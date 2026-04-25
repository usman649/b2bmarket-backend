from apps.core.api.v1.repositories.aboutus import AboutUsRepository
from apps.core.api.v1.serializers.aboutus import AboutUsSerializer
from apps.core.models import AboutUs
from apps.core.services import BaseService


class AboutUsService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = AboutUsRepository()

    def get_about_us(self, *args, **kwargs):
        faqs = self.db.get_about_us()
        return self.get_response(
            faqs,
            AboutUsSerializer,
            context={"request": self.request},
            many=True,
        )