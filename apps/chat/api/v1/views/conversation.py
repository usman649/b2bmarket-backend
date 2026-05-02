from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.chat.api.v1.serializers.conversation import (
    ConversationSerializer,
    OrderConversationCreateSerializer,
    ProductConversationCreateSerializer,
)
from apps.chat.api.v1.serializers.message import (
    MessageFileUploadSerializer,
    MessageSerializer,
)
from apps.chat.api.v1.services.conversation import ConversationService


class ProductConversationView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=ProductConversationCreateSerializer,
        responses={200: ConversationSerializer, 201: ConversationSerializer},
        tags=["Chat"],
        operation_description=(
            "Get or create a product conversation for the authenticated buyer. "
            "Returns 200 if it already exists, 201 if newly created."
        ),
    )
    def post(self, request):
        return ConversationService(request=request).get_or_create_product_conversation()


class OrderConversationView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=OrderConversationCreateSerializer,
        responses={200: ConversationSerializer, 201: ConversationSerializer},
        tags=["Chat"],
        operation_description=(
            "Get or create an order conversation. "
            "Accessible by the order's buyer or any seller company member. "
            "Returns 200 if already exists, 201 if newly created."
        ),
    )
    def post(self, request):
        return ConversationService(request=request).get_or_create_order_conversation()


class ConversationListView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: ConversationSerializer(many=True)},
        tags=["Chat"],
        operation_description=(
            "List all conversations for the authenticated user. "
            "Includes unread_count and last_message for each."
        ),
    )
    def get(self, request):
        return ConversationService(request=request).list_conversations()


class ConversationMessageListView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: MessageSerializer(many=True)},
        tags=["Chat"],
        operation_description="List paginated messages in a "
        "conversation (oldest first).",
    )
    def get(self, request, conversation_id):
        return ConversationService(request=request).list_messages(conversation_id)


class ConversationMarkReadView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: "Messages marked as read"},
        tags=["Chat"],
        operation_description="Mark all unread messages in a "
        "conversation as read (excludes own messages).",
    )
    def post(self, request, conversation_id):
        return ConversationService(request=request).mark_messages_read(conversation_id)


class ConversationFileUploadView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter(
                "files",
                openapi.IN_FORM,
                type=openapi.TYPE_ARRAY,
                items=openapi.Items(type=openapi.TYPE_FILE),
                description="One or more files to upload. Use the "
                "returned file IDs when sending a WebSocket message.",
            )
        ],
        responses={201: MessageFileUploadSerializer(many=True)},
        tags=["Chat"],
        operation_description=(
            "Upload files before sending a message. "
            "Returns [{id, url}] — pass the IDs in the WebSocket message as file_ids."
        ),
    )
    def post(self, request, conversation_id):
        return ConversationService(request=request).upload_files(conversation_id)
