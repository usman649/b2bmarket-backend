from django.db import transaction
from rest_framework import serializers

from apps.authentication.models import User
from apps.company.api.v1.serializers.certificates import (
    CompanyCertificateListSerializer,
)
from apps.company.api.v1.serializers.galleries import CompanyGalleryListSerializer
from apps.company.models import Company, CompanyMember, Feature
from apps.core.exceptions import ActionNotAllowedException, BaseUnauthorizedException


class RegionListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()


class IndustryListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()


class CompanyListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    logo = serializers.FileField()
    region = RegionListSerializer(read_only=True)
    industries = IndustryListSerializer(read_only=True, many=True)
    status = serializers.CharField()
    description_moderator = serializers.CharField()

    contacts = serializers.SerializerMethodField()
    order_counts = serializers.IntegerField(read_only=True)
    member_counts = serializers.IntegerField(read_only=True)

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


class FeatureCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feature
        fields = (
            "name_uz",
            "name_ru",
            "name_en",
        )


class FeatureUpdateSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name_uz = serializers.CharField()
    name_ru = serializers.CharField()
    name_en = serializers.CharField()


class FeatureListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    name_uz = serializers.CharField()
    name_ru = serializers.CharField()
    name_en = serializers.CharField()


class CompanyDetailListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    name_uz = serializers.CharField()
    name_ru = serializers.CharField()
    name_en = serializers.CharField()
    description = serializers.CharField(read_only=True)
    description_uz = serializers.CharField(read_only=True)
    description_ru = serializers.CharField(read_only=True)
    description_en = serializers.CharField(read_only=True)
    status = serializers.CharField()
    logo = serializers.FileField()
    cover = serializers.FileField(read_only=True)
    address = serializers.CharField(read_only=True)
    region = RegionListSerializer(read_only=True)
    industries = IndustryListSerializer(read_only=True, many=True)

    certificates = CompanyCertificateListSerializer(read_only=True, many=True)
    gallery = CompanyGalleryListSerializer(read_only=True, many=True)
    features = FeatureListSerializer(many=True)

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


class CompanyCreateSerializer(serializers.ModelSerializer):
    features = FeatureCreateSerializer(many=True)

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
            "features",
        )

    @transaction.atomic
    def create(self, validated_data):
        features_data = validated_data.pop("features", [])
        industries_data = validated_data.pop("industries", [])

        request = self.context.get("request")
        if not request or not request.user:
            raise BaseUnauthorizedException(
                detail="User must be logged in to create company"
            )

        company = Company.objects.create(**validated_data)

        if request.user.role == User.Roles.SELLER:
            if CompanyMember.objects.filter(user=request.user).exists():
                raise ActionNotAllowedException(detail="Company already exists")
            CompanyMember.objects.create(
                company=company, user=request.user, is_owner=True
            )

        if industries_data:
            company.industries.set(industries_data)

        if features_data:
            Feature.objects.bulk_create(
                [Feature(company=company, **item) for item in features_data]
            )
        return company


class CompanyUpdateSerializer(serializers.ModelSerializer):
    features = FeatureUpdateSerializer(many=True)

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
            "features",
        )

    @transaction.atomic
    def update(self, instance, validated_data):
        features_data = validated_data.pop("features", None)
        industries_data = validated_data.pop("industries", None)

        instance = super().update(instance, validated_data)

        if industries_data:
            instance.industries.set(industries_data)

        if features_data:
            Feature.objects.bulk_update(
                [
                    Feature(
                        id=item["id"],
                        name_uz=item["name_uz"],
                        name_ru=item["name_ru"],
                        name_en=item["name_en"],
                    )
                    for item in features_data
                    if "id" in item
                ],
                fields=["name_uz", "name_ru", "name_en"],
            )
        return instance


class DraftCompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ("id", "status", "description_moderator")


class CompanySerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(read_only=True)
    logo = serializers.FileField(read_only=True)
    region = RegionListSerializer()
