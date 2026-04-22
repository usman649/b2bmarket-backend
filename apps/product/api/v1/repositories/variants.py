from apps.core.exceptions import ObjectNotFoundException
from apps.product.models import Variant


class ProductVariantRepository:
    def get_variant(self, variant_id):
        variant = Variant.objects.filter(id=variant_id).first()
        if not variant:
            raise ObjectNotFoundException(
                message="Product variant not found",
                message_key="product_variant_not_found",
            )

        return variant
