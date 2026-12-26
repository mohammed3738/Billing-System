from decimal import Decimal, InvalidOperation

from django import template

register = template.Library()

ONES = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine',
        'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen',
        'Seventeen', 'Eighteen', 'Nineteen']
TENS = ['', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety']


def _two_digits(n):
    if n < 20:
        return ONES[n]
    tens, ones = divmod(n, 10)
    return f"{TENS[tens]} {ONES[ones]}".strip()


def _three_digits(n):
    hundreds, rest = divmod(n, 100)
    parts = []
    if hundreds:
        parts.append(f"{ONES[hundreds]} Hundred")
    if rest:
        parts.append(_two_digits(rest))
    return ' '.join(parts)


def _number_to_words_indian(n):
    """Convert a non-negative integer to words using the Indian numbering system."""
    if n == 0:
        return 'Zero'

    crore, n = divmod(n, 10000000)
    lakh, n = divmod(n, 100000)
    thousand, n = divmod(n, 1000)
    hundred = n

    parts = []
    if crore:
        parts.append(f"{_number_to_words_indian(crore)} Crore")
    if lakh:
        parts.append(f"{_two_digits(lakh) if lakh < 100 else _three_digits(lakh)} Lakh")
    if thousand:
        parts.append(f"{_two_digits(thousand) if thousand < 100 else _three_digits(thousand)} Thousand")
    if hundred:
        parts.append(_three_digits(hundred))
    return ' '.join(parts).strip()


@register.filter
def inr(value, decimals=2):
    """Format a number with Indian comma grouping (lakh/crore)."""
    try:
        amount = Decimal(str(value))
        decimals = int(decimals)
    except (InvalidOperation, TypeError, ValueError):
        return value

    negative = amount < 0
    quant = Decimal(1).scaleb(-decimals) if decimals else Decimal(1)
    amount = abs(amount).quantize(quant)
    int_part, _, dec_part = f"{amount:.{decimals}f}".partition('.')

    if len(int_part) <= 3:
        formatted = int_part
    else:
        last3 = int_part[-3:]
        rest = int_part[:-3]
        groups = []
        while len(rest) > 2:
            groups.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.insert(0, rest)
        formatted = ','.join(groups) + ',' + last3

    result = f"{formatted}.{dec_part}" if decimals else formatted
    return f"-{result}" if negative else result


@register.filter
def amount_in_words(value):
    """Render a currency amount as 'Rupees ... and Paise ... Only'."""
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return ''

    amount = amount.quantize(Decimal('0.01'))
    rupees = int(amount)
    paise = int((amount - rupees) * 100)

    words = f"Rupees {_number_to_words_indian(rupees)}"
    if paise:
        words += f" and Paise {_number_to_words_indian(paise)}"
    return f"{words} Only"
