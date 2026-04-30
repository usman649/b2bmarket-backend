from apps.order.api.v1.filters.order import OrderFilter
from apps.order.models import Order


class CompanyOrderRepository:
    def get(self, pk, query_params):
        qs = (
            Order.objects.filter(product_variant__product__owner_id=pk)
            .select_related("buyer", "product_variant__product", "category")
            .prefetch_related(
                "attributes__attribute",
                "attributes__value_option",
                "product_variant__product_variant_medias",
            )
        )
        return OrderFilter(query_params, queryset=qs).qs
