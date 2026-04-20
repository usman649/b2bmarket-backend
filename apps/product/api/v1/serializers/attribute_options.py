# from rest_framework import serializers

# from apps.product.api.v1.serializers.attributes import AttributeListSerializer
# from apps.product.models import AttributeValue


# class AttributeOptionCreateUpdateSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = AttributeValue
#         fields = [
#             "id",
#             "attribute",
#             "value",
#         ]


# class AttributeOptionListSerializer(serializers.Serializer):
#     id = serializers.IntegerField()
#     attribute = AttributeListSerializer(read_only=True)
#     value = serializers.CharField()
