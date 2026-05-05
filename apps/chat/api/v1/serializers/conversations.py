from rest_framework import serializers

from apps.chat.models import File, Message


class ConversationBuyerSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    full_name = serializers.CharField()
    email = serializers.EmailField()


class ConversationListSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    type = serializers.CharField()
    buyer = ConversationBuyerSerializer()
    product_variant = serializers.IntegerField(
        source="product_variant_id", allow_null=True
    )
    order = serializers.IntegerField(source="order_id", allow_null=True)
    created_at = serializers.DateTimeField()
    updated_at = serializers.DateTimeField()


class FileUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = File
        fields = ("file",)


class FileUploadResponseSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    file = serializers.FileField()


class MessageSenderSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    full_name = serializers.CharField()
    email = serializers.EmailField()


class MessageFileSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    file = serializers.FileField()


class MessageSerializer(serializers.ModelSerializer):
    sender = MessageSenderSerializer()
    files = MessageFileSerializer(many=True)

    class Meta:
        model = Message
        fields = (
            "id",
            "sender",
            "message",
            "system_message",
            "is_read",
            "files",
            "created_at",
            "updated_at",
        )
