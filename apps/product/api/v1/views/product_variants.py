from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.product.api.v1.serializers.product_variants import (
    ProductVariantCreateUpdateSerializer,
    ProductVariantListSerializer,
    UnitOfMeasureCreateUpdateSerializer,
    UnitOfMeasureListSerializer,
)
from apps.product.api.v1.services.product_variants import (
    ProductVariantService,
    UnitOfMeasureService,
)


class ProductVariantCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={201: ProductVariantListSerializer},
        request_body=ProductVariantCreateUpdateSerializer,
        tags=["Product variant"],
        operation_description="API to create product variant for product",
    )
    def post(self, request, *args, **kwargs):
        return ProductVariantService(request=request).create_product_variant(
            *args, **kwargs
        )


class ProductVariantUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: ProductVariantListSerializer},
        request_body=ProductVariantCreateUpdateSerializer,
        tags=["Product variant"],
        operation_description="API to update certain product variant of product",
    )
    def patch(self, request, *args, **kwargs):
        return ProductVariantService(request=request).update_product_variant(
            *args, **kwargs
        )


class UnitOfMeasureListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: UnitOfMeasureListSerializer},
        tags=["Unit of measure"],
        operation_description="API to get all units of measure",
    )
    def get(self, request, *args, **kwargs):
        return UnitOfMeasureService(request=request).get_units_of_measure(
            *args, **kwargs
        )

    @swagger_auto_schema(
        responses={200: UnitOfMeasureListSerializer},
        request_body=UnitOfMeasureCreateUpdateSerializer,
        tags=["Unit of measure"],
        operation_description="API to get all units of measure",
    )
    def post(self, request, *args, **kwargs):
        return UnitOfMeasureService(request=request).create_units_of_measure(
            *args, **kwargs
        )


class UnitOfMeasureUpdateDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: UnitOfMeasureListSerializer},
        request_body=UnitOfMeasureCreateUpdateSerializer,
        tags=["Unit of measure"],
        operation_description="API to update certain unit of measure",
    )
    def patch(self, request, *args, **kwargs):
        return UnitOfMeasureService(request=request).update_unit_of_measure(
            *args, **kwargs
        )

    @swagger_auto_schema(
        tags=["Unit of measure"],
        operation_description="API to delete certain unit of measure",
    )
    def delete(self, request, *args, **kwargs):
        return UnitOfMeasureService(request=request).delete_unit_of_measure(
            *args, **kwargs
        )
