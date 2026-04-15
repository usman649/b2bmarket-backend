from django.db.models.signals import pre_delete
from django.dispatch import receiver

from apps.product.models import ProductVariant


@receiver(pre_delete, sender=ProductVariant)
def delete_variant_options(sender, instance, **kwargs):
    instance.options.all().delete()
