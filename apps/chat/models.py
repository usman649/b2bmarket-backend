from django.db import models

from apps.core.models import CreatedUpdatedAbstractModel


class Conversation(CreatedUpdatedAbstractModel):
    class ConversationType(models.TextChoices):
        PRODUCT = "product", "Product"
        ORDER = "order", "Order"

    conversation_type = models.CharField(
        max_length=10, choices=ConversationType.choices
    )
    buyer = models.ForeignKey(
        "authentication.User",
        on_delete=models.CASCADE,
        related_name="chat_conversations_as_buyer",
        null=True,
        blank=True,
    )
    variant = models.ForeignKey(
        "product.Variant",
        on_delete=models.CASCADE,
        related_name="chat_conversations",
        null=True,
        blank=True,
    )
    order = models.OneToOneField(
        "order.Order",
        on_delete=models.CASCADE,
        related_name="chat_conversation",
        null=True,
        blank=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["buyer", "variant"],
                condition=models.Q(conversation_type="product"),
                name="unique_product_conversation",
            ),
        ]
        indexes = [
            models.Index(fields=["buyer", "variant"]),
        ]

    def __str__(self):
        if self.conversation_type == self.ConversationType.PRODUCT:
            return f"Product chat: {self.buyer_id} - variant#{self.variant_id}"
        return f"Order chat: order#{self.order_id}"


class Message(CreatedUpdatedAbstractModel):
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    sender = models.ForeignKey(
        "authentication.User",
        on_delete=models.CASCADE,
        related_name="chat_messages",
    )
    body = models.TextField(blank=True, default="")
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["conversation", "created_at"]),
            models.Index(fields=["conversation", "is_read"]),
        ]

    def __str__(self):
        return f"Msg#{self.id} by user#{self.sender_id}"


class MessageFile(CreatedUpdatedAbstractModel):
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name="files",
        null=True,
        blank=True,
    )
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="uploaded_files",
    )
    uploaded_by = models.ForeignKey(
        "authentication.User",
        on_delete=models.CASCADE,
        related_name="chat_files",
    )
    file = models.FileField(upload_to="chat/files/%Y/%m/")

    class Meta:
        indexes = [
            models.Index(fields=["message"]),
            models.Index(fields=["conversation"]),
        ]

    def __str__(self):
        return f"File#{self.id} in conv#{self.conversation_id}"
