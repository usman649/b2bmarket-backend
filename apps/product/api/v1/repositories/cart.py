from apps.product.models import Cart, ProductVariant


class CartRepository:
    def cart_product_exists(self, product, user=None, session_key=None):
        filters = {"product": product}

        if user is not None:
            filters["user"] = user
        elif session_key is not None:
            filters["session_key"] = session_key
        else:
            return False

        return Cart.objects.filter(**filters).exists()

    def get_cart_by_product(self, product_id, user=None, session_key=None):
        filters = {"product_id": product_id}

        if user is not None:
            filters["user"] = user
        elif session_key is not None:
            filters["session_key"] = session_key
        else:
            return None

        return Cart.objects.filter(**filters).first()

    def get_cart_list(self, user=None, session_key=None):
        filters = {}

        if user is not None:
            filters["user"] = user
        elif session_key is not None:
            filters["session_key"] = session_key
        else:
            return Cart.objects.none()

        return Cart.objects.filter(**filters).select_related("product")

    def create_cart(self, product, quantity, user=None, session_key=None):
        data = {
            "product": product,
            "quantity": quantity,
        }

        if user is not None:
            data["user"] = user
        elif session_key is not None:
            data["session_key"] = session_key

        return Cart.objects.create(**data)


    def update_cart_quantity(self, cart, quantity):
        cart.quantity = quantity
        cart.save(update_fields=["quantity"])
        return cart


    def get_product_variant(self, product):
        return ProductVariant.objects.filter(product=product).first()


    def get_product_variant_by_product_id(self, product_id):
        return ProductVariant.objects.filter(product_id=product_id).first()