import io
from pathlib import Path

from web.app import app

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "dev" / "01_en_simple.pdf"


def test_upload_shows_the_result():
    data = {"invoices": (io.BytesIO(SAMPLE.read_bytes()), "01_en_simple.pdf")}
    page = app.test_client().post("/", data=data).get_data(as_text=True)
    assert "Brightwater Supplies Ltd" in page
    assert "Download Excel" in page


def test_upload_without_pdf_shows_a_message():
    data = {"invoices": (io.BytesIO(b"hello"), "notes.txt")}
    page = app.test_client().post("/", data=data).get_data(as_text=True)
    assert "at least one PDF" in page
