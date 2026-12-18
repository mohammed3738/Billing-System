#!/usr/bin/env python3
"""Dummy data for the 'Zaco Computers' company — local development only.

Safe to re-run: every record is get_or_create'd on a natural key.

    python seed_dummy_data.py
"""
import os
import sys
import datetime
from decimal import Decimal

import django

os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth.models import User  # noqa: E402
from superadmin.models import Company, CompanyUser  # noqa: E402
from clients.models import Client  # noqa: E402
from products.models import Product  # noqa: E402
from invoices.models import Invoice, InvoiceItem, Payment  # noqa: E402

# Dev-only logins. Change or delete before any deployment.
DEV_PASSWORD = 'zaco@dev123'

TODAY = datetime.date.today()


def company():
    co, _ = Company.objects.get_or_create(name='Zaco Computers', defaults={
        'gst_no': '27ABCDE1234F1Z5',
        'address': 'Shop 5, MG Road, Thane, Maharashtra 400601',
        'mobile': '9876543210', 'email': 'info@zacocomputers.com',
        'invoice_prefix': 'ZAC', 'financial_year': '26-27',
        'beneficiary_name': 'Zaco Computers',
        'beneficiary_account': '12345678901234',
        'beneficiary_ifsc': 'HDFC0001234',
        'beneficiary_branch': 'Thane Main Branch',
    })
    return co


def users(co):
    made = []
    for username, role, first in [('zaco_admin', 'admin', 'Zaco Admin'),
                                  ('zaco_staff', 'staff', 'Zaco Staff')]:
        user, created = User.objects.get_or_create(username=username, defaults={
            'first_name': first, 'email': f'{username}@zacocomputers.com',
        })
        if created:
            user.set_password(DEV_PASSWORD)
            user.save()
        CompanyUser.objects.get_or_create(user=user, defaults={'company': co, 'role': role})
        made.append(username)
    return made


PRODUCTS = [
    # name, hsn_sac, unit, rate, gst, description
    ('CP Plus 2MP HD IR Bullet Camera', '85258090', 'Nos', 1500, 18,
     '2MP HD bullet camera, 20m IR range, IP66 weatherproof housing.'),
    ('CP Plus 2MP Dome Camera', '85258090', 'Nos', 1350, 18,
     'Indoor dome camera, 2MP, 3.6mm fixed lens.'),
    ('Hikvision 4CH DVR', '85219090', 'Nos', 4200, 18,
     '4 channel H.265+ DVR, supports up to 6MP cameras.'),
    ('Hikvision 8CH DVR', '85219090', 'Nos', 6800, 18,
     '8 channel H.265+ DVR with dual HDD bays.'),
    ('Seagate SkyHawk 1TB Surveillance HDD', '84717020', 'Nos', 3600, 18,
     'Purpose-built surveillance drive, 24x7 workload rated.'),
    ('12V 5A SMPS Power Supply', '85044090', 'Nos', 650, 18,
     'Metal cabinet SMPS with short-circuit protection.'),
    ('5x5 Surface Box', '39269090', 'Nos', 100, 18, 'PVC surface mounting box.'),
    ('Wire BNC & DC Pin with Connection', '85444290', 'Nos', 100, 18,
     'Moulded BNC and DC pin pair, crimped.'),
    ('Polycab 4+1 CCTV Cable', '85444290', 'Mtr', 40, 18,
     '4+1 coaxial CCTV cable, 90 mtr pull box.'),
    ('Cat6 LAN Cable', '85444299', 'Mtr', 28, 18, 'Cat6 UTP cable, 23 AWG copper.'),
    ('2U Network Rack', '84733099', 'Nos', 2800, 18, 'Wall mount 2U rack with fan and tray.'),
    ('New Camera Installation Charge', '998719', 'Job', 500, 18,
     'Per-camera mounting, focusing and testing.'),
    ('DVR & SMPS Wiring Alignment', '998719', 'Job', 2000, 18,
     'DVR rack dressing, SMPS wiring and labelling.'),
    ('CCTV Wiring Labour Charges', '998719', 'Mtr', 45, 18,
     'Cable laying with clips and casing.'),
    ('Annual Maintenance Contract', '998719', 'Job', 7500, 18,
     'One year AMC: 4 preventive visits, labour included.'),
]


def products(co):
    out = {}
    for name, hsn, unit, rate, gst, desc in PRODUCTS:
        p, _ = Product.objects.get_or_create(company=co, name=name, defaults={
            'hsn_sac': hsn, 'unit': unit, 'rate': Decimal(rate),
            'gst_rate': gst, 'is_service': unit == 'Job', 'description': desc,
        })
        out[name] = p
    return out


CLIENTS = [
    # code, name, gstin, city, state, pin, terms/days, contact, phone
    ('C0001', 'ANOOP C.H.S. LTD', '27AAACA1111A1Z1', 'Thane', 'Maharashtra',
     '401107', '30 days', 30, 'Ramesh Patil', '9820011223'),
    ('C0002', 'Sai Shraddha Enterprises', '27AABCS2222B1Z2', 'Mumbai', 'Maharashtra',
     '400068', '15 days', 15, 'Nilesh Shah', '9820022334'),
    ('C0003', 'Greenfield Realty LLP', '27AADCG3333C1Z3', 'Navi Mumbai', 'Maharashtra',
     '400703', '45 days', 45, 'Priya Deshmukh', '9820033445'),
    ('C0004', 'Shree Ganesh Textiles', '24AAFCS4444D1Z4', 'Surat', 'Gujarat',
     '395003', '30 days', 30, 'Mehul Bhai', '9879044556'),
    ('C0005', 'Vertex Softech Pvt Ltd', '29AACCV5555E1Z5', 'Bengaluru', 'Karnataka',
     '560076', '60 days', 60, 'Arun Kumar', '9845055667'),
    ('C0006', 'Mahalaxmi Jewellers', '27AAHPM6666F1Z6', 'Thane', 'Maharashtra',
     '400601', 'Immediate', 0, 'Suresh Jain', '9820066778'),
    ('C0007', 'Orchid Hospital', '27AABTO7777G1Z7', 'Dombivli', 'Maharashtra',
     '421201', '30 days', 30, 'Dr. Kavita Rao', '9820077889'),
]


def clients(co):
    out = {}
    for code, name, gst, city, state, pin, terms, days, person, phone in CLIENTS:
        c, _ = Client.objects.get_or_create(company=co, vendor_name=name, defaults={
            'client_code': code, 'gst_no': gst,
            'payment_terms': terms, 'term_in_days': days,
            'billing_address1': f'{city} (E)', 'billing_city': city,
            'billing_state': state, 'billing_pin': pin,
            'billing_contact_person': person, 'billing_contact_no': phone,
            'billing_email': f"accounts@{name.split()[0].lower()}.example.com",
            'whatsapp_number': phone,
        })
        # Fill blanks on rows an earlier run (or setup.py) created with fewer fields.
        # Client has no auto-numbering, so client_code is set here too.
        blanks = {
            'client_code': code, 'gst_no': gst, 'payment_terms': terms,
            'billing_city': city, 'billing_state': state, 'billing_pin': pin,
            'billing_contact_person': person, 'billing_contact_no': phone,
            'whatsapp_number': phone,
            'billing_email': f"accounts@{name.split()[0].lower()}.example.com",
        }
        fill = [f for f, v in blanks.items() if not getattr(c, f)]
        if fill:
            for f in fill:
                setattr(c, f, blanks[f])
            if 'payment_terms' in fill:
                c.term_in_days = days
                fill.append('term_in_days')
            c.save(update_fields=fill)
        out[name] = c
    return out


def gst_type_for(co, client):
    """Same state code in the GSTIN → CGST+SGST, otherwise IGST."""
    if not (co.gst_no and client.gst_no):
        return 'cgst_sgst'
    return 'cgst_sgst' if co.gst_no[:2] == client.gst_no[:2] else 'igst'


# invoice spec: days_ago, client, [(product, qty, discount_pct)], paid_fraction, mode
INVOICES = [
    (118, 'ANOOP C.H.S. LTD', [
        ('CP Plus 2MP HD IR Bullet Camera', 8, 0),
        ('Hikvision 8CH DVR', 1, 0),
        ('Seagate SkyHawk 1TB Surveillance HDD', 1, 0),
        ('Polycab 4+1 CCTV Cable', 180, 0),
        ('New Camera Installation Charge', 8, 0),
    ], 1.0, 'neft'),
    (96, 'Sai Shraddha Enterprises', [
        ('CP Plus 2MP Dome Camera', 4, 5),
        ('Hikvision 4CH DVR', 1, 0),
        ('12V 5A SMPS Power Supply', 1, 0),
        ('CCTV Wiring Labour Charges', 120, 0),
    ], 1.0, 'upi'),
    (84, 'Shree Ganesh Textiles', [
        ('CP Plus 2MP HD IR Bullet Camera', 16, 0),
        ('Hikvision 8CH DVR', 2, 0),
        ('Cat6 LAN Cable', 300, 0),
        ('2U Network Rack', 1, 0),
    ], 1.0, 'neft'),
    (72, 'Greenfield Realty LLP', [
        ('CP Plus 2MP Dome Camera', 10, 0),
        ('Seagate SkyHawk 1TB Surveillance HDD', 2, 0),
        ('DVR & SMPS Wiring Alignment', 1, 0),
    ], 0.5, 'cheque'),
    (61, 'Mahalaxmi Jewellers', [
        ('CP Plus 2MP HD IR Bullet Camera', 6, 0),
        ('5x5 Surface Box', 12, 0),
        ('Wire BNC & DC Pin with Connection', 12, 0),
        ('New Camera Installation Charge', 6, 0),
    ], 1.0, 'cash'),
    (48, 'Vertex Softech Pvt Ltd', [
        ('Annual Maintenance Contract', 1, 0),
        ('Cat6 LAN Cable', 450, 10),
    ], 0.0, 'neft'),
    (40, 'Orchid Hospital', [
        ('CP Plus 2MP Dome Camera', 14, 0),
        ('Hikvision 8CH DVR', 2, 0),
        ('Seagate SkyHawk 1TB Surveillance HDD', 2, 0),
        ('CCTV Wiring Labour Charges', 260, 0),
        ('New Camera Installation Charge', 14, 0),
    ], 0.35, 'neft'),
    (27, 'ANOOP C.H.S. LTD', [
        ('Annual Maintenance Contract', 1, 0),
    ], 1.0, 'upi'),
    (19, 'Sai Shraddha Enterprises', [
        ('12V 5A SMPS Power Supply', 2, 0),
        ('Wire BNC & DC Pin with Connection', 8, 0),
        ('CCTV Wiring Labour Charges', 60, 0),
    ], 0.0, 'cash'),
    (11, 'Greenfield Realty LLP', [
        ('CP Plus 2MP HD IR Bullet Camera', 12, 5),
        ('Hikvision 8CH DVR', 1, 0),
        ('Polycab 4+1 CCTV Cable', 220, 0),
        ('New Camera Installation Charge', 12, 0),
    ], 0.4, 'neft'),
    (5, 'Mahalaxmi Jewellers', [
        ('CP Plus 2MP Dome Camera', 2, 0),
        ('New Camera Installation Charge', 2, 0),
    ], 1.0, 'upi'),
    (2, 'Orchid Hospital', [
        ('Cat6 LAN Cable', 120, 0),
        ('2U Network Rack', 1, 0),
        ('DVR & SMPS Wiring Alignment', 1, 0),
    ], 0.0, 'neft'),
]


def money(value):
    return Decimal(value).quantize(Decimal('0.01'))


def invoices(co, cl, pr):
    made = 0
    for n, (days_ago, client_name, rows, paid_fraction, mode) in enumerate(INVOICES, start=1):
        client = cl[client_name]
        date = TODAY - datetime.timedelta(days=days_ago)
        po_no = f'PO/{client.client_code}/{date:%m%y}'

        if Invoice.objects.filter(company=co, client=client, buyer_order_no=po_no).exists():
            continue

        inv = Invoice(
            company=co, client=client, invoice_date=date,
            buyer_order_no=po_no,
            buyer_order_date=date - datetime.timedelta(days=4),
            dispatch_through='By Hand', destination=client.billing_city,
            gst_type=gst_type_for(co, client),
            status='sent',
            notes='Dummy record created by seed_dummy_data.py',
        )
        inv.save()

        subtotal = Decimal('0')
        gross = Decimal('0')
        gst_total = Decimal('0')
        for sl, (product_name, qty, disc) in enumerate(rows, start=1):
            p = pr[product_name]
            item = InvoiceItem(
                invoice=inv, sl_no=sl, product=p, description=p.name,
                product_description=p.description, hsn_sac=p.hsn_sac,
                unit=p.unit, quantity=Decimal(qty), rate=p.rate,
                discount_pct=Decimal(disc), gst_rate=p.gst_rate,
            )
            item.save()  # computes amount
            gross += p.rate * Decimal(qty)
            subtotal += item.amount
            gst_total += item.amount * Decimal(p.gst_rate) / Decimal(100)

        inv.subtotal = money(gross)
        inv.discount_amount = money(gross - subtotal)
        inv.taxable_amount = money(subtotal)
        if inv.gst_type == 'igst':
            inv.igst_amount = money(gst_total)
        elif inv.gst_type == 'cgst_sgst':
            inv.cgst_amount = money(gst_total / 2)
            inv.sgst_amount = money(gst_total / 2)
        inv.total_gst = money(inv.cgst_amount + inv.sgst_amount + inv.igst_amount)
        inv.grand_total = money(inv.taxable_amount + inv.total_gst)
        inv.save()

        if paid_fraction > 0:
            amount = money(inv.grand_total * Decimal(str(paid_fraction)))
            Payment.objects.create(
                invoice=inv, amount=amount, mode=mode,
                payment_date=min(TODAY, date + datetime.timedelta(days=7)),
                reference_no=f'REF{date:%y%m}{n:03d}',
                notes='Dummy payment',
            )

        # Unpaid and past its due date → overdue, so the dashboard alert has rows.
        inv.refresh_from_db()
        if inv.balance_due > 0 and inv.due_date and inv.due_date < TODAY:
            Invoice.objects.filter(pk=inv.pk).update(status='overdue')
        made += 1
    return made


def main():
    co = company()
    made_users = users(co)
    pr = products(co)
    cl = clients(co)
    made = invoices(co, cl, pr)

    print(f"Company      : {co.name}")
    print(f"Users        : {', '.join(made_users)} (password in this file)")
    print(f"Products     : {Product.objects.filter(company=co).count()}")
    print(f"Clients      : {Client.objects.filter(company=co).count()}")
    print(f"Invoices     : {Invoice.objects.filter(company=co).count()} ({made} new)")
    print(f"Payments     : {Payment.objects.filter(invoice__company=co).count()}")


if __name__ == '__main__':
    main()
