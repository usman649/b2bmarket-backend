# from rest_framework import serializers

# from apps.product.api.v1.serializers.categories import CategoryListSerializer
# from apps.product.models import Attribute


# class AttributeCreateUpdateSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Attribute
#         fields = [
#             "id",
#             "name",
#             "attribute_type",
#             "unit",
#             "categories",
#             "is_filterable",
#         ]


# class AttributeListSerializer(serializers.Serializer):
#     id = serializers.IntegerField()
#     name = serializers.CharField()
#     attribute_type = serializers.CharField()
#     unit = serializers.CharField()
#     categories = CategoryListSerializer(read_only=True, many=True)
#     is_filterable = serializers.BooleanField()
