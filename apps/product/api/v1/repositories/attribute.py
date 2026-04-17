from apps.core.exceptions import ObjectNotFoundException
from apps.product.models import Attribute, AttributeOption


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


class AttributeOptionRepository:
    def get_attribute_options(self):
        attribute_option = AttributeOption.objects.all()
        return attribute_option

    def get_attribute_option(self, attribute_id):
        attribute_option = AttributeOption.objects.filter(id=attribute_id).first()
        if not attribute_option:
            raise ObjectNotFoundException(
                message="Attribute Option not found",
                message_key="attribute_option_not_found",
            )
        return attribute_option
