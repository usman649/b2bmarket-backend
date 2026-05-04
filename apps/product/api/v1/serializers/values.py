from rest_framework import serializers


class AttributeValueListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    value = serializers.CharField()
