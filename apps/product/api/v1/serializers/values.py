from rest_framework import serializers

from apps.product.models import AttributeValue


class AttributeValueListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    value = serializers.CharField()
    image = serializers.FileField()


class AttributeValueCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttributeValue
        fields = ("id", "attribute", "value", "image")
