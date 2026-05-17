from rest_framework import serializers

from apps.company.api.v1.serializers.companies import CompanyListSerializer
from apps.product.api.v1.serializers.products import ProductListSerializer
from apps.product.models import Cart, CartItem


class CartCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = ("id", "product", "quantity")


class CartUpdateSerializer(serializers.Serializer):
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
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ("id", "product", "variant", "quantity", "company", "total_price")

    def get_total_price(self, obj):
        product = obj.product
        if not product:
            return None
        price = (
            getattr(product, "price_min", None)
            or getattr(product, "price_override", None)
            or 0
        )
        return obj.quantity * price


class CartGroupSerializer(serializers.Serializer):
    company = CompanyListSerializer(allow_null=True)
    items = CartItemSerializer(many=True)
    total_price = serializers.DecimalField(
        max_digits=14, decimal_places=2, read_only=True
    )

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["total_price"] = sum(
            item["total_price"]
            for item in data["items"]
            if item.get("total_price") is not None
        )
        return data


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
            items_data = items_serializer.data
            company_total = sum(
                item["total_price"]
                for item in items_data
                if item.get("total_price") is not None
            )
            groups_data.append(
                {
                    "company": company_serializer.data if company_serializer else None,
                    "items": items_data,
                    "company_total": company_total,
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
            items_data = items_serializer.data
            company_total = sum(
                item["total_price"]
                for item in items_data
                if item.get("total_price") is not None
            )
            groups_data.append(
                {
                    "company": company_serializer.data if company_serializer else None,
                    "items": items_data,
                    "company_total": company_total,
                }
            )
        return groups_data
