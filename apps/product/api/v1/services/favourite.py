from rest_framework import status

from apps.core.exceptions import (
    ObjectAlreadyExistsException,
    ObjectNotFoundException,
)
from apps.core.services import BaseService
from apps.product.api.v1.repositories.favourite import FavouriteRepository
from apps.product.api.v1.serializers.favourite import (
    FavouriteListSerializer,
)


class FavouriteService(BaseService):

    def __init__(self, request):
        super().__init__(request)
        self.db = FavouriteRepository()

    def post(self, *args, **kwargs):
        product_id = self.request.data.get("product_id")
        product_model = self.db.get_product(product_id)

        if not product_model:
            raise ObjectNotFoundException("Object not found")

        if self.request.user.is_authenticated:
            if self.db.favourite_exists(
                product_id=product_id,
                user=self.request.user,
            ):
                raise ObjectAlreadyExistsException("Object already exists")

            favourite = self.db.create_favourite(
                user=self.request.user,
                product=product_model,
            )
            response = self.get_response_object(
            favourite,
            FavouriteListSerializer,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )
        else:
            session_key = self.request.COOKIES.get("sessionid")

            if self.db.favourite_exists(
                product_id=product_id,
                session_key=session_key,
            ):
                raise ObjectAlreadyExistsException("Object already exists")

            favourite = self.db.create_favourite(
                session_key=session_key,
                product=product_model,
            )
            response = self.get_response_object(
                favourite,
                FavouriteListSerializer,
                context={"request": self.request},
                status_code=status.HTTP_201_CREATED,
            )

            response.set_cookie(
                "sessionid",
                session_key,
                max_age=60*60*24*10,
                httponly=True,
                samesite="Lax",
            )

        return response

    def get(self, *args, **kwargs):
        if self.request.user.is_authenticated:
            favourite = self.db.get_favourite_list(user=self.request.user)
        else:
            session_key = self.request.COOKIES.get("sessionid")
            favourite = self.db.get_favourite_list(session_key=session_key)

        return self.get_response(
            favourite,
            FavouriteListSerializer,
            context={"request": self.request},
            many=True,
            status_code=status.HTTP_200_OK,
        )


class FavouriteDeleteService(BaseService):
    def __init__(self, request, product_id):
        super().__init__(request)
        self.product_id = product_id
        self.db = FavouriteRepository()

    def delete(self, *args, **kwargs):
        if self.request.user.is_authenticated:
            favourite = self.db.get_favourite_by_product(
                product_id=self.product_id,
                user=self.request.user,
            )
        else:
            favourite = self.db.get_favourite_by_product(
                product_id=self.product_id,
                session_key=self.request.COOKIES.get("sessionid"),
            )

        if not favourite:
            raise ObjectNotFoundException("Object not found")

        favourite.delete()

        return self.get_response_object(
            context={"request": self.request},
            status_code=status.HTTP_200_OK,
        )