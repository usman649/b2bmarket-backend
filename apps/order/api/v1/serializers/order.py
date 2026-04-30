from rest_framework import serializers

from apps.order.models import Order
from apps.product.models import (
    Attribute,
    AttributeValue,
    Category,
    Product,
    Variant,
    VariantMedia,
)


class VariantMediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = VariantMedia
        fields = ["id", "file", "product_media_type"]


class SimpleProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "name", "product_type", "price_type"]


class ProductVariantDetailSerializer(serializers.ModelSerializer):
    product = SimpleProductSerializer(read_only=True)
    medias = VariantMediaSerializer(
        source="product_variant_medias", many=True, read_only=True
    )

    class Meta:
        model = Variant
        fields = [
            "id",
            "product",
            "sku_variant",
            "price_override",
            "moq_override",
            "stock_quantity",
            "medias",
        ]


class RFQAttributeSerializer(serializers.Serializer):
    attribute = serializers.PrimaryKeyRelatedField(queryset=Attribute.objects.all())
    value_option = serializers.PrimaryKeyRelatedField(
        queryset=AttributeValue.objects.all(), required=False
    )
    value = serializers.CharField(required=False, allow_null=True)


class OrderCreateUpdateSerializer(serializers.Serializer):
    order_type = serializers.ChoiceField(choices=Order.OrderType.choices)
    status = serializers.ChoiceField(choices=Order.OrderStatus.choices)
    product_variant = serializers.PrimaryKeyRelatedField(queryset=Variant.objects.all())
    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), required=False, allow_null=True
    )
    description = serializers.CharField(required=False, allow_null=True)
    quantity = serializers.IntegerField()
    price_min = serializers.DecimalField(
        max_digits=14, decimal_places=2, required=False, allow_null=True
    )
    price_max = serializers.DecimalField(
        max_digits=14, decimal_places=2, required=False, allow_null=True
    )
    deadline = serializers.DateTimeField(required=False, allow_null=True)
    attributes = RFQAttributeSerializer(many=True, required=False)

    def validate(self, data):
        variant = data.get("product_variant")
        quantity = data.get("quantity")
        order_type = data.get("order_type")

        if order_type == Order.OrderType.RFQ and not data.get("category"):
            raise serializers.ValidationError(
                {"category": "You must select category for the RFQ order"}
            )

        if variant and quantity:
            if quantity < variant.moq_override:
                raise serializers.ValidationError(
                    {
                        "quantity": "The order quantity may not less than MOQ"
                        + f" (Minimal: {variant.moq_override})."
                    }
                )
            elif quantity > variant.stock_quantity:
                raise serializers.ValidationError(
                    {
                        "quantity": "The order quantity may not greater than"
                        + f" available quantity (Max: {variant.stock_quantity})."
                    }
                )

        return data


class OrderListSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    buyer = serializers.StringRelatedField()
    order_type = serializers.CharField()
    status = serializers.CharField()
    product_variant = ProductVariantDetailSerializer(read_only=True)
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
