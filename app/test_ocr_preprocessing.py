
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
IMAGE_PATH = ROOT / "sample_data" / "mixed_scanned_page.png"


def test_opencv_image_loading():
    image = cv2.imread(str(IMAGE_PATH))
    assert image is not None
    assert image.size > 0


def test_grayscale_conversion():
    image = cv2.imread(str(IMAGE_PATH))
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    assert len(gray.shape) == 2
    assert gray.shape == image.shape[:2]


def test_image_enlargement():
    image = cv2.imread(str(IMAGE_PATH))
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    enlarged = cv2.resize(
        gray,
        None,
        fx=2,
        fy=2,
        interpolation=cv2.INTER_CUBIC
    )

    assert enlarged.shape[0] == gray.shape[0] * 2
    assert enlarged.shape[1] == gray.shape[1] * 2


def test_adaptive_threshold():
    image = cv2.imread(str(IMAGE_PATH))
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    enlarged = cv2.resize(gray, None, fx=2, fy=2)

    adaptive = cv2.adaptiveThreshold(
        enlarged,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        11
    )

    assert adaptive.dtype == np.uint8
    assert set(np.unique(adaptive)).issubset({0, 255})
