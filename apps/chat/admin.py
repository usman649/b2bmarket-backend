from django.contrib import admin

from apps.chat.models import Conversation, Message, MessageFile


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "conversation_type",
        "buyer",
        "variant",
        "order",
        "created_at",
    )
    list_filter = ("conversation_type",)
    raw_id_fields = ("buyer", "variant", "order")


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("id", "conversation", "sender", "is_read", "created_at")
    list_filter = ("is_read",)
    raw_id_fields = ("conversation", "sender")


@admin.register(MessageFile)
class MessageFileAdmin(admin.ModelAdmin):
    list_display = ("id", "conversation", "message", "uploaded_by", "created_at")
    raw_id_fields = ("conversation", "message", "uploaded_by")
