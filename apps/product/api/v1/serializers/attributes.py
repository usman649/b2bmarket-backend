from rest_framework import serializers

from apps.product.api.v1.serializers.products import AttributeUnitBaseSerializer


class AttributeListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    attribute_type = serializers.CharField()
    unit = AttributeUnitBaseSerializer()
