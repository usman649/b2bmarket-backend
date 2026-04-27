from django.db import transaction
from rest_framework import serializers

from apps.company.models import Company, CompanyCertificate, CompanyGallery, Feature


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
    title_uz = serializers.CharField(read_only=True)
    title_ru = serializers.CharField(read_only=True)
    title_en = serializers.CharField(read_only=True)


class CompanyCertificateCreateUpdateSerializer(serializers.ModelSerializer):
    file = serializers.FileField(allow_null=True, required=False)

    class Meta:
        model = CompanyCertificate
        fields = (
            "id",
            "title",
            "file",
            "earned_at",
        )


class CompanyGalleryCreateUpdateSerializer(serializers.ModelSerializer):
    image = serializers.FileField(allow_null=True, required=False)

    class Meta:
        model = CompanyGallery
        fields = (
            "id",
            "title_uz",
            "title_ru",
            "title_en",
            "image",
        )


class FeatureCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feature
        fields = (
            "id",
            "name_uz",
            "name_ru",
            "name_en",
        )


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


class CompanyCreateUpdateSerializer(serializers.ModelSerializer):
    certificates = CompanyCertificateCreateUpdateSerializer(many=True)
    gallery = CompanyGalleryCreateUpdateSerializer(many=True)
    features = FeatureCreateUpdateSerializer(many=True)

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
            "certificates",
            "gallery",
            "features",
        )

    @transaction.atomic
    def create(self, validated_data):
        certs_data = validated_data.pop("certificates", [])
        gallery_data = validated_data.pop("gallery", [])
        features_data = validated_data.pop("features", [])
        industries_data = validated_data.pop("industries", [])

        company = Company.objects.create(**validated_data)

        if industries_data:
            company.industries.set(industries_data)

        if certs_data:
            CompanyCertificate.objects.bulk_create(
                [CompanyCertificate(company=company, **item) for item in certs_data]
            )

        if gallery_data:
            CompanyGallery.objects.bulk_create(
                [CompanyGallery(company=company, **item) for item in gallery_data]
            )

        if features_data:
            Feature.objects.bulk_create(
                [Feature(company=company, **item) for item in features_data]
            )

        return company

    @transaction.atomic
    def update(self, instance, validated_data):
        certs_data = validated_data.pop("certificates", None)
        gallery_data = validated_data.pop("gallery", None)
        features_data = validated_data.pop("features", None)

        instance = super().update(instance, validated_data)

        if certs_data is not None:
            instance.certificates.all().delete()
            CompanyCertificate.objects.bulk_create(
                [CompanyCertificate(company=instance, **item) for item in certs_data]
            )

        if gallery_data is not None:
            instance.gallery.all().delete()
            CompanyGallery.objects.bulk_create(
                [CompanyGallery(company=instance, **item) for item in gallery_data]
            )

        if features_data is not None:
            instance.features.all().delete()
            Feature.objects.bulk_create(
                [Feature(company=instance, **item) for item in features_data]
            )

        return instance
