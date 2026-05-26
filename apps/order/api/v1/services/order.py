from rest_framework import status

from apps.authentication.models import User
from apps.chat.api.v1.serializers.conversations import ConversationListSerializer
from apps.chat.models import Conversation, Message
from apps.company.models import CompanyMember
from apps.core.exceptions import (
    ObjectNotFoundException,
    PermissionDeniedException,
    ValidationError,
)
from apps.core.services import BaseService
from apps.notification.api.v1.repositories.notifications import NotificationRepository
from apps.notification.models import Notification
from apps.order.api.v1.repositories.order import OrderRepository
from apps.order.api.v1.serializers.order import (
    OrderCreateUpdateSerializer,
    OrderItemCreateSerializer,
    OrderItemUpdateQuantitySerializer,
    OrderListSerializer,
)
from apps.order.models import Order
from apps.product.models import CartItem, Product, Variant


class OrderService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = OrderRepository()

    def _detect_order_type(self, items_data):
        variant_ids = [
            getattr(item.get("product_variant"), "pk", item.get("product_variant"))
            for item in items_data
            if item.get("product_variant")
        ]
        if not variant_ids:
            return Order.OrderType.READY
        product_types = set(
            Variant.objects.filter(id__in=variant_ids)
            .values_list("product__product_type", flat=True)
            .distinct()
        )
        if not product_types:
            return Order.OrderType.READY
        if product_types == {Product.ProductType.READY}:
            return Order.OrderType.READY
        if product_types == {Product.ProductType.MADE_TO_ORDER}:
            return Order.OrderType.RFQ
        if product_types == {Product.ProductType.BOTH}:
            return Order.OrderType.READY
        return Order.OrderType.BOTH

    def get_all_orders(self):
        user = self.request.user
        orders = self.db.get_all(user, query_params=self.request.query_params)
        return self.get_paginated_response(
            orders, OrderListSerializer, context={"request": self.request}
        )

    def get_order(self, pk):
        order = self.db.get_by_id(pk)
        if not order:
            raise ObjectNotFoundException(
                message="Order not found", message_key="order_not_found"
            )
        user = self.request.user
        if user.role not in (User.Roles.ADMIN, User.Roles.SUPER_ADMIN):
            is_buyer = order.buyer == user
            is_seller = CompanyMember.objects.filter(
                company=order.company, user=user
            ).exists()
            if not is_buyer and not is_seller:
                raise ObjectNotFoundException(
                    message="Order not found", message_key="order_not_found"
                )
        return self.get_response(
            order, OrderListSerializer, context={"request": self.request}
        )

    def create_order(self):
        serializer = OrderCreateUpdateSerializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        validated_data = serializer.validated_data

        items_data = validated_data.pop("items", [])
        if not items_data:
            cart_items = CartItem.objects.filter(
                cart__user=self.request.user,
                company=validated_data["company"],
            ).select_related("product__product")
            if not cart_items:
                raise ObjectNotFoundException(message="No cart items for this company")
            deadlines = []
            for cart_item in cart_items:
                item_data = {
                    "product_variant": cart_item.product,
                    "quantity": cart_item.quantity,
                }
                if cart_item.attribute_stock:
                    item_data["attribute_stock"] = cart_item.attribute_stock
                if cart_item.attributes:
                    item_data["attributes"] = cart_item.attributes
                if cart_item.deadline:
                    deadlines.append(cart_item.deadline)
                items_data.append(item_data)
            if deadlines and "deadline" not in validated_data:
                validated_data["deadline"] = min(deadlines)
            CartItem.objects.filter(
                cart__user=self.request.user,
                company=validated_data["company"],
            ).delete()

        for item in items_data:
            variant = item.get("product_variant")
            quantity = item.get("quantity")
            if variant and quantity:
                moq = variant.moq_override or variant.product.moq
                if quantity < moq:
                    raise ValidationError(
                        message=f"Minimum order quantity is {moq}",
                        message_key="quantity_below_moq",
                    )

        if "order_type" not in validated_data:
            validated_data["order_type"] = self._detect_order_type(items_data)
        validated_data["items"] = items_data
        order = self.db.create(self.request.user, validated_data)
        self._create_order_conversation(order)

        return self.get_response(
            order,
            OrderListSerializer,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )

    def _create_order_conversation(self, order):
        seller = (
            CompanyMember.objects.filter(
                company=order.company, user__role=User.Roles.SELLER
            )
            .select_related("user")
            .first()
        )
        conversation, created = Conversation.objects.get_or_create(
            order=order,
            defaults={
                "type": Conversation.Type.ORDER,
                "buyer": order.buyer,
                "seller": seller.user if seller else None,
            },
        )
        if created:
            msg = f"Order #{order.id} has been created."
            if order.order_type == Order.OrderType.RFQ:
                msg += " Start negotiating!"
            Message.objects.create(
                conversation=conversation,
                sender=order.buyer,
                system_message={
                    "type": "order_created",
                    "order_id": order.id,
                    "order_type": order.order_type,
                    "message": msg,
                },
            )

    def update_order(self, pk, partial=True):
        order = self.db.get_by_id(pk)
        if not order:
            raise ObjectNotFoundException(
                message="Order not found", message_key="order_not_found"
            )
        data = self.request.data
        is_negotiation = order.status == Order.OrderStatus.NEGOTIATION

        if not is_negotiation:
            allowed_keys = {"status"}
            if any(key not in allowed_keys for key in data):
                raise PermissionDeniedException(
                    message="You can change the status only."
                )

        serializer = OrderCreateUpdateSerializer(data=data, partial=partial)
        serializer.is_valid(raise_exception=True)
        validated_data = serializer.validated_data

        old_status = order.status
        self.db.update(order, validated_data)

        new_status = validated_data.get("status")
        if new_status and new_status != old_status:
            if new_status == Order.OrderStatus.ACCEPTED:
                NotificationRepository().create_notification(
                    user=order.buyer,
                    title="Order Accepted",
                    message=f"Your order #{order.id} has been accepted by the seller.",
                    notification_type=Notification.NotificationType.ORDER,
                )
            elif new_status == Order.OrderStatus.REJECTED:
                NotificationRepository().create_notification(
                    user=order.buyer,
                    title="Order Rejected",
                    message=f"Your order #{order.id} has been rejected by the seller.",
                    notification_type=Notification.NotificationType.ORDER,
                )

        return self.get_response(
            order, OrderListSerializer, context={"request": self.request}
        )

    def _verify_order_access(self, order, user):
        if user.role in (User.Roles.ADMIN, User.Roles.SUPER_ADMIN):
            return
        is_buyer = order.buyer == user
        is_seller = CompanyMember.objects.filter(
            company=order.company, user=user
        ).exists()
        if not is_buyer and not is_seller:
            raise ObjectNotFoundException(
                message="Order not found", message_key="order_not_found"
            )

    def update_item_quantity(self, order_pk, item_pk):
        order = self.db.get_by_id(order_pk)
        if not order:
            raise ObjectNotFoundException(
                message="Order not found", message_key="order_not_found"
            )
        self._verify_order_access(order, self.request.user)
        if order.status != Order.OrderStatus.NEGOTIATION:
            raise PermissionDeniedException(
                message="Items can only be modified during negotiation.",
                message_key="order_not_in_negotiation",
            )
        item = self.db.get_order_item(order_pk, item_pk)
        if not item:
            raise ObjectNotFoundException(
                message="Order item not found", message_key="order_item_not_found"
            )
        serializer = OrderItemUpdateQuantitySerializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        quantity = serializer.validated_data["quantity"]
        variant = item.product_variant
        available = (
            item.attribute_stock.quantity
            if item.attribute_stock
            else variant.stock_quantity
        )
        moq = variant.moq_override or variant.product.moq
        if quantity < moq:
            raise ValidationError(
                message=f"Minimum order quantity is {moq}",
                message_key="quantity_below_moq",
            )
        if quantity > available:
            raise ValidationError(
                message=f"Available quantity is {available}",
                message_key="quantity_exceeds_available",
            )
        self.db.update_item_quantity(item, quantity)
        return self.get_response(
            order, OrderListSerializer, context={"request": self.request}
        )

    def add_item(self, order_pk):
        order = self.db.get_by_id(order_pk)
        if not order:
            raise ObjectNotFoundException(
                message="Order not found", message_key="order_not_found"
            )
        self._verify_order_access(order, self.request.user)
        if order.status != Order.OrderStatus.NEGOTIATION:
            raise PermissionDeniedException(
                message="Items can only be added during negotiation.",
                message_key="order_not_in_negotiation",
            )
        serializer = OrderItemCreateSerializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        item_data = serializer.validated_data
        variant = item_data["product_variant"]
        quantity = item_data["quantity"]
        available = (
            item_data["attribute_stock"].quantity
            if item_data.get("attribute_stock")
            else variant.stock_quantity
        )
        moq = variant.moq_override or variant.product.moq
        if quantity < moq:
            raise ValidationError(
                message=f"Minimum order quantity is {moq}",
                message_key="quantity_below_moq",
            )
        if quantity > available:
            raise ValidationError(
                message=f"Available quantity is {available}",
                message_key="quantity_exceeds_available",
            )
        self.db.add_item(order, item_data)
        return self.get_response(
            order, OrderListSerializer, context={"request": self.request}
        )

    def remove_item(self, order_pk, item_pk):
        order = self.db.get_by_id(order_pk)
        if not order:
            raise ObjectNotFoundException(
                message="Order not found", message_key="order_not_found"
            )
        self._verify_order_access(order, self.request.user)
        if order.status != Order.OrderStatus.NEGOTIATION:
            raise PermissionDeniedException(
                message="Items can only be removed during negotiation.",
                message_key="order_not_in_negotiation",
            )
        item = self.db.get_order_item(order_pk, item_pk)
        if not item:
            raise ObjectNotFoundException(
                message="Order item not found", message_key="order_item_not_found"
            )
        self.db.delete_item(item)
        return self.get_response(
            order, OrderListSerializer, context={"request": self.request}
        )

    def delete_order(self, pk):
        order = self.db.get_by_id(pk)
        if not order:
            raise ObjectNotFoundException(
                message="Order not found", message_key="order_not_found"
            )
        self.db.delete(pk)
        return self.get_response_object(status_code=status.HTTP_204_NO_CONTENT)

    def get_order_conversation(self, pk):
        order = self.db.get_by_id(pk)
        if not order:
            raise ObjectNotFoundException(
                message="Order not found", message_key="order_not_found"
            )
        user = self.request.user
        if user.role not in (User.Roles.ADMIN, User.Roles.SUPER_ADMIN):
            is_buyer = order.buyer == user
            is_seller = CompanyMember.objects.filter(
                company=order.company, user=user
            ).exists()
            if not is_buyer and not is_seller:
                raise ObjectNotFoundException(
                    message="Order not found", message_key="order_not_found"
                )
        conversation = Conversation.objects.filter(order=order).first()
        if not conversation:
            raise ObjectNotFoundException(
                message="Conversation not found", message_key="conversation_not_found"
            )
        return self.get_response_object(
            conversation,
            ConversationListSerializer,
            context={"request": self.request},
        )
