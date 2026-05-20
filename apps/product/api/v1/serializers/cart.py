from rest_framework import serializers

from apps.company.api.v1.serializers.companies import CompanyListSerializer
from apps.product.api.v1.serializers.products import ProductListSerializer
from apps.product.api.v1.utils.cart import get_cart_item_total_price
from apps.product.models import Cart, CartItem, VariantAttributeStock


class CartCreateSerializer(serializers.ModelSerializer):
    attribute_stock = serializers.PrimaryKeyRelatedField(
        queryset=VariantAttributeStock.objects.all(),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = CartItem
        fields = ("id", "product", "quantity", "attribute_stock")


class CartUpdateSerializer(serializers.Serializer):
    quantity = serializers.IntegerField()


class CartAttributeStockValueSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    value = serializers.CharField()


class CartAttributeStockSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    attribute_values = CartAttributeStockValueSerializer(many=True)
    quantity = serializers.IntegerField()


class CartVariantSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    sku_variant = serializers.CharField()
    description = serializers.CharField()
    price_override = serializers.DecimalField(
        max_digits=14, decimal_places=2, allow_null=True
    )
    moq_override = serializers.IntegerField()
    stock_quantity = serializers.IntegerField()
    is_active = serializers.BooleanField()


class CartItemSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True, source="product.product")
    variant = CartVariantSerializer(read_only=True, source="product")
    attribute_stock = CartAttributeStockSerializer(read_only=True)
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = (
            "id",
            "product",
            "variant",
            "attribute_stock",
            "quantity",
            "company",
            "total_price",
        )

    def get_total_price(self, obj):
        return get_cart_item_total_price(obj)


class CartGroupSerializer(serializers.Serializer):
    company = CompanyListSerializer(allow_null=True)
    items = CartItemSerializer(many=True)
    total_price = serializers.SerializerMethodField()

    def get_total_price(self, obj):
        return sum(
            get_cart_item_total_price(item) or 0 for item in obj.get("items", [])
        )


class CartListSerializer(serializers.ModelSerializer):
    groups = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ("id", "groups")

    def get_groups(self, obj):
        items = obj.cartitem_set.select_related(
            "product", "company", "product__product__owner"
        ).all()
        grouped = {}
        for item in items:
            company = item.company or (
                item.product.product.owner if item.product else None
            )
            if company not in grouped:
                grouped[company] = []
            grouped[company].append(item)

        groups_data = []
        for company, company_items in grouped.items():
            company_serializer = (
                CompanyListSerializer(company, context=self.context)
                if company
                else None
            )
            items_serializer = CartItemSerializer(
                company_items, many=True, context=self.context
            )
            groups_data.append(
                {
                    "company": company_serializer.data if company_serializer else None,
                    "items": items_serializer.data,
                }
            )
        return groups_data


class CartSerializer(serializers.ModelSerializer):
    groups = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ("id", "groups")

    def get_groups(self, obj):
        items = obj.cartitem_set.select_related(
            "product", "company", "product__product__owner"
        ).all()
        grouped = {}
        for item in items:
            company = item.company or (
                item.product.product.owner if item.product else None
            )
            if company not in grouped:
                grouped[company] = []
            grouped[company].append(item)

        groups_data = []
        for company, company_items in grouped.items():
            company_serializer = (
                CompanyListSerializer(company, context=self.context)
                if company
                else None
            )
            items_serializer = CartItemSerializer(
                company_items, many=True, context=self.context
            )
            groups_data.append(
                {
                    "company": company_serializer.data if company_serializer else None,
                    "items": items_serializer.data,
                }
            )
        return groups_data
