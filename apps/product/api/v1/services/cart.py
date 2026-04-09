from apps.core.services import BaseService
from rest_framework import status
from apps.product.utils import get_session_key
from apps.core.exceptions import (
    ObjectNotFoundException,
    ObjectAlreadyExistsException,
    ObjectIsNotAvailableException
)
from apps.product.models import (
    Product,
    Cart,
    ProductVariant,
)
from apps.product.api.v1.serializers.cart import  (
    CartCreateSerializer,
    CartListSerializer,
)


class CartService(BaseService):
    response_serializer_class = CartListSerializer
    serializer_class = CartCreateSerializer


    def post(self,*args, **kwargs):
        product_id = self.request.data.get('product_id')
        quantity = self.request.data.get('quantity')
        product_model = Product.objects.filter(id=product_id).first()
        product_variant = ProductVariant.objects.filter(product_id=product_id).first()

        if not product_model:
            raise ObjectNotFoundException("Object not found")

        if self.request.user.is_authenticated:
            if Cart.objects.filter(
                    user=self.request.user.id, product_id=product_id, quantity=quantity
            ).exists():
                raise ObjectAlreadyExistsException("Object already exists")

            if not quantity <= product_variant.stock_quantity:
                raise ObjectIsNotAvailableException("Object is not available")
            cart = Cart.objects.create(
                user=self.request.user, product=product_model, quantity=quantity
            )
        else:
            if Cart.objects.filter(
                    session_key=self.request.session.session_key,product_id=product_id, quantity=quantity
            ).exists():
                raise ObjectAlreadyExistsException("Object already exists")

            if not quantity <= product_variant.stock_quantity:
                raise ObjectIsNotAvailableException("Object is not available")

            cart = Cart.objects.create(
                session_key=get_session_key(request=self.request), product=product_model, quantity=quantity
            )

        return self.get_response_object(
            cart,
            self.response_serializer_class,
            context={'request': self.request},
            status_code=status.HTTP_201_CREATED,
        )

    def get(self,*args, **kwargs):
        if self.request.user.is_authenticated:
            cart = Cart.objects.filter(
                user=self.request.user,
            ).select_related('product')
        elif self.request.session.session_key:
            cart = Cart.objects.filter(
                session_key=self.request.session.session_key
            ).select_related('product')
        else:
            cart = Cart.objects.none()

        return self.get_response(
            cart,
            self.response_serializer_class,
            context={'request': self.request},
            many=True,
            status_code=status.HTTP_200_OK,
        )


class CartUpdateDeleteService(BaseService):
    response_serializer_class = CartListSerializer
    def __init__(self,request,product_id):
        super().__init__(request)
        self.product_id = product_id

    def delete(self,*args, **kwargs):
        if self.request.user.is_authenticated:
            cart = Cart.objects.filter(
                user=self.request.user,
                product_id=self.product_id
            ).first()
        else:
            cart = Cart.objects.filter(
                session_key=self.request.session.session_key,
                product_id=self.product_id
            ).first()

        if not cart:
            raise ObjectNotFoundException("Object not found")

        cart.delete()

        return self.get_response_object(
            context={'request': self.request},
            status_code=status.HTTP_200_OK
        )

    def patch(self,*args, **kwargs):
        quantity = self.request.data.get('quantity')
        product_variant = ProductVariant.objects.filter(product_id=self.product_id).first()
        if self.request.user.is_authenticated:
            cart = Cart.objects.filter(
                user=self.request.user,
                product_id=self.product_id
            ).first()
        else:
            cart = Cart.objects.filter(
                session_key=self.request.session.session_key,
                product_id=self.product_id
            ).first()

        if not cart:
            raise ObjectNotFoundException("Object not found")
        if not quantity <= product_variant.stock_quantity:
            raise ObjectIsNotAvailableException("Object is not available")
        Cart.objects.filter(id=cart.id).update(
            id=cart.id,
            quantity=quantity,
        )

        return self.get_response_object(
            cart,
            self.response_serializer_class,
            context={'request': self.request},
        )
