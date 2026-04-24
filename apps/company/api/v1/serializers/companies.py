from rest_framework import serializers

from apps.company.models import Company


class RegionListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()


class IndustryListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()


class CompanyListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    status = serializers.CharField()
    logo = serializers.FileField()
    region = RegionListSerializer(read_only=True)

    contacts = serializers.SerializerMethodField()

    def get_contacts(self, obj):
        return {
            "phone": obj.phone,
            "email": obj.email,
            "telegram": obj.telegram,
            "youtube": obj.youtube,
            "instagram": obj.instagram,
            "facebook": obj.facebook,
            "whatsapp": obj.whatsapp,
            "own_site": obj.own_site,
        }


class CompanyStatisticsSerializer(serializers.Serializer):
    companies = serializers.IntegerField()
    products = serializers.IntegerField()
    users = serializers.IntegerField()


class CompanyCertificateListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField(read_only=True)
    file = serializers.FileField(read_only=True)
    earned_at = serializers.DateField(read_only=True)


class CompanyGalleryListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    image = serializers.FileField(read_only=True)
    title = serializers.CharField(read_only=True)


class CompanyDetailListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    status = serializers.CharField()
    logo = serializers.FileField()
    cover = serializers.FileField(read_only=True)
    description = serializers.CharField(read_only=True)
    address = serializers.CharField(read_only=True)
    region = RegionListSerializer(read_only=True)
    industries = IndustryListSerializer(read_only=True, many=True)

    certificates = CompanyCertificateListSerializer(read_only=True, many=True)
    gallery = CompanyGalleryListSerializer(read_only=True, many=True)

    info = serializers.SerializerMethodField()

    def get_info(self, obj):
        return {
            "avg_answer_time": obj.avg_answer_time,
            "avg_delivery_time": obj.avg_delivery_time,
            "longitude": obj.longitude,
            "latitude": obj.latitude,
            "phone": obj.phone,
            "email": obj.email,
            "telegram": obj.telegram,
            "youtube": obj.youtube,
            "instagram": obj.instagram,
            "facebook": obj.facebook,
            "whatsapp": obj.whatsapp,
            "own_site": obj.own_site,
        }


class CompanyCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = (
            "id",
            "name_uz",
            "name_ru",
            "name_en",
            "description_uz",
            "description_ru",
            "description_en",
            "status",
            "phone",
            "email",
            "telegram",
            "youtube",
            "instagram",
            "facebook",
            "whatsapp",
            "own_site",
            "logo",
            "cover",
            "avg_answer_time",
            "avg_delivery_time",
            "region",
            "address",
            "longitude",
            "latitude",
            "industries",
        )
