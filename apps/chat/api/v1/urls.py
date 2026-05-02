from django.urls import path

from apps.chat.api.v1.views.conversation import (
    ConversationFileUploadView,
    ConversationListView,
    ConversationMarkReadView,
    ConversationMessageListView,
    OrderConversationView,
    ProductConversationView,
)

urlpatterns = [
    path("conversations/", ConversationListView.as_view(), name="conversation-list"),
    path(
        "conversations/product/",
        ProductConversationView.as_view(),
        name="product-conversation",
    ),
    path(
        "conversations/order/",
        OrderConversationView.as_view(),
        name="order-conversation",
    ),
    path(
        "conversations/<int:conversation_id>/messages/",
        ConversationMessageListView.as_view(),
        name="message-list",
    ),
    path(
        "conversations/<int:conversation_id>/read/",
        ConversationMarkReadView.as_view(),
        name="mark-read",
    ),
    path(
        "conversations/<int:conversation_id>/upload/",
        ConversationFileUploadView.as_view(),
        name="file-upload",
    ),
]
