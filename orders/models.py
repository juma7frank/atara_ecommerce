from django.db import models
from django.contrib.auth import get_user_model
from products.models import ProductVariant

# Create your models here.

# Fetch our active custom User model.
User = get_user_model()


class Order(models.Model):
    """This table tracks the overarching order invoice details."""

    # Status choices to track where the package is in the fulfillment pipeline.
    STATUS_CHOICES = [
        ("PENDING", "Pending Payment"),
        ("PAID", "Paid / Processing"),
        ("SHIPPED", "Shipped"),
        ("DELIVERED", "Delivered"),
        ("CANCELLED", "Canceled"),
    ]

    # Link the order to a user. SET_NULL means if a user deletes their account, we keep the order record for bookkeeping.
    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders"
    )
    # Ship details captured explicitly at the exact moment of checkout.
    shipping_name = models.CharField(max_length=255)
    shipping_address = models.TextField()
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default="Kenya")

    # Financial metrics.
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_paid = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING")

    # Timestamps.
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Link M-Pesa Payments to Order
    chekout_request_id = models.CharField(
        max_length=255, unique=True, null=True, blank=True
    )
    mpesa_receipt_number = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        """Return the string representaion of the order."""
        return f"Order #{self.id} by {self.shipping_name}"


class OrderItem(models.Model):
    """This table records each separate item variation included within a specific order."""

    # Link back to the main parent order container.
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")

    # Link to the specific product variant bought (e.g., Pink Satin Scrunchie).
    # SET_NULL keeps our sales metrics intact even if a product variant is deleted from the store later.
    product_variant = models.ForeignKey(
        ProductVariant, on_delete=models.SET_NULL, null=True
    )

    # Store the purchase price at the moment of checkout (in case prices change in the future).
    price = models.DecimalField(max_digits=6, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        """Return the string representation of the Order Item."""
        return f"{self.quantity}x Variant ID {self.product_variant_id} for Order #{self.order.id}"
