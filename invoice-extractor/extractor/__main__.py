"""Command line: python -m extractor FOLDER [-o invoices.xlsx]"""
import argparse
from pathlib import Path

from extractor.excel import write_excel
from extractor.fields import extract
from extractor.pdf_text import read_lines


def process(path):
    """Read one PDF. A broken file must not stop the other invoices."""
    try:
        lines = read_lines(path)
    except Exception:  # pdfplumber raises many different error types
        lines, problem = [], "could not read the PDF"
    else:
        problem = "" if lines else "no text in PDF (scanned image?)"
    row = extract(lines)
    if problem:
        row["reason"] = problem
    return {"file": path.name, **row}


def main():
    parser = argparse.ArgumentParser(prog="extractor", description="Invoices to Excel")
    parser.add_argument("folder", type=Path, help="folder with PDF invoices")
    parser.add_argument("-o", "--output", default="invoices.xlsx", help="Excel file")
    args = parser.parse_args()

    if not args.folder.is_dir():
        parser.error(f"not a folder: {args.folder}")
    files = sorted(p for p in args.folder.iterdir() if p.suffix.lower() == ".pdf")
    if not files:
        parser.error(f"no PDF files in {args.folder}")

    rows = [process(path) for path in files]
    write_excel(rows, args.output)
    ok = sum(row["status"] == "OK" for row in rows)
    print(f"{len(rows)} invoices: {ok} OK, {len(rows) - ok} need review -> {args.output}")


if __name__ == "__main__":
    main()
