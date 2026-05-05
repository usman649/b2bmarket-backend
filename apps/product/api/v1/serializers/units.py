from rest_framework import serializers


class UnitListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    unit = serializers.CharField()
