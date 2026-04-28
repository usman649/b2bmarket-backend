from apps.product.models import Attribute


class AttributeRepository:
    def get_attributes(self):
        attribute = Attribute.objects.all()
        return attribute

    def get_filterable_attributes(self, category_id):
        attributes = Attribute.objects.filter(
            category_id=category_id,
            is_filterable=True,
        )
        return attributes
