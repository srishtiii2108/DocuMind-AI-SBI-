
import pdfplumber
import pandas as pd
import re


# ---------------------------------------------------------
# 1. BASIC WORD AND ROW PROCESSING
# ---------------------------------------------------------

def group_words_into_rows(page, y_tolerance=3):
    """
    Group PDF words into rows using their vertical positions.
    """

    words = page.extract_words(
        x_tolerance=3,
        y_tolerance=y_tolerance
    )

    words = sorted(words, key=lambda word: (word["top"], word["x0"]))

    rows = []

    for word in words:
        if not rows or abs(word["top"] - rows[-1][0]["top"]) > y_tolerance:
            rows.append([word])
        else:
            rows[-1].append(word)

    return [
        sorted(row, key=lambda word: word["x0"])
        for row in rows
    ]


def is_numeric_token(text):
    """
    Identify financial numbers, years, percentages and negatives.
    """

    text = str(text).strip().replace(",", "")

    return bool(
        re.fullmatch(
            r"\(?\$?-?\d+(?:\.\d+)?%?\)?\.?",
            text
        )
    )


def clean_numeric_token(text):
    """
    Normalize a numeric token without losing negative notation.
    """

    text = str(text).strip()
    text = text.replace("$", "").replace(",", "")

    if text.endswith(".") and text[:-1].isdigit():
        text = text[:-1]

    return text


def is_leader_or_symbol(text):
    """
    Ignore dotted leaders and standalone currency symbols.
    """

    return bool(
        re.fullmatch(r"[.\s]+", str(text))
        or str(text).strip() in {"$", "€", "£"}
    )


# ---------------------------------------------------------
# 2. EXISTING HEADER-BASED DETECTION
# ---------------------------------------------------------

def detect_header_row(rows):
    """
    Identify a conventional alphabetic header row.
    """

    ignored_terms = {
        "report", "continued", "page"
    }

    for row_words in rows:

        row_text = " ".join(
            word["text"] for word in row_words
        ).lower()

        words = [
            word["text"]
            for word in row_words
        ]

        if any(term in row_text for term in ignored_terms):
            continue

        if len(words) >= 2 and all(
            re.fullmatch(r"[A-Za-z][A-Za-z_-]*", word)
            for word in words
        ):
            return row_words

    return None



def detect_column_positions(header_words):
    """
    Detect column starts from header word positions.

    Nearby words are grouped only when their gap is small,
    allowing multi-word headers while keeping separate
    borderless columns independent.
    """

    groups = []

    HEADER_WORD_GAP = 18

    for word in header_words:

        if not groups:
            groups.append([word])
            continue

        previous_right = groups[-1][-1]["x1"]
        gap = word["x0"] - previous_right

        if gap <= HEADER_WORD_GAP:
            groups[-1].append(word)
        else:
            groups.append([word])

    column_positions = [
        group[0]["x0"] for group in groups
    ]

    headers = [
        " ".join(word["text"] for word in group)
        for group in groups
    ]

    return column_positions, headers


def extract_text_rows(page, column_positions, header_top=None):
    """
    Extract rows using known column positions.
    """

    rows = group_words_into_rows(page)
    extracted_rows = []

    for row_words in rows:

        if header_top is not None:
            if row_words[0]["top"] <= header_top + 5:
                continue

        cells = [""] * len(column_positions)

        for word in row_words:

            x_position = word["x0"]

            column_index = max(
                (
                    index
                    for index, position in enumerate(column_positions)
                    if position <= x_position
                ),
                default=0
            )

            cells[column_index] += word["text"] + " "

        cells = [cell.strip() for cell in cells]

        if all(cells):
            extracted_rows.append(cells)

    return extracted_rows


# ---------------------------------------------------------
# 3. BORDERED TABLE EXTRACTION
# ---------------------------------------------------------



def extract_bordered_tables(page, page_number):
    """
    Extract meaningful bordered tables using pdfplumber.
    Accept short continuation tables with one data row
    when they contain sufficient structured information.
    """

    extracted_tables = []
    tables = page.extract_tables()

    for table_number, table in enumerate(tables, start=1):

        if not table or len(table) < 2:
            continue

        # Remove completely empty columns.
        cleaned_table = [
            [cell.strip() if cell else "" for cell in row]
            for row in table
        ]

        non_empty_columns = [
            index
            for index in range(len(cleaned_table[0]))
            if any(
                index < len(row) and row[index]
                for row in cleaned_table
            )
        ]

        cleaned_table = [
            [
                row[index] if index < len(row) else ""
                for index in non_empty_columns
            ]
            for row in cleaned_table
        ]

        # Reject single-column text blocks.
        if len(non_empty_columns) < 2:
            continue

        # Identify meaningful data rows.
        data_rows = [
            row for row in cleaned_table[1:]
            if sum(bool(cell) for cell in row) >= 2
        ]

        # Allow a structured single-row continuation table.
        has_single_row_continuation = (
            len(data_rows) == 1
            and len(non_empty_columns) >= 3
            and sum(bool(cell) for cell in data_rows[0]) >= 3
        )

        if len(data_rows) < 2 and not has_single_row_continuation:
            continue

        headers = [
            cell if cell else f"Column_{index + 1}"
            for index, cell in enumerate(cleaned_table[0])
        ]

        df = pd.DataFrame(data_rows, columns=headers)

        extracted_tables.append({
            "page_number": page_number,
            "table_number": len(extracted_tables) + 1,
            "data": df,
            "extraction_method": "BORDERED"
        })

    return extracted_tables

# ---------------------------------------------------------
# 4. FINANCIAL TABLE ROW DETECTION
# ---------------------------------------------------------

def detect_financial_candidate_rows(page, rows):
    """
    Identify rows containing financial values positioned
    towards the right side of the PDF page.

    This helps detect tables with dotted leaders and
    numeric year headings.
    """

    page_width = page.width

    right_boundary = page_width * 0.60

    candidates = []

    for row_words in rows:

        numeric_words = []
        left_words = []

        for word in row_words:

            text = word["text"].strip()

            if is_leader_or_symbol(text):
                continue

            if is_numeric_token(text) and word["x0"] >= right_boundary:
                numeric_words.append(word)

            elif word["x0"] < right_boundary:
                left_words.append(word)

        # A financial row should have at least one
        # right-aligned numeric value.
        if not numeric_words:
            continue

        # Exclude rows that contain only isolated numbers.
        # Header rows with multiple years are allowed.
        if not left_words and len(numeric_words) < 2:
            continue

        candidates.append({
            "top": row_words[0]["top"],
            "left_words": left_words,
            "numeric_words": numeric_words
        })

    return candidates


# ---------------------------------------------------------
# 5. GROUP NUMERIC COLUMNS BY HORIZONTAL POSITION
# ---------------------------------------------------------

def group_numeric_columns(candidates, x_tolerance=20):
    """
    Cluster numeric values based on their horizontal positions.

    Example:
    2007 and 284 belong to one column if their x positions
    are approximately aligned.
    """

    positions = sorted(
        word["x0"]
        for candidate in candidates
        for word in candidate["numeric_words"]
    )

    clusters = []

    for position in positions:

        if not clusters:
            clusters.append([position])
            continue

        current_center = sum(clusters[-1]) / len(clusters[-1])

        if abs(position - current_center) <= x_tolerance:
            clusters[-1].append(position)
        else:
            clusters.append([position])

    return [
        sum(cluster) / len(cluster)
        for cluster in clusters
    ]


# ---------------------------------------------------------
# 6. SPLIT FINANCIAL ROWS INTO SEPARATE TABLES
# ---------------------------------------------------------

def group_candidate_rows(candidates, max_vertical_gap=18):
    """
    Group vertically adjacent financial rows.

    Large gaps generally indicate a change in document section.
    """

    if not candidates:
        return []

    groups = []
    current_group = [candidates[0]]

    for candidate in candidates[1:]:

        previous_top = current_group[-1]["top"]

        gap = candidate["top"] - previous_top

        if gap <= max_vertical_gap:
            current_group.append(candidate)
        else:
            groups.append(current_group)
            current_group = [candidate]

    groups.append(current_group)

    return groups


# ---------------------------------------------------------
# 7. RECONSTRUCT ONE FINANCIAL TABLE
# ---------------------------------------------------------

def reconstruct_financial_group(group):
    """
    Reconstruct a financial table from word positions.
    """

    if len(group) < 2:
        return None

    column_positions = group_numeric_columns(group)

    if not column_positions:
        return None

    # Find a row containing multiple numeric values but
    # no description. Such a row may contain year headers.
    header_row = None

    for candidate in group:

        if (
            not candidate["left_words"]
            and len(candidate["numeric_words"]) >= 2
        ):
            header_row = candidate
            break

    if header_row is not None:
        headers = ["Description"] + [
            clean_numeric_token(word["text"])
            for word in sorted(
                header_row["numeric_words"],
                key=lambda word: word["x0"]
            )
        ]
    else:
        headers = ["Description"] + [
            f"Value_{index + 1}"
            for index in range(len(column_positions))
        ]

    data_rows = []

    for candidate in group:

        if candidate is header_row:
            continue

        description = " ".join(
            word["text"]
            for word in candidate["left_words"]
            if not is_leader_or_symbol(word["text"])
        ).strip()

        if not description:
            continue

        values = [""] * len(column_positions)

        for word in candidate["numeric_words"]:

            word_position = word["x0"]

            column_index = min(
                range(len(column_positions)),
                key=lambda index: abs(
                    column_positions[index] - word_position
                )
            )

            value = clean_numeric_token(word["text"])

            if values[column_index]:
                values[column_index] += " " + value
            else:
                values[column_index] = value

        data_rows.append([description] + values)

    if not data_rows:
        return None

    # Ensure that the DataFrame has the correct number
    # of columns, even if a header row was not detected.
    expected_columns = len(data_rows[0])

    if len(headers) != expected_columns:
        headers = [
            "Description"
        ] + [
            f"Value_{index + 1}"
            for index in range(expected_columns - 1)
        ]

    return pd.DataFrame(
        data_rows,
        columns=headers
    )


# ---------------------------------------------------------
# 8. FINANCIAL TABLE EXTRACTION
# ---------------------------------------------------------

def extract_financial_tables(page, page_number):
    """
    Detect and reconstruct financial tables using
    positional information.
    """

    rows = group_words_into_rows(page)

    candidates = detect_financial_candidate_rows(
        page,
        rows
    )

    groups = group_candidate_rows(candidates)

    extracted_tables = []

    for group in groups:

        df = reconstruct_financial_group(group)

        if df is None or len(df) < 2:
            continue

        extracted_tables.append({
            "page_number": page_number,
            "table_number": len(extracted_tables) + 1,
            "data": df,
            "extraction_method": "FINANCIAL_POSITIONAL"
        })

    return extracted_tables


# ---------------------------------------------------------
# 9. MAIN EXTRACTION FUNCTION
# ---------------------------------------------------------

def extract_tables(pdf_path: str) -> list:
    """
    Extract bordered and position-based financial tables
    from every page of a PDF.

    Each page is processed independently. Previous page
    column positions are not automatically reused.
    """

    extracted_tables = []

    with pdfplumber.open(pdf_path) as pdf:

        for page_number, page in enumerate(pdf.pages, start=1):

            # First attempt conventional bordered extraction.
            bordered_tables = extract_bordered_tables(
                page,
                page_number
            )

            if bordered_tables:
                extracted_tables.extend(bordered_tables)
                continue

            # If no bordered table is found, attempt
            # financial positional extraction.
            financial_tables = extract_financial_tables(
                page,
                page_number
            )

            if financial_tables:
                extracted_tables.extend(financial_tables)
                continue

            # Final fallback: conventional alphabetic
            # borderless header extraction.
            rows = group_words_into_rows(page)

            header_words = detect_header_row(rows)

            if header_words is None:
                continue

            column_positions, headers = detect_column_positions(
                header_words
            )

            data_rows = extract_text_rows(
                page,
                column_positions,
                header_words[0]["top"]
            )

            valid_rows = [
                row for row in data_rows
                if len(row) == len(headers)
            ]

            if not valid_rows:
                continue

            df = pd.DataFrame(
                valid_rows,
                columns=headers
            )

            extracted_tables.append({
                "page_number": page_number,
                "table_number": 1,
                "data": df,
                "extraction_method": "HEADER_POSITIONAL"
            })

    return extracted_tables
