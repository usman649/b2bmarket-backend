from apps.core.services import BaseService
from rest_framework import status
import uuid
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
        serializer = self.serializer_class(data=self.request.data , context={'request': self.request})
        serializer.is_valid(raise_exception=True)

        product = serializer.validated_data.get('product')
        quantity = serializer.validated_data.get('quantity')

        product_variant = ProductVariant.objects.filter(product_id=product).first()

        if not product_variant:
            raise ObjectIsNotAvailableException("Object is not available")

        if not quantity <= product_variant.stock_quantity:
            raise ObjectIsNotAvailableException("Object is not available")

        if self.request.user.is_authenticated:
            if Cart.objects.filter(user=self.request.user, product=product).exists():
                raise ObjectAlreadyExistsException("Object already exists")
            cart = Cart.objects.create(
                user=self.request.user, product=product, quantity=quantity
            )
            response = self.get_response_object(
                cart,
                self.response_serializer_class,
                context={'request': self.request},
                status_code=status.HTTP_201_CREATED,
            )
        else:
            session_key = self.request.COOKIES.get('sessionid')

            if not session_key:
                session_key = str(uuid.uuid4())

            if Cart.objects.filter(session_key=session_key, product=product).exists():
                raise ObjectAlreadyExistsException("Object already exists")

            cart = Cart.objects.create(
                session_key= session_key , product=product, quantity=quantity
            )

            response = self.get_response_object(
                cart,
                self.response_serializer_class,
                context={'request': self.request},
                status_code=status.HTTP_201_CREATED,
            )

            response.set_cookie('sessionid', session_key, max_age=30, httponly=True, samesite='Lax')


        return response

    def get(self,*args, **kwargs):
        if self.request.user.is_authenticated:
            cart = Cart.objects.filter(
                user=self.request.user,
            ).select_related('product')
        elif self.request.COOKIES.get('sessionid'):
            cart = Cart.objects.filter(
                session_key=self.request.COOKIES.get('sessionid'),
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
        if self.request.user:
            cart = Cart.objects.filter(
                user=self.request.user,
                product_id=self.product_id
            ).first()
        else:
            cart = Cart.objects.filter(
                session_key = self.request.COOKIES.get('sessionid'),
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
        if self.request.user:
            cart = Cart.objects.filter(
                user=self.request.user,
                product_id=self.product_id
            ).first()
        else:
            cart = Cart.objects.filter(
                session_key = self.request.COOKIES.get('sessionid'),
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
