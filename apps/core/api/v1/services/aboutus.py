from apps.core.api.v1.repositories.aboutus import AboutUsRepository
from apps.core.api.v1.serializers.aboutus import AboutUsSerializer, AboutUsImageSerializer
from apps.core.models import AboutUs, CreatedUpdatedAbstractModel
from apps.core.services import BaseService


class AboutUsService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = AboutUsRepository()

    def get_about_us(self, *args, **kwargs):
        about = self.db.get_about_us()
        return self.get_response_object(
            about,
            AboutUsSerializer,
            context={"request": self.request},
        )

    def create_about_us(self, *args, **kwargs):
        serializer = AboutUsSerializer(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        about = self.db.get_about_us()
        if about:
            information_uz = serializer.validated_data.get("information_uz")
            information_ru = serializer.validated_data.get("information_ru")
            information_en = serializer.validated_data.get("information_en")

            about.information_uz = information_uz
            about.information_ru = information_ru
            about.information_en = information_en
            about.save(update_fields=["information_en", "information_uz", "information_ru"])
        else:
            about = serializer.save()
        return self.get_response_object(
            about, AboutUsSerializer, context={"request": self.request}
        )


class AboutUsImagesService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = AboutUsRepository()


    def create_about_us(self, *args, **kwargs):
        serializer = AboutUsImageSerializer(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        images = serializer.save()
        return self.get_response_object(
            images, AboutUsImageSerializer, context={"request": self.request}
        )