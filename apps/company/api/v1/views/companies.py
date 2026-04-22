from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView

from apps.company.api.v1.serializers.companies import (
    CompanyListSerializer,
    CompanyStatisticsSerializer,
)
from apps.company.api.v1.services.companies import (
    CompanyService,
)


class CompanyListView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        responses={200: CompanyListSerializer},
        tags=["Company"],
        operation_description="Company List",
    )
    def get(self, request, *args, **kwargs):
        return CompanyService(request=request).get_companies(*args, **kwargs)


class CompanyStatisticsView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        responses={200: CompanyStatisticsSerializer},
        tags=["Company"],
        operation_description="Company Statistics",
    )
    def get(self, request, *args, **kwargs):
        return CompanyService(request=request).get_company_statistics(*args, **kwargs)
