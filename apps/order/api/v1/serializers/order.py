from rest_framework import serializers

from apps.order.models import Order
from apps.product.models import Attribute, AttributeValue, Category, Variant


class RFQAttributeSerializer(serializers.Serializer):
    attribute_id = serializers.PrimaryKeyRelatedField(queryset=Attribute.objects.all())
    value_option_id = serializers.PrimaryKeyRelatedField(
        queryset=AttributeValue.objects.all(), required=False
    )


class OrderCreateUpdateSerializer(serializers.Serializer):
    order_type = serializers.ChoiceField(choices=Order.OrderType.choices)
    product_variant = serializers.PrimaryKeyRelatedField(queryset=Variant.objects.all())
    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), required=False, allow_null=True
    )
    description = serializers.CharField(required=False, allow_null=True)
    quantity = serializers.IntegerField()
    price_unit = serializers.DecimalField(
        max_digits=14, decimal_places=2, required=False, allow_null=True
    )
    price_min = serializers.DecimalField(
        max_digits=14, decimal_places=2, required=False, allow_null=True
    )
    price_max = serializers.DecimalField(
        max_digits=14, decimal_places=2, required=False, allow_null=True
    )
    deadline = serializers.DateTimeField(required=False, allow_null=True)
    attributes = RFQAttributeSerializer(many=True, required=False)

    def validate(self, data):
        if data.get("order_type") == Order.OrderType.RFQ and not data.get("category"):
            raise serializers.ValidationError(
                {"category": "RFQ uchun kategoriya shart."}
            )
        return data


class OrderListSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    buyer = serializers.StringRelatedField()
    order_type = serializers.CharField()
    status = serializers.CharField()
    product_variant = serializers.PrimaryKeyRelatedField(read_only=True)
    quantity = serializers.IntegerField()
    created_at = serializers.DateTimeField(read_only=True)

    attributes = serializers.SerializerMethodField()

    def get_attributes(self, obj):
        if obj.order_type != "rfq":
            return {}
        return {
            attr.attribute.name: attr.value_option.value if attr.value_option else None
            for attr in obj.attributes.all()
        }
