from apps.core.exceptions import ObjectNotFoundException
from apps.product.models import Product


class ProductRepository:
    def get_products(self, company=None):
        if not company:
            return Product.objects.all()
        return Product.objects.filter(owner=company)

    def get_product(self, product_id):
        product = Product.objects.filter(id=product_id).first()
        if not product:
            raise ObjectNotFoundException(
                message="Product not found", message_key="product_not_found"
            )

        return product

    def get_draft_products(self):
        product = Product.objects.filter(status=Product.ProductStatus.DRAFT)
        if not product:
            raise ObjectNotFoundException(
                message="Product not found", message_key="product_not_found"
            )
        return product

    def get_draft_product(self, product_id):
        product = Product.objects.filter(status=Product.ProductStatus.DRAFT, id=product_id).first()
        if not product:
            raise ObjectNotFoundException(
                message="Product not found", message_key="product_not_found"
            )
        return product
