import uuid
from django.db import models
from django.db.models import CheckConstraint, Q
from django.core.validators import MinValueValidator
from decimal import Decimal

class Seller(models.Model):
    name = models.CharField(max_length=255)
    balance = models.DecimalField(
        max_digits=18, decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
    )

    class Meta:
        constraints = [
            CheckConstraint(check=Q(balance__gte=0), name="seller_balance_non_negative"),
        ]

    def __str__(self):
        return f"{self.id} - {self.name}"


class PhoneNumber(models.Model):
    number = models.CharField(max_length=20, unique=True)
    credit = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            CheckConstraint(
                check=Q(credit__gte=0),
                name="phone_credit_non_negative",
            ),
        ]
    


class CreditRequest(models.Model):
    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    seller = models.ForeignKey(Seller, on_delete=models.CASCADE, related_name='credit_requests')
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    applied = models.BooleanField(default=False)

    def __str__(self):
        return f"CR#{self.id} seller={self.seller_id} amount={self.amount} status={self.status}"
    

class BillingTransaction(models.Model):
    seller = models.ForeignKey(Seller, on_delete=models.CASCADE, related_name='Billings')
    phone_number = models.ForeignKey(PhoneNumber, on_delete=models.PROTECT, related_name='Billings')
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"Billing#{self.id} seller={self.seller_id} phone={self.phone_number} amount={self.amount}"

    


class LedgerEntry(models.Model):
    TYPE_CREDIT = 'credit'
    TYPE_DEBIT = 'debit'
    TYPE_CHOICES = [
        (TYPE_CREDIT, 'Credit'),
        (TYPE_DEBIT, 'Debit'),
    ]

    seller = models.ForeignKey(Seller, on_delete=models.CASCADE, related_name='ledger_entries')
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    entry_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    credit_request = models.ForeignKey(
        CreditRequest, null=True, blank=True, on_delete=models.SET_NULL, related_name='ledger_entries'
    )
    billing = models.ForeignKey(
        'BillingTransaction', null=True, blank=True, on_delete=models.SET_NULL, related_name='ledger_entries'
    )

    def __str__(self):
        return f"{self.entry_type} {self.amount} for seller {self.seller_id}"
    



