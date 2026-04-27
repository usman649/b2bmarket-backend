from rest_framework import serializers

from apps.product.api.v1.serializers.products import ProductListSerializer
from apps.product.models import Favourite


class FavouriteListSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)

    class Meta:
        model = Favourite
        fields = ('id', 'product')

class FavouriteCreateSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    is_favourite = serializers.BooleanField()
