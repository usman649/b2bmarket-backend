from django.db import transaction
from apps.product.models import (
    Favourite,
    Cart
)


@transaction.atomic
def merge_session_to_db(user,request):
    if not request.COOKIES.get('sessionid'):
        return
    session_favourite = Favourite.objects.filter(
        session_key=request.COOKIES.get('sessionid')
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
    if not  request.COOKIES.get('sessionid'):
        return
    session_cart = Cart.objects.filter(
        session_key=request.COOKIES.get('sessionid')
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


