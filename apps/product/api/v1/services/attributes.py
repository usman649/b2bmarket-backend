from apps.core.services import BaseService
from apps.product.api.v1.filters.attributes import AttributeFilter
from apps.product.api.v1.repositories.attributes import (
    AttributeRepository,
)
from apps.product.api.v1.serializers.attributes import (
    AttributeFilterSerializer,
    AttributeListSerializer,
)


class AttributeService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = AttributeRepository()

    def get_attributes(self, *args, **kwargs):
        unfiltered_attributes = self.db.get_attributes()
        filtered_attributes = AttributeFilter(
            data=self.request.query_params,
            queryset=unfiltered_attributes,
            request=self.request,
        ).qs

        return self.get_response(
            filtered_attributes,
            AttributeListSerializer,
            context={"request": self.request},
            many=True,
        )

    def get_filterable_attributes(self, *args, **kwargs):
        category_id = kwargs.get("id")
        attributes = self.db.get_filterable_attributes(category_id)
        return self.get_response(
            attributes,
            AttributeFilterSerializer,
            many=True,
            context={"request": self.request},
        )
