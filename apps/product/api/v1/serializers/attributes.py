from rest_framework import serializers

from apps.product.models import Attribute


class AttributeListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()


class AttributeCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attribute
        fields = (
            "id",
            "name",
            "attribute_type",
            "unit",
            "categories",
            "is_filterable",
        )
