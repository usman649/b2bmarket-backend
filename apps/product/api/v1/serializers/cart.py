from rest_framework import serializers
from apps.product.models import Cart
from apps.product.api.v1.serializers.product import ProductSerializer


class CartCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cart
        fields = ('id','product','quantity')


class CartUpdateSerializer(serializers.Serializer):
    quantity = serializers.IntegerField()

class CartListSerializer(serializers.ModelSerializer):
    quantity = serializers.IntegerField()
    product = ProductSerializer(read_only=True)

    class Meta:
        model = Cart
        fields = ('id','product','quantity')