
import io
from pathlib import Path

import pymupdf
import pytest
from PIL import Image

from extraction.ocr_table_extractor import extract_ocr_rows
from extraction.key_value_parser import parse_key_value_rows


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = PROJECT_ROOT / "sample_data" / "scanned_banking_report.pdf"


def make_row(text):
    """Convert a text line into the OCR word format expected by the parser."""
    return [{"text": word} for word in text.split()]


def get_reconstructed_records():
    assert PDF_PATH.exists(), f"Test PDF not found: {PDF_PATH}"

    document = pymupdf.open(str(PDF_PATH))

    try:
        page = document[0]

        pix = page.get_pixmap(
            matrix=pymupdf.Matrix(2, 2),
            alpha=False
        )

        image = Image.open(
            io.BytesIO(pix.tobytes("png"))
        )

        rows = extract_ocr_rows(image)
        return parse_key_value_rows(rows)

    finally:
        document.close()


def test_parser_creates_records_from_customer_ids():
    rows = [
        make_row("Customer ID: 1001"),
        make_row("Customer Name: Aarav Mehta"),
        make_row("Loan Amount: 420000"),
        make_row("Customer ID: 1002"),
        make_row("Customer Name: Diya Shah"),
        make_row("Loan Amount: 380000"),
    ]

    records = parse_key_value_rows(rows)

    assert len(records) == 2
    assert records[0]["Customer ID"] == "1001"
    assert records[1]["Customer ID"] == "1002"


def test_parser_preserves_customer_fields():
    rows = [
        make_row("Customer ID: 1001"),
        make_row("Customer Name: Aarav Mehta"),
        make_row("Loan Amount: 420000"),
        make_row("Status: Active"),
    ]

    records = parse_key_value_rows(rows)

    assert records[0]["Customer Name"] == "Aarav Mehta"
    assert records[0]["Loan Amount"] == "420000"
    assert records[0]["Status"] == "Active"


def test_parser_ignores_rows_without_colons():
    rows = [
        make_row("Report Date 2026"),
        make_row("Customer ID: 1001"),
        make_row("Customer Name: Aarav Mehta"),
        make_row("Some unrelated text"),
    ]

    records = parse_key_value_rows(rows)

    assert len(records) == 1
    assert "Report Date 2026" not in records[0]
    assert "Some unrelated text" not in records[0]


def test_parser_handles_empty_input():
    assert parse_key_value_rows([]) == []


def test_parser_preserves_colons_inside_values():
    rows = [
        make_row("Customer ID: 1001"),
        make_row("Reference: Branch: Mumbai"),
    ]

    records = parse_key_value_rows(rows)

    assert records[0]["Reference"] == "Branch: Mumbai"


def test_scanned_pdf_reconstructs_two_customer_records():
    records = get_reconstructed_records()

    assert len(records) == 2
    assert all(isinstance(record, dict) for record in records)
    assert all("Customer ID" in record for record in records)


def main():
    records = get_reconstructed_records()

    print("\nRECONSTRUCTED CUSTOMER RECORDS:\n")

    for index, record in enumerate(records, start=1):
        print(f"\nCUSTOMER {index}")

        for key, value in record.items():
            print(f"{key}: {value}")

    print("\nTOTAL RECORDS:", len(records))

    if len(records) == 2:
        print("\nKEY-VALUE RECONSTRUCTION PASSED!")
    else:
        print("\nRECONSTRUCTION NEEDS IMPROVEMENT")


if __name__ == "__main__":
    main()
