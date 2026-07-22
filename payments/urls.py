from django.urls import path
from .views import initiate_stk_push, mpesa_callback, check_requirement_status

urlpatterns = [
    # Route for React to trigger the STK Push prompt: e.g., POST /api/payments/initiate/
    path("initiate/", initiate_stk_push, name="initiate-stk-push"),
    # Webhook Route for Safaricom to ping: e.g., POST /api/payments/mpesa-callback/
    path("mpesa_callback/", mpesa_callback, name="mpesa_callback"),
    # Handle status checks:
    path("status/<str:checkout_request_id>/", check_requirement_status, name="check-payment-status")
]
