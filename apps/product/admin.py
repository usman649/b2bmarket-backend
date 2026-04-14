from django.contrib import admin

from apps.product.models import (
    Attribute,
    AttributeOption,
    Category,
    Product,
    ProductVariant,
    ProductVariantMedia,
    UnitOfMeasure, Cart, Favourite, CartItem,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "code", "name", "parent", "level", "is_leaf", "is_active")
    search_fields = ("code", "name")
    list_filter = ("is_leaf", "level")


@admin.register(UnitOfMeasure)
class UnitOfMeasureAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "symbol")
    search_fields = ("name", "symbol")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "owner", "category", "price_type", "is_active")
    list_filter = ("is_active", "price_type", "product_type")
    search_fields = ("name", "slug", "sku")
    prepopulated_fields = {"slug": ("name",)}


class ProductVariantMediaInline(admin.TabularInline):
    model = ProductVariantMedia
    extra = 1


@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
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

    inlines = [ProductVariantMediaInline]


@admin.register(Attribute)
class AttributeAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "attribute_type", "is_filterable", "is_active")
    list_filter = ("attribute_type", "is_filterable", "is_active")
    search_fields = ("name",)
    filter_horizontal = ("categories",)


@admin.register(AttributeOption)
class AttributeOptionAdmin(admin.ModelAdmin):
    list_display = ("id", "attribute", "value", "is_active")
    list_filter = ("is_active",)
    search_fields = ("key", "value", "attribute__name")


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