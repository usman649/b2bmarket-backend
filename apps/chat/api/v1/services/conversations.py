from rest_framework import status

from apps.authentication.models import User
from apps.chat.api.v1.repositories.conversations import ConversationRepository
from apps.chat.api.v1.serializers.conversations import (
    ConversationListSerializer,
    FileUploadResponseSerializer,
    FileUploadSerializer,
    MessageSerializer,
)
from apps.core.services import BaseService


class ConversationService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = ConversationRepository()

    def get_conversations(self):
        user = self.request.user
        if user.role == User.Roles.BUYER:
            conversations = self.db.get_by_buyer(user=user)
        elif user.role == User.Roles.SELLER:
            conversations = self.db.get_by_seller(user=user)
        elif user.role == User.Roles.ADMIN:
            conversations = self.db.get_by_admin()
        else:
            conversations = []
        return self.get_paginated_response(
            conversations, ConversationListSerializer, context={"request": self.request}
        )

    def upload_file(self, *args, **kwargs):
        conversation_id = kwargs.get("conversation_id")
        message_id = kwargs.get("message_id")
        user = self.request.user
        conversation = self.db.get_conversation_for_user(conversation_id, user)
        message = self.db.get_message_for_conversation(message_id, conversation)
        serializer = FileUploadSerializer(
            data=self.request.data, context={"request": self.request}
        )
        serializer.is_valid(raise_exception=True)
        file_obj = serializer.save(
            conversation=conversation, message=message, sender=user
        )
        return self.get_response_object(
            file_obj,
            FileUploadResponseSerializer,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )

    def get_messages(self, *args, **kwargs):
        conversation_id = kwargs.get("id")
        user = self.request.user
        if user.role == User.Roles.ADMIN:
            conversation = self.db.get_by_id(conversation_id)
        else:
            conversation = self.db.get_conversation_for_user(conversation_id, user)
        messages = self.db.get_messages_by_conversation(conversation)
        return self.get_paginated_response(
            messages,
            MessageSerializer,
            context={"request": self.request},
        )
