from rest_framework import status
from rest_framework.response import Response

from apps.chat.api.v1.repositories.conversation import ConversationRepository
from apps.chat.api.v1.repositories.message import MessageRepository
from apps.chat.api.v1.serializers.conversation import (
    ConversationSerializer,
    OrderConversationCreateSerializer,
    ProductConversationCreateSerializer,
)
from apps.chat.api.v1.serializers.message import (
    MessageFileUploadSerializer,
    MessageSerializer,
)
from apps.chat.permissions import can_access_conversation
from apps.core.exceptions import ObjectNotFoundException, PermissionDeniedException
from apps.core.services import BaseService


class ConversationService(BaseService):
    def __init__(self, request):
        super().__init__(request)
        self.db = ConversationRepository()
        self.msg_db = MessageRepository()

    def get_or_create_product_conversation(self):
        from apps.authentication.models import User
        from apps.product.models import Variant

        serializer = ProductConversationCreateSerializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)

        user = self.request.user
        if user.role != User.Roles.BUYER:
            raise PermissionDeniedException()

        variant_id = serializer.validated_data["variant_id"]
        variant = Variant.objects.filter(id=variant_id, is_active=True).first()
        if not variant:
            raise ObjectNotFoundException(
                message="Variant not found", message_key="variant_not_found"
            )

        conversation, created = self.db.get_or_create_product_conversation(
            buyer=user, variant=variant
        )
        status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return self.get_response(
            conversation,
            ConversationSerializer,
            context={"request": self.request},
            status_code=status_code,
        )

    def get_or_create_order_conversation(self):
        from apps.company.models import CompanyMember
        from apps.order.models import Order

        serializer = OrderConversationCreateSerializer(data=self.request.data)
        serializer.is_valid(raise_exception=True)

        order_id = serializer.validated_data["order_id"]
        order = (
            Order.objects.select_related("product_variant__product__owner")
            .filter(id=order_id)
            .first()
        )
        if not order:
            raise ObjectNotFoundException(
                message="Order not found", message_key="order_not_found"
            )

        user = self.request.user
        company = order.product_variant.product.owner
        is_buyer = order.buyer_id == user.id
        is_seller = CompanyMember.objects.filter(user=user, company=company).exists()
        if not is_buyer and not is_seller:
            raise PermissionDeniedException()

        conversation, created = self.db.get_or_create_order_conversation(order=order)
        status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return self.get_response(
            conversation,
            ConversationSerializer,
            context={"request": self.request},
            status_code=status_code,
        )

    def list_conversations(self):
        conversations = self.db.get_user_conversations(self.request.user)
        return self.get_paginated_response(
            conversations,
            ConversationSerializer,
            context={"request": self.request},
        )

    def list_messages(self, conversation_id):
        conversation = self.db.get_conversation_by_id(conversation_id)
        if not conversation:
            raise ObjectNotFoundException(
                message="Conversation not found", message_key="conversation_not_found"
            )
        if not can_access_conversation(self.request.user, conversation):
            raise PermissionDeniedException()

        messages = self.msg_db.get_messages(conversation_id)
        return self.get_paginated_response(
            messages,
            MessageSerializer,
            context={"request": self.request},
        )

    def mark_messages_read(self, conversation_id):
        conversation = self.db.get_conversation_by_id(conversation_id)
        if not conversation:
            raise ObjectNotFoundException(
                message="Conversation not found", message_key="conversation_not_found"
            )
        if not can_access_conversation(self.request.user, conversation):
            raise PermissionDeniedException()

        self.msg_db.mark_as_read(conversation_id, self.request.user)
        return Response({"message": "Ok"}, status=status.HTTP_200_OK)

    def upload_files(self, conversation_id):
        conversation = self.db.get_conversation_by_id(conversation_id)
        if not conversation:
            raise ObjectNotFoundException(
                message="Conversation not found", message_key="conversation_not_found"
            )
        if not can_access_conversation(self.request.user, conversation):
            raise PermissionDeniedException()

        files = self.request.FILES.getlist("files")
        if not files:
            raise PermissionDeniedException()

        created = self.msg_db.upload_files(conversation, self.request.user, files)
        return self.get_response(
            created,
            MessageFileUploadSerializer,
            many=True,
            context={"request": self.request},
            status_code=status.HTTP_201_CREATED,
        )
