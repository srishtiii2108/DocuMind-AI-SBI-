
from pathlib import Path

import pandas as pd

from extraction.table_extractor import extract_tables


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = PROJECT_ROOT / "sample_data" / "table_report.pdf"


def test_extract_tables_returns_results():
    """Check that the extraction engine returns at least one table."""

    assert PDF_PATH.exists(), f"Test PDF not found: {PDF_PATH}"

    tables = extract_tables(str(PDF_PATH))

    assert isinstance(tables, list)
    assert len(tables) > 0


def test_extracted_tables_have_valid_structure():
    """Check the structure and DataFrame content of extracted tables."""

    tables = extract_tables(str(PDF_PATH))

    for table in tables:
        assert "page_number" in table
        assert "table_number" in table
        assert "data" in table
        assert isinstance(table["data"], pd.DataFrame)


def main():
    print("=" * 55)
    print(" TABLE EXTRACTION ENGINE")
    print("=" * 55)

    tables = extract_tables(str(PDF_PATH))

    print(f"\nTotal tables extracted: {len(tables)}")

    for table in tables:
        print("\n" + "-" * 55)
        print("Page:", table["page_number"])
        print("Table:", table["table_number"])

        print("\nExtracted Data:")
        print(table["data"].to_string(index=False))

        print("\nDataFrame Information:")
        table["data"].info()


if __name__ == "__main__":
    main()
