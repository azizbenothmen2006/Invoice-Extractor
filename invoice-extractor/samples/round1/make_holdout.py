#!/usr/bin/env python3
"""Generates the blind holdout invoices (all data invented) and expected.json."""
import json
from pathlib import Path

from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.pagesizes import A4, letter
from reportlab.pdfgen import canvas

OUT = Path(__file__).resolve().parent
EXPECTED = {}


class Page:
    """Thin wrapper using top-down coordinates."""

    def __init__(self, name, size=A4):
        self.W, self.H = size
        self.c = canvas.Canvas(str(OUT / name), pagesize=size, invariant=1)

    def text(self, x, y, s, size=9.5, font="Helvetica", color=black, align="l"):
        self.c.setFont(font, size)
        self.c.setFillColor(color)
        f = {"l": self.c.drawString, "r": self.c.drawRightString,
             "c": self.c.drawCentredString}[align]
        f(x, self.H - y, s)

    def lines(self, x, y, rows, step=13, **kw):
        for i, row in enumerate(rows):
            self.text(x, y + i * step, row, **kw)

    def rule(self, x1, y, x2, width=0.6, color=black):
        self.c.setStrokeColor(color)
        self.c.setLineWidth(width)
        self.c.line(x1, self.H - y, x2, self.H - y)

    def box(self, x, y, w, h, fill):
        self.c.setFillColor(fill)
        self.c.rect(x, self.H - y - h, w, h, stroke=0, fill=1)

    def table(self, y, cols, header, rows, step=16, font="Helvetica", head_fill=None,
              head_color=black):
        """cols: list of (x, align)."""
        x0, x1 = 45, self.W - 45
        if head_fill:
            self.box(x0, y - 12, x1 - x0, 18, head_fill)
        for (x, a), h in zip(cols, header):
            self.text(x, y, h, 9, "Helvetica-Bold", head_color, a)
        if not head_fill:
            self.rule(x0, y + 5, x1)
        y += 21
        for row in rows:
            for (x, a), v in zip(cols, row):
                self.text(x, y, v, 9.5, font, black, a)
            y += step
        self.rule(x0, y - 7, x1, 0.4)
        return y + 8

    def save(self):
        self.c.showPage()
        self.c.save()


def expect(name, date, vendor, total, currency):
    ok = all(v is not None for v in (date, vendor, total, currency))
    EXPECTED[name] = dict(date=date, vendor=vendor, total=total, currency=currency,
                          status="OK" if ok else "Needs review")


def inv01():
    n = "holdout_01.pdf"
    p = Page(n)
    teal = HexColor("#146c70")
    p.box(0, 0, p.W, 80, teal)
    p.text(45, 42, "Brightwater Studio Ltd", 20, "Helvetica-Bold", white)
    p.text(45, 62, "Brand and web design", 10, color=white)
    p.text(550, 48, "INVOICE", 24, "Helvetica-Bold", white, "r")
    p.lines(45, 108, ["14 Coppergate Lane", "York YO1 9QX", "hello@brightwaterstudio.example"])
    p.lines(360, 108, ["Invoice number: BW-2291", "Invoice date: 14 March 2026",
                       "Due date: 13 April 2026", "Your reference: PO 7741"])
    p.text(45, 178, "Bill to", 9, "Helvetica-Bold", teal)
    p.lines(45, 193, ["Harrow & Finch Bakery", "3 Mill Street", "Leeds LS2 7HY"])
    y = p.table(268, [(50, "l"), (370, "r"), (450, "r"), (545, "r")],
                ["Description", "Hours", "Rate", "Amount"],
                [["Logo refresh", "12", "£65.00", "£780.00"],
                 ["Packaging artwork", "9", "£65.00", "£585.00"],
                 ["Website landing page", "16", "£70.00", "£1,120.00"]])
    for lab, val, f in [("Subtotal", "£2,485.00", "Helvetica"), ("VAT (20%)", "£497.00", "Helvetica"),
                        ("Total due", "£2,982.00", "Helvetica-Bold")]:
        p.text(440, y + 6, lab, 10, f, align="r")
        p.text(545, y + 6, val, 10, f, align="r")
        y += 17
    p.lines(45, 760, ["Payment by bank transfer within 30 days. Sort code 00-00-00, account 00000000.",
                      "Brightwater Studio Ltd, registered in England no. 00000000. VAT reg. GB 000 0000 00."],
            size=8)
    p.save()
    expect(n, "2026-03-14", "Brightwater Studio Ltd", "2982.00", "GBP")


def inv02():
    n = "holdout_02.pdf"
    p = Page(n)
    p.text(45, 60, "Tischlerei Holzmann GmbH", 17, "Times-Bold")
    p.text(45, 76, "Möbel nach Maß · Innenausbau", 10, "Times-Italic")
    p.rule(45, 86, 550, 1.5, HexColor("#6b4a2b"))
    p.text(45, 120, "Tischlerei Holzmann GmbH · Sägewerkstraße 8 · 79100 Freiburg", 7)
    p.lines(45, 138, ["Frau", "Sabine Vogelsang", "Lindenallee 22", "79104 Freiburg"])
    p.lines(375, 120, ["Rechnungsnr.: 2026-0457", "Kundennr.: 10388",
                       "Lieferdatum: 28.05.2026", "Rechnungsdatum: 02.06.2026"])
    p.text(45, 232, "Rechnung", 15, "Times-Bold")
    p.text(45, 252, "Für die ausgeführten Arbeiten berechnen wir Ihnen:", 10)
    y = p.table(282, [(50, "l"), (80, "l"), (380, "r"), (460, "r"), (545, "r")],
                ["Pos.", "Bezeichnung", "Menge", "Einzelpreis", "Gesamt"],
                [["1", "Einbauregal Eiche, geölt", "1", "1.280,00 €", "1.280,00 €"],
                 ["2", "Schubladenauszug", "4", "86,50 €", "346,00 €"],
                 ["3", "Montage vor Ort (Std.)", "6", "58,00 €", "348,00 €"]])
    for lab, val, f in [("Nettobetrag", "1.974,00 €", "Helvetica"),
                        ("zzgl. 19 % MwSt.", "375,06 €", "Helvetica"),
                        ("Rechnungsbetrag", "2.349,06 €", "Helvetica-Bold")]:
        p.text(350, y + 8, lab, 10, f)
        p.text(545, y + 8, val, 10, f, align="r")
        y += 17
    p.text(45, y + 30, "Zahlbar bis zum 16.06.2026 ohne Abzug.", 10)
    p.lines(45, 775, ["Geschäftsführer: Jonas Holzmann · Amtsgericht Freiburg HRB 000000",
                      "IBAN DE00 0000 0000 0000 0000 00 · USt-IdNr. DE000000000"], size=8)
    p.save()
    expect(n, "2026-06-02", "Tischlerei Holzmann GmbH", "2349.06", "EUR")


def inv03():
    n = "holdout_03.pdf"
    p = Page(n, letter)
    navy = HexColor("#1f2a52")
    p.text(567, 55, "Cedar Ridge IT Services, Inc.", 15, "Helvetica-Bold", navy, "r")
    p.lines(567, 72, ["880 Juniper Park Drive, Suite 210", "Boulder, CO 80301",
                      "(555) 013-4477"], align="r", size=9)
    p.text(45, 60, "INVOICE", 28, "Helvetica-Bold", navy)
    p.lines(45, 85, ["No. CR-10583", "Date: September 8, 2026", "Terms: Net 15"])
    p.lines(45, 150, ["SOLD TO:", "Pinecrest Dental Group", "41 Alder Court", "Denver, CO 80205"])
    y = p.table(240, [(50, "l"), (80, "l"), (470, "r"), (562, "r")],
                ["Qty", "Item", "Unit price", "Line total"],
                [["3", "Managed workstation support (monthly)", "95.00", "285.00"],
                 ["1", "Firewall appliance", "640.00", "640.00"],
                 ["5", "On-site technician hours", "120.00", "600.00"],
                 ["12", "Cloud mailbox licence", "8.25", "99.00"]],
                head_fill=navy, head_color=white)
    for lab, val, f in [("Subtotal:", "1,624.00", "Helvetica"), ("Sales tax (8.5%):", "138.04", "Helvetica"),
                        ("TOTAL (USD):", "$1,762.04", "Helvetica-Bold")]:
        p.text(470, y + 6, lab, 10, f, align="r")
        p.text(562, y + 6, val, 10, f, align="r")
        y += 17
    p.text(306, 740, "Thank you for your business!", 10, "Helvetica-Oblique", align="c")
    p.save()
    expect(n, "2026-09-08", "Cedar Ridge IT Services, Inc.", "1762.04", "USD")


def inv04():
    n = "holdout_04.pdf"
    p = Page(n)
    green = HexColor("#2f6b35")
    # Customer block and title first; issuer sits in a right-hand sidebar.
    p.text(45, 55, "RECHNUNG", 22, "Helvetica-Bold", green)
    p.lines(45, 130, ["An", "Hotel Seeblick KG", "Uferweg 5", "88131 Lindau"])
    p.box(405, 40, 150, 110, HexColor("#eef4ea"))
    p.lines(415, 58, ["Grünwerk Gartenbau AG", "Am Weidenring 17", "8005 Zürich",
                      "Tel. +41 00 000 00 00", "info@gruenwerk.example", "MWST CHE-000.000.000"],
            size=8.5, step=15)
    p.lines(45, 215, ["Beleg-Nr. GW/26/0912", "Zürich, den 19. August 2026",
                      "Leistungszeitraum: 01.07.2026 – 31.07.2026"])
    y = p.table(290, [(50, "l"), (370, "r"), (455, "r"), (545, "r")],
                ["Leistung", "Anzahl", "Ansatz", "Betrag CHF"],
                [["Rasenpflege", "4", "180.00", "720.00"],
                 ["Heckenschnitt (Std.)", "11", "85.00", "935.00"],
                 ["Grünabfuhr pauschal", "1", "240.00", "240.00"],
                 ["Neupflanzung Stauden", "30", "14.50", "435.00"]])
    for lab, val, f in [("Zwischensumme", "2'330.00", "Helvetica"), ("MWST 8.1 %", "188.73", "Helvetica"),
                        ("Zu bezahlen CHF", "2'518.73", "Helvetica-Bold")]:
        p.text(320, y + 6, lab, 10, f)
        p.text(545, y + 6, val, 10, f, align="r")
        y += 17
    p.text(45, y + 35, "Bitte überweisen Sie den Betrag innert 30 Tagen. Besten Dank!", 10)
    p.save()
    expect(n, "2026-08-19", "Grünwerk Gartenbau AG", "2518.73", "CHF")


def inv05():
    n = "holdout_05.pdf"
    p = Page(n)
    p.text(297, 55, "NORTHGATE COURIERS LIMITED", 16, "Courier-Bold", align="c")
    p.text(297, 70, "Unit 6, Dockside Trading Estate, Hull HU9 0ZZ", 9, "Courier", align="c")
    p.rule(45, 82, 550)
    p.lines(45, 108, ["INVOICE NO : NG008812", "TAX POINT  : 03/04/2026", "ACCOUNT    : KEL044"],
            font="Courier")
    p.lines(45, 170, ["Customer:", "Kelsey Print Works", "27 Foundry Road", "Hull HU3 4AB"],
            font="Courier")
    y = p.table(250, [(50, "l"), (130, "l"), (545, "r")], ["Job", "Route", "Charge (GBP)"],
                [["J-5531", "Hull - Sheffield same day", "118.00"],
                 ["J-5540", "Hull - Lincoln pallet", "94.50"],
                 ["J-5562", "Hull - Newcastle timed", "176.00"],
                 ["J-5570", "Waiting time", "22.00"]], font="Courier")
    for lab, val in [("Net", "410.50"), ("VAT 20%", "82.10"), ("Invoice total", "492.60")]:
        p.text(440, y + 6, lab, 10, "Courier-Bold", align="r")
        p.text(545, y + 6, val, 10, "Courier-Bold", align="r")
        y += 16
    p.text(297, 780, "Queries within 7 days please. Northgate Couriers Limited.", 8, "Courier", align="c")
    p.save()
    expect(n, None, "NORTHGATE COURIERS LIMITED", "492.60", "GBP")


def inv06():
    n = "holdout_06.pdf"
    p = Page(n)
    red = HexColor("#a3242b")
    p.box(45, 35, 8, 50, red)
    p.text(62, 55, "Elektro Brandt e.K.", 18, "Helvetica-Bold", red)
    p.text(62, 75, "Meisterbetrieb für Elektrotechnik", 9)
    p.lines(550, 45, ["Hafenstraße 31", "24103 Kiel", "Telefon 0431 000000"], align="r", size=9)
    p.lines(45, 135, ["Praxis Dr. Nowak", "Holtenauer Str. 90", "24105 Kiel"])
    p.text(45, 205, "Rechnung Nr. 7719", 14, "Helvetica-Bold")
    p.text(550, 205, "Datum: 7.11.26", 10, align="r")
    y = p.table(245, [(50, "l"), (380, "r"), (545, "r")], ["Artikel / Arbeit", "Menge", "Preis EUR"],
                [["LED-Panel 62x62", "8", "472,00"],
                 ["Installationsmaterial", "1", "63,40"],
                 ["Arbeitszeit Geselle", "5,5", "341,00"],
                 ["Anfahrt", "1", "35,00"]])
    for lab, val, f in [("Summe netto", "911,40", "Helvetica"), ("USt. 19 %", "173,17", "Helvetica"),
                        ("Endbetrag EUR", "1.084,57", "Helvetica-Bold")]:
        p.text(360, y + 8, lab, 10.5, f)
        p.text(545, y + 8, val, 10.5, f, align="r")
        y += 18
    p.lines(45, y + 30, ["Der Betrag ist innerhalb von 14 Tagen fällig.",
                         "Die ausgewiesenen Lohnkosten sind nach § 35a EStG begünstigt."])
    p.text(297, 800, "Elektro Brandt e.K. · Inh. Carsten Brandt · Steuernr. 00/000/00000", 8, align="c")
    p.save()
    expect(n, "2026-11-07", "Elektro Brandt e.K.", "1084.57", "EUR")


def inv07():
    n = "holdout_07.pdf"
    p = Page(n, letter)
    p.text(45, 60, "Marigold Event Catering LLC", 18, "Times-Bold", HexColor("#b36b00"))
    p.lines(45, 78, ["1205 Orchard Avenue", "Portland, OR 97214"], font="Times-Roman")
    p.text(567, 60, "Invoice", 22, "Times-Italic", align="r")
    p.lines(567, 80, ["# 0394", "Issued 2026-10-21", "Event date 2026-11-14"], align="r",
            font="Times-Roman")
    p.lines(45, 140, ["Client", "Lakeview Community Trust", "77 Shoreline Road", "Portland, OR 97209"],
            font="Times-Roman")
    y = p.table(235, [(50, "l"), (400, "r"), (475, "r"), (562, "r")],
                ["Service", "Guests", "Per head", "Amount"],
                [["Three-course dinner", "80", "$38.00", "$3,040.00"],
                 ["Welcome drinks", "80", "$7.50", "$600.00"],
                 ["Service staff", "-", "-", "$520.00"]], font="Times-Roman")
    for lab, val in [("Subtotal", "$4,160.00"), ("Gratuity", "$416.00"), ("Balance due", "$4,576.00")]:
        p.text(475, y + 6, lab, 11, "Times-Bold", align="r")
        p.text(562, y + 6, val, 11, "Times-Roman", align="r")
        y += 17
    p.lines(45, y + 40, ["Please make checks payable to Marigold Event Catering LLC.",
                         "A late fee may apply after the event date."], font="Times-Roman")
    p.save()
    # Bare "$" with no currency code anywhere.
    expect(n, "2026-10-21", "Marigold Event Catering LLC", "4576.00", None)


def inv08():
    n = "holdout_08.pdf"
    p = Page(n)
    blue = HexColor("#24508f")
    p.text(45, 55, "Nordlicht Softwarehaus UG (haftungsbeschränkt)", 14, "Helvetica-Bold", blue)
    p.text(45, 70, "Speicherlinie 4 | 18055 Rostock | kontakt@nordlicht-soft.example", 8.5)
    p.lines(45, 120, ["Rechnungsempfänger:", "Fahrradladen Kettenblatt", "Doberaner Platz 2",
                      "18057 Rostock"])
    p.box(350, 108, 200, 70, HexColor("#e8eef7"))
    p.lines(360, 124, ["Rechnungsnummer: NL-26-118", "Ausstellungsdatum: 30.09.2026",
                       "Fällig am: 14.10.2026", "Kundennummer: K-207"], size=9, step=15)
    p.text(45, 230, "Rechnung für September 2026", 13, "Helvetica-Bold")
    y = p.table(265, [(50, "l"), (390, "r"), (465, "r"), (545, "r")],
                ["Leistung", "Std.", "Satz", "Betrag"],
                [["Pflege Onlineshop", "6", "90,00", "540,00"],
                 ["Schnittstelle Warenwirtschaft", "14", "95,00", "1.330,00"],
                 ["Hosting (pauschal)", "1", "29,00", "29,00"]],
                head_fill=blue, head_color=white)
    for lab, val, f in [("Netto", "EUR 1.899,00", "Helvetica"),
                        ("Umsatzsteuer 19 %", "EUR 360,81", "Helvetica"),
                        ("Gesamtbetrag", "EUR 2.259,81", "Helvetica-Bold")]:
        p.text(350, y + 8, lab, 10, f)
        p.text(545, y + 8, val, 10, f, align="r")
        y += 17
    # Cover note states a different amount: conflicting totals.
    p.lines(45, y + 45, ["Bitte überweisen Sie den Gesamtbetrag von EUR 2.295,81 bis zum 14.10.2026",
                         "auf das Konto DE00 0000 0000 0000 0000 00."], size=10)
    p.save()
    expect(n, "2026-09-30", "Nordlicht Softwarehaus UG (haftungsbeschränkt)", None, None)


def inv09():
    n = "holdout_09.pdf"
    p = Page(n)
    purple = HexColor("#4b2e6f")
    p.text(45, 50, "Invoice INV-2026-0067", 16, "Helvetica-Bold")
    p.text(45, 68, "Date of issue: 5 Jan 2026", 10)
    p.text(45, 82, "Supply date: 18 Dec 2025", 10)
    p.lines(45, 125, ["Billed to:", "Orvane Logistics SA", "Rue des Ateliers 9", "1030 Brussels"])
    p.lines(340, 125, ["From:", "Quillon Translation Partners", "Keizerstraat 54",
                       "2000 Antwerp", "VAT BE 0000.000.000"])
    y = p.table(230, [(50, "l"), (370, "r"), (455, "r"), (545, "r")],
                ["Document", "Words", "Rate", "Amount"],
                [["Safety manual FR>EN", "8,420", "0.12", "1,010.40"],
                 ["Tender dossier NL>EN", "5,150", "0.13", "669.50"],
                 ["Certification fee", "-", "-", "75.00"]])
    for lab, val, f in [("Total excl. VAT", "EUR 1,754.90", "Helvetica"),
                        ("VAT 21%", "EUR 368.53", "Helvetica"),
                        ("Total incl. VAT", "EUR 2,123.43", "Helvetica-Bold"),
                        ("Deposit paid", "EUR 0.00", "Helvetica"),
                        ("Amount payable", "EUR 2,123.43", "Helvetica-Bold")]:
        p.text(440, y + 6, lab, 10, f, align="r")
        p.text(545, y + 6, val, 10, f, align="r")
        y += 17
    p.rule(45, 770, 550, 2, purple)
    p.text(45, 786, "Quillon Translation Partners · IBAN BE00 0000 0000 0000", 8, color=purple)
    p.save()
    expect(n, "2026-01-05", "Quillon Translation Partners", "2123.43", "EUR")


def inv10():
    n = "holdout_10.pdf"
    p = Page(n)
    p.text(550, 60, "Fotoatelier Morgenrot", 20, "Times-BoldItalic", HexColor("#8a3b5c"), "r")
    p.lines(550, 78, ["Inhaberin Lea Sommer", "Gerbergasse 12, 99084 Erfurt"], align="r", size=9)
    p.lines(45, 140, ["Kindergarten Sonnenhügel e.V.", "Am Anger 40", "99086 Erfurt"])
    p.text(550, 190, "Erfurt, 12. Februar 2026", 10, align="r")
    p.text(45, 225, "Rechnung 26-014", 14, "Helvetica-Bold")
    p.text(45, 248, "Vielen Dank für Ihren Auftrag. Ich stelle Ihnen folgende Leistungen in Rechnung:", 10)
    y = p.table(280, [(50, "l"), (400, "r"), (545, "r")], ["Beschreibung", "Anzahl", "Betrag"],
                [["Fototermin Gruppenaufnahmen", "1", "250,00 €"],
                 ["Abzüge 13x18", "64", "160,00 €"],
                 ["Digitale Bilddateien", "1", "90,00 €"]])
    p.text(360, y + 10, "Zu zahlender Betrag", 11, "Helvetica-Bold")
    p.text(545, y + 10, "500,00 €", 11, "Helvetica-Bold", align="r")
    p.text(45, y + 45, "Gemäß § 19 UStG wird keine Umsatzsteuer berechnet.", 9)
    p.text(45, y + 75, "Mit freundlichen Grüßen", 10)
    p.text(45, y + 92, "Lea Sommer", 10)
    p.text(297, 795, "Bankverbindung: IBAN DE00 0000 0000 0000 0000 00", 8, align="c")
    p.save()
    expect(n, "2026-02-12", "Fotoatelier Morgenrot", "500.00", "EUR")


if __name__ == "__main__":
    for f in (inv01, inv02, inv03, inv04, inv05, inv06, inv07, inv08, inv09, inv10):
        f()
    (OUT / "expected.json").write_text(
        json.dumps(EXPECTED, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
