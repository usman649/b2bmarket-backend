from rest_framework import status

from apps.core.exceptions import ObjectNotFoundException, PermissionDeniedException
from apps.core.services import BaseService
from apps.order.api.v1.repositories.order import OrderRepository
from apps.order.api.v1.serializers.order import (
    OrderCreateUpdateSerializer,
    OrderListSerializer,
)
from apps.order.models import Order


class OrderService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = OrderRepository()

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
        return self.get_response(
            order, OrderListSerializer, context={"request": self.request}
        )

    def create_order(self):
        serializer = OrderCreateUpdateSerializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        order = self.db.create(self.request.user, serializer.validated_data)
        return self.get_response(
            order,
            OrderListSerializer,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )

    def update_order(self, pk):
        order = self.db.get_by_id(pk)
        data = self.request.data
        is_negotiation = order.status == Order.OrderStatus.NEGOTIATION

        if not is_negotiation:
            allowed_keys = {"status"}
            if any(key not in allowed_keys for key in data):
                raise PermissionDeniedException(
                    message="You can change the status only."
                )

        serializer = OrderCreateUpdateSerializer(data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        validated_data = serializer.validated_data

        if "attributes" in validated_data and is_negotiation:
            self.db.update_attributes(order, validated_data.pop("attributes"))

        self.db.update(order, validated_data)

        return self.get_response(
            order, OrderListSerializer, context={"request": self.request}
        )
