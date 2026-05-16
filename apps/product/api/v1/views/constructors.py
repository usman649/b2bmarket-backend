from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.core.permissions import IsAdminOrSuperAdmin, IsModerator, IsSeller
from apps.product.api.v1.serializers.constructors import (
    ProductConstructorCreateUpdateSerializer,
    ProductConstructorListSerializer,
    VariantConstructorCreateUpdateSerializer,
    VariantConstructorListSerializer,
)
from apps.product.api.v1.services.constructors import ConstructorService


class ConstructorListCreateView(APIView):
    permission_classes = [IsAuthenticated, IsSeller | IsModerator | IsAdminOrSuperAdmin]

    @swagger_auto_schema(
        responses={200: ProductConstructorListSerializer},
        tags=["Product"],
        operation_description="API to list seller's product constructors",
    )
    def get(self, request, *args, **kwargs):
        return ConstructorService(request=request).list_constructors(*args, **kwargs)

    @swagger_auto_schema(
        request_body=ProductConstructorCreateUpdateSerializer,
        responses={201: ProductConstructorListSerializer},
        tags=["Product"],
        operation_description="API to create a product constructor",
    )
    def post(self, request, *args, **kwargs):
        return ConstructorService(request=request).create_constructor(*args, **kwargs)


class VariantConstructorCreateView(APIView):
    permission_classes = [IsAuthenticated, IsSeller | IsModerator | IsAdminOrSuperAdmin]

    @swagger_auto_schema(
        request_body=VariantConstructorCreateUpdateSerializer,
        responses={201: VariantConstructorListSerializer},
        tags=["Product"],
        operation_description="API to create a variant constructor",
    )
    def post(self, request, *args, **kwargs):
        return ConstructorService(request=request).create_variant_constructor(
            *args, **kwargs
        )
