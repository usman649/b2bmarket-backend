def can_access_conversation(user, conversation):
    from apps.chat.models import Conversation
    from apps.company.models import CompanyMember

    if conversation.conversation_type == Conversation.ConversationType.PRODUCT:
        if conversation.buyer_id == user.id:
            return True
        return CompanyMember.objects.filter(
            user=user, company=conversation.variant.product.owner
        ).exists()

    if conversation.conversation_type == Conversation.ConversationType.ORDER:
        if conversation.order.buyer_id == user.id:
            return True
        return CompanyMember.objects.filter(
            user=user, company=conversation.order.product_variant.product.owner
        ).exists()

    return False
