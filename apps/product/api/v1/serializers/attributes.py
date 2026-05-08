from rest_framework import serializers

from apps.product.models import Attribute


class AttributeCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attribute
        fields = ("id", "name", "attribute_type", "category", "is_filterable")


class AttributeListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    attribute_type = serializers.CharField()


class AttributeValueFilterSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    value = serializers.CharField()


class AttributeFilterSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    attribute_type = serializers.CharField()
    unit = serializers.CharField(source="unit.unit")
    values = AttributeValueFilterSerializer(
        source="attribute_values",
        many=True,
        read_only=True,
    )
