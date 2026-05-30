from rest_framework import serializers

from apps.core.exceptions import MissingFieldException
from apps.product.models import Category


class CategoryListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    code = serializers.CharField()
    slug = serializers.CharField()
    parent = serializers.IntegerField(source="parent_id", allow_null=True)
    level = serializers.IntegerField()
    is_leaf = serializers.BooleanField()
    image = serializers.FileField()
    is_active = serializers.BooleanField()


class CategoryCreateSerializer(serializers.ModelSerializer):
    names = serializers.DictField()

    class Meta:
        model = Category
        fields = ("id", "names", "code", "parent", "image", "is_active")

    def create(self, validated_data):
        all_names = validated_data.pop("names")
        if not all_names:
            raise MissingFieldException(
                message="Names field should not be empty",
                message_key="names_field_should_not_be_empty",
            )
        name = all_names.get("uz")
        name_uz = all_names.get("uz")
        name_ru = all_names.get("ru")
        name_en = all_names.get("en")

        return Category.objects.create(
            name=name,
            name_uz=name_uz,
            name_ru=name_ru,
            name_en=name_en,
            **validated_data,
        )


class CategoryBreadcrumbHelperSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")


class CategoryBreadcrumbSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    parent = serializers.IntegerField()
    slug = serializers.CharField()
    breadcrumbs = serializers.SerializerMethodField()

    def get_breadcrumbs(self, obj):
        categories = obj.get_breadcrumbs()
        return CategoryBreadcrumbHelperSerializer(categories, many=True).data


class CategoryUpdateSerializer(serializers.ModelSerializer):
    names = serializers.DictField()

    class Meta:
        model = Category
        fields = ("id", "names", "code", "parent", "image", "is_active")

    def update(self, instance, validated_data):
        all_names = validated_data.pop("names")

        if "uz" in all_names:
            instance.name_uz = all_names.get("uz")
        if "ru" in all_names:
            instance.name_ru = all_names.get("ru")
        if "en" in all_names:
            instance.name_en = all_names.get("en")

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance
