"""Write the result rows to an Excel file."""
from openpyxl import Workbook
from openpyxl.styles import Font

COLUMNS = ["file", "date", "vendor", "total", "currency", "status", "reason"]
WIDTHS = [30, 12, 32, 12, 10, 14, 60]


def write_excel(rows, path):
    book = Workbook()
    sheet = book.active
    sheet.title = "Invoices"
    sheet.append([name.capitalize() for name in COLUMNS])
    for row in rows:
        sheet.append([row[name] for name in COLUMNS])
        cells = sheet[sheet.max_row]
        for cell in cells:
            if isinstance(cell.value, str):
                cell.data_type = "s"  # text from a PDF must never run as a formula
        cells[1].number_format = "dd.mm.yyyy"
        cells[3].number_format = "#,##0.00"
    for cell, width in zip(sheet[1], WIDTHS):
        cell.font = Font(bold=True)
        sheet.column_dimensions[cell.column_letter].width = width
    sheet.freeze_panes = "A2"
    book.save(path)
