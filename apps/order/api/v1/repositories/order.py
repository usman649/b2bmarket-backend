from django.db import transaction

from apps.company.models import CompanyMember
from apps.order.api.v1.filters.order import OrderFilter
from apps.order.models import Order, OrderItem, RFQOrderAttribute
from apps.product.models import AttributeValue


class OrderRepository:
    def _handle_attributes(self, order, attributes_data):
        for attr_data in attributes_data:
            attribute = attr_data.get("attribute")
            value_obj = attr_data.get("value_option")
            value_str = attr_data.get("value")

            if not value_obj:
                value_obj = AttributeValue.objects.filter(
                    attribute=attribute, value=value_str
                ).first()
                if not value_obj:
                    value_obj = AttributeValue.objects.create(
                        attribute=attribute, value=value_str
                    )

            RFQOrderAttribute.objects.create(
                order=order, attribute=attribute, value_option=value_obj
            )

    def get_all(self, user, query_params):
        qs = (
            Order.objects.select_related(
                "buyer", "company"
            )
            .prefetch_related(
                "items__product_variant__product",
                "items__product_variant__product_variant_medias",
                "items__category",
                "attributes__attribute",
                "attributes__value_option",
            )
            .order_by("-created_at")
        )

        if CompanyMember.objects.filter(user=user).exists():
            user_company_ids = user.company_memberships.values_list(
                "company_id", flat=True
            )
            qs = qs.filter(company_id__in=user_company_ids)
        else:
            qs = qs.filter(buyer=user)

        return OrderFilter(query_params, queryset=qs).qs

    def get_by_id(self, pk):
        return (
            Order.objects.select_related("buyer", "company")
            .prefetch_related(
                "items__product_variant__product",
                "items__product_variant__product_variant_medias",
                "items__category",
                "attributes__attribute",
                "attributes__value_option",
            )
            .filter(id=pk)
            .first()
        )

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            if attr != "attributes" and attr != "items":
                setattr(instance, attr, value)
        instance.save()
        return instance

    def create(self, buyer, validated_data):
        attrs = validated_data.pop("attributes", [])
        items_data = validated_data.pop("items", [])
        order = Order.objects.create(buyer=buyer, **validated_data)
        self._handle_items(order, items_data)
        self._handle_attributes(order, attrs)
        return order

    def _handle_items(self, order, items_data):
        for item_data in items_data:
            OrderItem.objects.create(order=order, **item_data)

    def update_attributes(self, order, attributes_data):
        with transaction.atomic():
            order.attributes.all().delete()
            self._handle_attributes(order, attributes_data)

    def create_order_from_cart_group(
        self, buyer, company, items_data, order_type="ready"
    ):
        with transaction.atomic():
            order = Order.objects.create(
                buyer=buyer,
                company=company,
                order_type=order_type,
            )
            for item_data in items_data:
                OrderItem.objects.create(order=order, **item_data)
            return order

    def delete(self, pk):
        order = self.get_by_id(pk)
        if order:
            order.delete()
            return True
        return False

    def get_all_by_ids(self, ids):
        return Order.objects.filter(id__in=ids).select_related(
            "buyer", "company"
        ).prefetch_related(
            "items__product_variant__product",
            "items__product_variant__product_variant_medias",
            "items__category",
            "attributes__attribute",
            "attributes__value_option",
        )
