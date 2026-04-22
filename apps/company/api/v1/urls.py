from django.urls import path

from apps.company.api.v1.views.companies import CompanyListView, CompanyStatisticsView

urlpatterns = [
    path(
        "",
        CompanyListView.as_view(),
        name="company-list",
    ),
    path(
        "statistics/",
        CompanyStatisticsView.as_view(),
        name="company-statistics",
    ),
]
