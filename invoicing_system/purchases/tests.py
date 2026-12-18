from django.test import SimpleTestCase
from .extract import parse

TYPICAL_BILL = """
SHREE BALAJI ELECTRONICS
Shop 12, Lamington Road, Mumbai 400004
GSTIN: 27AAACB1234C1Z9

TAX INVOICE

Invoice No : SBE/2026/0481          Invoice Date : 14/11/2026
Buyer : Zaco Computers
GSTIN : 27ABCDE1234F1Z5

Sr  Description              HSN       Qty   Rate      Amount
1   Hikvision 8CH DVR        85219090   2    6800.00   13600.00
2   Cat6 LAN Cable           85444299  300     28.00    8400.00

                                      Taxable Value    22000.00
                                      CGST 9%           1980.00
                                      SGST 9%           1980.00
                                      Grand Total      25960.00
"""


class ParseInvoiceTextTests(SimpleTestCase):
    def test_reads_a_typical_bill(self):
        got = parse(TYPICAL_BILL)
        self.assertEqual(got['purchase_date'], '2026-11-14')
        self.assertEqual(got['invoice_number'], 'SBE/2026/0481')
        self.assertEqual(got['vendor_name'], 'SHREE BALAJI ELECTRONICS')
        self.assertEqual(got['amount'], '25960.00')

    def test_picks_the_payable_total_not_a_line_amount(self):
        got = parse('Total 100.00\nGrand Total 1180.00\n')
        self.assertEqual(got['amount'], '1180.00')

    def test_empty_text_gives_no_fields(self):
        self.assertEqual(
            parse(''),
            {'purchase_date': None, 'invoice_number': None, 'vendor_name': None, 'amount': None},
        )

    def test_rejects_an_absurd_date(self):
        self.assertIsNone(parse('Invoice Date : 14/11/1899')['purchase_date'])
