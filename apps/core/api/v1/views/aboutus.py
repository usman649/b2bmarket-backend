from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView

from apps.core.api.v1.serializers.aboutus import AboutUsSerializer
from apps.core.api.v1.services.aboutus import AboutUsService


class AboutUsView(APIView):
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        responses={200: AboutUsSerializer},
        tags=["Faq"],
        operation_description="About Us",
    )
    def get(self, request, *args, **kwargs):
        return AboutUsService(request=request).get_about_us(*args, **kwargs)
