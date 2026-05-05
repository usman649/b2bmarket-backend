from django.urls import path

from apps.chat.api.v1.views.conversations import (
    ConversationListView,
    ConversationMessageFileUploadView,
    ConversationMessagesView,
)

urlpatterns = [
    path(
        "conversations/",
        ConversationListView.as_view(),
        name="conversation-list",
    ),
    path(
        "conversation/<int:id>/messages/",
        ConversationMessagesView.as_view(),
        name="conversation-messages",
    ),
    path(
        "conversations/<int:conversation_id>/messages/<int:message_id>/files/",
        ConversationMessageFileUploadView.as_view(),
        name="conversation-message-file-upload",
    ),
]
