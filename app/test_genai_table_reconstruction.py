
from llm.table_reconstruction import analyze_table_relationship


def main():

    print("=" * 60)
    print(" GENAI TABLE RECONSTRUCTION TEST")
    print("=" * 60)

    # Synthetic table from page 1
    previous_table = {
        "page_number": 1,
        "columns": [
            "Customer ID",
            "Name",
            "Loan Amount"
        ],
        "rows": [
            ["1001", "Rahul", "500000"],
            ["1002", "Priya", "300000"]
        ]
    }

    # Synthetic table from page 2
    current_table = {
        "page_number": 2,
        "columns": [
            "Customer ID",
            "Customer Name",
            "Loan Amount"
        ],
        "rows": [
            ["1003", "Amit", "450000"],
            ["1004", "Neha", "600000"]
        ]
    }

    print("\nAnalysing tables using Cohere GenAI...")

    try:
        result = analyze_table_relationship(
            previous_table,
            current_table
        )

        print("\nGENAI ANALYSIS RESULT")
        print("-" * 60)

        for key, value in result.items():
            print(f"{key}: {value}")

        print("\nGENAI TABLE ANALYSIS COMPLETED")

    except Exception as error:
        print("\nGENAI TEST FAILED:", error)


if __name__ == "__main__":
    main()
