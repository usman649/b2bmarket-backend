from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.views import APIView

from apps.company.api.v1.serializers.companies import (
    CompanyCreateSerializer,
    CompanyDetailListSerializer,
    CompanyListSerializer,
    CompanyStatisticsSerializer,
    CompanyUpdateSerializer,
    RegionListSerializer,
)
from apps.company.api.v1.services.companies import (
    CompanyService,
)
from apps.product.api.v1.serializers.products import ProductListSerializer


class CompanyCreateListView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        responses={200: CompanyListSerializer},
        tags=["Company"],
        operation_description="Company List",
    )
    def get(self, request, *args, **kwargs):
        return CompanyService(request=request).get_companies(*args, **kwargs)

    @swagger_auto_schema(
        responses={200: CompanyDetailListSerializer},
        request_body=CompanyCreateSerializer,
        tags=["Company"],
        operation_description="Company create",
    )
    def post(self, request, *args, **kwargs):
        return CompanyService(request=request).create_company(*args, **kwargs)


class CompanyStatisticsView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        responses={200: CompanyStatisticsSerializer},
        tags=["Company"],
        operation_description="Company Statistics",
    )
    def get(self, request, *args, **kwargs):
        return CompanyService(request=request).get_company_statistics(*args, **kwargs)


class CompanyDetailUpdateDeleteView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        responses={200: CompanyListSerializer},
        tags=["Company"],
        operation_description="Company Detail ",
    )
    def get(self, request, *args, **kwargs):
        return CompanyService(request=request).get_company(*args, **kwargs)

    @swagger_auto_schema(
        tags=["Company"],
        operation_description="Company Delete ",
    )
    def delete(self, request, *args, **kwargs):
        return CompanyService(request=request).delete_company(*args, **kwargs)

    @swagger_auto_schema(
        responses={200: CompanyDetailListSerializer},
        request_body=CompanyUpdateSerializer,
        tags=["Company"],
        operation_description="Company  Update",
    )
    def patch(self, request, *args, **kwargs):
        return CompanyService(request=request).update_company(*args, **kwargs)


class CompanyProductView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        responses={200: ProductListSerializer},
        tags=["Company"],
        operation_description="Company Product",
    )
    def get(self, request, *args, **kwargs):
        return CompanyService(request=request).get_company_products(*args, **kwargs)


class SellerCompanyView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: CompanyDetailListSerializer},
        tags=["Company"],
        operation_description="Companies for Seller ",
    )
    def get(self, request, *args, **kwargs):
        return CompanyService(request=request).get_seller_company(*args, **kwargs)


class RegionListView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        responses={200: RegionListSerializer},
        tags=["Region"],
        operation_description="Region List",
    )
    def get(self, request, *args, **kwargs):
        return CompanyService(request=request).get_regions(*args, **kwargs)
