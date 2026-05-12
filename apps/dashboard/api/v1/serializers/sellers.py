from rest_framework import serializers


class HeroSummarySerializer(serializers.Serializer):
    monthly_growth = serializers.FloatField()
    unread_buyer_chats = serializers.IntegerField()
    dispatch_due_today = serializers.IntegerField()

class KpiSerializer(serializers.Serializer):
    value = serializers.FloatField()
    delta = serializers.FloatField()


class RevenueMomentumSerializer(serializers.Serializer):
    month = serializers.CharField()
    revenue = serializers.FloatField()
    orders = serializers.IntegerField()
    quotes = serializers.IntegerField()


class SalesByCategorySerializer(serializers.Serializer):
    category = serializers.CharField()
    value = serializers.IntegerField()


class BuyerEngagementSerializer(serializers.Serializer):
    day = serializers.CharField()
    views = serializers.IntegerField()
    chats = serializers.IntegerField()


class TopProductSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    product = serializers.CharField()
    sku = serializers.CharField(allow_null=True, allow_blank=True)
    orders = serializers.IntegerField()
    revenue = serializers.FloatField()
    stock_health = serializers.IntegerField()


class RecentOrderSerializer(serializers.Serializer):
    buyer = serializers.CharField()
    order = serializers.CharField()
    amount = serializers.FloatField()
    status = serializers.CharField()


class RfqPipelineSerializer(serializers.Serializer):
    new = serializers.IntegerField(default=0)
    pending = serializers.IntegerField(default=0)
    negotiation = serializers.IntegerField(default=0)
    accepted = serializers.IntegerField(default=0)
    rejected = serializers.IntegerField(default=0)
    closed = serializers.IntegerField(default=0)