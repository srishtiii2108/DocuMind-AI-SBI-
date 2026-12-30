
from pathlib import Path

import pytest

from extraction.ocr_engine import (
    extract_text_from_image,
    extract_words_with_positions,
    load_image,
    preprocess_image,
)

ROOT = Path(__file__).resolve().parents[1]
IMAGE_PATH = ROOT / "sample_data" / "ocr_test.png"


def test_image_loads_successfully():
    image = load_image(IMAGE_PATH)
    assert image.width > 0
    assert image.height > 0


def test_preprocessing_returns_image():
    image = preprocess_image(IMAGE_PATH)
    assert image.mode == "L"
    assert image.width > 0


def test_text_extraction_returns_string():
    text = extract_text_from_image(IMAGE_PATH)
    assert isinstance(text, str)
    assert text.strip()


def test_word_extraction_returns_positions():
    words = extract_words_with_positions(IMAGE_PATH)
    assert words

    for word in words:
        assert word["text"]
        assert word["x"] >= 0
        assert word["y"] >= 0
        assert word["width"] >= 0
        assert word["height"] >= 0
        assert "confidence" in word


def test_invalid_confidence_is_rejected():
    with pytest.raises(ValueError):
        extract_words_with_positions(
            IMAGE_PATH,
            min_confidence=101
        )


def test_missing_image_raises_error():
    with pytest.raises(FileNotFoundError):
        load_image(ROOT / "sample_data" / "missing.png")
