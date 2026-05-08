from apps.core.exceptions import ObjectNotFoundException
from apps.product.models import Attribute


class AttributeRepository:
    def get_attributes(self):
        attribute = Attribute.objects.all()
        return attribute

    def get_attribute(self, attribute_id):
        attribute = Attribute.objects.filter(id=attribute_id).first()
        if not attribute:
            raise ObjectNotFoundException(
                message="Attribute not found",
                message_key="attribute_not_found",
            )
        return attribute

    def get_filterable_attributes(self, category_id):
        attributes = Attribute.objects.filter(
            category_id=category_id,
            is_filterable=True,
        )
        return attributes
