from rest_framework import serializers

from apps.product.api.v1.serializers.products import AttributeUnitBaseSerializer


class AttributeListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    attribute_type = serializers.CharField()
    unit = AttributeUnitBaseSerializer()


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
