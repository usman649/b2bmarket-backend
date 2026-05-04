from rest_framework import serializers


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
