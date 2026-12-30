
import pandas as pd

from llm.genai_adapter import analyze_with_genai
from reconstruction.table_merger import (
    apply_column_mapping,
    calculate_continuation_score
)


def create_tables():
    previous_table = {
        "page_number": 1,
        "table_number": 1,
        "data": pd.DataFrame({
            "Customer ID": ["1001", "1002"],
            "Name": ["Rahul", "Priya"],
            "Loan Amount": [500000, 300000]
        })
    }

    current_table = {
        "page_number": 2,
        "table_number": 1,
        "data": pd.DataFrame({
            "Customer ID": ["1003", "1004"],
            "Customer Name": ["Amit", "Neha"],
            "Loan Amount": [450000, 600000]
        })
    }

    return previous_table, current_table


def test_rule_based_continuation_score():
    previous, current = create_tables()

    score = calculate_continuation_score(previous, current)

    assert score == 50


def test_genai_disabled_fallback():
    previous, current = create_tables()

    result = analyze_with_genai(
        previous,
        current,
        enabled=False
    )

    assert result["status"] == "SKIPPED"


def test_column_mapping():
    previous, current = create_tables()

    mappings = [
        {
            "current_column": "Customer ID",
            "previous_column": "Customer ID"
        },
        {
            "current_column": "Customer Name",
            "previous_column": "Name"
        },
        {
            "current_column": "Loan Amount",
            "previous_column": "Loan Amount"
        }
    ]

    mapped_df = apply_column_mapping(
        current,
        previous,
        mappings
    )

    assert list(mapped_df.columns) == [
        "Customer ID",
        "Name",
        "Loan Amount"
    ]

    assert mapped_df.iloc[0]["Loan Amount"] == 450000
