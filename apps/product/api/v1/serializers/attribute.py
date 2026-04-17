from rest_framework import serializers

from apps.product.api.v1.serializers.categories import CategoryListSerializer
from apps.product.models import Attribute, AttributeOption


class AttributeCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attribute
        fields = [
            "id",
            "name",
            "attribute_type",
            "unit",
            "categories",
            "is_filterable",
        ]


class AttributeListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    attribute_type = serializers.CharField()
    unit = serializers.CharField()
    categories = CategoryListSerializer(read_only=True, many=True)
    is_filterable = serializers.BooleanField()


class AttributeOptionCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttributeOption
        fields = [
            "id",
            "attribute",
            "value",
        ]


class AttributeOptionListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    attribute = AttributeListSerializer(read_only=True)
    value = serializers.CharField()
