"""Create the made-up development invoices and their expected answers."""
import json
from pathlib import Path

from reportlab.pdfgen import canvas

OUT = Path(__file__).resolve().parent.parent / "samples" / "dev"
LEFT, RIGHT = 60, 360  # x positions of the two columns, in points


def block(x, y, *lines, size=10, bold=False):
    """A group of lines that starts at (x, y) and goes downwards."""
    return [(x, y - i * (size + 5), text, size, bold) for i, text in enumerate(lines)]


def row(y, label, value, bold=False):
    """A label on the left and its value on the right, on the same line."""
    return block(LEFT, y, label, bold=bold) + block(RIGHT, y, value, bold=bold)


def answer(date, vendor, total, currency):
    complete = None not in (date, vendor, total, currency)
    return {"date": date, "vendor": vendor, "total": total, "currency": currency,
            "status": "OK" if complete else "Needs review"}


SAMPLES = {
    "01_en_simple.pdf": (
        block(LEFT, 780, "Brightwater Supplies Ltd", size=18, bold=True)
        + block(LEFT, 755, "4 Harbour Road, Bristol")
        + block(LEFT, 700, "INVOICE", "Invoice date: 14 March 2026", "Printer paper, 40 boxes")
        + row(600, "Total", "£1,240.50", bold=True),
        answer("2026-03-14", "Brightwater Supplies Ltd", "1240.50", "GBP"),
    ),
    "02_de_tax.pdf": (
        block(LEFT, 780, "Müller Bürotechnik GmbH", "Lindenweg 8, 28195 Bremen")
        + block(LEFT, 710, "Rechnung Nr. 2026-117", "Rechnungsdatum: 05.02.2026")
        + row(620, "Nettobetrag", "1.037,00 €")
        + row(605, "MwSt. 19 %", "197,03 €")
        + row(590, "Gesamtbetrag", "1.234,03 €", bold=True),
        answer("2026-02-05", "Müller Bürotechnik GmbH", "1234.03", "EUR"),
    ),
    "03_en_subtotal.pdf": (
        block(RIGHT, 780, "Northfield Analytics Inc.", "500 Lake Street, Chicago", bold=True)
        + block(LEFT, 780, "INVOICE", size=22, bold=True)
        + block(LEFT, 700, "Date: 2026-04-22")
        + row(620, "Subtotal", "USD 2,500.00")
        + row(605, "Sales tax", "USD 205.00")
        + row(590, "Total due", "USD 2,705.00", bold=True),
        answer("2026-04-22", "Northfield Analytics Inc.", "2705.00", "USD"),
    ),
    "04_de_two_dates.pdf": (
        block(LEFT, 780, "Hansa Logistik AG", size=16, bold=True)
        + block(RIGHT, 730, "Datum: 18.05.2026", "Fällig am: 01.06.2026")
        + block(LEFT, 660, "Transport Bremen - Hamburg")
        + row(600, "Rechnungsbetrag", "EUR 642,60", bold=True),
        answer("2026-05-18", "Hansa Logistik AG", "642.60", "EUR"),
    ),
    "05_en_two_dates.pdf": (
        block(LEFT, 780, "Cedar & Pine Studio LLC", size=14, bold=True)
        + block(LEFT, 720, "Due date: 30 June 2026", "Issue date: 31 May 2026")
        + block(LEFT, 660, "Logo design")
        + row(600, "Amount due", "€950.00", bold=True),
        answer("2026-05-31", "Cedar & Pine Studio LLC", "950.00", "EUR"),
    ),
    "06_de_missing_total.pdf": (
        block(LEFT, 780, "Nordlicht Elektro GmbH")
        + block(LEFT, 720, "Rechnungsdatum: 09.07.2026")
        + row(640, "Kabel, 50 m", "45,00 €")
        + row(625, "Steckdosen, 10 Stück", "62,50 €"),
        answer("2026-07-09", "Nordlicht Elektro GmbH", None, None),
    ),
    "07_de_customer_first.pdf": (
        block(LEFT, 790, "An: Beispiel Kunde GmbH", "Marktplatz 1, 28195 Bremen")
        + block(RIGHT, 730, "Weserdruck GmbH & Co. KG", "Am Deich 12, Bremen", bold=True)
        + block(LEFT, 660, "Rechnungsdatum: 12. März 2026")
        + row(580, "Zu zahlen", "89,90 EUR", bold=True),
        answer("2026-03-12", "Weserdruck GmbH & Co. KG", "89.90", "EUR"),
    ),
    "08_en_ambiguous_date.pdf": (
        block(LEFT, 780, "Summit Tools Ltd", size=16, bold=True)
        + block(LEFT, 720, "Invoice date: 03/04/2026")
        + row(620, "Total", "GBP 310.00", bold=True),
        answer(None, "Summit Tools Ltd", "310.00", "GBP"),
    ),
    "09_en_dollar_sign.pdf": (
        block(LEFT, 780, "Maple Print Inc.", size=16, bold=True)
        + block(LEFT, 720, "Invoice date: August 3, 2026")
        + row(620, "Balance due", "$480.00", bold=True),
        answer("2026-08-03", "Maple Print Inc.", "480.00", None),
    ),
    "10_en_conflicting_totals.pdf": (
        block(LEFT, 780, "Riverside Catering Ltd", size=16, bold=True)
        + block(LEFT, 720, "Invoice date: 21 September 2026")
        + row(640, "Total", "£500.00")
        + row(560, "Total", "£550.00", bold=True),
        answer("2026-09-21", "Riverside Catering Ltd", None, None),
    ),
    "11_de_footer_vendor.pdf": (
        block(LEFT, 780, "RECHNUNG", size=24, bold=True)
        + block(LEFT, 720, "Datum: 30.10.2026")
        + row(620, "Endbetrag", "2.380,00 €", bold=True)
        + block(LEFT, 70, "Feldmann Gartenbau e.K. - Ringstraße 3 - 27568 Bremerhaven", size=8),
        answer("2026-10-30", "Feldmann Gartenbau e.K.", "2380.00", "EUR"),
    ),
    "12_en_no_vendor_suffix.pdf": (
        block(LEFT, 780, "Blue Door Bakery", size=18, bold=True)
        + block(LEFT, 720, "Invoice date: 2 November 2026")
        + row(620, "Grand total", "EUR 76.40", bold=True),
        answer("2026-11-02", "Blue Door Bakery", "76.40", "EUR"),
    ),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for filename, (items, _) in SAMPLES.items():
        pdf = canvas.Canvas(str(OUT / filename))
        for x, y, text, size, bold in items:
            pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
            pdf.drawString(x, y, text)
        pdf.save()
    expected = {name: truth for name, (_, truth) in SAMPLES.items()}
    (OUT / "expected.json").write_text(
        json.dumps(expected, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(SAMPLES)} invoices to {OUT}")


if __name__ == "__main__":
    main()
