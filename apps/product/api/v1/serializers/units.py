from rest_framework import serializers

from apps.product.models import AttributeUnit, Unit


class UnitListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    unit = serializers.ChoiceField(choices=Unit.Unit.choices)


class AttributeUnitListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    unit = serializers.ChoiceField(choices=AttributeUnit.Unit.choices)
