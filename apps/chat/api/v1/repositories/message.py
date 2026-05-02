from apps.chat.models import Message, MessageFile


class MessageRepository:
    def get_messages(self, conversation_id):
        return (
            Message.objects.filter(conversation_id=conversation_id)
            .select_related("sender")
            .prefetch_related("files")
            .order_by("created_at")
        )

    def mark_as_read(self, conversation_id, user):
        Message.objects.filter(
            conversation_id=conversation_id,
            is_read=False,
        ).exclude(sender=user).update(is_read=True)

    def upload_files(self, conversation, user, files):
        objs = [
            MessageFile(conversation=conversation, uploaded_by=user, file=f)
            for f in files
        ]
        return MessageFile.objects.bulk_create(objs)
