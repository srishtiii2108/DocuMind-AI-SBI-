
import re
import statistics
import pandas as pd


from extraction.ocr_engine import extract_words_with_positions
import cv2
import numpy as np
from PIL import Image

import pytesseract


def detect_table_region(
    image_input,
    min_area_ratio: float = 0.005
):
    """
    Detect a bordered table region dynamically using
    horizontal and vertical lines.

    Returns:
        cropped PIL Image, or None if no suitable
        table region is detected.
    """

    if isinstance(image_input, Image.Image):
        image = image_input.convert("RGB")
    else:
        image = Image.open(image_input).convert("RGB")

    image_array = np.array(image)
    gray = cv2.cvtColor(
        image_array,
        cv2.COLOR_RGB2GRAY
    )

    height, width = gray.shape
    image_area = height * width

    # Convert dark table lines into white foreground pixels.
    binary = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )[1]

    # Detect horizontal lines.
    horizontal_length = max(15, width // 30)
    horizontal_kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (horizontal_length, 1)
    )

    horizontal = cv2.morphologyEx(
        binary,
        cv2.MORPH_OPEN,
        horizontal_kernel
    )

    # Detect vertical lines.
    vertical_length = max(15, height // 30)
    vertical_kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (1, vertical_length)
    )

    vertical = cv2.morphologyEx(
        binary,
        cv2.MORPH_OPEN,
        vertical_kernel
    )

    # Combine both line directions.
    table_mask = cv2.add(
        horizontal,
        vertical
    )

    # Connect nearby line intersections.
    connection_kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (3, 3)
    )

    table_mask = cv2.dilate(
        table_mask,
        connection_kernel,
        iterations=2
    )

    contours, _ = cv2.findContours(
        table_mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    candidates = []

    for contour in contours:
        x, y, box_width, box_height = (
            cv2.boundingRect(contour)
        )

        box_area = box_width * box_height

        if box_area < image_area * min_area_ratio:
            continue

        if box_width < width * 0.25:
            continue

        if box_height < height * 0.08:
            continue

        candidates.append(
            (box_area, x, y, box_width, box_height)
        )

    if not candidates:
        return None

    # Select the largest suitable table-shaped region.
    _, x, y, box_width, box_height = max(
        candidates,
        key=lambda item: item[0]
    )

    # Add padding so the crop retains table headers
    # and outer borders.
    padding_x = max(10, int(width * 0.01))
    padding_y = max(10, int(height * 0.01))

    left = max(0, x - padding_x)
    top = max(0, y - padding_y)
    right = min(width, x + box_width + padding_x)
    bottom = min(height, y + box_height + padding_y)

    cropped_image = image.crop(
        (left, top, right, bottom)
    )

    return cropped_image


# ==========================================================
# 1. HEADER KEYWORDS
# ==========================================================

HEADER_KEYWORDS = {
    "customer", "id", "name", "loan", "amount",
    "status", "account", "balance", "date", "rate",
    "type", "description", "total", "particulars",
    "assets", "liabilities", "equity", "capital",
    "reserves", "deposits", "advances", "income",
    "expenses", "profit", "loss", "tax",
    "branch", "region", "product", "category",
    "opening", "closing", "interest", "provision",
    "npa", "gross", "net", "year", "period",
    "financial", "statement", "reference", "ref",
    "percentage", "variance", "value", "count",
    "transaction", "description", "classification"
}


# ==========================================================
# 2. TEXT NORMALIZATION
# ==========================================================

def normalize_word(text: str) -> str:
    """
    Normalize OCR text for header comparison.
    """

    return re.sub(
        r"[^a-z0-9]",
        "",
        str(text).lower()
    )


# ==========================================================
# 3. GROUP WORDS INTO ROWS
# ==========================================================

def group_words_into_rows(
    words: list,
    y_tolerance: int = None
) -> list:
    """
    Group OCR words appearing on approximately
    the same horizontal line.

    If y_tolerance is not provided, estimate it
    from the median OCR word height.
    """

    if not words:
        return []

    sorted_words = sorted(
        words,
        key=lambda word: (
            word["y"],
            word["x"]
        )
    )

    if y_tolerance is None:

        heights = [
            word["height"]
            for word in sorted_words
            if word.get("height", 0) > 0
        ]

        median_height = (
            statistics.median(heights)
            if heights
            else 10
        )

        y_tolerance = max(
            5,
            int(median_height * 0.6)
        )

    rows = []

    for word in sorted_words:

        word_center_y = (
            word["y"] + word.get("height", 0) / 2
        )

        matched_row = None

        for row in rows:

            row_center_y = statistics.mean(
                item["y"] + item.get("height", 0) / 2
                for item in row
            )

            if abs(word_center_y - row_center_y) <= y_tolerance:
                matched_row = row
                break

        if matched_row is None:
            rows.append([word])

        else:
            matched_row.append(word)

    for row in rows:

        row.sort(
            key=lambda word: word["x"]
        )

    return rows


# ==========================================================
# 4. EXTRACT OCR ROWS
# ==========================================================


def extract_ocr_rows(
    image_input,
    min_confidence: float = -1,
    preprocess: bool = False,
    config: str = "--psm 6"
) -> list:
    """
    Extract OCR words and group them into rows.
    """

    words = extract_words_with_positions(
        image_input,
        min_confidence=min_confidence,
        preprocess=preprocess,
        config=config
    )

    return group_words_into_rows(words)



# ==========================================================
# 5. HEADER DETECTION
# ==========================================================

def find_header_row(rows: list):
    """
    Identify a likely table header row.

    Uses:
    - Recognized banking and financial keywords
    - Number of distinct textual labels
    - Header-like text composition

    Returns the index of the best candidate.
    """

    if not rows:
        return None

    best_index = None
    best_score = 0

    for index, row in enumerate(rows[:15]):

        tokens = [
            normalize_word(word["text"])
            for word in row
        ]

        tokens = [
            token
            for token in tokens
            if token
        ]

        if len(tokens) < 2:
            continue

        recognized_keywords = {
            token
            for token in tokens
            if token in HEADER_KEYWORDS
        }

        # Count distinct alphabetic header labels.
        text_labels = {
            token
            for token in tokens
            if re.search(r"[a-z]", token)
        }

        keyword_score = len(recognized_keywords)

        label_score = min(
            len(text_labels),
            4
        )

        # Penalize rows containing mostly numeric values.
        alphabetic_ratio = (
            len(text_labels) / len(tokens)
        )

        score = (
            keyword_score * 3
            + label_score
        )

        if alphabetic_ratio < 0.5:
            score -= 3

        # A reasonable header should contain
        # at least two distinct textual labels.
        if len(text_labels) < 2:
            continue

        if score > best_score:
            best_score = score
            best_index = index

    return best_index if best_score >= 2 else None


# ==========================================================
# 6. DETECT TABLE COLUMNS
# ==========================================================

def detect_columns(
    rows: list,
    gap_threshold: int = 80
) -> list:
    """
    Detect column starting positions using
    horizontal gaps between header words.

    Supports multi-word headers such as:
    Customer ID, Loan Amount, Total Assets.
    """

    header_index = find_header_row(rows)

    if header_index is None:
        return []

    header_row = sorted(
        rows[header_index],
        key=lambda word: word["x"]
    )

    if not header_row:
        return []

    column_groups = []

    for word in header_row:

        word_x = word["x"]

        if not column_groups:
            column_groups.append([word])
            continue

        previous_word = column_groups[-1][-1]

        previous_right = (
            previous_word["x"]
            + previous_word.get("width", 0)
        )

        horizontal_gap = word_x - previous_right

        if horizontal_gap <= gap_threshold:
            column_groups[-1].append(word)

        else:
            column_groups.append([word])

    column_positions = [
        min(word["x"] for word in group)
        for group in column_groups
    ]

    return sorted(column_positions)


# ==========================================================
# 7. ASSIGN WORDS TO COLUMNS
# ==========================================================

def assign_word_to_column(
    word: dict,
    column_positions: list
) -> int:
    """
    Assign a word to the closest detected column
    using its horizontal center.
    """

    word_center = (
        word["x"] + word.get("width", 0) / 2
    )

    return min(
        range(len(column_positions)),
        key=lambda index: abs(
            word_center - column_positions[index]
        )
    )


# ==========================================================
# 8. RECONSTRUCT OCR TABLE
# ==========================================================

def reconstruct_ocr_table(
    rows: list,
    column_positions: list
) -> pd.DataFrame:
    """
    Reconstruct OCR words into a structured DataFrame.

    Preserves:
    - Detected headers
    - Non-empty partial rows
    - OCR confidence metadata
    """

    if not rows:
        raise ValueError(
            "No OCR rows available."
        )

    if not column_positions:
        raise ValueError(
            "No column positions detected."
        )

    header_index = find_header_row(rows)

    if header_index is None:
        raise ValueError(
            "Table header row not detected."
        )

    column_positions = sorted(
        set(column_positions)
    )

    if not column_positions:
        raise ValueError(
            "Invalid column positions."
        )

    structured_rows = []
    row_confidences = []

    for row in rows:

        cells = [
            ""
            for _ in column_positions
        ]

        confidences = [
            []
            for _ in column_positions
        ]

        for word in row:

            column_index = assign_word_to_column(
                word,
                column_positions
            )

            if cells[column_index]:
                cells[column_index] += " "

            cells[column_index] += word["text"]

            confidence = word.get("confidence")

            if confidence is not None and confidence >= 0:
                confidences[column_index].append(
                    float(confidence)
                )

        structured_rows.append(cells)

        row_confidences.append([
            (
                round(statistics.mean(values), 2)
                if values
                else None
            )
            for values in confidences
        ])

    # ------------------------------------------------------
    # HEADER RECONSTRUCTION
    # ------------------------------------------------------

    headers = structured_rows[header_index]

    cleaned_headers = []
    seen_headers = {}

    for index, header in enumerate(headers):

        header = header.strip()

        if not header:
            header = f"Column_{index + 1}"

        base_header = header
        normalized_header = normalize_word(header)

        if normalized_header in seen_headers:

            seen_headers[normalized_header] += 1

            header = (
                f"{base_header}_"
                f"{seen_headers[normalized_header]}"
            )

        else:
            seen_headers[normalized_header] = 0

        cleaned_headers.append(header)

    # ------------------------------------------------------
    # DATA ROWS
    # ------------------------------------------------------

    data = structured_rows[header_index + 1:]

    data_confidences = (
        row_confidences[header_index + 1:]
    )

    df = pd.DataFrame(
        data,
        columns=cleaned_headers
    )

    # Remove completely empty rows.
    df = (
        df.replace("", pd.NA)
        .dropna(how="all")
        .fillna("")
        .reset_index(drop=True)
    )

    # Preserve confidence information separately.
    df.attrs["ocr_confidence"] = data_confidences
    df.attrs["header_confidence"] = (
        row_confidences[header_index]
    )
    df.attrs["column_positions"] = column_positions

    return df




def reconstruct_table_from_grid(image_input):
    """
    Dynamically detect the table region, identify grid cells,
    and reconstruct the table using cell-based OCR.
    """

    # STEP 1: Detect and crop the table from the full page.
    table_region = detect_table_region(image_input)

    if table_region is None:
        return None

    # STEP 2: Convert the detected table region to grayscale.
    image = np.array(table_region.convert("RGB"))
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    binary = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )[1]

    height, width = binary.shape

    # STEP 3: Detect vertical and horizontal table lines.
    vertical_kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (1, max(15, height // 30))
    )

    horizontal_kernel = cv2.getStructuringElement(
        cv2.MORPH_RECT,
        (max(15, width // 30), 1)
    )

    vertical_lines = cv2.morphologyEx(
        binary,
        cv2.MORPH_OPEN,
        vertical_kernel
    )

    horizontal_lines = cv2.morphologyEx(
        binary,
        cv2.MORPH_OPEN,
        horizontal_kernel
    )

    vertical_projection = (vertical_lines > 0).sum(axis=0)
    horizontal_projection = (horizontal_lines > 0).sum(axis=1)

    # STEP 4: Group nearby line positions.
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

    vertical_groups = group_positions(
        np.where(vertical_projection > height * 0.30)[0]
    )

    horizontal_groups = group_positions(
        np.where(horizontal_projection > width * 0.30)[0]
    )

    x_bounds = [
        (start + end) // 2
        for start, end in vertical_groups
    ]

    y_bounds = [
        (start + end) // 2
        for start, end in horizontal_groups
    ]

    # STEP 5: Validate detected grid.
    if len(x_bounds) < 3 or len(y_bounds) < 3:
        return None

    reconstructed_rows = []

    # STEP 6: Crop and OCR each individual cell.
    for row_index in range(len(y_bounds) - 1):
        cells = []

        for col_index in range(len(x_bounds) - 1):

            left = x_bounds[col_index] + 5
            right = x_bounds[col_index + 1] - 5
            top = y_bounds[row_index] + 5
            bottom = y_bounds[row_index + 1] - 5

            if right <= left or bottom <= top:
                return None

            cell = gray[top:bottom, left:right]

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

    # STEP 7: Validate headers.
    headers = reconstructed_rows[0]

    non_empty_headers = [
        header.strip()
        for header in headers
        if header.strip()
    ]

    if len(non_empty_headers) < 2:
        return None

    normalized_headers = [
        header.lower()
        for header in non_empty_headers
    ]

    if len(set(normalized_headers)) != len(normalized_headers):
        return None

    # STEP 8: Reconstruct the DataFrame.
    df = pd.DataFrame(
        reconstructed_rows[1:],
        columns=headers
    )

    df = (
        df.replace("", pd.NA)
        .dropna(how="all")
        .fillna("")
        .reset_index(drop=True)
    )

    if df.empty:
        return None

    df.attrs["ocr_method"] = "CELL_BASED_GRID"

    return df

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

    vertical_groups = group_positions(
        np.where(vertical_projection > height * 0.30)[0]
    )

    horizontal_groups = group_positions(
        np.where(horizontal_projection > width * 0.30)[0]
    )

    x_bounds = [
        (start + end) // 2
        for start, end in vertical_groups
    ]

    y_bounds = [
        (start + end) // 2
        for start, end in horizontal_groups
    ]

    # Require at least two columns and a header plus data row.
    if len(x_bounds) < 3 or len(y_bounds) < 3:
        return None

    reconstructed_rows = []

    for row_index in range(len(y_bounds) - 1):
        cells = []

        for col_index in range(len(x_bounds) - 1):

            left = x_bounds[col_index] + 5
            right = x_bounds[col_index + 1] - 5
            top = y_bounds[row_index] + 5
            bottom = y_bounds[row_index + 1] - 5

            if right <= left or bottom <= top:
                return None

            cell = gray[top:bottom, left:right]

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

    headers = reconstructed_rows[0]

    # Reject grids without enough meaningful header labels.
    if sum(bool(header.strip()) for header in headers) < 2:
        return None

    if len(set(header.strip().lower() for header in headers if header.strip())) != len(
        [header for header in headers if header.strip()]
    ):
        return None

    df = pd.DataFrame(
        reconstructed_rows[1:],
        columns=headers
    )

    df = df.replace("", pd.NA).dropna(how="all").fillna("")
    df = df.reset_index(drop=True)

    if df.empty:
        return None

    df.attrs["ocr_method"] = "CELL_BASED_GRID"
    return df

