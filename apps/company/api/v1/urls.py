from django.urls import path

from apps.company.api.v1.views.companies import (
    CompanyCreateListView,
    CompanyDetailUpdateDeleteView,
    CompanyProductView,
    CompanyStatisticsView,
    SellerCompanyView,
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
        "<int:id>/product/",
        CompanyProductView.as_view(),
        name="company-product",
    ),
    path(
        "seller/",
        SellerCompanyView.as_view(),
        name="seller-company",
    ),
]
