from apps.order.api.v1.filters.order import OrderFilter
from apps.order.models import Order


class CompanyOrderRepository:
    def get(self, pk, query_params):
        qs = Order.objects.filter(product_variant__product__owner=pk)
        return OrderFilter(query_params, queryset=qs).qs
