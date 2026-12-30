from typing import Any

import pandas as pd


def serialize_table_group(group: dict[str, Any], index: int) -> dict[str, Any]:
    """Serialize every table cell by position, preserving duplicate headers."""

    df = group["data"]

    headers = [str(column) for column in df.columns]
    rows = []

    for row_index, values in enumerate(df.itertuples(index=False, name=None)):
        cells = []

        for value in values:
            if pd.isna(value):
                value = None
            elif hasattr(value, "item"):
                value = value.item()

            cells.append(value)

        rows.append({
            "row_index": row_index,
            "cells": cells,
        })

    return {
        "table_id": f"table_{index}",
        "start_page": group.get("start_page"),
        "end_page": group.get("end_page"),
        "source_tables": group.get("source_tables", []),
        "continuation_scores": group.get("continuation_scores", []),
        "genai_decisions": group.get("genai_decisions", []),
        "review_required": group.get("review_required", False),
        "review_reasons": group.get("review_reasons", []),
        "structure": {
            "row_count": len(rows),
            "column_count": len(headers),
            "headers": headers,
            "rows": rows,
        },
    }
def build_document(
    document_data: dict[str, Any],
    reconstructed_groups: list[dict[str, Any]],
) -> dict[str, Any]:

    pages = []

    for page in document_data.get("pages", []):
        page_number = page.get("page_number")

        blocks = []

        if page.get("text"):
            blocks.append({
                "block_id": f"page_{page_number}_text",
                "type": "page_text",
                "reading_order": 1,
                "text": page["text"],
                "extraction_method": page.get("extraction_method"),
                "review_required": False,
            })

        pages.append({
            "page_number": page_number,
            "width": page.get("width"),
            "height": page.get("height"),
            "blocks": blocks,
        })

    tables = [
        serialize_table_group(group, index)
        for index, group in enumerate(reconstructed_groups, start=1)
    ]

    return {
        "schema_version": "1.0.0",
        "document": {
            "file_name": document_data.get("file_name"),
            "total_pages": document_data.get("total_pages", 0),
            "pages": pages,
            "tables": tables,
        },
    }