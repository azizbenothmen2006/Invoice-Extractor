"""Read the text of a PDF as a list of lines."""
import pdfplumber


def read_lines(path):
    with pdfplumber.open(path) as pdf:
        text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    return [line.strip() for line in text.splitlines() if line.strip()]
