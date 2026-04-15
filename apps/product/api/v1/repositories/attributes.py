from apps.product.models import Attribute


class AttributeRepository:
    def get_attributes(self):
        attributes = Attribute.objects.all()
        return attributes
