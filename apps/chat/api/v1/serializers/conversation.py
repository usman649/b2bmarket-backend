from rest_framework import serializers

from apps.chat.models import Conversation


class LastMessageSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    sender_name = serializers.CharField(source="sender.full_name")
    body = serializers.CharField()
    created_at = serializers.DateTimeField()


class ConversationSerializer(serializers.ModelSerializer):
    buyer_id = serializers.IntegerField(
        source="buyer.id", read_only=True, allow_null=True
    )
    buyer_name = serializers.CharField(
        source="buyer.full_name", read_only=True, allow_null=True
    )
    variant_id = serializers.IntegerField(
        source="variant.id", read_only=True, allow_null=True
    )
    order_id = serializers.IntegerField(
        source="order.id", read_only=True, allow_null=True
    )
    unread_count = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = (
            "id",
            "conversation_type",
            "buyer_id",
            "buyer_name",
            "variant_id",
            "order_id",
            "unread_count",
            "last_message",
            "created_at",
            "updated_at",
        )

    def get_unread_count(self, obj):
        user = self.context["request"].user
        return obj.messages.filter(is_read=False).exclude(sender=user).count()

    def get_last_message(self, obj):
        msg = obj.messages.order_by("-created_at").first()
        if not msg:
            return None
        return {
            "id": msg.id,
            "sender_name": msg.sender.full_name,
            "body": msg.body,
            "created_at": msg.created_at.isoformat(),
        }


class ProductConversationCreateSerializer(serializers.Serializer):
    variant_id = serializers.IntegerField()


class OrderConversationCreateSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()
