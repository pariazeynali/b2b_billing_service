from decimal import Decimal
from django.db import transaction
from rest_framework.exceptions import ValidationError
from django.utils import timezone
from django.db.models import F
from .models import PhoneNumber, Seller, CreditRequest, LedgerEntry, BillingTransaction

def apply_credit_request(credit_request_id: int):

    with transaction.atomic():
        cr = CreditRequest.objects.select_for_update().select_related('seller').get(id=credit_request_id)

        if cr.applied or cr.status != CreditRequest.STATUS_APPROVED:
            return cr

        seller = cr.seller

        Seller.objects.filter(id=seller.id).update(
            balance=F('balance') + cr.amount
        )

        LedgerEntry.objects.create(
            seller=seller,
            amount=cr.amount,
            entry_type=LedgerEntry.TYPE_CREDIT,
            credit_request=cr,
        )

        cr.applied = True
        cr.processed_at = timezone.now()
        cr.save(update_fields=['applied', 'processed_at'])

    return cr


def perform_billing(*, seller: Seller, phone_number: PhoneNumber, amount: Decimal):
    with transaction.atomic():
        seller_locked = Seller.objects.select_for_update().get(id=seller.id)
        phone_locked = PhoneNumber.objects.select_for_update().get(id=phone_number.id)

        if seller_locked.balance < amount:
            raise ValidationError("Insufficient balance")

        Seller.objects.filter(id=seller_locked.id).update(
            balance=F('balance') - amount
        )

        billing = BillingTransaction.objects.create(
            seller=seller_locked,
            phone_number=phone_number,
            amount=amount
        )

        PhoneNumber.objects.filter(id=phone_locked.id).update(
            credit=F('credit') + amount
        )

        LedgerEntry.objects.create(
            seller=seller_locked,
            amount=amount,
            entry_type=LedgerEntry.TYPE_DEBIT,
            billing=billing,
        )

        return billing

