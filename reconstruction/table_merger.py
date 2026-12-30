
import pandas as pd


from llm.genai_adapter import analyze_with_genai


CONFIDENCE_THRESHOLD = 0.80
CONTINUATION_THRESHOLD = 80
GENAI_CANDIDATE_THRESHOLD = 50


def calculate_continuation_score(
    previous_table: dict,
    current_table: dict
) -> int:
    """Calculate rule-based continuation score."""

    score = 0

    previous_df = previous_table["data"]
    current_df = current_table["data"]

    if current_table["page_number"] == previous_table["page_number"] + 1:
        score += 30

    if len(previous_df.columns) == len(current_df.columns):
        score += 20

    if list(previous_df.columns) == list(current_df.columns):
        score += 50

    return score


def remove_repeated_header_rows(df: pd.DataFrame) -> pd.DataFrame:
    """Remove rows that repeat all column headers."""

    if df.empty:
        return df.copy()

    header = tuple(
        str(column).strip().casefold()
        for column in df.columns
    )

    def is_repeated_header(row):
        row_values = tuple(
            str(value).strip().casefold()
            for value in row
        )
        return row_values == header

    mask = df.apply(
        lambda row: is_repeated_header(row.tolist()),
        axis=1
    )

    return df.loc[~mask].copy()


def normalize_lettered_continuation(
    previous_table: dict,
    current_table: dict,
) -> pd.DataFrame | None:
    """Align a two-column lettered continuation to the previous table."""

    import re
    import string

    previous_df = previous_table["data"]
    current_df = current_table["data"]

    if previous_df.empty or current_df.empty:
        return None

    if current_table["page_number"] != previous_table["page_number"] + 1:
        return None

    if len(previous_df.columns) < 2 or len(current_df.columns) != 2:
        return None

    def letter_label(value):
        match = re.fullmatch(
            r"\s*([a-z])\s*\.?\s*",
            str(value),
            flags=re.IGNORECASE,
        )
        return match.group(1).lower() if match else None

    previous_labels = [
        letter_label(value)
        for value in previous_df.iloc[:, 0].tolist()
    ]

    valid_previous_labels = [
    label for label in previous_labels
    if label is not None
]

    if not valid_previous_labels:
        return None

    last_label = valid_previous_labels[-1]
    if last_label not in string.ascii_lowercase[:-1]:
        return None

    expected_first = chr(ord(last_label) + 1)
    current_header_label = letter_label(current_df.columns[0])

    if current_header_label != expected_first:
        return None

    continuation_rows = [
        (current_df.columns[0], current_df.columns[1])
    ]

    continuation_rows.extend(
        current_df.itertuples(index=False, name=None)
    )

    labels = [letter_label(row[0]) for row in continuation_rows]

    if any(label is None for label in labels):
        return None

    expected_labels = [
        chr(ord(expected_first) + i)
        for i in range(len(labels))
    ]

    if labels != expected_labels:
        return None

    aligned = pd.DataFrame(
        continuation_rows,
        columns=list(previous_df.columns[:2]),
    )

    for column in previous_df.columns[2:]:
        aligned[column] = pd.NA

    return aligned[previous_df.columns]



def apply_column_mapping(
    current_table: dict,
    previous_table: dict,
    mappings: list
) -> pd.DataFrame:
    """Validate and apply GenAI column mapping."""

    current_df = current_table["data"].copy()

    previous_columns = list(previous_table["data"].columns)
    current_columns = list(current_df.columns)

    if not isinstance(mappings, list):
        raise ValueError("Invalid GenAI column mapping.")

    current_df = remove_repeated_header_rows(current_df)

    if current_columns == previous_columns:
        return current_df

    mapping_dict = {}

    for item in mappings:
        if not isinstance(item, dict):
            raise ValueError("Invalid mapping entry.")

        current_column = item.get("current_column")
        previous_column = item.get("previous_column")

        if current_column not in current_columns:
            raise ValueError(f"Unknown current column: {current_column}")

        if previous_column not in previous_columns:
            raise ValueError(f"Unknown previous column: {previous_column}")

        if current_column in mapping_dict:
            raise ValueError(f"Duplicate mapping for: {current_column}")

        if previous_column in mapping_dict.values():
            raise ValueError(f"Duplicate target mapping: {previous_column}")

        mapping_dict[current_column] = previous_column

    if set(mapping_dict.keys()) != set(current_columns):
        raise ValueError("GenAI mapping does not cover every current column.")

    if set(mapping_dict.values()) != set(previous_columns):
        raise ValueError("GenAI mapping does not cover every previous column.")

    current_df = current_df.rename(columns=mapping_dict)
    current_df = current_df[previous_columns]

    return current_df


def build_table_group(
    source_tables: list,
    continuation_scores: list,
    genai_decisions: list = None,
    review_required: bool = False,
    review_reasons: list = None
) -> dict:
    """Combine tables and preserve reconstruction metadata."""

    dataframes = []

    for table in source_tables:
        df = table["data"].copy()
        df = remove_repeated_header_rows(df)
        dataframes.append(df)

    combined_df = pd.concat(
        dataframes,
        ignore_index=True,
        sort=False
    )

    return {
        "start_page": source_tables[0]["page_number"],
        "end_page": source_tables[-1]["page_number"],
        "source_tables": [
            {
                "page_number": table["page_number"],
                "table_number": table["table_number"]
            }
            for table in source_tables
        ],
        "continuation_scores": continuation_scores,
        "genai_decisions": genai_decisions or [],
        "review_required": review_required,
        "review_reasons": review_reasons or [],
        "data": combined_df
    }



def reconstruct_table_groups(
    extracted_tables: list,
    use_genai: bool = False
) -> list:
    """
    Reconstruct multi-page tables using rule-based detection
    and optional GenAI semantic analysis.
    """

    if not extracted_tables:
        raise ValueError("No tables available to reconstruct.")

    # 1. Validate input
    for table in extracted_tables:
        for field in ["page_number", "table_number", "data"]:
            if field not in table:
                raise ValueError(f"Missing table field: {field}")

        if not isinstance(table["data"], pd.DataFrame):
            raise TypeError(
                "Each table's data must be a DataFrame."
            )

    sorted_tables = [
        {
            **table,
            "data": table["data"].copy()
        }
        for table in sorted(
            extracted_tables,
            key=lambda x: (
                x["page_number"],
                x["table_number"]
            )
        )
    ]

    reconstructed_groups = []

    current_group = [sorted_tables[0]]
    continuation_scores = []
    genai_decisions = []

    current_review_required = False
    current_review_reasons = []

    # 2. Compare consecutive extracted tables
    for table in sorted_tables[1:]:

        previous_table = current_group[-1]

        score = calculate_continuation_score(
            previous_table,
            table
        )

        consecutive_pages = (
            table["page_number"]
            == previous_table["page_number"] + 1
        )

        same_column_count = (
            len(previous_table["data"].columns)
            == len(table["data"].columns)
        )

        identical_headers = (
            list(previous_table["data"].columns)
            == list(table["data"].columns)
        )

        should_merge = False
        pair_review_required = False
        pair_review_reasons = []
        pair_decision = None
        decision_record = None

        print(
            f"\nComparing Page {previous_table['page_number']} "
            f"Table {previous_table['table_number']} with "
            f"Page {table['page_number']} "
            f"Table {table['table_number']}"
        )

        print(f"Continuation score: {score}/100")

        # 3. Detect lettered financial continuation
        normalized_continuation = None

        if consecutive_pages and not same_column_count:
            normalized_continuation = normalize_lettered_continuation(
                previous_table,
                table
            )

        financial_context = False

        if normalized_continuation is not None:

            financial_text = " ".join(
                str(value)
                for value in previous_table["data"].iloc[:, 1].tolist()
            ).lower()

            continuation_text = " ".join(
                str(value)
                for value in normalized_continuation.iloc[:, 1].tolist()
            ).lower()

            combined_text = financial_text + " " + continuation_text

            financial_keywords = [
                "capital",
                "surplus",
                "assets",
                "liabilities",
                "working capital",
                "ratio",
                "sales",
                "profit",
                "income",
                "charges",
                "depreciation",
                "tax",
                "cash accrual"
            ]

            matched_keywords = [
                keyword
                for keyword in financial_keywords
                if keyword in combined_text
            ]

            financial_context = len(matched_keywords) >= 3

        is_lettered_continuation = (
            normalized_continuation is not None
            and financial_context
        )

        # 4. Existing GenAI candidate rule
        is_candidate = (
            consecutive_pages
            and same_column_count
            and score >= GENAI_CANDIDATE_THRESHOLD
        )

        # 5. Verified lettered continuation takes priority
        # in both GenAI ON and OFF modes.
        if is_lettered_continuation:

            table["data"] = normalized_continuation
            should_merge = True

            pair_decision = {
                "status": "SUCCESS",
                "decision_source": "VERIFIED_RULE_BASED",
                "is_continuation": True,
                "confidence": 1.0,
                "reason": (
                    "Verified lettered financial continuation."
                )
            }

            print(
                "Verified financial continuation detected "
                "and normalized."
            )

        # 6. GenAI disabled
        elif not use_genai:

            if (
                consecutive_pages
                and identical_headers
                and score >= CONTINUATION_THRESHOLD
            ):

                should_merge = True

                print("Exact-header continuation detected.")

            elif is_candidate:

                pair_review_required = True

                pair_review_reasons.append(
                    "Possible semantic continuation detected. "
                    "Headers differ despite matching column counts "
                    "and consecutive pages. GenAI analysis or "
                    "human review is required."
                )

                pair_decision = {
                    "status": "REVIEW_REQUIRED",
                    "decision_source": "RULE_BASED_CANDIDATE",
                    "previous_page": previous_table["page_number"],
                    "current_page": table["page_number"],
                    "continuation_score": score,
                    "previous_columns": [
                        str(c)
                        for c in previous_table["data"].columns
                    ],
                    "current_columns": [
                        str(c)
                        for c in table["data"].columns
                    ],
                    "is_continuation": None,
                    "column_mapping": None
                }

                print("Semantic candidate sent for review.")

            else:
                print("Separate tables detected.")

                        # 7. GenAI enabled
        else:

            # Case 1: Page gap detected
            if table["page_number"] > previous_table["page_number"] + 1:

                pair_review_required = True

                pair_review_reasons.append(
                    "Pages are not consecutive. "
                    "Automatic merging is blocked and "
                    "human review is required."
                )

                print(
                    "GenAI skipped: page gap detected. "
                    "Human review required."
                )

            # Case 2: Different tables on the same page
            elif not consecutive_pages:

                print(
                    "Separate tables on the same page. "
                    "No review required."
                )

            # Case 3: Consecutive pages but weak structural evidence
            elif not is_candidate:

                print(
                    "GenAI skipped: insufficient structural evidence."
                )

            # Case 4: Eligible candidate — call GenAI
            else:

                print("Calling GenAI relationship analyser...")

                pair_decision = analyze_with_genai(
                    previous_table,
                    table,
                    enabled=True
                )

                if pair_decision.get("status") == "SUCCESS":

                    analysis = pair_decision["analysis"]

                    confidence = analysis["confidence"]
                    mapping = analysis["column_mapping"]
                    is_continuation = analysis["is_continuation"]
                    needs_review = analysis["needs_human_review"]

                    print("GenAI continuation:", is_continuation)
                    print("GenAI confidence:", confidence)
                    print("Human review:", needs_review)

                    if (
                        needs_review
                        or confidence < CONFIDENCE_THRESHOLD
                    ):

                        pair_review_required = True

                        pair_review_reasons.append(
                            "GenAI identified an uncertain relationship "
                            "or confidence below the required threshold."
                        )

                    elif not is_continuation:

                        print(
                            "GenAI identified independent tables."
                        )

                    else:

                        try:

                            mapped_df = apply_column_mapping(
                                table,
                                previous_table,
                                mapping
                            )

                            table["data"] = mapped_df
                            should_merge = True

                            print(
                                "GenAI approved continuation "
                                "and column mapping."
                            )

                        except (ValueError, KeyError) as error:

                            pair_review_required = True

                            pair_review_reasons.append(
                                f"Column mapping validation failed: {error}"
                            )

                else:

                    pair_review_required = True

                    pair_review_reasons.append(
                        "GenAI analysis failed: "
                        + pair_decision.get(
                            "reason",
                            "Unknown API error."
                        )
                    )
        # 8. Store decision metadata
        if pair_decision is not None:

            decision_record = {
                "previous_page": previous_table["page_number"],
                "current_page": table["page_number"],
                "result": pair_decision
            }

            genai_decisions.append(decision_record)

        # 9. Merge or create separate groups
        if should_merge:

            current_group.append(table)
            continuation_scores.append(score)

        else:

            reconstructed_groups.append(
                build_table_group(
                    current_group,
                    continuation_scores,
                    genai_decisions,
                    current_review_required or pair_review_required,
                    current_review_reasons + pair_review_reasons
                )
            )

            current_group = [table]
            continuation_scores = []

            genai_decisions = (
                [decision_record]
                if decision_record is not None
                else []
            )

            current_review_required = pair_review_required
            current_review_reasons = list(pair_review_reasons)

    # 10. Finalize last group
    reconstructed_groups.append(
        build_table_group(
            current_group,
            continuation_scores,
            genai_decisions,
            current_review_required,
            current_review_reasons
        )
    )

    # 11. Summary
    print("\n" + "=" * 60)
    print("TABLE RECONSTRUCTION SUMMARY")
    print("=" * 60)

    print("Extracted tables:", len(sorted_tables))
    print("Reconstructed groups:", len(reconstructed_groups))

    print(
        "Groups requiring review:",
        sum(
            group["review_required"]
            for group in reconstructed_groups
        )
    )

    print("GenAI enabled:", use_genai)

    return reconstructed_groups
def merge_tables(extracted_tables: list) -> pd.DataFrame:
    """
    Legacy utility for merging a single logical table.
    """

    groups = reconstruct_table_groups(
        extracted_tables,
        use_genai=False
    )

    if len(groups) != 1:
        raise ValueError(
            "Multiple logical tables detected. "
            "Use reconstruct_table_groups() instead."
        )

    return groups[0]["data"]