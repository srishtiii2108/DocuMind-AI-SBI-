
from pathlib import Path

import cv2
import numpy as np
import pytesseract


PROJECT_ROOT = Path(__file__).resolve().parents[1]
IMAGE_PATH = PROJECT_ROOT / "outputs" / "dynamically_detected_table.png"

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def group_positions(positions):
    if len(positions) == 0:
        return []

    groups = np.split(
        positions,
        np.where(np.diff(positions) > 3)[0] + 1
    )

    return [
        (int(group[0]), int(group[-1]))
        for group in groups
        if len(group)
    ]


def detect_grid(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    binary = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )[1]

    height, width = binary.shape

    vertical_kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (1, max(15, height // 30))
    )

    horizontal_kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (max(15, width // 30), 1)
    )

    vertical_lines = cv2.morphologyEx(
        binary, cv2.MORPH_OPEN, vertical_kernel
    )

    horizontal_lines = cv2.morphologyEx(
        binary, cv2.MORPH_OPEN, horizontal_kernel
    )

    vertical_projection = (vertical_lines > 0).sum(axis=0)
    horizontal_projection = (horizontal_lines > 0).sum(axis=1)

    vertical_groups = group_positions(
        np.where(vertical_projection > height * 0.30)[0]
    )

    horizontal_groups = group_positions(
        np.where(horizontal_projection > width * 0.30)[0]
    )

    x_bounds = [(start + end) // 2 for start, end in vertical_groups]
    y_bounds = [(start + end) // 2 for start, end in horizontal_groups]

    return gray, x_bounds, y_bounds


def reconstruct_cells(image):
    gray, x_bounds, y_bounds = detect_grid(image)

    if len(x_bounds) != 5 or len(y_bounds) != 6:
        raise ValueError(
            f"Unexpected grid: {len(x_bounds)-1} columns, "
            f"{len(y_bounds)-1} rows"
        )

    reconstructed_rows = []

    for row_index in range(len(y_bounds) - 1):
        cells = []

        for col_index in range(len(x_bounds) - 1):
            left = x_bounds[col_index] + 5
            right = x_bounds[col_index + 1] - 5
            top = y_bounds[row_index] + 5
            bottom = y_bounds[row_index + 1] - 5

            cell = gray[top:bottom, left:right]

            if cell.size == 0:
                raise ValueError("Detected an empty cell crop")

            cell = cv2.resize(
                cell,
                None,
                fx=2,
                fy=2,
                interpolation=cv2.INTER_CUBIC
            )

            text = pytesseract.image_to_string(
                cell,
                config="--psm 7"
            ).strip()

            cells.append(text)

        reconstructed_rows.append(cells)

    return reconstructed_rows


def get_reconstructed_rows():
    if not IMAGE_PATH.exists():
        raise FileNotFoundError(IMAGE_PATH)

    image = cv2.imread(str(IMAGE_PATH))

    if image is None:
        raise ValueError(f"Unable to read image: {IMAGE_PATH}")

    return reconstruct_cells(image)


def test_group_positions():
    positions = np.array([2, 3, 4, 10, 11, 20])

    result = group_positions(positions)

    assert result == [(2, 4), (10, 11), (20, 20)]


def test_grid_detection():
    assert IMAGE_PATH.exists()

    image = cv2.imread(str(IMAGE_PATH))
    assert image is not None

    _, x_bounds, y_bounds = detect_grid(image)

    assert len(x_bounds) == 5
    assert len(y_bounds) == 6


def test_cell_ocr_reconstructs_expected_dimensions():
    rows = get_reconstructed_rows()

    assert len(rows) == 5
    assert all(len(row) == 4 for row in rows)


def test_cell_ocr_returns_text():
    rows = get_reconstructed_rows()

    assert any(
        cell.strip()
        for row in rows
        for cell in row
    )


def main():
    rows = get_reconstructed_rows()

    print("Detected columns: 4")
    print("Detected rows: 5")
    print("\n===== CELL OCR RESULTS =====")

    for row in rows:
        print(row)


if __name__ == "__main__":
    main()
