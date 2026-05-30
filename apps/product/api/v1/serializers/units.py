from rest_framework import serializers

from apps.product.models import Unit


class UnitListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    unit = serializers.CharField()


class UnitCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = ("id", "unit")
