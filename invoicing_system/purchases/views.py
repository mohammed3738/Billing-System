from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Sum
from core.tenancy import company_required, get_company
from .models import PurchaseInvoice
from .forms import PurchaseInvoiceForm, validate_upload
from django import forms as django_forms


@company_required
def purchase_list(request):
    company = get_company(request.user)
    q         = request.GET.get('q', '').strip()
    date_from = request.GET.get('date_from', '').strip()
    date_to   = request.GET.get('date_to', '').strip()

    purchases = PurchaseInvoice.objects.filter(company=company)
    if q:
        purchases = purchases.filter(Q(vendor_name__icontains=q) | Q(invoice_number__icontains=q))
    if date_from:
        purchases = purchases.filter(purchase_date__gte=date_from)
    if date_to:
        purchases = purchases.filter(purchase_date__lte=date_to)

    return render(request, 'purchases/list.html', {
        'purchases': purchases,
        'total': purchases.aggregate(t=Sum('amount'))['t'] or 0,
        'q': q, 'date_from': date_from, 'date_to': date_to,
    })


@company_required
def purchase_create(request):
    company = get_company(request.user)
    form = PurchaseInvoiceForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        purchase = form.save(commit=False)
        purchase.company = company
        purchase.save()
        messages.success(request, f'Purchase invoice {purchase.invoice_number} saved.')
        return redirect('purchases:list')
    return render(request, 'purchases/form.html', {'form': form, 'title': 'Add Purchase Invoice'})


@company_required
def purchase_edit(request, pk):
    company = get_company(request.user)
    purchase = get_object_or_404(PurchaseInvoice, pk=pk, company=company)
    form = PurchaseInvoiceForm(request.POST or None, request.FILES or None, instance=purchase)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Purchase invoice updated.')
        return redirect('purchases:list')
    return render(request, 'purchases/form.html', {
        'form': form, 'title': f'Edit {purchase.invoice_number}', 'purchase': purchase,
    })


@company_required
def purchase_delete(request, pk):
    company = get_company(request.user)
    purchase = get_object_or_404(PurchaseInvoice, pk=pk, company=company)
    if request.method == 'POST':
        purchase.delete()
        messages.success(request, 'Purchase invoice deleted.')
    return redirect('purchases:list')


@company_required
def purchase_scan(request):
    """Read an uploaded invoice and return the fields found, for the form to prefill."""
    upload = request.FILES.get('attachment')
    if not upload:
        return JsonResponse({'error': 'No file received.'}, status=400)
    try:
        validate_upload(upload)
    except django_forms.ValidationError as e:
        return JsonResponse({'error': e.messages[0]}, status=400)

    from .extract import read_invoice  # imported here so the list page never pays for OCR
    try:
        fields = read_invoice(upload.read(), upload.name)
    except Exception as e:
        return JsonResponse({'error': f'Could not read this file: {e}'}, status=200)
    return JsonResponse({'fields': fields})
