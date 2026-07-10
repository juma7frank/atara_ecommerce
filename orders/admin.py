from django.contrib import admin
from .models import Order, OrderItem

# Register your models here.


class OrderItemInLine(admin.TabularInline):
    """Allows us to view and edit individual order items inside the main Order view."""

    model = OrderItem
    extra = 0  # Don't show empty placeholder rows by default.
    readonly_fields = ["product_variant", "price", "quantity"]


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    # Columns to show in the list view table.
    list_display = [
        "id",
        "shipping_name",
        "total_price",
        "is_paid",
        "status",
        "created_at",
    ]
    # Add a sidebar filter on the right to quickly sort by status or payment confirmation.
    list_filter = ["status", "is_paid", "created_at"]
    # Add a search bar targeting customer names.
    search_fields = ["shipping_name", "user__email"]
    # Embed the items inside the order page.
    inlines = [OrderItemInLine]
