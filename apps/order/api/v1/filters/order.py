import django_filters

from apps.order.models import Order


class OrderFilter(django_filters.FilterSet):
    category = django_filters.NumberFilter(field_name="category_id")
    status = django_filters.CharFilter(lookup_expr="iexact")
    order_type = django_filters.CharFilter(lookup_expr="iexact")

    class Meta:
        model = Order
        fields = ("category", "status", "order_type")
