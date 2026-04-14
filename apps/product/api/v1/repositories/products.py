from apps.core.exceptions import ObjectNotFoundException
from apps.product.models import Product


class ProductRepository:
    def get_products(self):
        products = Product.objects.all()
        return products

    def get_product(self, product_id):
        product = Product.objects.filter(id=product_id).first()
        if not product:
            raise ObjectNotFoundException(
                message="Product not found", message_key="product_not_found"
            )

        return product
