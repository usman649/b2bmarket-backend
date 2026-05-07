from apps.authentication.models import User
from apps.company.models import Company, CompanyMember, Region
from apps.core.exceptions import ObjectNotFoundException
from apps.order.models import Order
from apps.product.models import Product


class CompanyRepository:
    def __init__(self, request=None):
        self.request = request

    def get_companies(self):
        companies = Company.objects.all()
        return companies

    def get_company_statistics(self):
        return {
            "companies": Company.objects.count(),
            "products": Product.objects.count(),
            "users": User.objects.count(),
            "orders": Order.objects.count(),
        }

    def get_company(self, company_id):

        member = CompanyMember.objects.filter(
            company_id=company_id,
            user=self.request.user,
        ).first()

        if not member:
            raise ObjectNotFoundException(
                message="Company not found",
                message_key="company_not_found",
            )
        company = (
            Company.objects.prefetch_related(
                "certificates",
                "gallery",
            )
            .filter(id=company_id)
            .first()
        )
        if not company:
            raise ObjectNotFoundException(
                message="Company not found",
                message_key="company_not_found",
            )
        return company

    def get_company_products(self, company_id):
        if not Company.objects.filter(id=company_id).exists():
            raise ObjectNotFoundException(
                message="Company not found",
                message_key="company_not_found",
            )

        product = Product.objects.filter(owner_id=company_id)
        return product

    def get_seller_company(self, user):
        if user.role != "seller":
            raise ObjectNotFoundException(
                message="User not a seller",
                message_key="user_not_seller",
            )

        member = (
            CompanyMember.objects.filter(user=user).select_related("company").first()
        )
        if not member:
            raise ObjectNotFoundException(
                message="Company not found",
                message_key="company_not_found",
            )
        return member.company

    def get_regions(self):
        return Region.objects.all()


    def get_draft_companies(self):
        company = Company.objects.filter(status=Company.CompanyStatus.DRAFT)
        if not company:
            raise ObjectNotFoundException(
                message="Company not found",
            )
        return company

    def get_draft_company(self, company_id):
        company = Company.objects.filter(
            status=Company.CompanyStatus.DRAFT,
            id=company_id,
        ).first()
        if not company:
            raise ObjectNotFoundException(
                message="Company not found",
                message_key="company_not_found",
            )
        return company

    def get_public_company(self, company_id):
        company = Company.objects.filter(
            status=Company.CompanyStatus.ACTIVE,
            id=company_id,
        ).first()
        if not company:
            raise ObjectNotFoundException(
                message="Company not found",
                message_key="company_not_found",
            )
        return company

    def get_public_companies(self):
        companies = Company.objects.filter(
            status=Company.CompanyStatus.ACTIVE,
        )
        if not companies:
            raise ObjectNotFoundException(
                message="Company not found",
                message_key="company_not_found",
            )
        return companies
