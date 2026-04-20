from django.contrib import admin

from apps.product.models import (
    Attribute,
    AttributeUnit,
    AttributeValue,
    Cart,
    CartItem,
    Category,
    Characteristic,
    Favourite,
    Product,
    ProductAttributeValue,
    Unit,
    Variant,
    VariantMedia,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "code", "name", "parent", "level", "is_leaf", "is_active")
    search_fields = ("code", "name")
    list_filter = ("is_leaf", "level")


@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    list_display = ("id", "unit")
    search_fields = ("unit",)
    list_filter = ("unit",)


@admin.register(AttributeUnit)
class AttributeUnitAdmin(admin.ModelAdmin):
    list_display = ("id", "unit")
    search_fields = ("unit",)
    list_filter = ("unit",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "owner", "category", "price_type", "is_active")
    list_filter = ("is_active", "price_type", "product_type")
    search_fields = ("name", "sku")


class VariantMediaInline(admin.TabularInline):
    model = VariantMedia
    extra = 1


@admin.register(Variant)
class VariantAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "product",
        "sku_variant",
        "price_override",
        "stock_quantity",
        "is_active",
    )
    list_filter = ("is_active",)
    search_fields = ("product__name", "sku_variant")

    inlines = [VariantMediaInline]


@admin.register(Attribute)
class AttributeAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "attribute_type", "is_filterable")
    list_filter = ("attribute_type", "is_filterable")
    search_fields = ("name",)


@admin.register(AttributeValue)
class AttributeValueAdmin(admin.ModelAdmin):
    list_display = ("id", "attribute__name", "value")
    search_fields = ("value", "attribute__name")


@admin.register(Characteristic)
class CharacteristicAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "value")
    search_fields = ("id", "name", "value")


@admin.register(ProductAttributeValue)
class ProductAttributeValue(admin.ModelAdmin):
    list_display = ("id", "product", "attribute", "attribute_value")


@admin.register(Favourite)
class FavouriteAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "product", "session_key")
    list_filter = ("user", "product", "session_key")
    search_fields = ("user", "product", "session_key")


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "session_key")
    list_filter = ("user", "session_key")
    search_fields = ("user", "session_key")


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("id", "cart", "product", "quantity")
    list_filter = ("cart", "product")
    search_fields = ("cart", "product")
