
from llm.table_reconstruction import analyze_table_relationship


TEST_CASES = [
    {
        "name": "Scenario 1 - Same headers, consecutive pages",
        "previous": {
            "page_number": 1,
            "columns": ["Customer ID", "Name", "Loan Amount"],
            "rows": [
                ["1001", "Rahul", "500000"],
                ["1002", "Priya", "300000"]
            ]
        },
        "current": {
            "page_number": 2,
            "columns": ["Customer ID", "Name", "Loan Amount"],
            "rows": [
                ["1003", "Amit", "450000"],
                ["1004", "Neha", "600000"]
            ]
        },
        "expected": "Likely continuation"
    },
    {
        "name": "Scenario 2 - Renamed headers, consecutive pages",
        "previous": {
            "page_number": 1,
            "columns": ["Customer ID", "Name", "Loan Amount"],
            "rows": [
                ["1001", "Rahul", "500000"],
                ["1002", "Priya", "300000"]
            ]
        },
        "current": {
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
        },
        "expected": "Likely continuation with renamed header"
    },
    {
        "name": "Scenario 3 - Similar columns, ambiguous relationship",
        "previous": {
            "page_number": 1,
            "columns": ["ID", "Name", "Amount"],
            "rows": [
                ["101", "Rahul", "500000"],
                ["102", "Priya", "300000"]
            ]
        },
        "current": {
            "page_number": 2,
            "columns": ["ID", "Name", "Amount"],
            "rows": [
                ["FD01", "Fixed Deposit", "200000"],
                ["SA02", "Savings Account", "150000"]
            ]
        },
        "expected": "Ambiguous; review recommended"
    },
    {
        "name": "Scenario 4 - Non-consecutive pages",
        "previous": {
            "page_number": 1,
            "columns": ["Customer ID", "Name", "Loan Amount"],
            "rows": [
                ["1001", "Rahul", "500000"],
                ["1002", "Priya", "300000"]
            ]
        },
        "current": {
            "page_number": 3,
            "columns": ["Customer ID", "Name", "Loan Amount"],
            "rows": [
                ["1003", "Amit", "450000"],
                ["1004", "Neha", "600000"]
            ]
        },
        "expected": "Human review must be required"
    }
]


def run_tests():

    print("=" * 65)
    print(" GENAI TABLE RELATIONSHIP TEST SUITE")
    print("=" * 65)

    results = []

    for index, test_case in enumerate(TEST_CASES, start=1):

        print(f"\n\nTEST {index}: {test_case['name']}")
        print("-" * 65)

        print("Expected:", test_case["expected"])

        try:
            result = analyze_table_relationship(
                previous_table=test_case["previous"],
                current_table=test_case["current"]
            )

            print("\nActual GenAI Result:")
            print("Continuation:", result["is_continuation"])
            print("Confidence:", result["confidence"])
            print("Header changed:", result["header_changed"])
            print(
                "Repeated header:",
                result["repeated_header_detected"]
            )
            print(
                "Human review:",
                result["needs_human_review"]
            )
            print("Column mapping:", result["column_mapping"])
            print("Reason:", result["reason"])

            # Deterministic check for the page-gap safety rule
            if index == 4:
                assert result["needs_human_review"] is True, (
                    "Page-gap safety rule failed."
                )

            results.append({
                "name": test_case["name"],
                "status": "COMPLETED",
                "result": result
            })

        except Exception as error:

            print("\nTEST ERROR:", str(error))

            results.append({
                "name": test_case["name"],
                "status": "FAILED",
                "error": str(error)
            })

    print("\n\n" + "=" * 65)
    print(" FINAL TEST SUMMARY")
    print("=" * 65)

    completed = sum(
        1 for result in results
        if result["status"] == "COMPLETED"
    )

    failed = len(results) - completed

    print("Total scenarios:", len(TEST_CASES))
    print("Completed:", completed)
    print("Failed:", failed)

    for result in results:
        print(
            f"{result['status']}: {result['name']}"
        )

    print("\nGENAI TEST SUITE FINISHED")

    print(
        "\nNote: COMPLETED means the API returned a valid "
        "response. It does not automatically mean the model "
        "made the correct decision."
    )


if __name__ == "__main__":
    run_tests()
