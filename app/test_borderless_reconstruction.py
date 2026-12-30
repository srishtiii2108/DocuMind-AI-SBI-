
from pathlib import Path

import pandas as pd

from extraction.table_extractor import extract_tables
from reconstruction.table_merger import merge_tables
from validation.table_validator import validate_table
from export.table_exporter import export_to_excel


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = PROJECT_ROOT / "sample_data" / "continued_report.pdf"


def get_reconstructed_table():
    assert PDF_PATH.exists(), f"Test PDF not found: {PDF_PATH}"

    tables = extract_tables(str(PDF_PATH))

    assert len(tables) > 0, "No tables extracted from PDF."

    return merge_tables(tables)


def test_borderless_reconstruction_returns_dataframe():
    final_table = get_reconstructed_table()

    assert isinstance(final_table, pd.DataFrame)
    assert not final_table.empty
    assert len(final_table.columns) > 0


def test_reconstructed_table_passes_validation():
    final_table = get_reconstructed_table()

    report = validate_table(final_table)

    assert isinstance(report, dict)
    assert report["status"] == "PASSED"
    assert report["total_rows"] > 0
    assert report["total_columns"] > 0
    assert report["missing_cells"] == 0
    assert report["duplicate_rows"] == 0
    assert report["issues"] == []


def test_borderless_excel_export(tmp_path):
    final_table = get_reconstructed_table()

    output_path = tmp_path / "borderless_test.xlsx"
    saved_file = export_to_excel(final_table, str(output_path))

    assert Path(saved_file).exists()
    assert Path(saved_file).stat().st_size > 0


def main():
    print("=" * 55)
    print(" BORDERLESS TABLE RECONSTRUCTION")
    print("=" * 55)

    tables = extract_tables(str(PDF_PATH))

    print("\nTables extracted:", len(tables))

    final_table = merge_tables(tables)

    print("\nRECONSTRUCTED TABLE")
    print("-" * 55)
    print(final_table.to_string(index=False))

    report = validate_table(final_table)

    print("\nVALIDATION REPORT")
    print(report)

    output_path = PROJECT_ROOT / "outputs" / "borderless_reconstructed.xlsx"
    saved_file = export_to_excel(final_table, str(output_path))

    print("\nExcel exported:", saved_file)


if __name__ == "__main__":
    main()
