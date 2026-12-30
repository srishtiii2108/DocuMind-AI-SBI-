
import pandas as pd
from unittest.mock import patch

from reconstruction.table_merger import reconstruct_table_groups


def create_table(page, customer_ids, names, amounts):
    return {
        "page_number": page,
        "table_number": 1,
        "data": pd.DataFrame({
            "Customer ID": customer_ids,
            "Name": names,
            "Loan Amount": amounts
        })
    }


def test_ambiguous_tables_require_review():
    print("\nTEST 1: Ambiguous table relationship")

    previous = create_table(
        1, ["101", "102"], ["Rahul", "Priya"], [500000, 300000]
    )

    current = create_table(
        2, ["FD01", "SA02"],
        ["Fixed Deposit", "Savings Account"],
        [200000, 150000]
    )

    mock_response = {
        "enabled": True,
        "status": "SUCCESS",
        "analysis": {
            "is_continuation": True,
            "confidence": 0.70,
            "reason": "The table relationship is ambiguous.",
            "header_changed": False,
            "repeated_header_detected": False,
            "column_mapping": [
                {"current_column": "Customer ID", "previous_column": "Customer ID"},
                {"current_column": "Name", "previous_column": "Name"},
                {"current_column": "Loan Amount", "previous_column": "Loan Amount"}
            ],
            "needs_human_review": True
        },
        "needs_human_review": True
    }

    with patch(
        "reconstruction.table_merger.analyze_with_genai",
        return_value=mock_response
    ):
        groups = reconstruct_table_groups(
            [previous, current],
            use_genai=True
        )

    assert len(groups) == 2
    assert all(group["review_required"] for group in groups)

    print("Groups:", len(groups))
    print("Human review correctly requested.")
    print("PASSED")


def test_non_consecutive_pages_require_review():
    print("\nTEST 2: Non-consecutive pages")

    previous = create_table(
        1, ["101", "102"], ["Rahul", "Priya"], [500000, 300000]
    )

    current = create_table(
        3, ["103", "104"], ["Amit", "Neha"], [450000, 600000]
    )

    with patch(
        "reconstruction.table_merger.analyze_with_genai"
    ) as mock_genai:

        groups = reconstruct_table_groups(
            [previous, current],
            use_genai=True
        )

        # Non-consecutive pages should bypass GenAI.
        mock_genai.assert_not_called()

    assert len(groups) == 2
    assert all(group["review_required"] for group in groups)

    print("Groups:", len(groups))
    print("GenAI calls:", mock_genai.call_count)
    print("Human review correctly requested.")
    print("PASSED")


def test_api_failure_uses_safe_fallback():
    print("\nTEST 3: GenAI API failure")

    previous = create_table(
        1, ["101", "102"], ["Rahul", "Priya"], [500000, 300000]
    )

    current = create_table(
        2, ["103", "104"], ["Amit", "Neha"], [450000, 600000]
    )

    mock_failure = {
        "enabled": True,
        "status": "FALLBACK",
        "needs_human_review": True,
        "reason": "Simulated API connection failure."
    }

    with patch(
        "reconstruction.table_merger.analyze_with_genai",
        return_value=mock_failure
    ):
        groups = reconstruct_table_groups(
            [previous, current],
            use_genai=True
        )

    assert len(groups) == 2
    assert all(group["review_required"] for group in groups)

    print("Groups:", len(groups))
    print("Automatic merge prevented.")
    print("Human review correctly requested.")
    print("PASSED")


def main():
    print("=" * 60)
    print("GENAI SAFETY AND FALLBACK TESTS")
    print("=" * 60)

    test_ambiguous_tables_require_review()
    test_non_consecutive_pages_require_review()
    test_api_failure_uses_safe_fallback()

    print("\n" + "=" * 60)
    print("ALL GENAI SAFETY TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()
