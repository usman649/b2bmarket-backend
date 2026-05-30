import django_filters

from apps.order.models import Order


class OrderFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(lookup_expr="iexact")
    order_type = django_filters.CharFilter(lookup_expr="iexact")
    company = django_filters.NumberFilter(field_name="company_id")

    class Meta:
        model = Order
        fields = ("status", "order_type", "company")
