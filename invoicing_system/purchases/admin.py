from django.contrib import admin
from .models import PurchaseInvoice


@admin.register(PurchaseInvoice)
class PurchaseInvoiceAdmin(admin.ModelAdmin):
    list_display = ('invoice_number', 'vendor_name', 'purchase_date', 'amount', 'company')
    list_filter = ('company', 'purchase_date')
    search_fields = ('invoice_number', 'vendor_name')
