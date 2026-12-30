
from pathlib import Path

from extraction.ocr_table_extractor import (
    detect_table_region,
    extract_ocr_rows,
    detect_columns,
    reconstruct_ocr_table,
)

ROOT = Path(__file__).resolve().parents[1]
IMAGE_PATH = ROOT / "sample_data" / "mixed_scanned_page.png"


def test_table_region_is_detected():
    cropped = detect_table_region(IMAGE_PATH)

    assert cropped is not None
    assert cropped.width > 0
    assert cropped.height > 0


def test_detected_region_contains_ocr_rows():
    cropped = detect_table_region(IMAGE_PATH)

    rows = extract_ocr_rows(
        cropped,
        config="--psm 4"
    )

    assert rows


def test_detected_columns_and_reconstruction():
    cropped = detect_table_region(IMAGE_PATH)
    rows = extract_ocr_rows(cropped, config="--psm 4")
    columns = detect_columns(rows)

    assert len(columns) >= 2

    df = reconstruct_ocr_table(rows, columns)

    assert not df.empty
    assert len(df.columns) >= 2
