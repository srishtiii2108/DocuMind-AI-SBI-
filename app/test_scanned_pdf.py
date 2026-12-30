
from pathlib import Path

import pytest

from ingestion.ocr_pdf_loader import load_scanned_pdf

ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = ROOT / "sample_data" / "scanned_banking_report.pdf"


@pytest.fixture(scope="module")
def scanned_result():
    return load_scanned_pdf(str(PDF_PATH))


def test_scanned_pdf_exists():
    assert PDF_PATH.exists()


def test_scanned_pdf_page_count(scanned_result):
    assert scanned_result["total_pages"] > 0
    assert len(scanned_result["pages"]) == scanned_result["total_pages"]


def test_scanned_pdf_page_metadata(scanned_result):
    for page in scanned_result["pages"]:
        assert page["page_number"] >= 1
        assert page["width"] > 0
        assert page["height"] > 0
        assert isinstance(page["text"], str)
        assert page["has_text"] == bool(page["text"])


def test_scanned_pdf_contains_ocr_text(scanned_result):
    assert any(page["has_text"] for page in scanned_result["pages"])


def test_missing_pdf_raises_error(tmp_path):
    missing_pdf = tmp_path / "missing.pdf"

    with pytest.raises(FileNotFoundError):
        load_scanned_pdf(str(missing_pdf))


def test_non_pdf_input_is_rejected(tmp_path):
    text_file = tmp_path / "sample.txt"
    text_file.write_text("not a PDF", encoding="utf-8")

    with pytest.raises(ValueError):
        load_scanned_pdf(str(text_file))
