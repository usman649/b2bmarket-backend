from django.urls import path

from apps.dashboard.api.v1.views.admins import (
    Last30DaysStatsAPIView,
    MonthlyRevenueStatsAPIView,
    TodayOrdersCountAPIView,
    UserCountsAPIView,
)

urlpatterns = [
    path(
        "admins/today-orders/",
        TodayOrdersCountAPIView.as_view(),
        name="admin-today-orders",
    ),
    path(
        "admins/last-30-days-stats/",
        Last30DaysStatsAPIView.as_view(),
        name="admin-last-30-days-stats",
    ),
    path(
        "admins/monthly-revenue/",
        MonthlyRevenueStatsAPIView.as_view(),
        name="admin-monthly-revenue",
    ),
    path("admins/user-counts/", UserCountsAPIView.as_view(), name="admin-user-counts"),
]
