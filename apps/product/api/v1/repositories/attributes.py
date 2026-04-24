from apps.product.models import Attribute


class AttributeRepository:
    def get_attributes(self):
        attribute = Attribute.objects.all()
        return attribute
