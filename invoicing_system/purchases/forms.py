from django import forms
from .models import PurchaseInvoice

ALLOWED_EXTENSIONS = ('.pdf', '.jpg', '.jpeg', '.png', '.webp')
MAX_UPLOAD_MB = 10


def validate_upload(f):
    """Guard the upload: a purchase invoice is a PDF or a picture of one, and not huge."""
    if not f.name.lower().endswith(ALLOWED_EXTENSIONS):
        raise forms.ValidationError('Attach a PDF or an image (jpg, png, webp).')
    if f.size > MAX_UPLOAD_MB * 1024 * 1024:
        raise forms.ValidationError(f'File is larger than {MAX_UPLOAD_MB} MB.')
    return f


class PurchaseInvoiceForm(forms.ModelForm):
    class Meta:
        model = PurchaseInvoice
        fields = ['purchase_date', 'invoice_number', 'vendor_name', 'amount', 'attachment', 'notes']
        widgets = {
            'purchase_date':  forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'invoice_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Vendor’s invoice no.'}),
            'vendor_name':    forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Supplier name'}),
            'amount':         forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'attachment':     forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.pdf,image/*'}),
            'notes':          forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Optional'}),
        }

    def clean_attachment(self):
        f = self.cleaned_data.get('attachment')
        # Only a freshly uploaded file has size; an untouched existing one passes through.
        return validate_upload(f) if f and hasattr(f, 'size') else f
