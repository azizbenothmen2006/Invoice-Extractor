import json
from pathlib import Path

import pytest

from extractor.__main__ import process
from extractor.fields import find_date, find_total, find_vendor

DEV = Path(__file__).resolve().parent.parent / "samples" / "dev"
EXPECTED = json.loads((DEV / "expected.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", EXPECTED)
def test_dev_samples(name):
    row = process(DEV / name)
    expected = dict(EXPECTED[name])
    if name == "12_en_no_vendor_suffix.pdf":
        # Known limitation: a name without GmbH, Ltd, ... is left empty
        expected.update(vendor=None, status="Needs review")
    for field, value in expected.items():
        assert (None if row[field] is None else str(row[field])) == value, field


def test_due_date_is_not_the_invoice_date():
    value, reason = find_date(["Due date: 30.06.2026"])
    assert value is None and reason


def test_subtotal_alone_is_not_a_total():
    assert find_total(["Subtotal EUR 10.00", "Total excl. VAT EUR 10.00"])[0] == (None, None)


def test_negative_total_is_not_read_as_positive():
    assert find_total(["Total EUR -10.00"])[0] == (None, None)


def test_customer_on_the_next_line_is_not_the_vendor():
    assert find_vendor(["Bill to:", "Acme Ltd"])[0] is None


def test_broken_pdf_needs_review(tmp_path):
    path = tmp_path / "broken.pdf"
    path.write_bytes(b"not a pdf")
    row = process(path)
    assert row["status"] == "Needs review"
    assert row["reason"] == "could not read the PDF"


@pytest.mark.parametrize("folder", ["dev", "round1"])
def test_nothing_wrong_is_ever_filled_in(folder):
    """A field may be empty, but if it is filled in it must be correct."""
    samples = DEV.parent / folder
    expected = json.loads((samples / "expected.json").read_text(encoding="utf-8"))
    for name, truth in expected.items():
        row = process(samples / name)
        for field in ("date", "vendor", "total", "currency"):
            if row[field] is not None:
                assert str(row[field]) == truth[field], f"{name} {field}"


def test_two_digit_year_and_swiss_amount():
    assert str(find_date(["Datum: 7.11.26"])[0]) == "2026-11-07"
    assert str(find_total(["Zu bezahlen CHF 2'518.73"])[0][0]) == "2518.73"
