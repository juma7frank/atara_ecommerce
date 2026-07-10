from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db import transaction
from products.models import ProductVariant
from .models import Order, OrderItem
from .serializers import CartItemInputSerializer, OrderDetailedSerializer


# Create your views here.
class CheckoutAPIView(APIView):
    """This view handles processing and placing fresh customer orders."""

    # Protects this endpoint—only logged-in users with a token can checkout.
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        # Extract shipping metadata and our list of cart items.
        shipping_name = request.data.get("shipping_name")
        shipping_address = request.data.get("shipping_address")
        city = request.data.get("city")
        postal_code = request.data.get("postal_code")
        country = request.data.get("country", "Kenya")
        cart_items_data = request.data.get("items", [])

        # Validate that basic shipping data was provided.
        if not shipping_name or not shipping_address or not cart_items_data:
            return Response(
                {"error": "Missing shipping details or cart items"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Validate incoming cart inputs using our input utility serializer.
        cart_serializer = CartItemInputSerializer(data=cart_items_data, many=True)
        if not cart_serializer.is_valid():
            return Response(cart_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        # Create a clean base Order record shell (pricing will be accumulated next).
        order = Order.objects.create(
            user=request.user,
            shipping_name=shipping_name,
            shipping_address=shipping_address,
            city=city,
            postal_code=postal_code,
            country=country,
            total_price=0.00,  # A placeholder, that's to be updated dynamically.
        )

        running_total = 0
        items_to_create = []

        # Loop through the cart items to inspect inventory availability and compute prices.
        for item in cart_serializer.validated_data:
            v_id = item["variant_id"]
            qty = item["quantity"]

            try:
                # Select the exact variant and lock the database row momentarily for evaluation.
                variant = ProductVariant.objects.select_for_update().get(id=v_id)
            except ProductVariant.DoesNotExist:
                return Response(
                    {"error": f"Product variant ID {v_id} does not exist."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Enforce stock verification rules.
            if variant.stock < qty:
                return Response(
                    {
                        "error": f"Insufficient stock for {variant.product.name} ({variant.color}). Only {variant.stock} left."
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Deduct inventory quantities immediately.
            variant.stock -= qty
            variant.save()

            # Calculate price using parent product price matrix fields.
            item_price = variant.product.base_price
            running_total += item_price * qty

            # Append memory item rows for bulk insertion.
            items_to_create.append(
                OrderItem(
                    order=order, product_variant=variant, price=item_price, quantity=qty
                )
            )

            # Bulk write item records and save computed final financials.
            OrderItem.objects.bulk_create(items_to_create)
            order.total_price = running_total
            order.save()

            # Format order details and pass a confirmation back to React.
            response_serializer = OrderDetailedSerializer(order)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class OrderHistoryAPIView(APIView):
    # Protect this endpoint—only logged-in users can view their order history
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """Fetch all orders belonging strictly to the currently logged-in user."""
        # We use select_related and prefetch_related to load all nested product data efficiently in one go.
        user_orders = (
            Order.objects.filter(user=request.user)
            .order_by("-created_at")
            .prefetch_related("items__product_variant__products")
        )

        # Pass the user's orders through our detailed translator serializer
        # many=True lets Django know it's a list of multiple orders, not just a single invoice
        serializer = OrderDetailedSerializer(user_orders, many=True)

        # Return the clean list data back to React with an HTTP 200 OK status
        return Response(serializer.data, status=status.HTTP_200_OK)
