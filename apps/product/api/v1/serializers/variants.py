from rest_framework import serializers

# from apps.product.api.v1.serializers.attribute_options import (
#     AttributeOptionCreateUpdateSerializer,
# )
# from apps.product.api.v1.serializers.attributes import AttributeCreateUpdateSerializer
from apps.product.models import (
    AttributeValue,
    ProductAttributeValue,
    Variant,
)


class ProductAttributeValueSerializer(serializers.Serializer):
    attribute = serializers.IntegerField()
    value = serializers.CharField()

    class Meta:
        ref_name = "VariantProductAttributeValue"


class VariantCreateUpdateSerializer(serializers.ModelSerializer):
    attributes = ProductAttributeValueSerializer(
        many=True, write_only=True, required=False
    )

    class Meta:
        model = Variant
        fields = (
            "id",
            "product",
            "description_uz",
            "description_ru",
            "description_en",
            "sku_variant",
            "price_override",
            "moq_override",
            "stock_quantity",
            "attributes",
            "is_active",
        )

    def _set_attributes(self, variant, attributes_data):
        av_ids = ProductAttributeValue.objects.filter(product=variant).values_list(
            "attribute_value_id", flat=True
        )

        AttributeValue.objects.filter(id__in=av_ids).delete()

        ProductAttributeValue.objects.filter(product=variant).delete()

        product_attribute_values = []

        for item in attributes_data:
            attribute = item.get("attribute")
            value = item.get("value")

            created_value = AttributeValue.objects.create(
                attribute_id=attribute, value=value
            )

            product_attribute_values.append(
                ProductAttributeValue(
                    product=variant,
                    attribute_id=attribute,
                    attribute_value=created_value,
                )
            )

        ProductAttributeValue.objects.bulk_create(product_attribute_values)

    def create(self, validated_data):
        attributes_data = validated_data.pop("attributes", [])
        variant = super().create(validated_data)
        self._set_attributes(variant, attributes_data)
        return variant

    def update(self, instance, validated_data):
        attributes_data = validated_data.pop("attributes", None)
        variant = super().update(instance, validated_data)
        if attributes_data:
            self._set_attributes(variant, attributes_data)
        return variant


class VariantListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    product = serializers.IntegerField(source="product.id")
    description = serializers.CharField()
    sku_variant = serializers.CharField()
    options = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    price_override = serializers.DecimalField(max_digits=14, decimal_places=2)
    moq_override = serializers.IntegerField()
    stock_quantity = serializers.IntegerField()
    is_active = serializers.BooleanField()


class VariantDetailSerializer(VariantListSerializer):
    description_uz = serializers.CharField()
    description_ru = serializers.CharField()
    description_en = serializers.CharField()
