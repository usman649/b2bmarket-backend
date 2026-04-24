from django.urls import path

from apps.company.api.v1.views.companies import (
    CompanyCreateListView,
    CompanyDetailUpdateDeleteView,
    CompanyProductView,
    CompanyStatisticsView,
)

urlpatterns = [
    path(
        "",
        CompanyCreateListView.as_view(),
        name="company-list",
    ),
    path(
        "statistics/",
        CompanyStatisticsView.as_view(),
        name="company-statistics",
    ),
    path(
        "<int:id>/",
        CompanyDetailUpdateDeleteView.as_view(),
        name="company-detail",
    ),
    path(
        "product/<int:id>/",
        CompanyProductView.as_view(),
        name="company-product",
    ),
]
