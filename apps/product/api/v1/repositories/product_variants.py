from apps.core.exceptions import ObjectNotFoundException
from apps.product.models import ProductVariant, UnitOfMeasure


class ProductVariantRepository:
    def get_product_variant(self, product_variant_id):
        product_variant = ProductVariant.objects.filter(id=product_variant_id).first()
        if not product_variant:
            raise ObjectNotFoundException(
                message="Product variant not found",
                message_key="product_variant_not_found",
            )

        return product_variant


class UnitOfMeasureRepository:
    def get_units_of_measure(self):
        units_of_measure = UnitOfMeasure.objects.all()
        return units_of_measure

    def get_unit_of_measure(self, unit_of_measure_id):
        unit_of_measure = UnitOfMeasure.objects.filter(id=unit_of_measure_id).first()
        if not unit_of_measure:
            raise ObjectNotFoundException(
                message="Unit of measure not found",
                message_key="unit_of_measure_not_found",
            )

        return unit_of_measure
