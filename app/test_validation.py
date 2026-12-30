
from pathlib import Path

import pandas as pd

from extraction.table_extractor import extract_tables
from reconstruction.table_merger import merge_tables
from validation.table_validator import validate_table


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = PROJECT_ROOT / "sample_data" / "table_report.pdf"


def get_validated_report():
    assert PDF_PATH.exists(), f"Test PDF not found: {PDF_PATH}"

    tables = extract_tables(str(PDF_PATH))
    assert len(tables) > 0, "No tables extracted from test PDF"

    final_table = merge_tables(tables)
    assert isinstance(final_table, pd.DataFrame)

    return validate_table(final_table)


def test_validation_returns_dictionary():
    report = get_validated_report()

    assert isinstance(report, dict)
    assert len(report) > 0


def test_validation_report_contains_expected_fields():
    report = get_validated_report()

    expected_fields = {
        "status",
        "total_rows",
        "total_columns",
        "missing_cells",
        "duplicate_rows",
        "issues",
    }

    assert expected_fields.issubset(report.keys())


def test_validation_report_has_valid_structure():
    report = get_validated_report()

    assert report["status"] in {"PASSED", "FAILED"}
    assert isinstance(report["total_rows"], int)
    assert isinstance(report["total_columns"], int)
    assert isinstance(report["missing_cells"], int)
    assert isinstance(report["duplicate_rows"], int)
    assert isinstance(report["issues"], list)


def main():
    pdf_path = str(PDF_PATH)

    print("=" * 55)
    print(" TABLE VALIDATION ENGINE")
    print("=" * 55)

    tables = extract_tables(pdf_path)
    final_table = merge_tables(tables)
    report = validate_table(final_table)

    print("\nVALIDATION REPORT")
    print("-" * 55)

    for key, value in report.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
