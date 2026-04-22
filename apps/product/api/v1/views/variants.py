from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.product.api.v1.serializers.variants import (
    VariantCreateUpdateSerializer,
    VariantListSerializer,
)
from apps.product.api.v1.services.variants import (
    VariantService,
)


class ProductVariantCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={201: VariantListSerializer},
        request_body=VariantCreateUpdateSerializer,
        tags=["Product variant"],
        operation_description="API to create product variant for product",
    )
    def post(self, request, *args, **kwargs):
        return VariantService(request=request).create_variant(*args, **kwargs)


class ProductVariantUpdateDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: VariantListSerializer},
        request_body=VariantCreateUpdateSerializer,
        tags=["Product variant"],
        operation_description="API to update certain product variant of product",
    )
    def patch(self, request, *args, **kwargs):
        return VariantService(request=request).update_variant(*args, **kwargs)

    @swagger_auto_schema(
        tags=["Product variant"],
        operation_description="API to update certain product variant of product",
    )
    def delete(self, request, *args, **kwargs):
        return VariantService(request=request).delete_variant(*args, **kwargs)
