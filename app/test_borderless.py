
from pathlib import Path

import pandas as pd

from extraction.table_extractor import extract_tables


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = PROJECT_ROOT / "sample_data" / "continued_report.pdf"


def get_borderless_tables():
    """Extract tables from the borderless sample PDF."""

    assert PDF_PATH.exists(), f"Test PDF not found: {PDF_PATH}"

    tables = extract_tables(str(PDF_PATH))

    assert isinstance(tables, list)
    return tables


def test_borderless_pdf_returns_tables():
    """Verify that the sample PDF produces extracted tables."""

    tables = get_borderless_tables()

    assert len(tables) > 0


def test_borderless_tables_have_valid_structure():
    """Verify the structure of extracted table data."""

    tables = get_borderless_tables()

    for table in tables:
        assert "page_number" in table
        assert "table_number" in table
        assert "data" in table
        assert isinstance(table["data"], pd.DataFrame)
        assert not table["data"].empty


def main():
    print("=" * 55)
    print(" BORDERLESS TABLE EXTRACTION TEST")
    print("=" * 55)

    tables = extract_tables(str(PDF_PATH))

    print("\nTotal tables extracted:", len(tables))

    for table in tables:
        print("\nPage:", table["page_number"])
        print("\nExtracted Data:")
        print(table["data"].to_string(index=False))


if __name__ == "__main__":
    main()
