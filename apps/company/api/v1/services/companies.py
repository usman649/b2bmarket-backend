from rest_framework import status

from apps.company.api.v1.filters.companies import CompanyDraftFilter, CompanyFilter
from apps.company.api.v1.repositories.companies import CompanyRepository
from apps.company.api.v1.serializers.companies import (
    CompanyCreateSerializer,
    CompanyDetailListSerializer,
    CompanyListSerializer,
    CompanyStatisticsSerializer,
    CompanyUpdateSerializer,
    DraftCompanySerializer,
    RegionListSerializer,
)
from apps.core.services import BaseService
from apps.product.api.v1.filters.products import ProductFilter
from apps.product.api.v1.serializers.products import ProductListSerializer


class CompanyService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = CompanyRepository(request=request)

    def get_companies(self, *args, **kwargs):
        companies = self.db.get_companies()
        return self.get_response(
            companies,
            CompanyListSerializer,
            context={"request": self.request},
            many=True,
        )

    def get_company_statistics(self, *args, **kwargs):
        company = self.db.get_company_statistics()
        return self.get_response(
            company,
            CompanyStatisticsSerializer,
            context={"request": self.request},
        )

    def get_company(self, *args, **kwargs):
        company = self.db.get_company(company_id=kwargs.get("id"))
        return self.get_response_object(
            company,
            CompanyDetailListSerializer,
            context={"request": self.request},
        )

    def create_company(self, *args, **kwargs):
        serializer = CompanyCreateSerializer(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        company = serializer.save()
        return self.get_response_object(
            company,
            CompanyDetailListSerializer,
            context={"request": self.request},
        )

    def delete_company(self, *args, **kwargs):
        company = self.db.get_company(company_id=kwargs.get("id"))
        company.delete()
        return self.get_response_object(
            context={"request": self.request},
            status_code=status.HTTP_204_NO_CONTENT,
        )

    def update_company(self, *args, **kwargs):
        company = self.db.get_company(company_id=kwargs.get("id"))
        serializer = CompanyUpdateSerializer(
            data=self.request.data,
            context={"request": self.request},
            partial=True,
            instance=company,
        )
        serializer.is_valid(raise_exception=True)
        new_company = serializer.save()
        return self.get_response_object(
            new_company, CompanyDetailListSerializer, context={"request": self.request}
        )

    def get_company_products(self, *args, **kwargs):
        product = self.db.get_company_products(company_id=kwargs.get("id"))
        product = ProductFilter(
            data=self.request.query_params,
            queryset=product,
            request=self.request,
        ).qs
        return self.get_paginated_response(
            product,
            ProductListSerializer,
            context={"request": self.request},
        )

    def get_seller_company(self, *args, **kwargs):
        company = self.db.get_seller_company(user=self.request.user)
        return self.get_response_object(
            company,
            CompanyDetailListSerializer,
            context={"request": self.request},
        )

    def get_regions(self, *args, **kwargs):
        regions = self.db.get_regions()
        return self.get_response(
            regions,
            RegionListSerializer,
            context={"request": self.request},
            many=True,
        )

    def get_draft_companies(self, *args, **kwargs):
        company = self.db.get_companies()
        companies = CompanyDraftFilter(self.request.query_params, queryset=company).qs
        return self.get_paginated_response(
            companies,
            CompanyListSerializer,
            context={"request": self.request},
        )

    def update_draft_company(self, *args, **kwargs):
        company = self.db.get_draft_company(company_id=kwargs.get("id"))
        serializer = DraftCompanySerializer(
            data=self.request.data,
            instance=company,
            partial=True,
            context={"request": self.request},
        )
        serializer.is_valid(raise_exception=True)
        new_company = serializer.save()
        return self.get_response_object(
            new_company, DraftCompanySerializer, context={"request": self.request}
        )

    def get_public_company(self, *args, **kwargs):
        company = self.db.get_public_company(company_id=kwargs.get("id"))
        return self.get_response_object(
            company,
            CompanyDetailListSerializer,
            context={"request": self.request},
        )

    def get_public_companies(self, *args, **kwargs):
        companies = self.db.get_public_companies()
        companies = CompanyFilter(self.request.query_params, queryset=companies).qs
        return self.get_paginated_response(
            companies,
            CompanyListSerializer,
            context={"request": self.request},
        )
