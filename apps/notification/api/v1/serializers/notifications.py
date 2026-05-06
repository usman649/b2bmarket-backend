from rest_framework import serializers
from apps.notification.models import Notification
from apps.authentication.api.v1.serializers.users import UserSerializer


class NotificationsListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    user = UserSerializer()
    title = serializers.CharField()
    message = serializers.CharField()
    notification_type = serializers.CharField()
    is_read = serializers.BooleanField()
    created_at = serializers.DateTimeField()