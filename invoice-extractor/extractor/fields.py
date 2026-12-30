"""Find date, vendor and total in the lines of an invoice.

Each find_ function returns (value, reason). If the value is None,
the reason says why. Nothing is ever guessed.
"""
import re

from extractor.parsing import parse_amount, parse_date

# Something shaped like a date
DATE = (r"(\d{4}-\d{2}-\d{2}|\d{1,2}[./]\d{1,2}[./]\d{4}|\d{1,2}\.\d{1,2}\.\d{2}(?!\d)"
        r"|\d{1,2}\.? [^\W\d]+ \d{4}|[^\W\d]+ \d{1,2}, \d{4})")
DATE_PATTERNS = [
    # A clear label, anywhere in the line
    re.compile(r"\b(?:invoice date|issue date|date of issue|issued|tax point"
               r"|rechnungsdatum|ausstellungsdatum)\b\s*:?\s*" + DATE, re.IGNORECASE),
    # Plain "Date" only at the start of a line, so "Due date" and "Event date" do not count
    re.compile(r"^(?:date|datum)\b\s*:?\s*" + DATE, re.IGNORECASE),
    # German letter style, the whole line: "Erfurt, den 12. Februar 2026"
    re.compile(r"^[A-ZÄÖÜ][\w-]+, (?:den )?" + DATE + "$"),
]

CURRENCY = r"€|£|\$|EUR\b|GBP\b|USD\b|CHF\b"
CODES = {"€": "EUR", "£": "GBP", "EUR": "EUR", "GBP": "GBP", "USD": "USD", "CHF": "CHF"}

# A line that starts with a total label and ends with an amount.
# "Subtotal" does not match, because the line must START with the label.
AMOUNT = rf"(?P<before>{CURRENCY})?\s*(?<![\d.,'’-])(?P<amount>\d[\d.,'’]*\d)\s*(?P<after>{CURRENCY})?"
TOTAL_LINE = re.compile(
    r"^(?:total due|grand total|invoice total|total amount|amount due|amount payable"
    r"|balance due|total|gesamtbetrag|rechnungsbetrag|endbetrag|gesamtsumme"
    r"|zu zahlender betrag|zu zahlen|zu bezahlen)\b"
    rf"(?P<middle>.*?){AMOUNT}$",
    re.IGNORECASE)
# A payment sentence that repeats the total: "... den Gesamtbetrag von EUR 10,00"
TOTAL_SENTENCE = re.compile(
    rf"\b(?:gesamtbetrag|rechnungsbetrag|total amount) (?:von|of) (?P<middle>){AMOUNT}",
    re.IGNORECASE)
NOT_FINAL = re.compile(r"\b(excl|net|netto|tax|vat|mwst)\b", re.IGNORECASE)
INCLUDED = re.compile(r"\b(incl|including|inkl)\b", re.IGNORECASE)

# Company endings such as GmbH or Ltd
COMPANY = re.compile(
    r"^(.*?\S (?:GmbH & Co\. KG|GmbH|AG|KG|UG \(haftungsbeschränkt\)|UG|e\.K\.|e\.V\."
    r"|Ltd\.?|Limited|LLC|Inc\.?|PLC))(?![\w&])", re.IGNORECASE)
SEPARATORS = re.compile(r" [-–|·•] |, (?!Inc|LLC|Ltd)")
CUSTOMER = re.compile(
    r"^(an:|to:|bill to|billed to|invoice to|customer\b|client\b|kunde\b"
    r"|rechnung an|rechnungsempfänger)", re.IGNORECASE)
EDGE = 3  # the sender's name is in the first or last lines of an invoice


def find_date(lines):
    found = set()
    for line in lines:
        for pattern in DATE_PATTERNS:
            found.update(match[1] for match in pattern.finditer(line))
    if not found:
        return None, "no invoice date found"
    dates = {parse_date(text) for text in found}
    if None in dates:
        return None, "date is unclear: " + ", ".join(sorted(found))
    if len(dates) > 1:
        return None, "several different invoice dates"
    return dates.pop(), ""


def find_total(lines):
    """Return ((amount, currency), reason)."""
    found = []
    for line in lines:
        for match in (TOTAL_LINE.match(line), TOTAL_SENTENCE.search(line)):
            if not match:
                continue
            middle = match["middle"]
            if NOT_FINAL.search(middle) and not INCLUDED.search(middle):
                continue  # for example "Total excl. VAT"
            symbols = {s.upper() for s in (match["before"], match["after"]) if s}
            symbols |= set(re.findall(CURRENCY, middle))  # "TOTAL (USD): $5.00"
            if "USD" in symbols:
                symbols.discard("$")
            found.append((parse_amount(match["amount"]), symbols))

    if not found:
        return (None, None), "no total found"
    amounts = {amount for amount, _ in found}
    if None in amounts:
        return (None, None), "total amount is unclear"
    if len(amounts) > 1:
        return (None, None), "conflicting totals"

    symbols = {s for _, line_symbols in found for s in line_symbols}
    if not symbols:  # no currency next to the total: look at the whole invoice
        text = "\n".join(lines)
        symbols = set(re.findall(CURRENCY, text))
    codes = {CODES.get(s) for s in symbols}  # "$" gives None: many countries use it
    currency = codes.pop() if len(codes) == 1 else None
    reason = "" if currency else "currency is missing or unclear"
    return (amounts.pop(), currency), reason


def find_vendor(lines):
    names = []
    skip_next = False
    for number, line in enumerate(lines):
        if skip_next:
            skip_next = False
            continue
        if CUSTOMER.match(line):
            # "Bill to" alone on a line: the customer's name is on the next one
            skip_next = line.lower().rstrip(":") in (
                "an", "to", "bill to", "billed to", "invoice to", "customer",
                "client", "kunde", "rechnung an", "rechnungsempfänger")
            continue
        if EDGE <= number < len(lines) - EDGE:
            continue  # the middle of the page: could be the customer
        for part in SEPARATORS.split(line):
            if match := COMPANY.match(part):
                # a heading on the same height ends up on the same line
                names.append(re.sub(r"^(INVOICE|RECHNUNG)\s+", "", match[1]))

    unique = []
    for name in sorted(names, key=len):  # shortest first
        # "Thank you. Acme Ltd" and "ACME LTD" are both the same company as "Acme Ltd"
        if not any(name.casefold().endswith(u.casefold()) for u in unique):
            unique.append(name)
    if not unique:
        return None, "no vendor name with a company ending (GmbH, Ltd, ...)"
    if len(unique) > 1:
        return None, "several possible vendor names"
    # use the spelling that appears first on the invoice
    return next(n for n in names if n.casefold() == unique[0].casefold()), ""


def extract(lines):
    """One result row for one invoice."""
    invoice_date, date_reason = find_date(lines)
    vendor, vendor_reason = find_vendor(lines)
    (total, currency), total_reason = find_total(lines)
    reasons = [r for r in (date_reason, vendor_reason, total_reason) if r]
    return {"date": invoice_date, "vendor": vendor, "total": total, "currency": currency,
            "status": "Needs review" if reasons else "OK", "reason": "; ".join(reasons)}
