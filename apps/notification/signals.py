from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.product.models import Product
from apps.notification.api.v1.repositories.notifications import NotificationRepository
from apps.notification.models import Notification

@receiver(post_save, sender=Product)
def product_created_notification(sender, instance, created, **kwargs):
    if created and instance.owner:
        for member in instance.owner.members.all():
            NotificationRepository().create_notification(
                user=member.user,
                title="Product Created",
                message=f"Product {instance.name} has been successfully created.",
                notification_type=Notification.NotificationType.PRODUCT
            )
