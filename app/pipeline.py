
from pathlib import Path
import pandas as pd

from ingestion.pdf_loader import load_pdf

from reconstruction.table_merger import reconstruct_table_groups

from validation.table_validator import validate_table
from validation.financial_validator import (
    validate_balance_sheet,
    validate_profit_and_loss
)

from export.table_exporter import export_table_groups_to_excel


# ============================================================
# 1. PDF INPUT VALIDATION
# ============================================================

def validate_pdf_input(pdf_path: str) -> Path:
    """
    Validate PDF path and file extension.
    """

    path = Path(pdf_path)

    if not path.exists():
        raise FileNotFoundError(
            f"PDF file not found: {path}"
        )

    if not path.is_file():
        raise ValueError(
            f"Provided path is not a file: {path}"
        )

    if path.suffix.lower() != ".pdf":
        raise ValueError(
            "Only PDF files are supported."
        )

    return path


# ============================================================
# 2. UNIFIED NATIVE + OCR EXTRACTION
# ============================================================


def extract_pdf_document(pdf_path: str) -> dict:
    """
    Extract tables while preserving complete page-level content.
    """

    path = validate_pdf_input(pdf_path)

    print("\n" + "=" * 60)
    print("PDF DOCUMENT EXTRACTION")
    print("=" * 60)

    print(f"Processing PDF: {path.name}")
    print("Starting native + OCR extraction...")

    pdf_result = load_pdf(str(path))

    extracted_tables = pdf_result.get("extracted_tables", [])
    valid_tables = []

    for table in extracted_tables:
        df = table.get("data")

        if not isinstance(df, pd.DataFrame) or df.empty:
            continue

        valid_tables.append(table)

        print(
            f"Page: {table.get('page_number')} | "
            f"Table: {table.get('table_number')} | "
            f"Source: {table.get('source', 'UNKNOWN')} | "
            f"Shape: {df.shape}"
        )

    native_count = sum(
        table.get("source") == "NATIVE"
        for table in valid_tables
    )

    ocr_count = sum(
        table.get("source") == "OCR"
        for table in valid_tables
    )

    print("\nEXTRACTION SUMMARY")
    print("Total pages:", pdf_result.get("total_pages", 0))
    print("Native tables:", native_count)
    print("OCR tables:", ocr_count)
    print("Total valid tables:", len(valid_tables))

    return {
        "file_name": pdf_result.get("file_name", path.name),
        "total_pages": pdf_result.get("total_pages", 0),
        "pages": pdf_result.get("pages", []),
        "extracted_tables": valid_tables
    }


def extract_pdf_tables(pdf_path: str) -> list:
    """
    Backward-compatible table-only extraction function.
    """

    document = extract_pdf_document(pdf_path)

    return document["extracted_tables"]



# ============================================================
# 3. TABLE RECONSTRUCTION
# ============================================================

def reconstruct_tables(
    extracted_tables: list,
    use_genai: bool = False
) -> list:
    """
    Reconstruct logical tables from extracted page-level tables.

    GenAI is optional and disabled by default.
    """

    print("\n" + "=" * 60)
    print("TABLE RECONSTRUCTION")
    print("=" * 60)

    if not extracted_tables:
        return []

    reconstructed_groups = reconstruct_table_groups(
        extracted_tables,
        use_genai=use_genai
    )

    print(
        "Total reconstructed table groups:",
        len(reconstructed_groups)
    )

    return reconstructed_groups


# ============================================================
# 4. FINANCIAL TABLE IDENTIFICATION
# ============================================================

def identify_financial_table(df: pd.DataFrame) -> str:
    """
    Identify whether a reconstructed table is a
    Balance Sheet or Profit and Loss statement.
    """

    if df is None or df.empty:
        return "OTHER"

    table_text = " ".join(
        str(value)
        for value in df.to_numpy().flatten()
    ).lower()

    balance_sheet_keywords = [
        "balance sheet",
        "total assets",
        "total liabilities",
        "shareholders equity"
    ]

    profit_loss_keywords = [
        "profit and loss",
        "profit & loss",
        "income statement",
        "profit before tax",
        "profit after tax"
    ]

    if any(
        keyword in table_text
        for keyword in balance_sheet_keywords
    ):
        return "BALANCE_SHEET"

    if any(
        keyword in table_text
        for keyword in profit_loss_keywords
    ):
        return "PROFIT_AND_LOSS"

    return "OTHER"


# ============================================================
# 5. RECONSTRUCTED TABLE VALIDATION
# ============================================================

def validate_reconstructed_tables(
    reconstructed_groups: list
) -> list:
    """
    Perform structural validation and applicable
    financial validation on reconstructed tables.
    """

    print("\n" + "=" * 60)
    print("TABLE VALIDATION")
    print("=" * 60)

    validation_results = []

    for index, group in enumerate(
        reconstructed_groups,
        start=1
    ):

        df = group.get("data")

        if not isinstance(df, pd.DataFrame):
            continue

        if df.empty:
            continue

        print(f"\nValidating Table Group {index}")

        # Structural validation
        structural_result = validate_table(df,group)

        financial_type = identify_financial_table(df)

        financial_result = None

        # Financial validation
        if financial_type == "BALANCE_SHEET":

            financial_result = validate_balance_sheet(df)

        elif financial_type == "PROFIT_AND_LOSS":

            financial_result = validate_profit_and_loss(df)

        result = {
            "table_group": index,
            "financial_type": financial_type,
            "structural_validation": structural_result,
            "financial_validation": financial_result
        }

        validation_results.append(result)

        print("Financial type:", financial_type)
        print("Structural validation:", structural_result)

        if financial_result is not None:
            print("Financial validation:", financial_result)

    print("\nValidation completed.")

    return validation_results


# ============================================================
# 6. EXCEL EXPORT
# ============================================================

def export_reconstructed_tables(
    reconstructed_groups: list,
    output_path: str
) -> str:
    """
    Export reconstructed table groups into an Excel workbook.
    """

    print("\n" + "=" * 60)
    print("EXCEL EXPORT")
    print("=" * 60)

    if not reconstructed_groups:
        raise ValueError(
            "No reconstructed tables available for export."
        )

    output_file = Path(output_path)

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    export_table_groups_to_excel(
        reconstructed_groups,
        str(output_file)
    )

    if not output_file.exists():
        raise RuntimeError(
            "Excel export did not create the expected file."
        )

    print("Excel exported successfully!")
    print("Output:", output_file.resolve())

    return str(output_file)


# ============================================================
# 7. COMPLETE PDF PROCESSING PIPELINE
# ============================================================

def run_pipeline(
    pdf_path: str,
    output_path: str = "outputs/reconstructed_banking_report.xlsx",
    use_genai: bool = False
) -> dict:
    """
    Complete processing pipeline:

    1. Validate PDF
    2. Extract native and OCR tables
    3. Reconstruct logical tables
    4. Validate reconstructed tables
    5. Export Excel workbook
    """

    print("\n")
    print("=" * 60)
    print("INTELLIGENT MULTI-PAGE TABLE EXTRACTION")
    print("AND RECONSTRUCTION PIPELINE")
    print("=" * 60)

    # Step 1: Validate input
    path = validate_pdf_input(pdf_path)

    # Step 2: Extract tables
    document_data = extract_pdf_document(str(path))

    extracted_tables = document_data["extracted_tables"]
    pages = document_data["pages"]

    if not extracted_tables:
        raise ValueError(
            "No tables could be extracted using "
            "native extraction or OCR."
        )

    native_count = sum(
        table.get("source") == "NATIVE"
        for table in extracted_tables
    )

    ocr_count = sum(
        table.get("source") == "OCR"
        for table in extracted_tables
    )

    # Step 3: Reconstruct tables
    reconstructed_groups = reconstruct_tables(
        extracted_tables,
        use_genai=use_genai
    )

    if not reconstructed_groups:
        raise ValueError(
            "Table reconstruction did not produce any groups."
        )

    # Step 4: Validate reconstructed tables
    validation_results = validate_reconstructed_tables(
        reconstructed_groups
    )

    # Step 5: Export Excel
    excel_output = export_reconstructed_tables(
        reconstructed_groups,
        output_path
    )

    # Final summary
    print("\n")
    print("=" * 60)
    print("PIPELINE EXECUTION SUMMARY")
    print("=" * 60)

    print("Input PDF:", path.name)
    print("Native tables:", native_count)
    print("OCR tables:", ocr_count)
    print("Total extracted tables:", len(extracted_tables))
    print("Reconstructed groups:", len(reconstructed_groups))
    print("GenAI enabled:", use_genai)
    print("Excel output:", excel_output)

    print("\nPIPELINE EXECUTION COMPLETED!")

    return {
        "file_name": path.name,
        "native_tables": native_count,
        "ocr_tables": ocr_count,
        "total_extracted_tables": len(extracted_tables),
        "total_reconstructed_groups": len(reconstructed_groups),

        # Detailed results for the frontend
        "extracted_tables": extracted_tables,
        "reconstructed_groups": reconstructed_groups,
        "validation_results": validation_results,

        "excel_output": excel_output,
        "genai_enabled": use_genai,

        "total_pages": document_data["total_pages"],
        "pages": pages,
    }


# ============================================================
# 8. DIRECT EXECUTION
# ============================================================

if __name__ == "__main__":
    result = run_pipeline(
        "sample_data/mixed_native_scanned_test.pdf",
        use_genai=True
    )

    print("\nFINAL RESULT:")
    print(result)
