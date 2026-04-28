from apps.product.models import AttributeUnit, Unit


class UnitRepository:
    def get_units(self):
        return Unit.objects.all()


class AttributeUnitRepository:
    def get_attribute_units(self):
        return AttributeUnit.objects.all()
