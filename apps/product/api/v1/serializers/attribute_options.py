from rest_framework import serializers

from apps.product.models import AttributeOption


class AttributeOptionCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttributeOption
        fields = (
            "id",
            "value",
            "attribute",
        )
