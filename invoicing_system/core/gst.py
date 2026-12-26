from collections import OrderedDict
from decimal import Decimal


def hsn_summary(items, gst_type):
    """Group invoice/quotation items by (HSN/SAC, GST rate) and compute the
    per-group tax split, the way a GST tax invoice's HSN-wise summary works."""
    groups = OrderedDict()
    for item in items:
        key = (item.hsn_sac or '', item.gst_rate)
        group = groups.setdefault(key, {
            'hsn_sac': item.hsn_sac, 'gst_rate': item.gst_rate, 'taxable': Decimal('0'),
        })
        group['taxable'] += item.amount

    rows = []
    for group in groups.values():
        rate = Decimal(group['gst_rate'])
        taxable = group['taxable']
        if gst_type == 'cgst_sgst':
            half_rate = rate / 2
            cgst = taxable * half_rate / 100
            sgst = cgst
            total_tax = cgst + sgst
        elif gst_type == 'igst':
            half_rate = None
            cgst = sgst = Decimal('0')
            total_tax = taxable * rate / 100
        else:
            half_rate = None
            cgst = sgst = total_tax = Decimal('0')
        rows.append({
            'hsn_sac': group['hsn_sac'], 'gst_rate': rate, 'half_rate': half_rate,
            'taxable': taxable, 'cgst': cgst, 'sgst': sgst,
            'igst': total_tax if gst_type == 'igst' else Decimal('0'),
            'total_tax': total_tax,
        })
    return rows
