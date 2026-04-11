from rest_framework import serializers

from apps.product.models import Category


class CategoryListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    name_uz = serializers.CharField()
    name_ru = serializers.CharField()
    name_en = serializers.CharField()
    code = serializers.CharField()
    slug = serializers.CharField()
    parent = serializers.IntegerField(source="parent_id", allow_null=True)
    level = serializers.IntegerField()
    is_leaf = serializers.BooleanField()
    image = serializers.FileField()
    is_active = serializers.BooleanField()


class CategoryCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = (
            "id",
            "name_uz",
            "name_ru",
            "name_en",
            "code",
            "parent",
            "image",
            "is_active",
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
    class Meta:
        model = Category
        fields = (
            "id",
            "name_uz",
            "name_ru",
            "name_en",
            "code",
            "parent",
            "image",
            "is_active",
        )
