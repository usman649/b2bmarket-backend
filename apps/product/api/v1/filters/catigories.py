from apps.product.models import Category
import django_filters


class CategoryFilter(django_filters.FilterSet):
    is_popular = django_filters.BooleanFilter(method="filter_popular")

    class Meta:
        model = Category
        fields = ("is_popular", )


    def filter_popular(self, queryset, name, value):
        queryset = queryset.all()
        return queryset