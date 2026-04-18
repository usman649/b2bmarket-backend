from rest_framework import serializers

from apps.product.models import (
    Attribute,
    Product,
    ProductVariantMedia,
)


class CategoryBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    image = serializers.CharField()
    code = serializers.CharField()
    slug = serializers.CharField()
    parent = serializers.IntegerField()
    level = serializers.IntegerField()
    is_leaf = serializers.BooleanField()
    name = serializers.CharField()
    is_active = serializers.BooleanField


class UnitOfMeasureBaseSerialzer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    symbol = serializers.CharField()


class ProductVariantMediaBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    user = serializers.IntegerField(source="user.id")
    product_variant = serializers.IntegerField(source="product_variant.id")
    file = serializers.FileField()
    product_media_type = serializers.ChoiceField(
        choices=ProductVariantMedia.ProductMediaType.choices
    )


class AttributeOptionBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    value = serializers.CharField()
    is_active = serializers.BooleanField()


class AttributeBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    attribute_type = serializers.ChoiceField(choices=Attribute.AttributeType.choices)
    unit = UnitOfMeasureBaseSerialzer()
    is_filterable = serializers.BooleanField()
    is_active = serializers.BooleanField()
    attribute_options = AttributeOptionBaseSerializer(many=True)


class AttributeOptionWithAttributeSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    value = serializers.CharField()
    is_active = serializers.BooleanField()
    attribute = AttributeBaseSerializer()


class ProductVariantBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    sku_variant = serializers.IntegerField()
    slug = serializers.CharField()
    color = serializers.CharField()
    size = serializers.CharField()
    material = serializers.CharField()
    price_override = serializers.DecimalField(max_digits=55, decimal_places=2)
    moq_override = serializers.IntegerField()
    stock_quantity = serializers.IntegerField()
    options = AttributeOptionWithAttributeSerializer(many=True)


class IndustryBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()


class ProductListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    slug = serializers.CharField()
    sku = serializers.CharField()
    product_type = serializers.ChoiceField(choices=Product.ProductType.choices)
    price_type = serializers.ChoiceField(choices=Product.PriceType.choices)
    price_min = serializers.DecimalField(max_digits=55, decimal_places=2)
    price_max = serializers.DecimalField(max_digits=55, decimal_places=2)
    moq = serializers.IntegerField()
    moq_unit = UnitOfMeasureBaseSerialzer()
    lead_time_min = serializers.IntegerField()
    lead_time_max = serializers.IntegerField()
    industry = IndustryBaseSerializer(many=True, source="owner.industries")
    product_variants = ProductVariantBaseSerializer(many=True)
    product_variant_medias = serializers.SerializerMethodField()
    updated_at = serializers.DateTimeField()
    created_at = serializers.DateTimeField()

    def get_product_variant_medias(self, obj):
        medias = ProductVariantMedia.objects.filter(product_variant__product=obj)
        return ProductVariantMediaBaseSerializer(medias, many=True).data


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = (
            "id",
            "name_uz",
            "name_ru",
            "name_en",
            "description_uz",
            "description_ru",
            "description_en",
            "category",
            "sku",
            "product_type",
            "price_type",
            "price_min",
            "price_max",
            "is_active",
            "moq",
            "moq_unit",
            "lead_time_min",
            "lead_time_max",
        )


class ProductDetailSerializer(ProductListSerializer):
    category = CategoryBaseSerializer(read_only=True)


class ProductSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    description = serializers.CharField()
    owner = serializers.IntegerField(read_only=True, source="owner.id")
    category = serializers.IntegerField(read_only=True, source="category.id")
