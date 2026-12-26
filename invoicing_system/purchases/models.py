from django.db import models
import os


class PurchaseInvoice(models.Model):
    """A purchase invoice received from a vendor, with the original file attached."""
    company        = models.ForeignKey(
        'superadmin.Company', on_delete=models.CASCADE, related_name='purchase_invoices'
    )
    purchase_date  = models.DateField()
    invoice_number = models.CharField(max_length=100)
    vendor_name    = models.CharField(max_length=200)
    amount         = models.DecimalField(max_digits=14, decimal_places=2)
    attachment     = models.FileField(upload_to='purchase_invoices/', blank=True, null=True)
    notes          = models.CharField(max_length=300, blank=True)
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-purchase_date', '-id']

    def __str__(self):
        return f"{self.invoice_number} — {self.vendor_name}"

    @property
    def filename(self):
        return os.path.basename(self.attachment.name) if self.attachment else None
