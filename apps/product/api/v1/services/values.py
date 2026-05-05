from apps.core.exceptions import ObjectNotFoundException
from apps.core.services import BaseService
from apps.product.api.v1.filters.values import AttributeValueFilter
from apps.product.api.v1.repositories.values import AttributeValueRepository
from apps.product.api.v1.serializers.values import AttributeValueListSerializer


class AttributeValueService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = AttributeValueRepository()

    def get_values(self, *args, **kwargs):
        attribute_id = kwargs.get("id")
        if not self.db.get_attribute(attribute_id):
            raise ObjectNotFoundException(
                message="Attribute not found", message_key="attribute_not_found"
            )

        values = self.db.get_values_by_attribute(attribute_id)
        filtered_values = AttributeValueFilter(
            data=self.request.query_params,
            queryset=values,
            request=self.request,
        ).qs
        return self.get_paginated_response(
            filtered_values,
            AttributeValueListSerializer,
            context={"request": self.request},
        )
