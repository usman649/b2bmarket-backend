from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.dashboard.api.v1.serializers.admins import (
    Last30DaysStatsSerializer,
    MonthlyRevenueItemSerializer,
    TodayOrdersCountSerializer,
    UserCountsSerializer,
)
from apps.dashboard.api.v1.services.admins import AdminService


class TodayOrdersCountAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: TodayOrdersCountSerializer()},
        tags=["Dashboard"],
        operation_description="Returns today's order count and RFQ order count",
    )
    def get(self, request, *args, **kwargs):
        return AdminService(request=request).get_today_orders_count(*args, **kwargs)


class Last30DaysStatsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: Last30DaysStatsSerializer()},
        tags=["Dashboard"],
        operation_description="Returns last 30 days stats: total money "
        "spent, total orders count, verified sellers count, total users count",
    )
    def get(self, request, *args, **kwargs):
        return AdminService(request=request).get_last_30_days_stats(*args, **kwargs)


class UserCountsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: UserCountsSerializer()},
        tags=["Dashboard"],
        operation_description="Returns count of sellers, buyers and total users",
    )
    def get(self, request, *args, **kwargs):
        return AdminService(request=request).get_user_counts()


class MonthlyRevenueStatsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: MonthlyRevenueItemSerializer(many=True)},
        tags=["Dashboard"],
        operation_description="Returns total order revenue (GMV) "
        "for each month from January to the current month",
    )
    def get(self, request, *args, **kwargs):
        return AdminService(request=request).get_monthly_revenue_stats()
