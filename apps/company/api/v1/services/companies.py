from apps.company.api.v1.repositories.companies import CompanyRepository
from apps.company.api.v1.serializers.companies import (
    CompanyListSerializer,
    CompanyStatisticsSerializer,
)
from apps.core.services import BaseService


class CompanyService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = CompanyRepository()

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
