from rest_framework import serializers

from apps.core.models import Faq


class FaqCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Faq
        fields = [
            "id",
            "name",
            "description",
        ]


class FaqListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    description = serializers.CharField()
