from django.db import transaction

from apps.company.models import CompanyMember
from apps.order.api.v1.filters.order import OrderFilter
from apps.order.models import Order, RFQOrderAttribute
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
                "buyer", "product_variant__product", "category"
            )
            .prefetch_related(
                "attributes__attribute",
                "attributes__value_option",
                "product_variant__product_variant_medias",
            )
            .order_by("-created_at")
        )

        if CompanyMember.objects.filter(user=user).exists():
            user_company_ids = user.company_memberships.values_list(
                "company_id", flat=True
            )
            qs = qs.filter(product_variant__product__owner_id__in=user_company_ids)
        else:
            qs = qs.filter(buyer=user)

        return OrderFilter(query_params, queryset=qs).qs

    def get_by_id(self, pk):
        return Order.objects.filter(id=pk).first()

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            if attr != "attributes":
                setattr(instance, attr, value)
        instance.save()
        return instance

    def create(self, buyer, validated_data):
        attrs = validated_data.pop("attributes", [])
        order = Order.objects.create(buyer=buyer, **validated_data)
        self._handle_attributes(order, attrs)
        return order

    def update_attributes(self, order, attributes_data):
        with transaction.atomic():
            order.attributes.all().delete()
            self._handle_attributes(order, attributes_data)
