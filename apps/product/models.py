from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.core.models import CreatedUpdatedAbstractModel


class Category(CreatedUpdatedAbstractModel):
    code = models.CharField(max_length=20, unique=True)
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="children",
    )
    level = models.PositiveSmallIntegerField()
    is_leaf = models.BooleanField(default=False)

    name = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.code} — {self.name}"


class UnitOfMeasure(models.Model):
    name = models.CharField(max_length=64)
    symbol = models.CharField(max_length=16)

    def __str__(self):
        return self.symbol


class Product(CreatedUpdatedAbstractModel):
    class ProductType(models.TextChoices):
        READY = "ready", _("Ready")  # Tayyor mahsulot
        MADE_TO_ORDER = "made_to_order", _("Made to order")  # Ishlab chiqarishga
        BOTH = "both", _("Both")  # Ikkalasi

    class PriceType(models.TextChoices):
        EXACT = "exact", _("Exact")  # Aniq narx
        RANGE = "range", _("Range")  # Narx diapazoni
        ON_REQUEST = "on_request", _("On request")  # Narx so'rov bo'yicha

    name = models.CharField(max_length=255)
    description = models.TextField()
    slug = models.SlugField(max_length=255, unique=True)
    owner = models.ForeignKey("company.Company", on_delete=models.CASCADE)
    category = models.ForeignKey("product.Category", on_delete=models.CASCADE)
    sku = models.CharField(max_length=255)
    product_type = models.CharField(
        max_length=20,
        choices=ProductType.choices,
        default=ProductType.READY,
    )
    price_type = models.CharField(
        max_length=20,
        choices=PriceType.choices,
        default=PriceType.ON_REQUEST,
    )
    price_min = models.DecimalField(
        max_digits=55, decimal_places=2, blank=True, default=0
    )
    price_max = models.DecimalField(
        max_digits=55, decimal_places=2, blank=True, default=0
    )
    is_active = models.BooleanField(default=True)
    moq = models.PositiveIntegerField()
    moq_unit = models.ForeignKey(
        "product.UnitOfMeasure", on_delete=models.SET_NULL
    )  # dona / metr / kg / rulon / set / juft ...
    lead_time_min = models.PositiveSmallIntegerField(
        blank=True, default=0
    )  # Ishlab chiqarish muddati min (kun)
    lead_time_max = models.PositiveSmallIntegerField(
        blank=True, default=0
    )  # Ishlab chiqarish muddati max (kun)


class ProductMedia(CreatedUpdatedAbstractModel):
    class ProductMediaType(models.TextChoices):
        PHOTO = "photo", "Foto"
        VIDEO = "video", "Video"

    user = models.ForeignKey("authentication.User", on_delete=models.CASCADE)
    product = models.ForeignKey("product.Product", on_delete=models.CASCADE)
    file = models.FileField(upload_to="products/files/")
    product_media_type = models.CharField(
        max_length=10, choices=ProductMediaType.choices, default=ProductMediaType.PHOTO
    )

    def __str__(self):
        return self.product.name


class ProductVariant(CreatedUpdatedAbstractModel):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="variants"
    )
    sku_variant = models.CharField(
        max_length=150,
        blank=True,
    )

    options = models.ManyToManyField(
        "product.AttributeOption",
        blank=True,
    )

    color = models.CharField(max_length=100, blank=True)
    size = models.CharField(max_length=100, blank=True)
    material = models.CharField(max_length=100, blank=True)

    price_override = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        null=True,
        blank=True,
    )
    moq_override = models.PositiveIntegerField(blank=True, default=0)
    stock_quantity = models.PositiveIntegerField(blank=True, default=0)

    image = models.FileField(upload_to="products/variants/", null=True, blank=True)

    is_active = models.BooleanField(default=True)


class AttributeOption(CreatedUpdatedAbstractModel):
    attribute = models.ForeignKey(
        "product.Attribute", on_delete=models.CASCADE, related_name="options"
    )
    key = models.CharField(max_length=255)
    value = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)


class Attribute(CreatedUpdatedAbstractModel):
    class AttributeType(models.TextChoices):
        TEXT = "text", _("Text")
        NUMBER = (
            "number",
            _("Number"),
        )
        RANGE = "range", _("Range (min–max)")
        SELECT = "select", _("Select (single)")
        MULTISELECT = "multiselect", _("Multi-select")
        BOOLEAN = (
            "boolean",
            _("Boolean"),
        )
        TEMPLATE = "template", _("Template / suggested text")

    name = models.CharField(
        max_length=200,
    )
    attribute_type = models.CharField(
        max_length=20, choices=AttributeType.choices, default=AttributeType.TEXT
    )
    unit = models.CharField(max_length=50, blank=True)

    categories = models.ManyToManyField(
        "product.Category",
        related_name="attributes",
        blank=True,
    )
    is_filterable = models.BooleanField(
        default=True,
    )
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name}"
