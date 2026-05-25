from django.db.models.signals import post_save
from django.dispatch import receiver

from apps.authentication.models import User
from apps.chat.models import Conversation, Message
from apps.company.models import Company, CompanyMember
from apps.notification.api.v1.repositories.notifications import NotificationRepository
from apps.notification.models import Notification
from apps.order.models import Order
from apps.product.models import Product


@receiver(post_save, sender=Product)
def product_created_notification(sender, instance, created, **kwargs):
    if created and instance.owner:
        for member in instance.owner.members.all():
            NotificationRepository().create_notification(
                user=member.user,
                title="Product Created",
                message=f"Product {instance.name} has been successfully created.",
                notification_type=Notification.NotificationType.PRODUCT,
            )


@receiver(post_save, sender=Order)
def order_created_notification(sender, instance, created, **kwargs):
    if created:
        for member in instance.company.members.select_related("user"):
            NotificationRepository().create_notification(
                user=member.user,
                title="New Order",
                message=f"New order #{instance.id} has been placed.",
                notification_type=Notification.NotificationType.ORDER,
            )


@receiver(post_save, sender=Message)
def message_sent_notification(sender, instance, created, **kwargs):
    if created and not instance.system_message:
        conversation = instance.conversation
        if conversation.buyer and conversation.seller:
            recipient = (
                conversation.seller
                if instance.sender == conversation.buyer
                else conversation.buyer
            )
            NotificationRepository().create_notification(
                user=recipient,
                title="New Message",
                message=f"You have a new message in conversation #{conversation.id}.",
                notification_type=Notification.NotificationType.CHAT,
            )


@receiver(post_save, sender=Conversation)
def conversation_created_notification(sender, instance, created, **kwargs):
    if created:
        seller = instance.seller
        if not seller and instance.product_variant:
            first_member = (
                instance.product_variant.product.owner.members
                .select_related("user")
                .first()
            )
            if first_member:
                seller = first_member.user
        if seller and instance.buyer:
            NotificationRepository().create_notification(
                user=seller,
                title="New Conversation",
                message=f"Buyer {instance.buyer.full_name} started a conversation with you.",
                notification_type=Notification.NotificationType.CHAT,
            )


@receiver(post_save, sender=Company)
def company_created_notification(sender, instance, created, **kwargs):
    if created:
        moderators = User.objects.filter(
            role__in=[User.Roles.MODERATOR, User.Roles.ADMIN, User.Roles.SUPER_ADMIN]
        )
        for moderator in moderators:
            NotificationRepository().create_notification(
                user=moderator,
                title="New Company Registration",
                message=f"A new company '{instance.name}' has been registered and is pending review.",
                notification_type=Notification.NotificationType.COMPANY,
            )


@receiver(post_save, sender=CompanyMember)
def company_member_added_notification(sender, instance, created, **kwargs):
    if created:
        NotificationRepository().create_notification(
            user=instance.user,
            title="Welcome to Company",
            message=f"You have been added as a member of '{instance.company.name}'.",
            notification_type=Notification.NotificationType.COMPANY,
        )
