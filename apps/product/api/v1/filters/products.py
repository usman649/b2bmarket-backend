import django_filters
from django.db.models import Count, Q

from apps.product.models import Attribute, AttributeValue, Product


class ProductFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="search_filter")
    category = django_filters.NumberFilter(field_name="category_id")
    product_type = django_filters.ChoiceFilter(choices=Product.ProductType.choices)
    price_type = django_filters.ChoiceFilter(choices=Product.PriceType.choices)
    price_min = django_filters.NumberFilter(
        field_name="price_min",
        lookup_expr="gte",
    )
    price_max = django_filters.NumberFilter(
        field_name="price_max",
        lookup_expr="lte",
    )
    is_active = django_filters.BooleanFilter(field_name="is_active")

    class Meta:
        model = Product
        fields = (
            "category",
            "product_type",
            "price_type",
            "price_min",
            "price_max",
            "is_active",
        )

    def search_filter(self, queryset, name, value):
        return queryset.filter(
            Q(name__icontains=value)
            | Q(sku__icontains=value)
            | Q(product_variants__sku_variant__icontains=value)
        )


class ProductDynamicFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="search_filter")
    category = django_filters.NumberFilter(field_name="category_id")
    price_min = django_filters.NumberFilter(field_name="price_min", lookup_expr="gte")
    price_max = django_filters.NumberFilter(field_name="price_max", lookup_expr="lte")
    product_type = django_filters.CharFilter(field_name="product_type")
    is_popular = django_filters.BooleanFilter(method="filter_popular")
    values = django_filters.BaseInFilter(
        field_name="product_variants__product_attribute_values__attribute_value_id",
        method="filter_by_attribute_values",
    )

    def search_filter(self, queryset, name, value):
        return queryset.filter(
            Q(name__icontains=value)
            | Q(sku__icontains=value)
            | Q(product_variants__sku_variant__icontains=value)
        )

    def filter_popular(self, queryset, name, value):
        if not value:
            return queryset
        return queryset.annotate(
            orders_count=Count("product_variants__order", distinct=True)
        ).order_by("-orders_count", "-created_at")

    def filter_by_attribute_values(self, queryset, name, value):
        category_id = self.data.get("category")
        attribute_id = self.data.get("attribute")

        if not attribute_id:
            return queryset

        attribute = Attribute.objects.filter(
            id=attribute_id,
            category_id=category_id,
            is_filterable=True,
        ).first()

        if not attribute:
            return queryset

        valid_value_ids = AttributeValue.objects.filter(
            id__in=value,
            attribute=attribute,
        ).values_list("id", flat=True)

        return queryset.filter(
            product_variants__product_attribute_values__attribute_id=attribute.id,
            product_variants__product_attribute_values__attribute_value_id__in=valid_value_ids,
        )


class GlobalSearchFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="search_filter")

    def search_filter(self, queryset, name, value):
        return queryset.filter(
            Q(name__icontains=value)
            | Q(name_uz__icontains=value)
            | Q(name_ru__icontains=value)
            | Q(name_en__icontains=value)
        )[:5]
