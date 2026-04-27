from django.contrib import admin

from apps.order.models import Order, RFQOrderAttribute


class RFQOrderAttributeInline(admin.TabularInline):
    model = RFQOrderAttribute
    extra = 0
    fields = ("attribute", "value_option")
    autocomplete_fields = ["attribute", "value_option"]


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    inlines = [RFQOrderAttributeInline]

    list_display = ("id", "buyer", "order_type", "status", "quantity", "created_at")
    list_filter = ("order_type", "status", "created_at")
    search_fields = ("id", "buyer__username", "buyer__email")
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (
            "General Information",
            {
                "fields": (
                    "buyer",
                    "order_type",
                    "status",
                    "quantity",
                    "product_variant",
                )
            },
        ),
        (
            "RFQ Details",
            {
                "fields": ("category", "description"),
                "classes": ("collapse",),
            },
        ),
        (
            "Financials & Dates",
            {
                "fields": (
                    "price_unit",
                    "price_min",
                    "price_max",
                    "deadline",
                    "created_at",
                    "updated_at",
                ),
                "classes": ("collapse",),
            },
        ),
    )

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("buyer", "product_variant", "category")
        )
