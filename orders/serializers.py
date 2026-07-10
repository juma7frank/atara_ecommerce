from rest_framework import serializers
from .models import Order, OrderItem
from products.serializers import ProductVariantSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    """This serializer formats individual ordered items for receipt screens."""

    # Include the full breakdown of the scrunchie design details.
    product_variant = ProductVariantSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = ["id", "product_variant", "price", "quantity"]


class OrderDetailedSerializer(serializers.ModelSerializer):
    """This serializer displays complete order records with all nested lines included."""

    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "shipping_name",
            "shipping_address",
            "city",
            "postal_code",
            "country",
            "total_price",
            "is_paid",
            "status",
            "items",
            "created_at",
        ]


class CartItemInputSerializer(serializers.Serializer):
    """This utility serializer structures how React must pass cart details to our backend view."""

    variant_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)
