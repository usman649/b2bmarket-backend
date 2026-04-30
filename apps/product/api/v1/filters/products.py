import django_filters
from django.db.models import Q

from apps.product.models import Attribute, Product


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

    class Meta:
        model = Product
        fields = []

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        category_id = self.data.get("category")
        if category_id:
            attributes = Attribute.objects.filter(
                category_id=category_id,
                is_filterable=True,
            )

            for attr in attributes:
                if attr.attribute_type == Attribute.Type.RANGE:
                    self.filters[f"attribute_{attr.id}_min"] = (
                        django_filters.NumberFilter(
                            method=self._make_range_filter(attr.id, "min"),
                        )
                    )
                    self.filters[f"attribute_{attr.id}_max"] = (
                        django_filters.NumberFilter(
                            method=self._make_range_filter(attr.id, "max"),
                        )
                    )

                elif attr.attribute_type in (
                    Attribute.Type.TEXT,
                    Attribute.Type.SELECT,
                    Attribute.Type.MULTISELECT,
                ):
                    self.filters[f"attribute_{attr.id}"] = django_filters.CharFilter(
                        method=self._make_exact_filter(attr.id, attr.attribute_type),
                    )

                elif attr.attribute_type == Attribute.Type.NUMBER:
                    self.filters[f"attribute_{attr.id}"] = django_filters.NumberFilter(
                        method=self._make_exact_filter(attr.id, attr.attribute_type),
                    )

                elif attr.attribute_type == Attribute.Type.BOOLEAN:
                    self.filters[f"attribute_{attr.id}"] = django_filters.BooleanFilter(
                        method=self._make_exact_filter(attr.id, attr.attribute_type),
                    )

    def _make_range_filter(self, attribute_id, bound):
        def filter_method(queryset, name, value):
            lookup = "gte" if bound == "min" else "lte"
            return queryset.filter(
                product_variants__product_attribute_values__attribute_id=attribute_id,
                product_variants__product_attribute_values__attribute__attribute_type=Attribute.Type.RANGE,
                **{
                    f"product_variants__product_attribute \
                    _values__attribute_value__value__{lookup}": value,
                },
            )

        return filter_method

    def _make_exact_filter(self, attribute_id, attribute_type):
        def filter_method(queryset, name, value):
            return queryset.filter(
                product_variants__product_attribute_values__attribute_id=attribute_id,
                product_variants__product_attribute_values__attribute__attribute_type=attribute_type,
                product_variants__product_attribute_values__attribute_value__value__icontains=value,
            )

        return filter_method

    def search_filter(self, queryset, name, value):
        return queryset.filter(
            Q(name__icontains=value)
            | Q(sku__icontains=value)
            | Q(product_variants__sku_variant__icontains=value)
        )

    def filter_popular(self, queryset, name, value):
        queryset = queryset.all()
        return queryset
