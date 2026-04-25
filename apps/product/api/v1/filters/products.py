import django_filters

from apps.product.models import Product


class ProductFilter(django_filters.FilterSet):
    category = django_filters.NumberFilter(field_name="category_id")

    class Meta:
        model = Product
        fields = ("category",)




class PublicProductFilter(django_filters.FilterSet):
    category = django_filters.NumberFilter(field_name="category_id")
    is_popular = django_filters.BooleanFilter(method="filter_popular")

    class Meta:
        model = Product
        fields = ("category", "is_popular")


    def filter_popular(self, queryset, name, value):
        queryset = queryset.all()
        return queryset