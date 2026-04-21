from rest_framework import serializers

# from apps.product.api.v1.serializers.attribute_options import (
#     AttributeOptionCreateUpdateSerializer,
# )
# from apps.product.api.v1.serializers.attributes import AttributeCreateUpdateSerializer
from apps.product.models import (
    Unit,
    Variant,
)


class ProductVariantCreateUpdateSerializer(serializers.ModelSerializer):
    medias = serializers.ListField(
        child=serializers.FileField(),
        required=False,
        write_only=True,
    )

    attributes = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        write_only=True,
    )

    class Meta:
        model = Variant
        fields = (
            "id",
            "product",
            "sku_variant",
            "price_override",
            "moq_override",
            "stock_quantity",
            "is_active",
            "medias",
            "attributes",
        )


class ProductVariantListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    product = serializers.IntegerField(source="product.id")
    sku_variant = serializers.CharField()
    options = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    price_override = serializers.DecimalField(max_digits=14, decimal_places=2)
    moq_override = serializers.IntegerField()
    stock_quantity = serializers.IntegerField()
    is_active = serializers.BooleanField()


class UnitListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    unit = serializers.ChoiceField(choices=Unit.Unit.choices)


class UnitOfMeasureCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = ("id", "unit")
