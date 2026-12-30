from datetime import date
from decimal import Decimal

import pytest

from extractor.parsing import parse_amount, parse_date


@pytest.mark.parametrize("text, expected", [
    ("1,234.56", "1234.56"),
    ("1.234,56", "1234.56"),
    ("89,90", "89.90"),
    ("1240.50", "1240.50"),
    ("12.345.678,00", "12345678.00"),
])
def test_amounts(text, expected):
    assert parse_amount(text) == Decimal(expected)


@pytest.mark.parametrize("text", ["1.234", "1,234", "12,34.56", "abc", ""])
def test_unclear_amounts_are_rejected(text):
    assert parse_amount(text) is None


@pytest.mark.parametrize("text, expected", [
    ("05.02.2026", date(2026, 2, 5)),
    ("2026-04-22", date(2026, 4, 22)),
    ("14 March 2026", date(2026, 3, 14)),
    ("12. März 2026", date(2026, 3, 12)),
    ("August 3, 2026", date(2026, 8, 3)),
    ("25/12/2026", date(2026, 12, 25)),
    ("12/25/2026", date(2026, 12, 25)),
])
def test_dates(text, expected):
    assert parse_date(text) == expected


@pytest.mark.parametrize("text", ["03/04/2026", "31.02.2026", "3 Smarch 2026", "soon"])
def test_unclear_dates_are_rejected(text):
    assert parse_date(text) is None
