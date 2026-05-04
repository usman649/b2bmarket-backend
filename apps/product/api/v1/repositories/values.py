from apps.product.models import Attribute, AttributeValue


class AttributeValueRepository:
    def get_attribute(self, attribute_id):
        return Attribute.objects.filter(id=attribute_id).first()

    def get_values_by_attribute(self, attribute_id):
        return AttributeValue.objects.filter(attribute_id=attribute_id)
