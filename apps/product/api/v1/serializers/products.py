from rest_framework import serializers

from apps.company.api.v1.serializers.companies import CompanySerializer
from apps.company.models import Company
from apps.product.api.v1.serializers.categories import CategoryListSerializer
from apps.product.models import (
    Attribute,
    Product,
    VariantMedia,
)


class CategoryBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()


class UnitBaseSerialzer(serializers.Serializer):
    id = serializers.IntegerField()
    unit = serializers.CharField()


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


class AttributeValueStockBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    value = serializers.CharField()


class AttributeStockBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    attribute_values = AttributeValueStockBaseSerializer(many=True)
    quantity = serializers.IntegerField()


class VariantBaseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    variant_constructor_id = serializers.SerializerMethodField()
    description = serializers.CharField()
    moq_override = serializers.IntegerField()
    price_override = serializers.DecimalField(max_digits=14, decimal_places=2)
    sku_variant = serializers.CharField()
    stock_quantity = serializers.IntegerField()
    attributes = ProductAttributeValueSerializer(
        many=True, source="product_attribute_values"
    )
    medias = VariantMediaBaseSerializer(many=True, source="product_variant_medias")
    characteristics = CharacteristicBaseSerializer(
        many=True, source="characteristic_set"
    )
    attribute_stocks = AttributeStockBaseSerializer(many=True, read_only=True)
    is_active = serializers.BooleanField()

    def get_variant_constructor_id(self, obj):
        vc = obj.variant_constructors.first()
        return vc.id if vc else None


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
    category = serializers.IntegerField(source="category_id")
    variants = serializers.IntegerField(source="product_variants.count")
    company = CompanySerializer(source="owner")
    image = serializers.FileField()
    updated_at = serializers.DateTimeField()
    created_at = serializers.DateTimeField()


class CompanyProductListSerializer(ProductListSerializer):
    category = CategoryBaseSerializer()


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    owner = serializers.PrimaryKeyRelatedField(
        queryset=Company.objects.all(), required=False, allow_null=True
    )

    class Meta:
        model = Product
        fields = (
            "id",
            "owner",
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
    product_id = serializers.IntegerField(source="pk")
    constructor_id = serializers.SerializerMethodField()
    category = CategoryBaseSerializer()
    variants = VariantBaseSerializer(many=True, source="product_variants")
    moderator_comment = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()

    def _get_constructor(self, obj):
        return getattr(obj, "product_constructor", None)

    def get_constructor_id(self, obj):
        constructor = self._get_constructor(obj)
        return constructor.id if constructor else None

    def get_moderator_comment(self, obj):
        constructor = self._get_constructor(obj)
        return constructor.moderator_comment if constructor else ""

    def get_status(self, obj):
        constructor = self._get_constructor(obj)
        return constructor.status if constructor else None


class ProductSerializer(serializers.Serializer):
    id = serializers.IntegerField(source="product.id")
    name = serializers.CharField(source="product.name")
    media = serializers.SerializerMethodField()
    owner = serializers.IntegerField(read_only=True, source="product.owner.id")
    category = serializers.IntegerField(read_only=True, source="product.category.id")

    def get_media(self, obj):
        first = obj.product_variant_medias.first()
        if not first or not first.file:
            return None
        request = self.context.get("request")
        url = first.file.url
        return request.build_absolute_uri(url) if request else url


class DraftProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ("id",)


class GlobalSearchSerializer(serializers.Serializer):
    products = ProductSerializer(many=True)
    categories = CategoryListSerializer(many=True)
    companies = CompanySerializer(many=True)
