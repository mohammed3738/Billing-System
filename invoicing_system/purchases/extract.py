"""Read a purchase invoice file and guess its date, number, vendor and amount.

Everything here is a guess shown to the user for correction — never trust it blindly.
A digital PDF is read from its text layer; a scan or photo goes through OCR.
"""
import datetime
import re

MAX_OCR_PAGES = 2  # shortcut: only the first pages are OCR'd, upgrade if multi-page bills need it.
MIN_TEXT_LEN = 40  # Less than this from the text layer means the PDF is a scan.

_ocr_engine = None


def _ocr(image_bytes):
    """Run OCR over image bytes. The engine is loaded once; first call is slow."""
    global _ocr_engine
    if _ocr_engine is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr_engine = RapidOCR()
    result, _ = _ocr_engine(image_bytes)
    return '\n'.join(line[1] for line in result) if result else ''


def text_from(data, filename=''):
    """Plain text of an uploaded invoice: PDF text layer, else OCR."""
    is_pdf = data[:5] == b'%PDF-' or filename.lower().endswith('.pdf')
    if not is_pdf:
        return _ocr(data)

    import pymupdf
    with pymupdf.open(stream=data, filetype='pdf') as doc:
        text = '\n'.join(page.get_text() for page in doc)
        if len(text.strip()) >= MIN_TEXT_LEN:
            return text
        # Scanned PDF: render the pages and OCR them instead.
        pages = []
        for page in list(doc)[:MAX_OCR_PAGES]:
            png = page.get_pixmap(dpi=200).tobytes('png')
            pages.append(_ocr(png))
    return '\n'.join(pages)


# --- parsing -------------------------------------------------------------

DATE_PATTERNS = [
    (r'(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{4})', '%d %m %Y'),
    (r'(\d{1,2})[/\-.](\d{1,2})[/\-.](\d{2})(?!\d)', '%d %m %y'),
    (r'(\d{1,2})[\-\s]([A-Za-z]{3,9})[\-\s,]*(\d{4})', '%d %b %Y'),
    (r'(\d{4})-(\d{2})-(\d{2})', '%Y %m %d'),
]

AMOUNT_LABELS = (
    r'grand\s*total|total\s*amount|amount\s*payable|net\s*payable|net\s*amount'
    r'|invoice\s*total|bill\s*amount|total\s*invoice\s*value|total'
)

NUMBER_LABELS = r'invoice\s*(?:no|number|#)|bill\s*(?:no|number)|inv\.?\s*(?:no|#)|document\s*no'

# Lines that are never the vendor's name.
NOT_A_NAME = re.compile(
    r'^(tax\s*invoice|invoice|bill|proforma|original|duplicate|triplicate'
    r'|recipient|buyer|consignee|ship\s*to|bill\s*to|gstin|state\s*code)\b',
    re.I,
)


def _to_date(match, fmt):
    try:
        parsed = datetime.datetime.strptime(' '.join(match.groups()), fmt).date()
    except ValueError:
        return None
    # A bill from the far future is a misread, not a date.
    if parsed.year < 2000 or parsed > datetime.date.today() + datetime.timedelta(days=366):
        return None
    return parsed


def find_date(text):
    """Prefer a date sitting next to the word 'date', else the earliest plausible one."""
    labelled = re.search(r'(?:invoice|bill|document)?\s*date\s*[:\-]?\s*(.{0,24})', text, re.I)
    haystacks = [labelled.group(1)] if labelled else []
    haystacks.append(text)
    for hay in haystacks:
        for pattern, fmt in DATE_PATTERNS:
            for m in re.finditer(pattern, hay):
                found = _to_date(m, fmt)
                if found:
                    return found
    return None


def _as_decimal(raw):
    try:
        return float(raw.replace(',', '').strip())
    except ValueError:
        return None


def find_amount(text):
    """The largest labelled total — on most bills that is the payable figure."""
    found = []
    for m in re.finditer(rf'(?:{AMOUNT_LABELS})\D{{0,24}}?([\d,]+\.\d{{2}}|[\d,]{{2,}})', text, re.I):
        value = _as_decimal(m.group(1))
        if value:
            found.append(value)
    if not found:
        # No label matched: fall back to the biggest money-looking number.
        found = [v for v in (_as_decimal(m) for m in re.findall(r'[\d,]+\.\d{2}', text)) if v]
    return max(found) if found else None


def find_number(text):
    m = re.search(rf'(?:{NUMBER_LABELS})\s*[:\-#]?\s*([A-Za-z0-9][A-Za-z0-9/\-_]{{1,30}})', text, re.I)
    return m.group(1).strip(' -:') if m else None


def find_vendor(text):
    """The supplier's name: the first real line of the letterhead, above its GSTIN."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    gst_at = next(
        (i for i, l in enumerate(lines) if re.search(r'\d{2}[A-Z]{5}\d{4}[A-Z]\d[A-Z\d]{2}', l)),
        None,
    )
    header = lines[:gst_at] if gst_at else lines
    for line in header:
        if len(line) > 3 and not NOT_A_NAME.match(line) and re.search(r'[A-Za-z]{3}', line):
            return line[:200]
    return None


def parse(text):
    """Fields found in the invoice text. Any value may be None."""
    date = find_date(text)
    amount = find_amount(text)
    return {
        'purchase_date': date.isoformat() if date else None,
        'invoice_number': find_number(text),
        'vendor_name': find_vendor(text),
        'amount': f'{amount:.2f}' if amount is not None else None,
    }


def read_invoice(data, filename=''):
    return parse(text_from(data, filename))
