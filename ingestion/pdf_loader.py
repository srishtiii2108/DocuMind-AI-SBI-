
import io
from pathlib import Path

import pymupdf
import pandas as pd
from PIL import Image

from extraction.ocr_table_extractor import (
    extract_ocr_rows,
    detect_columns,
    reconstruct_ocr_table,
    reconstruct_table_from_grid,
)
from extraction.table_extractor import extract_tables as extract_native_tables
from extraction.ocr_engine import extract_text_from_image
from extraction.key_value_parser import parse_key_value_rows


def _prepare_native_tables(pdf_path: str) -> dict:
    """Extract native tables and group them by page."""

    native_tables = extract_native_tables(pdf_path)
    tables_by_page = {}

    for table in native_tables:
        page_number = table["page_number"]

        table_record = {
            **table,
            "source": "NATIVE",
        }

        tables_by_page.setdefault(page_number, []).append(
            table_record
        )

    return tables_by_page


def _extract_ocr_table(image, page_number: int):
    """
    Attempt grid-based OCR first, followed by word-position OCR.
    Reject weak one-row or one-column table candidates.
    """

    # First attempt: cell-based grid OCR.
    try:
        df = reconstruct_table_from_grid(image)

        if (
            df is not None
            and not df.empty
            and len(df) >= 2
            and len(df.columns) >= 2
        ):
            return {
                "page_number": page_number,
                "table_number": 1,
                "data": df,
                "source": "OCR",
                "ocr_method": "CELL_BASED_GRID",
                "ocr_confidence": df.attrs.get("ocr_confidence"),
                "header_confidence": df.attrs.get("header_confidence"),
            }, None

    except Exception as error:
        print(f"Grid OCR fallback on page {page_number}: {error}")

    # Second attempt: word-position OCR.
    rows = extract_ocr_rows(image)

    if not rows:
        return None, None

    columns = detect_columns(rows)

    if len(columns) < 2:
        return None, rows

    try:
        df = reconstruct_ocr_table(rows, columns)

        if (
            df.empty
            or len(df) < 2
            or len(df.columns) < 2
        ):
            return None, rows

        table_record = {
            "page_number": page_number,
            "table_number": 1,
            "data": df,
            "source": "OCR",
            "ocr_method": "WORD_POSITION",
            "ocr_confidence": df.attrs.get("ocr_confidence"),
            "header_confidence": df.attrs.get("header_confidence"),
        }

        return table_record, rows

    except (ValueError, IndexError) as error:
        print(f"Word-position OCR failed on page {page_number}: {error}")
        return None, rows


def load_pdf(pdf_path: str) -> dict:
    """
    Process digital and scanned PDFs.

    Native extraction is preferred.
    OCR is used when no native table is found on a page.
    """

    path = Path(pdf_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Input must be a PDF file")

    native_tables_by_page = _prepare_native_tables(str(path))

    document = pymupdf.open(path)

    pages = []
    unified_tables = []

    try:
        for page_number, page in enumerate(document, start=1):

            native_text = page.get_text("text").strip()

            page_native_tables = native_tables_by_page.get(
                page_number, []
            )

            ocr_table = None
            key_value_records = None
            ocr_error = None

            if page_native_tables:
                unified_tables.extend(page_native_tables)

                extraction_method = "NATIVE_TABLE_EXTRACTION"
                extracted_text = native_text

            else:
                pix = page.get_pixmap(
                    matrix=pymupdf.Matrix(2, 2),
                    alpha=False,
                )

                image = Image.open(
                    io.BytesIO(pix.tobytes("png"))
                ).convert("RGB")

                try:
                    extracted_text = extract_text_from_image(
                        image,
                        lang="eng",
                    )

                    ocr_table, ocr_rows = _extract_ocr_table(
                        image,
                        page_number,
                    )

                    if ocr_table is not None:
                        unified_tables.append(ocr_table)

                    elif ocr_rows:
                        records = parse_key_value_rows(ocr_rows)

                        if records:
                            key_value_records = records

                    extraction_method = "OCR"

                except Exception as error:
                    extracted_text = ""
                    extraction_method = "OCR_FAILED"
                    ocr_error = str(error)

            page_text = extracted_text or native_text

            ocr_table_preview = None

            if ocr_table is not None:
                df = ocr_table["data"]

                safe_df = df.astype(object).where(
                    pd.notna(df),
                    None,
                )

                ocr_table_preview = {
                    "columns": list(df.columns),
                    "data": safe_df.to_dict(orient="records"),
                    "shape": df.shape,
                    "ocr_confidence": ocr_table.get(
                        "ocr_confidence"
                    ),
                }

            pages.append({
                "page_number": page_number,
                "text": page_text,
                "native_text": native_text,
                "width": page.rect.width,
                "height": page.rect.height,
                "has_text": bool(page_text),
                "has_native_text": bool(native_text),
                "has_extracted_text": bool(page_text),
                "has_native_table": bool(page_native_tables),
                "extraction_method": extraction_method,
                "native_table_count": len(page_native_tables),
                "ocr_table": ocr_table_preview,
                "key_value_records": key_value_records,
                "ocr_error": ocr_error,
            })

        return {
            "file_name": path.name,
            "total_pages": len(pages),
            "total_tables": len(unified_tables),
            "pages": pages,
            "extracted_tables": unified_tables,
        }

    finally:
        document.close()
