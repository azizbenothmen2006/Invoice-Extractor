"""Turn the text of a date or an amount into a value, or None if unsure."""
import re
from datetime import date
from decimal import Decimal

ENGLISH_AMOUNT = re.compile(r"(\d{1,3}(,\d{3})+|\d+)\.\d{2}")   # 1,234.56
GERMAN_AMOUNT = re.compile(r"(\d{1,3}(\.\d{3})+|\d+),\d{2}")    # 1.234,56
SWISS_AMOUNT = re.compile(r"\d{1,3}(['’]\d{3})+\.\d{2}")          # 1'234.56

MONTHS = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11,
    "december": 12, "januar": 1, "februar": 2, "märz": 3, "mai": 5, "juni": 6,
    "juli": 7, "oktober": 10, "dezember": 12,
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7, "aug": 8,
    "sep": 9, "sept": 9, "oct": 10, "okt": 10, "nov": 11, "dec": 12, "dez": 12,
}


def parse_amount(text):
    """'1.234,56' and '1,234.56' both become Decimal('1234.56')."""
    if ENGLISH_AMOUNT.fullmatch(text):
        return Decimal(text.replace(",", ""))
    if GERMAN_AMOUNT.fullmatch(text):
        return Decimal(text.replace(".", "").replace(",", "."))
    if SWISS_AMOUNT.fullmatch(text):
        return Decimal(text.replace("'", "").replace("’", ""))
    return None


def parse_date(text):
    """Return a date, or None if the text is not a date or could mean two days."""
    text = text.strip()
    if m := re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", text):   # 05.02.2026
        return _make_date(m[3], m[2], m[1])
    if m := re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{2})", text):   # 7.11.26
        return _make_date("20" + m[3], m[2], m[1])
    if m := re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text):         # 2026-02-05
        return _make_date(m[1], m[2], m[3])
    if m := re.fullmatch(r"(\d{1,2})\.? (\w+) (\d{4})", text):      # 12. März 2026
        return _make_date(m[3], MONTHS.get(m[2].lower()), m[1])
    if m := re.fullmatch(r"(\w+) (\d{1,2}), (\d{4})", text):        # August 3, 2026
        return _make_date(m[3], MONTHS.get(m[1].lower()), m[2])
    if m := re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", text):     # 25/12/2026
        first, second = int(m[1]), int(m[2])
        if first > 12:
            return _make_date(m[3], second, first)
        if second > 12 or first == second:
            return _make_date(m[3], first, second)
    return None


def _make_date(year, month, day):
    """Build a date; None for impossible ones such as 31 February."""
    if month is None:
        return None
    try:
        return date(int(year), int(month), int(day))
    except ValueError:
        return None
