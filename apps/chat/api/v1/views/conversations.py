from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.chat.api.v1.serializers.conversations import (
    ConversationListSerializer,
    FileUploadResponseSerializer,
    FileUploadSerializer,
    MessageSerializer,
)
from apps.chat.api.v1.services.conversations import ConversationService


class ConversationListView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: ConversationListSerializer(many=True)},
        tags=["Chat"],
        operation_description="List conversations",
    )
    def get(self, request):
        return ConversationService(request=request).get_conversations()


class ConversationMessagesView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        responses={200: MessageSerializer(many=True)},
        tags=["Chat"],
        operation_description="List paginated messages for a conversation. "
        "User must be the buyer or seller.",
    )
    def get(self, request, *args, **kwargs):
        return ConversationService(request=request).get_messages(*args, **kwargs)


class ConversationMessageFileUploadView(APIView):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        request_body=FileUploadSerializer,
        responses={201: FileUploadResponseSerializer},
        tags=["Chat"],
        operation_description="Upload a file to a message in a conversation.",
    )
    def post(self, request, *args, **kwargs):
        return ConversationService(request=request).upload_file(*args, **kwargs)
