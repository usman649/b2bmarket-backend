from apps.authentication.models import User
from apps.company.models import Company
from apps.product.models import Product


class CompanyRepository:
    def get_companies(self):
        companies = Company.objects.all()
        return companies

    def get_company_statistics(self):
        return {
            "companies": Company.objects.count(),
            "products": Product.objects.count(),
            "users": User.objects.count(),
        }
