from rest_framework import serializers

from apps.product.models import (
    Attribute,
    AttributeUnit,
    Characteristic,
    Product,
    Unit,
    VariantMedia,
)


class CategoryBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()


class UnitBaseSerialzer(serializers.Serializer):
    id = serializers.IntegerField()
    unit = serializers.ChoiceField(choices=Unit.Unit.choices)


class AttributeUnitBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    unit = serializers.ChoiceField(choices=AttributeUnit.Unit.choices)


class IndustryBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()


class AttributeValueBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    value = serializers.CharField()


class ProductAttributeValueSerializer(serializers.Serializer):
    id = serializers.IntegerField(source="attribute.id")
    name = serializers.CharField(source="attribute.name")
    attribute_type = serializers.ChoiceField(
        source="attribute.attribute_type", choices=Attribute.Type.choices
    )
    unit = AttributeUnitBaseSerializer(source="attribute.unit")
    category = serializers.IntegerField(source="attribute.category_id")
    is_filterable = serializers.BooleanField(source="attribute.is_filterable")
    value = AttributeValueBaseSerializer(source="attribute_value")


class VariantMediaBaseSerializer(serializers.Serializer):
    product_variant = serializers.IntegerField(source="product_variant.id")
    file = serializers.FileField()
    product_media_type = serializers.ChoiceField(choices=VariantMedia.MediaType.choices)


class CharacteristicBaseSerializer(serializers.Serializer):
    name = serializers.CharField()
    value = serializers.CharField()


class VariantBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    moq_override = serializers.IntegerField()
    price_override = serializers.DecimalField(max_digits=14, decimal_places=2)
    sku_variant = serializers.CharField()
    stock_quantity = serializers.IntegerField()
    attributes = ProductAttributeValueSerializer(
        many=True, source="product_attribute_values"
    )
    is_active = serializers.BooleanField()


class ProductListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    sku = serializers.CharField()
    product_type = serializers.ChoiceField(choices=Product.ProductType.choices)
    price_type = serializers.ChoiceField(choices=Product.PriceType.choices)
    price_min = serializers.DecimalField(max_digits=55, decimal_places=2)
    price_max = serializers.DecimalField(max_digits=55, decimal_places=2)
    image = serializers.FileField()
    moq = serializers.IntegerField()
    moq_unit = UnitBaseSerialzer()
    lead_time_min = serializers.IntegerField()
    lead_time_max = serializers.IntegerField()
    industries = IndustryBaseSerializer(many=True, source="owner.industries")
    variants = serializers.IntegerField(source="product_variants.count")
    image = serializers.FileField()
    updated_at = serializers.DateTimeField()
    created_at = serializers.DateTimeField()


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = (
            "id",
            "name_uz",
            "name_ru",
            "name_en",
            "category",
            "sku",
            "image",
            "product_type",
            "price_type",
            "price_min",
            "price_max",
            "moq",
            "moq_unit",
            "lead_time_min",
            "lead_time_max",
            "is_active",
        )


class ProductDetailSerializer(ProductListSerializer):
    category = CategoryBaseSerializer()
    variants = VariantBaseSerializer(many=True, source="product_variants")
    images = serializers.SerializerMethodField()
    characteristics = serializers.SerializerMethodField()

    def get_images(self, obj):
        medias = VariantMedia.objects.filter(product_variant__product=obj)
        return VariantMediaBaseSerializer(medias, many=True, context=self.context).data

    def get_characteristics(self, obj):
        chars = Characteristic.objects.filter(product_variant__product=obj)
        return CharacteristicBaseSerializer(chars, many=True, context=self.context).data


class ProductSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    description = serializers.CharField()
    owner = serializers.IntegerField(read_only=True, source="owner.id")
    category = serializers.IntegerField(read_only=True, source="category.id")
