
from pathlib import Path

from extraction.ocr_table_extractor import (
    reconstruct_table_from_grid,
)

ROOT = Path(__file__).resolve().parents[1]
IMAGE_PATH = ROOT / "sample_data" / "mixed_scanned_page.png"


def test_grid_reconstruction_returns_dataframe():
    df = reconstruct_table_from_grid(IMAGE_PATH)

    assert df is not None
    assert not df.empty
    assert len(df.columns) >= 2


def test_grid_reconstruction_preserves_method_metadata():
    df = reconstruct_table_from_grid(IMAGE_PATH)

    assert df is not None
    assert df.attrs["ocr_method"] == "CELL_BASED_GRID"
