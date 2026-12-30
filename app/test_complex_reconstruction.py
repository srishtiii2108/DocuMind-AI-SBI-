
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from extraction.table_extractor import extract_tables
from reconstruction.table_merger import reconstruct_table_groups
from export.table_exporter import export_table_groups_to_excel

from validation.table_validator import validate_table

from validation.financial_validator import (
    validate_balance_sheet,
    validate_profit_and_loss
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

PDF_PATH = PROJECT_ROOT / "sample_data" / "complex_banking_report.pdf"

OUTPUT_PATH = PROJECT_ROOT / "outputs" / "complex_reconstructed_tables.xlsx"

SHEET_NAMES = [
    "Balance Sheet",
    "Profit and Loss",
    "Asset Quality",
    "Provisioning",
    "Deposits and Advances",
    "Cash Flow"
]

EXPECTED_PAGE_GROUPS = [
    (1, 2),
    (3, 3),
    (4, 4),
    (4, 4),
    (5, 5),
    (6, 7)
]


def get_reconstructed_groups():
    assert PDF_PATH.exists(), f"Test PDF not found: {PDF_PATH}"

    extracted_tables = extract_tables(str(PDF_PATH))

    assert len(extracted_tables) > 0, "No tables extracted from PDF."

    # Disable GenAI during automated regression tests.
    return reconstruct_table_groups(
        extracted_tables,
        use_genai=False
    )


def test_complex_reconstruction_returns_expected_groups():
    groups = get_reconstructed_groups()

    actual_page_groups = [
        (group["start_page"], group["end_page"])
        for group in groups
    ]

    assert actual_page_groups == EXPECTED_PAGE_GROUPS


def test_reconstructed_groups_have_valid_dataframes():
    groups = get_reconstructed_groups()

    assert len(groups) == len(EXPECTED_PAGE_GROUPS)

    for group in groups:
        assert "data" in group
        assert isinstance(group["data"], pd.DataFrame)
        assert not group["data"].empty
        assert len(group["data"].columns) > 0
        assert "source_tables" in group


def test_structural_and_financial_validators():
    groups = get_reconstructed_groups()

    valid_statuses = {"PASSED", "FAILED", "NOT APPLICABLE"}

    for group in groups:
        df = group["data"]

        structural_result = validate_table(df)

        assert isinstance(structural_result, dict)
        assert structural_result["status"] in {"PASSED", "FAILED"}
        assert structural_result["total_rows"] == len(df)
        assert structural_result["total_columns"] == len(df.columns)

        balance_result = validate_balance_sheet(df)
        profit_result = validate_profit_and_loss(df)

        for result in [balance_result, profit_result]:
            assert isinstance(result, dict)
            assert result["status"] in valid_statuses
            assert "check" in result
            assert "message" in result

            if "details" in result:
                assert isinstance(result["details"], list)


def test_excel_export_creates_all_worksheets(tmp_path):
    groups = get_reconstructed_groups()

    output_path = tmp_path / "complex_reconstruction_test.xlsx"

    saved_file = export_table_groups_to_excel(
        groups,
        str(output_path),
        SHEET_NAMES
    )

    assert Path(saved_file).exists()
    assert Path(saved_file).stat().st_size > 0

    workbook = load_workbook(saved_file, read_only=True)

    assert workbook.sheetnames == SHEET_NAMES
    assert len(workbook.sheetnames) == len(groups)

    workbook.close()


def test_excel_export_rejects_mismatched_sheet_names(tmp_path):
    groups = get_reconstructed_groups()

    output_path = tmp_path / "invalid_export.xlsx"

    try:
        export_table_groups_to_excel(
            groups,
            str(output_path),
            ["Only One Sheet"]
        )
    except ValueError as error:
        assert "Number of sheet names must match" in str(error)
    else:
        raise AssertionError("Expected ValueError was not raised.")


def main():

    print("=" * 65)
    print(" COMPLEX BANKING REPORT - TABLE RECONSTRUCTION")
    print("=" * 65)

    # Step 1: Extract tables from the PDF.
    extracted_tables = extract_tables(str(PDF_PATH))

    print("\nTotal extracted tables:", len(extracted_tables))

    # Step 2: Reconstruct logical table groups.
    reconstructed_groups = reconstruct_table_groups(
        extracted_tables
    )

    # Step 3: Perform structural and financial validation.
    print("\n" + "=" * 65)
    print(" AUTOMATED TABLE VALIDATION")
    print("=" * 65)

    for index, group in enumerate(reconstructed_groups, start=1):

        df = group["data"]

        validation_result = validate_table(df)

        print("\n" + "-" * 65)
        print(f"TABLE GROUP {index}")
        print("-" * 65)

        print("Pages:", group["start_page"], "-", group["end_page"])

        print("\nSTRUCTURAL VALIDATION")
        print("Status:", validation_result["status"])
        print("Rows:", validation_result["total_rows"])
        print("Columns:", validation_result["total_columns"])
        print("Missing Cells:", validation_result["missing_cells"])
        print("Duplicate Rows:", validation_result["duplicate_rows"])
        print("Issues:", validation_result["issues"])

        balance_result = validate_balance_sheet(df)
        profit_result = validate_profit_and_loss(df)

        print("\nFINANCIAL VALIDATION")

        for result in [balance_result, profit_result]:

            print(f"\n{result['check']}: {result['status']}")
            print("Message:", result["message"])

            for detail in result.get("details", []):
                print("Details:", detail)

    # Step 4: Display reconstructed table groups.
    print("\n" + "=" * 65)
    print(" RECONSTRUCTED TABLE GROUPS")
    print("=" * 65)

    for index, group in enumerate(reconstructed_groups, start=1):

        df = group["data"]

        print("\n" + "-" * 65)
        print(f"RECONSTRUCTED GROUP {index}")
        print("-" * 65)

        print(
            f"Pages: {group['start_page']} - "
            f"{group['end_page']}"
        )

        print("Source tables:", group["source_tables"])
        print("Shape:", df.shape)
        print("Columns:", list(df.columns))

        print("\nReconstructed Data:")
        print(df.to_string(index=False))

    # Step 5: Verify expected reconstruction.
    actual_page_groups = [
        (group["start_page"], group["end_page"])
        for group in reconstructed_groups
    ]

    print("\n" + "=" * 65)
    print(" RECONSTRUCTION TEST RESULTS")
    print("=" * 65)

    print("Expected groups:", len(EXPECTED_PAGE_GROUPS))
    print("Actual groups:", len(reconstructed_groups))

    if actual_page_groups == EXPECTED_PAGE_GROUPS:

        print("\nSUCCESS: All 6 table groups reconstructed correctly!")

    else:

        print("\nWARNING: Reconstruction does not match expectations.")
        print("Expected:", EXPECTED_PAGE_GROUPS)
        print("Actual:", actual_page_groups)

        raise AssertionError(
            "Complex banking report reconstruction failed."
        )

    # Step 6: Export all reconstructed groups to Excel.
    excel_path = export_table_groups_to_excel(
        reconstructed_groups,
        str(OUTPUT_PATH),
        SHEET_NAMES
    )

    print("\n" + "=" * 65)
    print(" EXCEL EXPORT RESULTS")
    print("=" * 65)

    print("Excel file created successfully!")
    print("Output path:", excel_path)
    print("Total worksheets:", len(reconstructed_groups))

    for sheet_name in SHEET_NAMES:
        print("Worksheet:", sheet_name)


if __name__ == "__main__":
    main()
