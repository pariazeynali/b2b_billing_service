from django.contrib import admin
from .models import Seller, PhoneNumber, CreditRequest, LedgerEntry, BillingTransaction

admin.site.register(Seller)
admin.site.register(PhoneNumber)
admin.site.register(CreditRequest)
admin.site.register(LedgerEntry)
admin.site.register(BillingTransaction)
