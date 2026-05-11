from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.core.permissions import CanManageSales, IsBuyer, IsSeller, IsAdminOrSuperAdmin
from apps.order.api.v1.serializers.order import (
    OrderCreateUpdateSerializer,
    OrderListSerializer,
)
from apps.order.api.v1.services.order import OrderService


class OrderListView(APIView):

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAuthenticated(), IsBuyer(), IsAdminOrSuperAdmin()]
        return [IsAuthenticated(), IsAdminOrSuperAdmin()]

    @swagger_auto_schema(
        responses={200: OrderListSerializer(many=True)},
        tags=["Order"],
        operation_description="API to get all orders with filters",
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
    def get(self, request):
        return OrderService(request=request).get_all_orders()

    @swagger_auto_schema(
        responses={201: OrderListSerializer},
        request_body=OrderCreateUpdateSerializer,
        tags=["Order"],
        operation_description="API to create a new order (Ready or RFQ)",
    )
    def post(self, request):
        return OrderService(request=request).create_order()


class OrderDetailView(APIView):

    def get_permissions(self):
        if self.request.method == "PATCH":
            return [IsAuthenticated(), IsSeller(), IsAdminOrSuperAdmin()]
        return [IsAuthenticated(), IsAdminOrSuperAdmin()]

    @swagger_auto_schema(
        responses={200: OrderListSerializer},
        tags=["Order"],
        operation_description="API to get details of a specific order",
    )
    def get(self, request, pk):
        return OrderService(request=request).get_order(pk)

    @swagger_auto_schema(
        responses={200: OrderListSerializer},
        request_body=OrderCreateUpdateSerializer,
        tags=["Order"],
        operation_description="API to update a specific order",
    )
    def patch(self, request, pk):
        return OrderService(request=request).update_order(pk)
