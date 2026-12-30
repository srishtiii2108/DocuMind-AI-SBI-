
from pathlib import Path

import pandas as pd

from extraction.table_extractor import extract_tables
from reconstruction.table_merger import merge_tables
from export.table_exporter import export_to_excel


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = PROJECT_ROOT / "sample_data" / "table_report.pdf"


def get_reconstructed_table():
    """Extract and reconstruct the sample PDF."""

    assert PDF_PATH.exists(), f"Test PDF not found: {PDF_PATH}"

    extracted_tables = extract_tables(str(PDF_PATH))

    assert len(extracted_tables) > 0, "No tables extracted from PDF."

    return merge_tables(extracted_tables)


def test_reconstruction_returns_dataframe():
    """Verify that table reconstruction returns valid data."""

    final_table = get_reconstructed_table()

    assert isinstance(final_table, pd.DataFrame)
    assert not final_table.empty
    assert len(final_table.columns) > 0


def test_reconstructed_table_has_valid_dimensions():
    """Verify reconstructed rows and columns."""

    final_table = get_reconstructed_table()

    assert len(final_table) > 0
    assert len(final_table.columns) > 0


def test_excel_export(tmp_path):
    """Verify Excel export without modifying project output files."""

    final_table = get_reconstructed_table()

    output_path = tmp_path / "test_reconstructed_table.xlsx"

    saved_file = export_to_excel(final_table, str(output_path))

    assert Path(saved_file).exists()
    assert Path(saved_file).stat().st_size > 0


def main():
    pdf_path = str(PDF_PATH)

    print("=" * 55)
    print(" MULTI-PAGE TABLE RECONSTRUCTION")
    print("=" * 55)

    extracted_tables = extract_tables(pdf_path)

    print("\nTables detected:", len(extracted_tables))

    final_table = merge_tables(extracted_tables)

    print("\nRECONSTRUCTED TABLE")
    print("-" * 55)

    print(final_table.to_string(index=False))

    print("\nTotal reconstructed rows:", len(final_table))
    print("Total columns:", len(final_table.columns))

    output_path = PROJECT_ROOT / "outputs" / "reconstructed_table.xlsx"
    saved_file = export_to_excel(final_table, str(output_path))

    print("\nExcel file exported successfully!")
    print("Saved at:", saved_file)


if __name__ == "__main__":
    main()
