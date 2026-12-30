
import io
from pathlib import Path

import pymupdf
from PIL import Image

from extraction.ocr_table_extractor import extract_ocr_rows

ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = ROOT / "sample_data" / "scanned_banking_report.pdf"


def test_scanned_banking_pdf_exists():
    assert PDF_PATH.exists()


def test_first_page_ocr_rows_are_extracted():
    document = pymupdf.open(PDF_PATH)

    try:
        page = document[0]

        pix = page.get_pixmap(
            matrix=pymupdf.Matrix(2, 2),
            alpha=False
        )

        image = Image.open(
            io.BytesIO(pix.tobytes("png"))
        ).convert("RGB")

        rows = extract_ocr_rows(image)

        assert isinstance(rows, list)
        assert rows

        for row in rows:
            assert isinstance(row, list)
            assert row

            for word in row:
                assert word["text"].strip()
                assert word["x"] >= 0
                assert word["y"] >= 0

    finally:
        document.close()
