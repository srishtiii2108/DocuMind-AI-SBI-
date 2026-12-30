
from pathlib import Path

import pytest

from ingestion.pdf_loader import load_pdf
from reconstruction.ocr_table_merger import merge_ocr_tables

ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = ROOT / "sample_data" / "scanned_multipage_banking_report.pdf"


@pytest.fixture(scope="module")
def extraction_result():
    return load_pdf(str(PDF_PATH))


@pytest.fixture(scope="module")
def merged_table(extraction_result):
    return merge_ocr_tables(extraction_result["pages"])


def test_multipage_pdf_exists():
    assert PDF_PATH.exists()


def test_pdf_has_two_scanned_pages(extraction_result):
    assert extraction_result["total_pages"] == 2

    assert all(
        page["extraction_method"] == "OCR"
        for page in extraction_result["pages"]
    )


def test_ocr_extracts_text_from_each_page(extraction_result):
    assert all(
        page["has_text"]
        for page in extraction_result["pages"]
    )

    assert all(
        page["text"].strip()
        for page in extraction_result["pages"]
    )


def test_tables_are_reconstructed_on_each_page(extraction_result):
    for page in extraction_result["pages"]:
        table = page["ocr_table"]

        assert table is not None
        assert len(table["columns"]) >= 2
        assert table["data"]
        assert len(table["shape"]) == 2


def test_multipage_tables_merge_successfully(merged_table):
    assert not merged_table.empty
    assert merged_table.shape == (8, 5)


def test_merged_table_preserves_customer_records(merged_table):
    assert "Customer ID" in merged_table.columns
    assert merged_table["Customer ID"].nunique() == 8

    assert merged_table["source_page"].tolist() == [
        1, 1, 1, 1, 2, 2, 2, 2
    ]


def test_incompatible_tables_are_not_merged():
    pages = [
        {
            "page_number": 1,
            "ocr_table": {
                "columns": ["Customer ID", "Name"],
                "data": [{"Customer ID": "1001", "Name": "A"}]
            }
        },
        {
            "page_number": 2,
            "ocr_table": {
                "columns": ["Account ID", "Balance"],
                "data": [{"Account ID": "2001", "Balance": "500"}]
            }
        }
    ]

    with pytest.raises(ValueError, match="Incompatible table structures"):
        merge_ocr_tables(pages)
