from apps.core.services import BaseService
from apps.product.api.v1.filters.units import AttributeUnitFilter, UnitFilter
from apps.product.api.v1.repositories.units import (
    AttributeUnitRepository,
    UnitRepository,
)
from apps.product.api.v1.serializers.units import (
    AttributeUnitListSerializer,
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


class AttributeUnitService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = AttributeUnitRepository()

    def get_attribute_units(self, *args, **kwargs):
        unfiltered_attribute_units = self.db.get_attribute_units(*args, **kwargs)
        filtered_attribute_units = AttributeUnitFilter(
            data=self.request.query_params,
            queryset=unfiltered_attribute_units,
            request=self.request,
        ).qs
        return self.get_paginated_response(
            filtered_attribute_units,
            AttributeUnitListSerializer,
            context={"request": self.request},
        )
