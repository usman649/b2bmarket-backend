from apps.core.permissions import IsAdminOrSuperAdmin
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.core.permissions import CanManageSales, IsSeller
from apps.order.api.v1.serializers.order import OrderListSerializer
from apps.order.api.v1.services.company import CompanyOrderService


class CompanyOrderView(APIView):
    permission_classes = [IsAuthenticated, IsSeller, IsAdminOrSuperAdmin]

    @swagger_auto_schema(
        responses={200: OrderListSerializer(many=True)},
        tags=["Company Orders"],
        operation_description="API to get company orders",
        manual_parameters=[
            openapi.Parameter(
                "category",
                openapi.IN_QUERY,
                description="Filter by category ID",
                type=openapi.TYPE_INTEGER,
            ),
            openapi.Parameter(
                "status",
                openapi.IN_QUERY,
                description="Filter by status (new, pending, etc.)",
                type=openapi.TYPE_STRING,
            ),
            openapi.Parameter(
                "order_type",
                openapi.IN_QUERY,
                description="Filter by type (ready, rfq)",
                type=openapi.TYPE_STRING,
            ),
        ],
    )
    def get(self, request, pk):
        return CompanyOrderService(request=request).get(pk=pk)
