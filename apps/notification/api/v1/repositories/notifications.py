from apps.notification.models import Notification


class NotificationRepository:
    def get_user_notifications(self, user):
        return Notification.objects.filter(user=user).order_by("-created_at")

    def get_unread_count(self, user):
        return Notification.objects.filter(user=user, is_read=False).count()

    def mark_as_read(self, user, notification_id):
        return Notification.objects.filter(user=user, id=notification_id).update(is_read=True)

    def mark_all_as_read(self, user):
        return Notification.objects.filter(user=user, is_read=False).update(is_read=True)

    def create_notification(self, user, title, message, notification_type=Notification.NotificationType.OTHER):
        return Notification.objects.create(
            user=user,
            title=title,
            message=message,
            notification_type=notification_type,
        )
