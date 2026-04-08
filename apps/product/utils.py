from django.db import transaction
from apps.product.models import (
    Favourite,
    Cart
)


def get_session_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


@transaction.atomic
def merge_session_to_db(user,request):
    if not request.session.session_key:
        return
    session_favourite = Favourite.objects.filter(
        session_key=request.session.session_key
    )

    existing_id = set(
        Favourite.objects.filter(user=user)
        .values_list('product_id', flat=True)
    )
    session_favourite.filter(
        product_id__in=existing_id
    ).delete()
    session_favourite.update(
        user = user,
        session_key = None
    )


@transaction.atomic
def merge_session_to_db_cart(user,request):
    if not request.session.session_key:
        return
    session_cart = Cart.objects.filter(
        session_key=request.session.session_key
    )

    existing_id = set(
        Cart.objects.filter(user=user)
        .values_list('product_id', flat=True)
    )
    session_cart.filter(
        product_id__in=existing_id
    ).delete()
    session_cart.update(
        user = user,
        session_key = None
    )


