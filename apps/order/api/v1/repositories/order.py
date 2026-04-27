from django.db import transaction

from apps.order.api.v1.filters.order import OrderFilter
from apps.order.models import Order, RFQOrderAttribute


class OrderRepository:
    def get_all(self, query_params):
        qs = (
            Order.objects.select_related("buyer", "product_variant", "category")
            .prefetch_related("attributes__attribute", "attributes__value_option")
            .order_by("-created_at")
        )

        return OrderFilter(query_params, queryset=qs).qs

    def get_by_id(self, pk):
        return Order.objects.filter(id=pk).first()

    def create(self, buyer, validated_data):
        attrs = validated_data.pop("attributes", [])
        with transaction.atomic():
            order = Order.objects.create(buyer=buyer, **validated_data)
            for attr in attrs:
                RFQOrderAttribute.objects.create(order=order, **attr)
            return order

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            if attr != "attributes":
                setattr(instance, attr, value)
        instance.save()
        return instance

    def delete(self, instance):
        instance.delete()
