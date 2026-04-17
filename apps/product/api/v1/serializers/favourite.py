from rest_framework import serializers


class FavouriteListSerializer(serializers.Serializer):
    id = serializers.CharField(source="product.id")
    name = serializers.CharField(source="product.name")
    description = serializers.CharField(source="product.description")
    slug = serializers.CharField(source="product.slug")
    owner = serializers.CharField(source="product.owner.id")
    category = serializers.CharField(source="product.category.id")


class FavouriteCreateSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    is_favourite = serializers.BooleanField()
