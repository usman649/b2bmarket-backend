from rest_framework import serializers


class TodayOrdersCountSerializer(serializers.Serializer):
    orders_count = serializers.IntegerField()
    rfq_orders_count = serializers.IntegerField()


class Last30DaysStatsSerializer(serializers.Serializer):
    total_spent = serializers.DecimalField(max_digits=20, decimal_places=2)
    orders_count = serializers.IntegerField()
    verified_sellers_count = serializers.IntegerField()
    total_users_count = serializers.IntegerField()


class UserCountsSerializer(serializers.Serializer):
    sellers = serializers.IntegerField()
    buyers = serializers.IntegerField()
    total_users = serializers.IntegerField()


class MonthlyRevenueItemSerializer(serializers.Serializer):
    month = serializers.CharField()
    total = serializers.DecimalField(max_digits=20, decimal_places=2)
