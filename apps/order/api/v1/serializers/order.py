from rest_framework import serializers

from apps.company.api.v1.serializers.companies import CompanyListSerializer
from apps.company.models import Company
from apps.order.models import Order, OrderItem
from apps.product.models import Attribute, AttributeValue, Category, Variant, VariantAttributeStock


class VariantMediaSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    file = serializers.FileField()
    product_media_type = serializers.CharField()


class SimpleProductSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField()
    product_type = serializers.CharField()
    price_type = serializers.CharField()
    price_min = serializers.DecimalField(max_digits=55, decimal_places=2)
    price_max = serializers.DecimalField(max_digits=55, decimal_places=2)
    moq = serializers.IntegerField()
    sku = serializers.CharField()


class ProductVariantDetailSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    sku_variant = serializers.CharField()
    price_override = serializers.DecimalField(max_digits=14, decimal_places=2)
    moq_override = serializers.IntegerField()
    stock_quantity = serializers.IntegerField()
    medias = VariantMediaSerializer(
        source="product_variant_medias", many=True, read_only=True
    )


class RFQAttributeSerializer(serializers.Serializer):
    attribute = serializers.PrimaryKeyRelatedField(queryset=Attribute.objects.all())
    value_option = serializers.PrimaryKeyRelatedField(
        queryset=AttributeValue.objects.all(), required=False
    )
    value = serializers.CharField(required=False, allow_null=True)


class OrderAttributeStockValueSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    value = serializers.CharField()


class OrderAttributeStockSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    attribute_values = OrderAttributeStockValueSerializer(many=True)
    quantity = serializers.IntegerField()


class OrderItemSerializer(serializers.ModelSerializer):
    product = SimpleProductSerializer(source="product_variant.product", read_only=True)
    variant = ProductVariantDetailSerializer(
        source="product_variant", read_only=True
    )
    attribute_stock = OrderAttributeStockSerializer(read_only=True)
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = (
            "id",
            "product",
            "variant",
            "attribute_stock",
            "quantity",
            "price_min",
            "price_max",
            "total_price",
            "category",
            "description",
        )

    def get_total_price(self, obj):
        price = (
            obj.price_min
            or obj.price_max
            or obj.product_variant.price_override
            or obj.product_variant.product.price_min
            or 0
        )
        return obj.quantity * price


class OrderItemCreateSerializer(serializers.Serializer):
    product_variant = serializers.PrimaryKeyRelatedField(queryset=Variant.objects.all())
    attribute_stock = serializers.PrimaryKeyRelatedField(
        queryset=VariantAttributeStock.objects.all(),
        required=False,
        allow_null=True,
    )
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

    def validate(self, data):
        variant = data.get("product_variant")
        quantity = data.get("quantity")
        attribute_stock = data.get("attribute_stock")

        if attribute_stock and attribute_stock.variant != variant:
            raise serializers.ValidationError(
                {"attribute_stock": "Attribute stock does not belong to this variant."}
            )

        if variant and quantity:
            available = (
                attribute_stock.quantity if attribute_stock
                else variant.stock_quantity
            )
            if quantity < variant.moq_override:
                raise serializers.ValidationError(
                    {
                        "quantity": "The order quantity may not less than MOQ"
                        + f" (Minimal: {variant.moq_override})."
                    }
                )
            elif quantity > available:
                raise serializers.ValidationError(
                    {
                        "quantity": "The order quantity may not greater than"
                        + f" available quantity (Max: {available})."
                    }
                )

        return data


class OrderCreateUpdateSerializer(serializers.Serializer):
    order_type = serializers.ChoiceField(
        choices=Order.OrderType.choices, required=False
    )
    status = serializers.ChoiceField(choices=Order.OrderStatus.choices, required=False)
    company = serializers.PrimaryKeyRelatedField(
        queryset=Company.objects.all()
    )
    deadline = serializers.DateTimeField(required=False, allow_null=True)
    budget = serializers.DecimalField(
        max_digits=14, decimal_places=2, required=False, allow_null=True
    )
    items = OrderItemCreateSerializer(many=True, required=False)
    attributes = RFQAttributeSerializer(many=True, required=False)

    def validate_order_type(self, value):
        if value == Order.OrderType.BOTH:
            raise serializers.ValidationError(
                "'Both' order type is auto-detected from items. "
                "Choose 'ready' or 'rfq', or omit it."
            )
        return value


class OrderListSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    buyer = serializers.StringRelatedField()
    company = CompanyListSerializer(read_only=True)
    order_type = serializers.CharField()
    status = serializers.CharField()
    deadline = serializers.DateTimeField(read_only=True)
    budget = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)
    attributes = serializers.SerializerMethodField()

    def get_attributes(self, obj):
        if obj.order_type not in ("rfq", "both"):
            return {}
        return {
            attr.attribute.name: attr.value_option.value if attr.value_option else None
            for attr in obj.attributes.all()
        }
