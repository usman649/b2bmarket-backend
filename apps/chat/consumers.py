import json
from urllib.parse import parse_qs

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.core.files.base import ContentFile

from apps.chat.models import Conversation, File, Message


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.conversation_id = self.scope["url_route"]["kwargs"]["conversation_id"]
        self.room_group_name = f"conversation_{self.conversation_id}"

        self.user = await self.get_user_from_token()
        if self.user is None:
            await self.close()
            return

        is_participant = await self.is_conversation_participant()
        if not is_participant:
            await self.close()
            return

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        content = text_data_json.get("content", "")
        files_data = text_data_json.get("files", [])

        message = await self.create_message(content)
        files = await self.create_files(message, files_data) if files_data else []

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "id": message.id,
                "sender": self.user.id,
                "message": content,
                "files": files,
                "created_at": message.created_at.isoformat(),
            },
        )

    async def chat_message(self, event):
        await self.send(
            text_data=json.dumps(
                {
                    "id": event["id"],
                    "sender": event["sender"],
                    "message": event["message"],
                    "files": event["files"],
                    "created_at": event["created_at"],
                }
            )
        )

    @database_sync_to_async
    def get_user_from_token(self):
        from rest_framework_simplejwt.tokens import AccessToken

        from apps.authentication.models import User

        query_string = self.scope.get("query_string", b"").decode()
        token_list = parse_qs(query_string).get("token", [])
        if not token_list:
            return None
        try:
            user_id = AccessToken(token_list[0])["user_id"]
            return User.objects.get(id=user_id)
        except Exception:
            return None

    @database_sync_to_async
    def is_conversation_participant(self):
        return (
            Conversation.objects.filter(
                id=self.conversation_id,
            )
            .filter(buyer_id=self.user.id)
            .exists()
            or Conversation.objects.filter(
                id=self.conversation_id,
                seller_id=self.user.id,
            ).exists()
        )

    @database_sync_to_async
    def create_message(self, content):
        return Message.objects.create(
            conversation_id=self.conversation_id,
            sender=self.user,
            message=content,
        )

    @database_sync_to_async
    def create_files(self, message, files_data):
        import base64

        objects = [
            File(
                message=message,
                conversation_id=self.conversation_id,
                sender=self.user,
                file=ContentFile(base64.b64decode(f["data"]), name=f["name"]),
            )
            for f in files_data
        ]
        created = File.objects.bulk_create(objects)
        return [{"id": f.id, "file": f.file.url} for f in created]
