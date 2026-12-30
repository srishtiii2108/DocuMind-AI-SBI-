
from pathlib import Path

from extraction.ocr_table_extractor import (
    extract_ocr_rows,
    find_header_row,
    detect_columns,
    reconstruct_ocr_table,
)

ROOT = Path(__file__).resolve().parents[1]
IMAGE_PATH = ROOT / "sample_data" / "ocr_table_test.png"


def test_ocr_rows_are_detected():
    rows = extract_ocr_rows(IMAGE_PATH)

    assert rows
    assert all(isinstance(row, list) for row in rows)


def test_header_is_detected():
    rows = extract_ocr_rows(IMAGE_PATH)

    header_index = find_header_row(rows)

    assert header_index is not None
    assert 0 <= header_index < len(rows)


def test_columns_are_detected():
    rows = extract_ocr_rows(IMAGE_PATH)

    columns = detect_columns(rows)

    assert len(columns) >= 2
    assert columns == sorted(columns)


def test_dataframe_reconstruction():
    rows = extract_ocr_rows(IMAGE_PATH)
    columns = detect_columns(rows)

    df = reconstruct_ocr_table(rows, columns)

    assert not df.empty
    assert len(df.columns) >= 2
    assert all(str(column).strip() for column in df.columns)
