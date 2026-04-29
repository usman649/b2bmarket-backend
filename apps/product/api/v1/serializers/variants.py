from rest_framework import serializers

from apps.product.models import (
    AttributeValue,
    Characteristic,
    ProductAttributeValue,
    Variant,
    VariantMedia,
)


class ProductAttributeValueSerializer(serializers.Serializer):
    attribute = serializers.IntegerField()
    value = serializers.CharField()

    class Meta:
        ref_name = "VariantProductAttributeValue"


class CharacteristicSerializer(serializers.Serializer):
    name = serializers.CharField()
    value = serializers.CharField()


class VariantCreateUpdateSerializer(serializers.ModelSerializer):
    attributes = ProductAttributeValueSerializer(
        many=True, write_only=True, required=False
    )
    images = serializers.ListField(child=serializers.FileField(), required=False)
    characteristics = CharacteristicSerializer(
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
            "images",
            "characteristics",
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

    def _set_images(self, variant, images_data):
        request = self.context.get("request")
        user = request.user

        old_medias = variant.product_variant_medias.all()
        old_medias.delete()

        new_medias = []
        for image in images_data:
            new_medias.append(
                VariantMedia(
                    user=user,
                    product_variant=variant,
                    file=image,
                )
            )
        VariantMedia.objects.bulk_create(new_medias)

    def _set_characteristics(self, variant, characteristics_data):
        Characteristic.objects.filter(product_variant=variant).delete()
        Characteristic.objects.bulk_create(
            [
                Characteristic(product_variant=variant, **item)
                for item in characteristics_data
            ]
        )

    def create(self, validated_data):
        attributes_data = validated_data.pop("attributes", [])
        images_data = validated_data.pop("images", [])
        characteristics_data = validated_data.pop("characteristics", [])
        variant = super().create(validated_data)
        self._set_attributes(variant, attributes_data)
        self._set_images(variant, images_data)
        self._set_characteristics(variant, characteristics_data)
        return variant

    def update(self, instance, validated_data):
        attributes_data = validated_data.pop("attributes", [])
        images_data = validated_data.pop("images", [])
        characteristics_data = validated_data.pop("characteristics", [])
        variant = super().update(instance, validated_data)
        if attributes_data:
            self._set_attributes(variant, attributes_data)
        if images_data:
            self._set_images(variant, images_data)
        if characteristics_data:
            self._set_characteristics(variant, characteristics_data)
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
