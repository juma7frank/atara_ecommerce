from django.urls import path
from .views import CheckoutAPIView, OrderHistoryAPIView

urlpatterns = [
    # Route for executing order transactions: /api/orders/checkout/.
    path("checkout/", CheckoutAPIView.as_view(), name="order-checkout"),
    # Route for viewing a user's previous purchases: /api/orders/history.
    path("history/", OrderHistoryAPIView.as_view(), name="order-history"),
]
