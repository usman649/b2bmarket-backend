from rest_framework import serializers


class FavouriteListSerializer(serializers.Serializer):
    id = serializers.IntegerField(source='product.id')
    name = serializers.CharField(source='product.name')
    description = serializers.CharField(source='product.description')
    slug = serializers.CharField(source='product.slug')
    owner = serializers.CharField(source='product.owner')
    category = serializers.CharField(source='product.category')

class FavouriteCreateSerializer(serializers.Serializer):
    product = serializers.IntegerField()
