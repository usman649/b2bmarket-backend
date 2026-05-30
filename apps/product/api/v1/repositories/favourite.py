from apps.product.models import Favourite, Product


class FavouriteRepository:
    def get_product(self, product_id):
        return Product.objects.filter(id=product_id).first()

    def favourite_exists(self, product_id, user=None, session_key=None):
        filters = {"product_id": product_id}

        if user is not None:
            filters["user"] = user
        elif session_key is not None:
            filters["session_key"] = session_key
        else:
            return False

        return Favourite.objects.filter(**filters).exists()

    def create_favourite(self, product, user=None, session_key=None):
        data = {"product": product}

        if user is not None:
            data["user"] = user
        elif session_key is not None:
            data["session_key"] = session_key

        return Favourite.objects.create(**data)

    def get_favourite_list(self, user=None, session_key=None):
        filters = {}

        if user is not None:
            filters["user"] = user
        elif session_key is not None:
            filters["session_key"] = session_key
        else:
            return Favourite.objects.none()

        return Favourite.objects.filter(**filters).select_related("product")

    def get_favourite_by_product(self, product_id, user=None, session_key=None):
        filters = {"product_id": product_id}

        if user is not None:
            filters["user"] = user
        elif session_key is not None:
            filters["session_key"] = session_key
        else:
            return None

        return Favourite.objects.filter(**filters).first()