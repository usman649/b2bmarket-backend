from apps.chat.models import Conversation
from apps.company.models import CompanyMember


class ConversationRepository:
    def get_or_create_product_conversation(self, buyer, variant):
        return Conversation.objects.get_or_create(
            conversation_type=Conversation.ConversationType.PRODUCT,
            buyer=buyer,
            variant=variant,
        )

    def get_or_create_order_conversation(self, order):
        return Conversation.objects.get_or_create(
            conversation_type=Conversation.ConversationType.ORDER,
            order=order,
        )

    def get_user_conversations(self, user):
        company_ids = CompanyMember.objects.filter(user=user).values_list(
            "company_id", flat=True
        )

        buyer_product = Conversation.objects.filter(
            conversation_type=Conversation.ConversationType.PRODUCT,
            buyer=user,
        )
        buyer_order = Conversation.objects.filter(
            conversation_type=Conversation.ConversationType.ORDER,
            order__buyer=user,
        )
        seller_product = Conversation.objects.filter(
            conversation_type=Conversation.ConversationType.PRODUCT,
            variant__product__owner_id__in=company_ids,
        )
        seller_order = Conversation.objects.filter(
            conversation_type=Conversation.ConversationType.ORDER,
            order__product_variant__product__owner_id__in=company_ids,
        )

        return (
            (buyer_product | buyer_order | seller_product | seller_order)
            .distinct()
            .select_related("buyer", "variant__product", "order")
            .prefetch_related("messages")
            .order_by("-updated_at")
        )

    def get_conversation_by_id(self, conversation_id):
        return (
            Conversation.objects.select_related(
                "buyer",
                "variant__product__owner",
                "order__buyer",
                "order__product_variant__product__owner",
            )
            .filter(id=conversation_id)
            .first()
        )
