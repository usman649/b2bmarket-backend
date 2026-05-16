from apps.core.exceptions import ObjectNotFoundException
from apps.product.models import ProductConstructor


class ConstructorRepository:
    def get_product_constructors(self, company=None):
        if company:
            return ProductConstructor.objects.filter(owner=company)
        return ProductConstructor.objects.all()

    def get_pending_constructors(self):
        return ProductConstructor.objects.exclude(
            status=ProductConstructor.Status.ACCEPTED
        )

    def get_product_constructor(self, constructor_id):
        constructor = ProductConstructor.objects.filter(id=constructor_id).first()
        if not constructor:
            raise ObjectNotFoundException(
                message="Product constructor not found",
                message_key="product_constructor_not_found",
            )
        return constructor
