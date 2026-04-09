from apps.core.services import BaseService
from rest_framework import status
from apps.product.utils import get_session_key
from apps.core.exceptions import (
    ObjectNotFoundException,
    ObjectAlreadyExistsException
)
from apps.product.models import (
    Favourite,
    Product
)
from apps.product.api.v1.serializers.favourite import (
    FavouriteListSerializer,
    FavouriteCreateSerializer
)


class FavouriteService(BaseService):
    response_serializer_class = FavouriteListSerializer
    serializer_class = FavouriteCreateSerializer

    def post(self,*args, **kwargs):
        product_id = self.request.data.get('product_id')
        product_model = Product.objects.filter(id=product_id).first()

        if not product_model:
            raise ObjectNotFoundException("Object not found")

        if self.request.user.is_authenticated:
            if Favourite.objects.filter(
                    user=self.request.user.id, product_id=product_id
            ).exists():
                raise ObjectAlreadyExistsException("Object already exists")

            favourite = Favourite.objects.create(
                user=self.request.user,product=product_model
            )
        else:
            if Favourite.objects.filter(
                    session_key=self.request.session.session_key,product_id=product_id
            ).exists():
                raise ObjectAlreadyExistsException("Object already exists")

            favourite = Favourite.objects.create(
                session_key=get_session_key(request=self.request),product=product_model
            )

        return self.get_response_object(
            favourite,
            self.response_serializer_class,
            context={'request': self.request},
            status_code=status.HTTP_201_CREATED,
        )

    def get(self,*args, **kwargs):
        if self.request.user.is_authenticated:
            favourite = Favourite.objects.filter(
                user=self.request.user,
            ).select_related('product')
        elif self.request.session.session_key:
            favourite = Favourite.objects.filter(
                session_key=self.request.session.session_key
            ).select_related('product')
        else:
            favourite = Favourite.objects.none()

        return self.get_response(
            favourite,
            self.response_serializer_class,
            context={'request': self.request},
            many=True,
            status_code=status.HTTP_200_OK

        )


class FavouriteDeleteService(BaseService):
    def __init__(self,request,product_id):
        super().__init__(request)
        self.product_id = product_id

    def delete(self,*args, **kwargs):
        if self.request.user.is_authenticated:
            favourite = Favourite.objects.filter(
                user=self.request.user,
                product_id=self.product_id
            ).first()
        else:
            favourite = Favourite.objects.filter(
                session_key=self.request.session.session_key,
                product_id=self.product_id
            ).first()

        if not favourite:
            raise ObjectNotFoundException("Object not found")

        favourite.delete()

        return self.get_response_object(
            context={'request': self.request},
            status_code=status.HTTP_200_OK
        )
