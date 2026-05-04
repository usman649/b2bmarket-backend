from apps.product.models import Unit


class UnitRepository:
    def get_units(self):
        return Unit.objects.all()
