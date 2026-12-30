
from pathlib import Path

import pandas as pd

from extraction.table_extractor import extract_tables


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = PROJECT_ROOT / "sample_data" / "complex_banking_report.pdf"


def get_complex_tables():
    assert PDF_PATH.exists(), f"Test PDF not found: {PDF_PATH}"

    tables = extract_tables(str(PDF_PATH))

    assert isinstance(tables, list)

    return tables


def test_complex_pdf_returns_tables():
    tables = get_complex_tables()

    assert len(tables) > 0, "No tables extracted from complex banking report."


def test_complex_tables_have_valid_structure():
    tables = get_complex_tables()

    for table in tables:
        assert "page_number" in table
        assert "table_number" in table
        assert "data" in table

        assert isinstance(table["data"], pd.DataFrame)
        assert not table["data"].empty
        assert len(table["data"].columns) > 0


def test_complex_tables_have_valid_page_numbers():
    tables = get_complex_tables()

    for table in tables:
        assert isinstance(table["page_number"], int)
        assert table["page_number"] >= 1


def main():
    print("=" * 60)
    print(" COMPLEX BANKING REPORT - TABLE EXTRACTION")
    print("=" * 60)

    tables = extract_tables(str(PDF_PATH))

    print("\nTotal tables extracted:", len(tables))

    for index, table in enumerate(tables, start=1):
        print("\n" + "-" * 60)
        print("Table:", index)
        print("Page:", table["page_number"])
        print("Rows:", len(table["data"]))
        print("Columns:", len(table["data"].columns))

        print("\nColumn Headers:")
        print(list(table["data"].columns))

        print("\nExtracted Data:")
        print(table["data"].to_string(index=False))


if __name__ == "__main__":
    main()
