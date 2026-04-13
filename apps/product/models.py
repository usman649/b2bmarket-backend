import time

from django.db import models
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

from apps.core.models import CreatedUpdatedAbstractModel


class Category(CreatedUpdatedAbstractModel):
    image = models.FileField(upload_to="categories/files/", null=True)
    code = models.CharField(max_length=255, unique=True)
    slug = models.SlugField(max_length=255, unique=True)
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="children",
    )
    level = models.PositiveSmallIntegerField()
    is_leaf = models.BooleanField(default=False)

    name = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def save(self, *args, **kwargs):
        ms = int(time.time())
        self.slug = f"{slugify(self.name)}-{ms}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.code} — {self.name}"

    def get_breadcrumbs(self):
        breadcrumbs = []
        current = self

        while current:
            breadcrumbs.append(current)
            current = current.parent

        return list(reversed(breadcrumbs))


class UnitOfMeasure(models.Model):
    name = models.CharField(max_length=64)
    symbol = models.CharField(max_length=16)

    class Meta:
        verbose_name = "Unit of measure"
        verbose_name_plural = "Unit of measures"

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
    owner = models.ForeignKey(
        "company.Company", on_delete=models.CASCADE, related_name="owner_products"
    )
    category = models.ForeignKey(
        "product.Category", on_delete=models.CASCADE, related_name="category_products"
    )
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
        "product.UnitOfMeasure",
        on_delete=models.SET_NULL,
        null=True,
        related_name="moq_unit_products",
    )  # dona / metr / kg / rulon / set / juft ...
    lead_time_min = models.PositiveSmallIntegerField(
        blank=True, default=0
    )  # Ishlab chiqarish muddati min (kun)
    lead_time_max = models.PositiveSmallIntegerField(
        blank=True, default=0
    )  # Ishlab chiqarish muddati max (kun)

    class Meta:
        verbose_name = "Product"
        verbose_name_plural = "Products"

    def save(self, *args, **kwargs):
        ms = int(time.time())
        self.slug = f"{slugify(self.name)}-{ms}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ProductVariantMedia(CreatedUpdatedAbstractModel):
    class ProductMediaType(models.TextChoices):
        PHOTO = "photo", _("Photo")
        VIDEO = "video", _("Video")

    user = models.ForeignKey(
        "authentication.User",
        on_delete=models.CASCADE,
        related_name="user_product_variant_medias",
    )
    product_variant = models.ForeignKey(
        "product.ProductVariant",
        on_delete=models.CASCADE,
        related_name="product_variant_medias",
    )
    file = models.FileField(upload_to="products/files/")
    product_media_type = models.CharField(
        max_length=10, choices=ProductMediaType.choices, default=ProductMediaType.PHOTO
    )

    class Meta:
        verbose_name = "Product variant media"
        verbose_name_plural = "Product variant medias"

    def __str__(self):
        return f"{self.user} - {self.product_variant.product.name} - {self.file}"


class ProductVariant(CreatedUpdatedAbstractModel):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="product_variants"
    )
    sku_variant = models.CharField(
        max_length=150,
        blank=True,
    )

    options = models.ManyToManyField(
        "product.AttributeOption", blank=True, related_name="options_product_variants"
    )

    slug = models.SlugField(max_length=255, unique=True)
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

    class Meta:
        verbose_name = "Product variant"
        verbose_name_plural = "Product variants"

    def save(self, *args, **kwargs):
        ms = int(time.time())
        self.slug = f"{slugify(self.product.name)}-{ms}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product.name} - {self.color} - {self.size} - {self.material}"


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

    name = models.CharField(
        max_length=200,
    )
    attribute_type = models.CharField(
        max_length=20, choices=AttributeType.choices, default=AttributeType.TEXT
    )
    unit = models.ForeignKey(
        "product.UnitOfMeasure", on_delete=models.SET_NULL, null=True
    )

    categories = models.ManyToManyField(
        "product.Category",
        related_name="attributes",
        blank=True,
    )
    is_filterable = models.BooleanField(
        default=True,
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Attribute"
        verbose_name_plural = "Attributes"

    def __str__(self):
        return f"{self.categories} - {self.name}"


class AttributeOption(CreatedUpdatedAbstractModel):
    attribute = models.ForeignKey(
        "product.Attribute", on_delete=models.CASCADE, related_name="attribute_options"
    )
    value = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Attribute option"
        verbose_name_plural = "Attribute options"

    def __str__(self):
        return f"{self.attribute} - {self.value}"

class Favourite(CreatedUpdatedAbstractModel):
    user = models.ForeignKey(
        "authentication.User",
        on_delete=models.CASCADE,
        related_name="favourite_user",
        blank=True,
        null=True,
    )
    product = models.ForeignKey(
        "Product",
        on_delete=models.CASCADE,
        related_name="favourite_product",
    )
    session_key = models.CharField(
        max_length=255,
        blank=True,
        null=True,
    )

    def __str__(self):
        if self.user:
            return f"{self.user} - {self.product}"
        return f"Guest({self.session_key}) - {self.product}"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "product"],
                condition=models.Q(user__isnull=False),
                name="unique_user_product",
            ),
            models.UniqueConstraint(
                fields=["session_key", "product"],
                condition=models.Q(session_key__isnull=False),
                name="unique_session_product",
            ),
        ]
        ordering = ("-created_at",)


class Cart(CreatedUpdatedAbstractModel):
    user = models.ForeignKey(
        "authentication.User",
        on_delete=models.CASCADE,
        related_name="cart_user",
        blank=True,
        null=True,
    )
    session_key = models.CharField(
        max_length=255,
        blank=True,
        null=True,
    )

    def __str__(self):
        if self.user:
            return f"{self.user}"
        return f"Guest({self.session_key})"


class CartItem(CreatedUpdatedAbstractModel):
    cart = models.ForeignKey('Cart', on_delete=models.CASCADE)
    product = models.ForeignKey(
        "Product",
        on_delete=models.CASCADE,
        related_name="cart_product",
        blank=True,
        null=True,
    )
    quantity = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.cart} - {self.product} - {self.quantity}"
