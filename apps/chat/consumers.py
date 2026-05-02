import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import AnonymousUser
from django.utils import timezone

from apps.chat.permissions import can_access_conversation


class NotificationConsumer(AsyncWebsocketConsumer):
    """
    Connects once per user on site open.
    Receives real-time notifications for any conversation (new message, unread count).
    Group: user_{user_id}
    """

    async def connect(self):
        user = self.scope["user"]
        if isinstance(user, AnonymousUser) or not user.is_authenticated:
            await self.close(code=4001)
            return

        self.group_name = f"user_{user.id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    # Handles group_send(type="notify_new_message", ...)
    async def notify_new_message(self, event):
        await self.send(
            text_data=json.dumps(
                {
                    "event": "new_message",
                    "conversation_id": event["conversation_id"],
                    "conversation_type": event["conversation_type"],
                    "message_id": event["message_id"],
                    "sender_id": event["sender_id"],
                    "sender_name": event["sender_name"],
                    "body_preview": event["body_preview"],
                    "unread_count": event["unread_count"],
                    "created_at": event["created_at"],
                }
            )
        )


class ChatConsumer(AsyncWebsocketConsumer):
    """
    Connects per-conversation when user opens a chat.
    Sends/receives full messages (body + files).
    Group: chat_{conversation_id}
    """

    async def connect(self):
        user = self.scope["user"]
        if isinstance(user, AnonymousUser) or not user.is_authenticated:
            await self.close(code=4001)
            return

        self.conversation_id = self.scope["url_route"]["kwargs"]["conversation_id"]
        self.room_group_name = f"chat_{self.conversation_id}"

        if not await self.check_access(user, self.conversation_id):
            await self.close(code=4003)
            return

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "room_group_name"):
            await self.channel_layer.group_discard(
                self.room_group_name, self.channel_name
            )

    async def receive(self, text_data):
        user = self.scope["user"]
        try:
            data = json.loads(text_data)
        except json.JSONDecodeError:
            return

        body = data.get("body", "").strip()
        file_ids = data.get("file_ids", [])

        if not body and not file_ids:
            return

        message, files = await self.save_message(
            user, self.conversation_id, body, file_ids
        )

        file_data = [{"id": f.id, "url": f.file.url} for f in files]

        # Broadcast full message to everyone in this chat room
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "message_id": message.id,
                "sender_id": user.id,
                "sender_name": user.full_name,
                "body": message.body,
                "files": file_data,
                "created_at": message.created_at.isoformat(),
            },
        )

        # Notify all other participants on their personal channel (updates chat list)
        participant_ids = await self.get_participant_ids(self.conversation_id)
        unread_counts = await self.get_unread_counts(
            self.conversation_id, participant_ids
        )
        body_preview = (
            body[:100] if body else (file_data[0]["url"] if file_data else "")
        )

        for uid in participant_ids:
            if uid == user.id:
                continue
            await self.channel_layer.group_send(
                f"user_{uid}",
                {
                    "type": "notify_new_message",
                    "conversation_id": int(self.conversation_id),
                    "conversation_type": await self.get_conversation_type(
                        self.conversation_id
                    ),
                    "message_id": message.id,
                    "sender_id": user.id,
                    "sender_name": user.full_name,
                    "body_preview": body_preview,
                    "unread_count": unread_counts.get(uid, 0),
                    "created_at": message.created_at.isoformat(),
                },
            )

    async def chat_message(self, event):
        await self.send(
            text_data=json.dumps(
                {
                    "event": "message",
                    "message_id": event["message_id"],
                    "sender_id": event["sender_id"],
                    "sender_name": event["sender_name"],
                    "body": event["body"],
                    "files": event["files"],
                    "created_at": event["created_at"],
                }
            )
        )

    @database_sync_to_async
    def check_access(self, user, conversation_id):
        from apps.chat.models import Conversation

        try:
            conv = Conversation.objects.select_related(
                "variant__product__owner",
                "order__product_variant__product__owner",
                "order__buyer",
            ).get(id=conversation_id)
        except Conversation.DoesNotExist:
            return False
        return can_access_conversation(user, conv)

    @database_sync_to_async
    def save_message(self, user, conversation_id, body, file_ids):
        from apps.chat.models import Conversation, Message, MessageFile

        msg = Message.objects.create(
            conversation_id=conversation_id,
            sender=user,
            body=body,
        )
        files = []
        if file_ids:
            files = list(
                MessageFile.objects.filter(
                    id__in=file_ids,
                    conversation_id=conversation_id,
                    uploaded_by=user,
                    message__isnull=True,
                )
            )
            for f in files:
                f.message = msg
            MessageFile.objects.bulk_update(files, ["message"])

        Conversation.objects.filter(id=conversation_id).update(
            updated_at=timezone.now()
        )
        return msg, files

    @database_sync_to_async
    def get_participant_ids(self, conversation_id):
        from apps.chat.models import Conversation
        from apps.company.models import CompanyMember

        conv = Conversation.objects.select_related(
            "variant__product__owner",
            "order__product_variant__product__owner",
            "order__buyer",
        ).get(id=conversation_id)

        ids = set()
        if conv.conversation_type == conv.ConversationType.PRODUCT:
            ids.add(conv.buyer_id)
            company = conv.variant.product.owner
        else:
            ids.add(conv.order.buyer_id)
            company = conv.order.product_variant.product.owner

        member_ids = CompanyMember.objects.filter(company=company).values_list(
            "user_id", flat=True
        )
        ids.update(member_ids)
        return ids

    @database_sync_to_async
    def get_unread_counts(self, conversation_id, participant_ids):
        from apps.chat.models import Message

        counts = {}
        for uid in participant_ids:
            counts[uid] = (
                Message.objects.filter(
                    conversation_id=conversation_id,
                    is_read=False,
                )
                .exclude(sender_id=uid)
                .count()
            )
        return counts

    @database_sync_to_async
    def get_conversation_type(self, conversation_id):
        from apps.chat.models import Conversation

        return Conversation.objects.values_list("conversation_type", flat=True).get(
            id=conversation_id
        )
