from django.db import models

# ==============================================================================
# MPESA TRANSACTION MODEL
# ==============================================================================
# This model stores the record of every M-Pesa transaction attempt.
# When Safaricom pings our webhook, we update this record with the result.
class MpesaTransaction(models.Model):
    # Unique M-Pesa code (e.g., QGR34RT67Y) sent by Safaricom upon success.
    # We set blank=True because we won't have this code until the user enters their PIN.
    mpesa_receipt_number = models.CharField(max_length=50, unique=True, null=True, blank=True)

    # The phone number that initiated the payment (formatted as 2547XXXXXXXX).
    phone_number = models.CharField(max_length=15)

    # The amount charged for the transaction.
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    # Safaricom's internal tracking ID for this specific STK push.
    # We use this to match the incoming callback response back to this database record.
    checkout_request_id = models.CharField(max_length=100, unique=True)

    # Status tracking: Sent, Completed, or Failed.
    status = models.CharField(max_length=20, default="Pending", choices=[("Pending", "Pending"), ("Completed", "Completed"), ("Failed", "Failed")])

    # Technical error message or response code details if the transaction fails.
    result_description = models.TextField(null=True, blank=True)

    # Automatic Timestamps.
    created_at = models.DateTimeField(auto_now_add=True)
    updtated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Return the string representation of the MpesaTransaction model."""
        return f"{self.phone_number} - Ksh {self.amount} ({self.status})"
