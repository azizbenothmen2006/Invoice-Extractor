"""Generate the blind holdout set (invented data) and expected.json."""
import json
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, letter

OUT = Path(__file__).resolve().parent
W, H = A4
F, B = "Helvetica", "Helvetica-Bold"
EXPECTED = {}


def T(c, x, y, s, size=9, font=F, align="l"):
    """Draw text; y is measured from the top of the page."""
    c.setFont(font, size)
    top = c._pagesize[1]
    {"l": c.drawString, "r": c.drawRightString, "c": c.drawCentredString}[align](x, top - y, s)


def block(c, x, y, lines, size=9, font=F, lead=12, align="l"):
    for i, s in enumerate(lines):
        T(c, x, y + i * lead, s, size, font, align)


def rule(c, y, x1=50, x2=545, w=0.6):
    c.setLineWidth(w)
    c.line(x1, c._pagesize[1] - y, x2, c._pagesize[1] - y)


def table(c, y, cols, rows, head, size=9, lead=15, line=True):
    for (x, a), h in zip(cols, head):
        T(c, x, y, h, size, B, a)
    if line:
        rule(c, y + 5)
    y += 20
    for r in rows:
        for (x, a), v in zip(cols, r):
            T(c, x, y, v, size, F, a)
        y += lead
    return y


def doc(name, date, vendor, total, cur, size=A4):
    status = "OK" if None not in (date, vendor, total, cur) else "Needs review"
    EXPECTED[name] = dict(date=date, vendor=vendor, total=total, currency=cur, status=status)
    return canvas.Canvas(str(OUT / name), pagesize=size, invariant=1)


def h01():
    c = doc("holdout_01.pdf", "2026-03-17", "Fernhollow Joinery Ltd", "2980.80", "GBP")
    T(c, 50, 60, "Fernhollow Joinery Ltd", 20, B)
    block(c, 50, 76, ["Unit 7, Cobb Lane Trading Estate", "Hexby HX4 2QT", "VAT Reg. GB 318 4471 09"])
    T(c, 545, 60, "INVOICE", 24, B, "r")
    block(c, 545, 85, ["Invoice No: FJ-2291", "Date: 17 March 2026", "Payment due: 16 April 2026"], align="r")
    block(c, 50, 140, ["Bill to:", "Mrs P. Ockendon", "14 Larkspur Close", "Hexby HX1 9AB"])
    y = table(c, 220, [(50, "l"), (370, "r"), (455, "r"), (545, "r")], [
        ["Oak fitted shelving, supply", "1", "£1,460.00", "£1,460.00"],
        ["Installation labour (hours)", "22", "£42.00", "£924.00"],
        ["Finishing oil and fixings", "1", "£100.00", "£100.00"]],
        ["Description", "Qty", "Unit price", "Amount"])
    rule(c, y, 340)
    for i, (k, v) in enumerate([("Subtotal", "£2,484.00"), ("VAT @ 20%", "£496.80"), ("Total due", "£2,980.80")]):
        T(c, 350, y + 18 + 16 * i, k, 10, B if i == 2 else F)
        T(c, 545, y + 18 + 16 * i, v, 10, B if i == 2 else F, "r")
    T(c, 297, 790, "Bank: Northmoor Bank · Sort 20-11-48 · Account 00481923", 8, align="c")
    c.save()


def h02():
    c = doc("holdout_02.pdf", "2026-05-04", "Brennholz & Wärme Kästner GmbH", "749.70", "EUR")
    block(c, 545, 50, ["Brennholz & Wärme Kästner GmbH", "Am Sägewerk 3", "37412 Herzfelde", "Tel. 05521 40 11 7"], align="r")
    T(c, 50, 130, "Brennholz & Wärme Kästner GmbH · Am Sägewerk 3 · 37412 Herzfelde", 7)
    block(c, 50, 145, ["Herrn", "Jürgen Plattner", "Lindenweg 22", "37431 Bad Lauterfeld"], 10, lead=13)
    block(c, 380, 160, ["Rechnungsnummer: 2026-0413", "Rechnungsdatum: 04.05.2026", "Lieferdatum: 28.04.2026", "Kundennr.: 10582"])
    T(c, 50, 240, "Rechnung", 16, B)
    y = table(c, 275, [(50, "l"), (90, "l"), (390, "r"), (465, "r"), (545, "r")], [
        ["1", "Buche Scheitholz, ofenfertig (SRM)", "5", "112,00", "560,00"],
        ["2", "Anlieferung frei Bordsteinkante", "1", "45,00", "45,00"],
        ["3", "Anzündholz im Sack", "4", "6,25", "25,00"]],
        ["Pos.", "Bezeichnung", "Menge", "Einzelpreis €", "Gesamt €"])
    rule(c, y)
    for i, (k, v) in enumerate([("Nettobetrag", "630,00 €"), ("zzgl. 19 % MwSt.", "119,70 €"), ("Rechnungsbetrag", "749,70 €")]):
        T(c, 360, y + 18 + 15 * i, k, 10, B if i == 2 else F)
        T(c, 545, y + 18 + 15 * i, v, 10, B if i == 2 else F, "r")
    T(c, 50, y + 90, "Bitte überweisen Sie den Betrag bis zum 18.05.2026 ohne Abzug.")
    block(c, 297, 780, ["Geschäftsführerin: Ute Kästner · HRB 4471 Amtsgericht Herzfelde", "USt-IdNr. DE 298 114 560 · IBAN DE12 2605 0001 0044 1188 20"], 7, lead=10, align="c")
    c.save()


def h03():
    c = doc("holdout_03.pdf", None, "Quillstone Analytics LLC", "6450.00", None, letter)
    c.setFillGray(0.15)
    c.rect(0, c._pagesize[1] - 90, 612, 90, stroke=0, fill=1)
    c.setFillGray(1)
    T(c, 40, 52, "Quillstone Analytics LLC", 22, B)
    T(c, 572, 52, "Statement of Services / Invoice", 11, F, "r")
    c.setFillGray(0)
    block(c, 40, 120, ["2210 Harbor Row, Suite 400", "Port Ellery, ME 04019"])
    block(c, 360, 120, ["Invoice #  QA-00977", "Issued  06/05/2026", "Terms  Net 30"], 10, lead=15)
    block(c, 40, 180, ["CLIENT", "Tamarack Outdoor Supply Co.", "88 Spruce Street", "Alder Falls, VT 05701"])
    y = table(c, 260, [(40, "l"), (400, "r"), (480, "r"), (572, "r")], [
        ["Demand forecasting model, phase 2", "30", "$150.00", "$4,500.00"],
        ["Dashboard maintenance (May)", "1", "$750.00", "$750.00"],
        ["Staff training workshop", "8", "$150.00", "$1,200.00"]],
        ["Service", "Hours", "Rate", "Fee"])
    rule(c, y, 40, 572)
    T(c, 480, y + 24, "BALANCE DUE", 12, B, "r")
    T(c, 572, y + 24, "$6,450.00", 12, B, "r")
    T(c, 40, 740, "Thank you for your business. Questions: billing@quillstone.example", 8)
    c.save()


def h04():
    c = doc("holdout_04.pdf", "2026-09-08", "Praxis für Physiotherapie Sonnleitner", "312.00", "EUR")
    T(c, 297, 55, "Praxis für Physiotherapie Sonnleitner", 15, B, "c")
    T(c, 297, 70, "Marktgasse 9 · 83224 Oberwiesen · Steuernummer 156/204/11872", 8, align="c")
    rule(c, 80)
    block(c, 50, 115, ["Frau Annelie Drosch", "Birkenring 5", "83209 Seefelden"], 10, lead=13)
    T(c, 545, 115, "Oberwiesen, den 8. September 2026", 10, align="r")
    T(c, 50, 190, "Liquidation Nr. 318/26", 13, B)
    T(c, 50, 212, "Für die Behandlungen im August erlaube ich mir zu berechnen:", 10)
    y = table(c, 240, [(50, "l"), (140, "l"), (545, "r")], [
        ["04.08.2026", "Krankengymnastik (25 Min.)", "38,00"],
        ["11.08.2026", "Krankengymnastik (25 Min.)", "38,00"],
        ["18.08.2026", "Manuelle Therapie", "44,00"],
        ["25.08.2026", "Manuelle Therapie", "44,00"],
        ["27.08.2026", "Massage und Fango, 4er-Serie", "148,00"]],
        ["Datum", "Leistung", "EUR"])
    rule(c, y)
    T(c, 50, y + 20, "Zu zahlender Betrag", 11, B)
    T(c, 545, y + 20, "312,00 EUR", 11, B, "r")
    block(c, 50, y + 55, ["Umsatzsteuerfrei nach § 4 Nr. 14 UStG.", "Zahlbar innerhalb von 14 Tagen auf IBAN DE55 7115 0000 0020 3344 91."])
    c.save()


def h05():
    c = doc("holdout_05.pdf", "2026-07-22", "Alpenblick Druckerei AG", "1341.10", "CHF")
    T(c, 50, 55, "Alpenblick Druckerei AG", 18, B)
    T(c, 50, 70, "Industriestrasse 41, 6374 Buochwil · CHE-114.882.305 MWST", 8)
    block(c, 360, 110, ["Verein Seeufer Kultur", "z. H. Frau R. Imhof", "Hafenweg 2", "6006 Luzern"], 10, lead=13)
    block(c, 50, 180, ["Faktura 70551", "Datum 22. Juli 2026", "Ihre Bestellung vom 30.06.2026"], 10, lead=14)
    y = table(c, 250, [(50, "l"), (380, "r"), (545, "r")], [
        ["Programmheft A5, 32 Seiten, 4-farbig", "800 Stk.", "920.00"],
        ["Plakate F4, Affichenpapier", "60 Stk.", "228.00"],
        ["Gestaltung und Datenaufbereitung", "1 Psch.", "92.60"]],
        ["Artikel", "Auflage", "Betrag CHF"])
    rule(c, y)
    for i, (k, v) in enumerate([("Zwischensumme", "1'240.60"), ("MWST 8.1 %", "100.50"), ("Total CHF", "1'341.10")]):
        T(c, 340, y + 18 + 16 * i, k, 10, B if i == 2 else F)
        T(c, 545, y + 18 + 16 * i, v, 10, B if i == 2 else F, "r")
    T(c, 50, y + 90, "Zahlbar rein netto bis 21. August 2026. Besten Dank für Ihren Auftrag.")
    c.save()


def h06():
    c = doc("holdout_06.pdf", "2026-10-13", "Copperkettle Catering Co.", "1875.50", "EUR")
    block(c, 50, 50, ["INVOICE"], 28, B)
    block(c, 50, 100, ["Invoice number", "Invoice date", "Event date", "Due date"], lead=14)
    block(c, 160, 100, ["CK/26/188", "13-Oct-2026", "09-Oct-2026", "27-Oct-2026"], lead=14)
    block(c, 545, 50, ["Copperkettle Catering Co.", "5 Quayside Mews", "Galway H91 X2R4", "Ireland"], 10, lead=13, align="r")
    block(c, 50, 180, ["Customer", "Bramblewick Software Ltd", "Dock Street 30", "Galway"])
    y = table(c, 260, [(50, "l"), (380, "r"), (545, "r")], [
        ["Buffet lunch, per head", "60", "1,320.00"],
        ["Coffee and pastry service", "60", "330.00"],
        ["Staff (2 x 4 hrs)", "8", "200.00"]],
        ["Item", "Qty", "Line total (EUR)"])
    rule(c, y)
    rows = [("Net", "1,850.00"), ("VAT 13.5%", "249.75"), ("Gross total", "2,099.75"),
            ("Less deposit received 01-Sep-2026", "-224.25"), ("Amount payable", "EUR 1,875.50")]
    for i, (k, v) in enumerate(rows):
        T(c, 300, y + 18 + 16 * i, k, 10, B if i == 4 else F)
        T(c, 545, y + 18 + 16 * i, v, 10, B if i == 4 else F, "r")
    T(c, 50, 780, "Copperkettle Catering Co. is registered in Ireland, no. 648213. VAT IE 3648213KH.", 8)
    c.save()


def h07():
    c = doc("holdout_07.pdf", "2026-02-11", "Nordlicht IT-Service UG (haftungsbeschränkt)", None, None)
    T(c, 50, 50, "Nordlicht IT-Service UG (haftungsbeschränkt)", 13, B)
    T(c, 50, 65, "Speicherkai 18, 24937 Flensholm", 9)
    block(c, 50, 110, ["An", "Kanzlei Vosswinkel & Partner", "Rathausstraße 4", "24937 Flensholm"])
    block(c, 400, 110, ["Beleg: NL-26-044", "Ausgestellt am: 11.02.2026", "Leistungszeitraum: Januar 2026"])
    T(c, 50, 200, "Rechnung über IT-Dienstleistungen", 14, B)
    y = table(c, 235, [(50, "l"), (400, "r"), (545, "r")], [
        ["Fernwartung (Stunden)", "6,5", "552,50 €"],
        ["Backup-Lizenz, monatlich", "5", "60,00 €"],
        ["Austausch Netzwerk-Switch", "1", "187,50 €"]],
        ["Leistung", "Menge", "Netto"])
    rule(c, y)
    block(c, 360, y + 18, ["Summe netto", "USt. 19 %", "Gesamtbetrag"], 10, lead=15)
    block(c, 545, y + 18, ["800,00 €", "152,00 €", "952,00 €"], 10, lead=15, align="r")
    T(c, 50, y + 100, "Bitte zahlen Sie 925,00 € bis zum 25.02.2026 auf unser Konto.", 10)
    T(c, 50, 790, "IBAN DE90 2175 0000 0164 2201 77 · Amtsgericht Flensholm HRB 9912", 7)
    c.save()


def h08():
    c = doc("holdout_08.pdf", "2026-11-30", "Saguaro Freight Partners, Inc.", "4218.36", "USD", letter)
    T(c, 572, 45, "FREIGHT INVOICE", 16, B, "r")
    block(c, 572, 62, ["PRO # 5540-1182", "Invoice Date: Nov 30, 2026", "Ship Date: Nov 19, 2026"], align="r")
    block(c, 40, 45, ["Saguaro Freight Partners, Inc.", "900 Mesa Industrial Pkwy", "Dry Creek, AZ 85120"], 11, B, 14)
    block(c, 40, 120, ["SHIPPER", "Ironwood Ceramics", "Tucson, AZ"])
    block(c, 230, 120, ["CONSIGNEE", "Larkfield Home Stores", "Boise, ID"])
    block(c, 420, 120, ["BILL TO", "Ironwood Ceramics", "Accounts Payable"])
    y = table(c, 200, [(40, "l"), (350, "r"), (450, "r"), (572, "r")], [
        ["Palletized ceramic tile", "12", "18,400 lb", "3,610.00"],
        ["Fuel surcharge", "", "", "458.36"],
        ["Liftgate at delivery", "1", "", "150.00"]],
        ["Commodity / charge", "Pallets", "Weight", "Charge (USD)"])
    rule(c, y, 40, 572)
    T(c, 40, y + 22, "Please remit this amount:", 11, B)
    T(c, 572, y + 22, "4,218.36 USD", 13, B, "r")
    T(c, 306, 750, "Claims must be filed within 9 months of delivery. Interest of 1.5% per month on late balances.", 7, align="c")
    c.save()


def h09():
    c = doc("holdout_09.pdf", "2026-04-02", "Gärtnerei Morgentau", "482.75", "EUR")
    T(c, 50, 60, "Gärtnerei Morgentau", 22, "Times-Bold")
    T(c, 50, 76, "Inh. Selin Acar · Feldstraße 77 · 49191 Wiesenbruch", 9, "Times-Roman")
    block(c, 50, 120, ["Hausverwaltung Kranich GbR", "Postfach 11 20", "49074 Osnabrück"], 10, lead=13)
    T(c, 545, 120, "2. April 2026", 10, align="r")
    T(c, 50, 190, "Rechnung Nr. 57", 14, B)
    y = table(c, 225, [(50, "l"), (380, "r"), (450, "r"), (545, "r")], [
        ["Frühjahrsschnitt Hecke (Std.)", "6", "7 %", "270,00"],
        ["Stiefmütterchen, Topf 9 cm", "80", "7 %", "120,00"],
        ["Entsorgung Grünschnitt", "1", "19 %", "55,00"]],
        ["Arbeit / Ware", "Anzahl", "USt", "netto €"])
    rule(c, y)
    block(c, 330, y + 18, ["Netto gesamt", "USt 7 % auf 390,00", "USt 19 % auf 55,00"], 10, lead=15)
    block(c, 545, y + 18, ["445,00 €", "27,30 €", "10,45 €"], 10, lead=15, align="r")
    total_y = y + 72
    T(c, 330, total_y, "Endsumme", 12, B)
    T(c, 545, total_y, "482,75 €", 12, B, "r")
    T(c, 50, total_y + 50, "Vielen Dank! Zahlbar sofort ohne Abzug.", 10)
    c.save()


def h10():
    c = doc("holdout_10.pdf", None, "Studio Vellichor", "640.00", "GBP")
    T(c, 297, 70, "Studio Vellichor", 24, "Times-Italic", "c")
    T(c, 297, 88, "portrait & event photography · 31 Weir Street, Ludmouth LM2 7FE", 9, "Times-Roman", "c")
    rule(c, 100, 150, 445)
    block(c, 70, 140, ["For: The Harrowgate Players", "c/o D. Mbeki, Secretary", "Ludmouth Arts Centre"], 10, lead=14)
    block(c, 525, 140, ["Our ref. SV-114", "Invoice date: 03/04/2026"], 10, lead=14, align="r")
    y = table(c, 230, [(70, "l"), (525, "r")], [
        ["Dress rehearsal coverage, half day", "£420.00"],
        ["Edited digital gallery (60 images)", "£180.00"],
        ["Two framed prints", "£40.00"]],
        ["What", "Fee"], size=10, lead=18)
    rule(c, y, 70, 525)
    T(c, 525, y + 24, "Total  £640.00", 13, B, "r")
    T(c, 297, y + 80, "No VAT charged. Please pay within 21 days.", 9, align="c")
    c.save()


if __name__ == "__main__":
    for make in (h01, h02, h03, h04, h05, h06, h07, h08, h09, h10):
        make()
    (OUT / "expected.json").write_text(json.dumps(EXPECTED, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
