"""Small upload page: python -m web.app, then open http://127.0.0.1:5000"""
import base64
import io
import tempfile
from pathlib import Path

from flask import Flask, render_template, request

from extractor.__main__ import process
from extractor.excel import write_excel

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20 MB per upload


@app.route("/", methods=["GET", "POST"])
def index():
    rows, excel, error = [], None, None
    if request.method == "POST":
        uploads = [f for f in request.files.getlist("invoices")
                   if f.filename.lower().endswith(".pdf")]
        if not uploads:
            error = "Please choose at least one PDF file."
        else:
            # The files are deleted as soon as the block ends
            with tempfile.TemporaryDirectory() as folder:
                for number, upload in enumerate(uploads):
                    # Our own file name on disk: never trust the uploaded one
                    path = Path(folder) / f"{number}.pdf"
                    upload.save(path)
                    rows.append({**process(path), "file": Path(upload.filename).name})
            buffer = io.BytesIO()
            write_excel(rows, buffer)
            excel = base64.b64encode(buffer.getvalue()).decode()
    return render_template("index.html", rows=rows, excel=excel, error=error)


if __name__ == "__main__":
    app.run()  # reachable from this computer only
