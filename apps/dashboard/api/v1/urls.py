from django.urls import path

from apps.dashboard.api.v1.views.admins import (
    CurrentWeekJoinedUsersAPIView,
    Last30DaysStatsAPIView,
    MonthlyRevenueStatsAPIView,
    OrdersCountByCategoryAPIView,
    RFQOrderStatusCountAPIView,
    TodayOrdersCountAPIView,
    TopCompaniesByOrdersAPIView,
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
    path(
        "admins/rfq-orders-by-status/",
        RFQOrderStatusCountAPIView.as_view(),
        name="admin-rfq-orders-by-status",
    ),
    path(
        "admins/weekly-joined-users/",
        CurrentWeekJoinedUsersAPIView.as_view(),
        name="admin-weekly-joined-users",
    ),
    path(
        "admins/top-companies/",
        TopCompaniesByOrdersAPIView.as_view(),
        name="admin-top-companies",
    ),
    path(
        "admins/orders-by-category/",
        OrdersCountByCategoryAPIView.as_view(),
        name="admin-orders-by-category",
    ),
]
