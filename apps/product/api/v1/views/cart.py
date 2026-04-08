from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from drf_yasg.utils import swagger_auto_schema
from apps.product.api.v1.services.cart import (
    CartService,
    CartUpdateDeleteService
)
from apps.product.api.v1.serializers.cart import (
    CartCreateSerializer,
    CartListSerializer,
    CartUpdateSerializer
)


class CartAPIView(APIView):
    permission_classes = [AllowAny]
    @swagger_auto_schema(
        request_body=CartCreateSerializer,
        responses={200: CartListSerializer},
        tags=["Cart"],
    )
    def post(self, request, *args, **kwargs):
        return CartService(request=request).post()

    @swagger_auto_schema(
        responses={200: CartListSerializer},
        tags=["Cart"],
    )

    def get(self, request, *args, **kwargs):
        return CartService(request=request).get()


class CartUpdateDeleteAPIView(APIView):
    permission_classes = [AllowAny]
    @swagger_auto_schema(
        request_body=CartUpdateSerializer,
        responses={200: CartListSerializer},
        tags=["Cart"],
    )
    def patch(self, request, *args, **kwargs):
        return CartUpdateDeleteService(request=request, product_id=kwargs.get("pk")).patch()

    @swagger_auto_schema(
        responses={200: CartListSerializer},
        tags=["Cart"],
    )
    def delete(self, request, *args, **kwargs):
        return CartUpdateDeleteService(request=request, product_id=kwargs.get("pk")).delete()
