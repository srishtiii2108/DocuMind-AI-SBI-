
import pandas as pd

from reconstruction.table_merger import reconstruct_table_groups


def main():
    print("=" * 60)
    print("LIVE GENAI TABLE RECONSTRUCTION INTEGRATION TEST")
    print("=" * 60)

    # Page 1: Original table
    previous_table = {
        "page_number": 1,
        "table_number": 1,
        "data": pd.DataFrame({
            "Customer ID": ["1001", "1002"],
            "Name": ["Rahul", "Priya"],
            "Loan Amount": [500000, 300000]
        })
    }

    # Page 2: Same table with a renamed column
    current_table = {
        "page_number": 2,
        "table_number": 1,
        "data": pd.DataFrame({
            "Customer ID": ["1003", "1004"],
            "Customer Name": ["Amit", "Neha"],
            "Loan Amount": [450000, 600000]
        })
    }

    print("\nInput tables prepared.")
    print("Page 1 columns:", list(previous_table["data"].columns))
    print("Page 2 columns:", list(current_table["data"].columns))

    print("\nCalling GenAI-enabled reconstruction...")

    groups = reconstruct_table_groups(
        [previous_table, current_table],
        use_genai=True
    )

    print("\n" + "=" * 60)
    print("RECONSTRUCTION RESULTS")
    print("=" * 60)

    print("Total reconstructed groups:", len(groups))

    for index, group in enumerate(groups, start=1):
        print(f"\nGROUP {index}")
        print("Pages:", group["start_page"], "-", group["end_page"])
        print("Shape:", group["data"].shape)
        print("Columns:", list(group["data"].columns))
        print("Human review required:", group["review_required"])
        print("Review reasons:", group["review_reasons"])
        print("\nReconstructed DataFrame:")
        print(group["data"].to_string(index=False))

    # Basic safety checks
    assert len(groups) == 1, (
        "Expected one reconstructed group. "
        "Check the GenAI decision and review output."
    )

    reconstructed = groups[0]["data"]

    assert len(reconstructed) == 4
    assert list(reconstructed.columns) == [
        "Customer ID",
        "Name",
        "Loan Amount"
    ]

    assert reconstructed["Customer ID"].tolist() == [
        "1001", "1002", "1003", "1004"
    ]

    print("\n" + "=" * 60)
    print("LIVE GENAI INTEGRATION TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()
