from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.core.permissions import IsAdminOrSuperAdmin, IsSeller
from apps.product.api.v1.serializers.variants import (
    VariantCreateUpdateSerializer,
    VariantDetailSerializer,
    VariantListSerializer,
)
from apps.product.api.v1.services.constructors import ConstructorService
from apps.product.api.v1.services.variants import (
    VariantService,
)


class ProductVariantCreateView(APIView):
    permission_classes = [IsAuthenticated, IsSeller | IsAdminOrSuperAdmin]

    @swagger_auto_schema(
        responses={201: VariantListSerializer},
        request_body=VariantCreateUpdateSerializer,
        tags=["Variant"],
        operation_description="API to create product variant for product",
    )
    def post(self, request, *args, **kwargs):
        return VariantService(request=request).create_variant(*args, **kwargs)


class ProductVariantUpdateDeleteDetailView(APIView):
    permission_classes = [IsAuthenticated, IsSeller | IsAdminOrSuperAdmin]

    @swagger_auto_schema(
        responses={200: VariantListSerializer},
        request_body=VariantCreateUpdateSerializer,
        tags=["Variant"],
        operation_description="API to update certain variant of product",
    )
    def patch(self, request, *args, **kwargs):
        return ConstructorService(request=request).update_variant_via_constructor(
            *args, **kwargs
        )

    @swagger_auto_schema(
        tags=["Variant"],
        operation_description="API to delete certain variant of product",
    )
    def delete(self, request, *args, **kwargs):
        return VariantService(request=request).delete_variant(*args, **kwargs)

    @swagger_auto_schema(
        responses={200: VariantDetailSerializer},
        tags=["Variant"],
        operation_description="API to get detail "
        "informaation certain variant of product",
    )
    def get(self, request, *args, **kwargs):
        return VariantService(request=request).get_variant(*args, **kwargs)
