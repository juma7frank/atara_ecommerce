from django.shortcuts import get_object_or_404
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django_daraja.mpesa.core import MpesaClient
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
import json
from .models import MpesaTransaction
from orders.models import Order, OrderItem
from orders.models import ProductVariant


# ==============================================================================
# VIEW 1: TRIGGER M-PESA STK PUSH (LIPA NA MPESA ONLINE)
# ==============================================================================
# This endpoint is called by our React checkout form when the user submits their payment.
# It parses their phone number, calculates the total, and tells Safaricom to trigger the popup.
@api_view(["POST"])
@permission_classes([AllowAny])
def initiate_stk_push(request):
    try:
        # Load the payload from the React frontend request
        data = request.data
        raw_phone = data.get("phone")
        amount = int(float(data.get("amount")))
        cart_items = data.get("items", [])  # Expecting array of cart items from React.

        # Format Phone Number to Kenyan standard (254XXXXXXXXX)
        if raw_phone.startswith("0"):
            phone_number = "254" + raw_phone[1:]
        elif raw_phone.startswith("+"):
            phone_number = raw_phone[1:]
        else:
            phone_number = raw_phone

        # Initialize the MpesaClient wrapper from django-daraja
        cl = MpesaClient()

        # Set up transaction description details
        transaction_desc = "Atara Scrunchies Payment"

        # 2. FIX: Pull your Ngrok callback path directly from settings.py
        callback_url = settings.MPESA_CALLBACK_URL

        # Fire the STK Push Request directly to Safaricom Daraja
        response = cl.stk_push(
            phone_number, amount, "ATARA SHOP", transaction_desc, callback_url
        )

        # Safaricom returns a response code. '0' means they successfully sent the popup
        if response.response_code == "0":
            checkout_id = response.checkout_Request_id

            # 1. CREATE THE UNPAID ORDER IN YOUR DATABASE.
            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                shipping_name=data.get("full_name", "Guest Customer"),
                shipping_address=data.get("address", "N/A"),
                city=data.get("ity", "Nairobi"),
                postal_code=data.get("postal_code", "00100"),
                country="Kenya",
                total_price=amount,
                is_paid=False,
                status="PENDING",
                checkout_request_id=checkout_id,
            )

            # 2. CREATE ORDER ITEMS (Linked to ProductVariant)
            for item in cart_items:
                # Find matching variant using variantId sent from React.
                variant_id = item.get("variantId") or item.get("id")
                variant_obj = ProductVariant.objects.filter(id=variant_id).first()

                OrderItem.objects.create(
                    order=order,
                    product_variant=variant_obj,
                    price=item.get("price", 0),
                    quantity=item.get("quantity", 1),
                )

                # 3. RECORD TRANSACTION IN PAYMENTS LOG
                MpesaTransaction.objects.create(
                    phone_number=phone_number,
                    amount=amount,
                    checkout_request_id=checkout_id,
                    status="Pending",
                )

            # Store the pending transaction record in our database
            MpesaTransaction.objects.create(
                phone_number=phone_number,
                amount=amount,
                checkout_request_id=response.checkout_request_id,
                status="Pending",
            )

            return Response(
                {
                    "status": "success",
                    "message": "STK Push sent successfully! Check your phone to enter PIN.",
                    "checkout_request_id": response.checkout_request_id,
                    "checkout_request_id": checkout_id,
                    "order_id": order.id,
                },
                status=200,
            )
        else:
            print(f"❌ SAFARICOM ERROR DETAILS: {response.response_description}")
            return Response(
                {
                    "status": "failed",
                    "message": f"Safaricom rejected request: {response.response_description}",
                },
                status=400,
            )

    except Exception as e:
        return Response({"status": "error", "message": str(e)}, status=500)


# ==============================================================================
# VIEW 2: MPESA CALLBACK WEBHOOK
# ==============================================================================
# This is the endpoint Safaricom's servers call once the user acts on the PIN prompt.
# Safaricom sends their response asynchronously as a POST request with JSON data.
# We use @csrf_exempt because Safaricom doesn't carry our session cookies/CSRF tokens.
@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def mpesa_callback(request):
    # Parse the incoming JSON body payload sent by Safaricom.
    mpesa_data = request.data

    # Log it inside the terminal so you can inspect exactly what Safaricom sent us!
    print("--- MPESA CALLBACK DATA RECEIVED ---")
    print(json.dumps(mpesa_data, indent=4))

    # Extract the main result parameters from Safaricom's standard structure.
    stk_callback = mpesa_data.get("Body", {}).get("stkCallback", {})
    result_code = stk_callback.get("ResultCode")
    result_desc = stk_callback.get("ResultDesc")
    checkout_request_id = stk_callback.get("CheckoutRequestID")

    # Find the corresponding transaction record in the database.
    try:
        transaction = MpesaTransaction.objects.get(
            checkout_request_id=checkout_request_id
        )
    except MpesaTransaction.DoesNotExist:
        # If we can't find this record, we return a success code to Safaricom anyway.
        # so they don't keep hammering our server with retries.
        return JsonResponse(
            {"ResultCode": 1, "ResultDesc": "Transaction not found on our system"}
        )

    # ResultCode 0 means the payment was completely SUCCESSFUL!
    if result_code == 0:
        # Extract the metadata array where Safaricom stores Receipts, Dates, and Amounts.
        callback_metadata = stk_callback.get("CallbackMetadata", {}).get("Item", [])

        receipt_number = None
        for item in callback_metadata:
            # We look for the receipt number inside the key-value list Safaricom sent.
            if item.get("Name") == "MpesaReceiptNumber":
                receipt_number = item.get("Value")
                break

        # Update our database record to reflect complete success.
        transaction.status = "Completed"
        transaction.mpesa_receipt_number = receipt_number
        # transaction.result_description = result_desc
        transaction.save()

        # Mark your order sa paid & processing.
        Order.objects.filter(checkout_request_id=checkout_request_id).update(
            is_paid=True, status="PAID", mpesa_receipt_number=receipt_number
        )

        print(
            f"✅ Transaction {checkout_request_id} Completed! Receipt: {receipt_number}"
        )

    # Any other result code means failure (e.g., user cancelled, wrong PIN, timeout).
    else:
        transaction.status = "Failed"
        transaction.result_description = result_desc
        transaction.save()

        print(f"❌ Transaction {checkout_request_id} Failed! Reason: {result_desc}")

    # We must respond to Safaricom with this specific JSON schema to acknowledge receipt.
    return JsonResponse(
        {"ResultCode": 0, "ResultDesc": "Callback received successfully"}
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def check_requirement_status(request, checkout_request_id):
    """
    React will poll this view every few seconds using the CheckoutRequestID
    to check if Safaricom has sent the payment confirmation yet.
    """

    # Look up the transaction in the database using the unique tracking ID.
    transaction = get_object_or_404(
        MpesaTransaction, checkout_request_id=checkout_request_id
    )

    return Response(
        {
            "checkout_request_id": transaction.checkout_request_id,
            "status": transaction.status,  # Returns "Pending", "Completed", or "Failed".
            "amount": transaction.amount,
        },
        status=200,
    )
