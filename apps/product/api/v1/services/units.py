from apps.core.services import BaseService
from apps.product.api.v1.filters.units import UnitFilter
from apps.product.api.v1.repositories.units import (
    UnitRepository,
)
from apps.product.api.v1.serializers.units import (
    UnitListSerializer,
)


class UnitService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = UnitRepository()

    def get_units(self, *args, **kwargs):
        unfiltered_units = self.db.get_units(*args, **kwargs)
        filtered_units = UnitFilter(
            data=self.request.query_params,
            queryset=unfiltered_units,
            request=self.request,
        ).qs
        return self.get_paginated_response(
            filtered_units, UnitListSerializer, context={"request": self.request}
        )
