
import pandas as pd


def parse_financial_value(value):
    """Convert formatted financial values into numbers."""

    if pd.isna(value):
        return None

    value = str(value).strip()

    if not value:
        return None

    value = value.replace(",", "")
    value = value.replace("₹", "")
    value = value.replace("I", "")
    value = value.replace("%", "")
    value = value.strip()

    is_negative = value.startswith("(") and value.endswith(")")

    if is_negative:
        value = value[1:-1]

    try:
        number = float(value)
        return -number if is_negative else number
    except ValueError:
        return None


def find_financial_row(df, keyword):
    """
    Search for a financial label in the Particulars column.
    Fall back to searching all columns if necessary.
    """

    if df is None or df.empty:
        return None

    search_columns = []

    if "Particulars" in df.columns:
        search_columns = [
            i for i, col in enumerate(df.columns)
            if col == "Particulars"
        ]
    else:
        search_columns = list(range(len(df.columns)))

    for column_index in search_columns:
        column_data = df.iloc[:, column_index]

        matches = column_data.astype(str).str.strip().str.upper().str.contains(
            keyword.upper(),
            regex=False,
            na=False
        )

        matching_rows = df.loc[matches]

        if not matching_rows.empty:
            return matching_rows.iloc[-1]

    return None


def validate_balance_sheet(df):
    """Check whether Total Assets equal Total Liabilities."""

    assets = find_financial_row(df, "TOTAL ASSETS")
    liabilities = find_financial_row(df, "TOTAL LIABILITIES")

    if assets is None or liabilities is None:
        return {
            "check": "Balance Sheet Equation",
            "status": "NOT APPLICABLE",
            "message": "Required total rows were not found."
        }

    results = []

    for column in df.columns:

        if column == "Particulars":
            continue

        asset_value = parse_financial_value(assets[column])
        liability_value = parse_financial_value(liabilities[column])

        if asset_value is None or liability_value is None:
            continue

        difference = abs(asset_value - liability_value)

        results.append({
            "column": str(column),
            "assets": asset_value,
            "liabilities": liability_value,
            "difference": round(difference, 2),
            "status": "PASSED" if difference <= 0.01 else "FAILED"
        })

    if not results:
        status = "NOT APPLICABLE"
        message = "No comparable numeric values were found."
    else:
        status = (
            "PASSED"
            if all(r["status"] == "PASSED" for r in results)
            else "FAILED"
        )
        message = "Total Assets should equal Total Liabilities."

    return {
        "check": "Balance Sheet Equation",
        "status": status,
        "message": message,
        "details": results
    }


def validate_profit_and_loss(df):
    """Check PAT = PBT - Tax Expense."""

    pbt = find_financial_row(df, "PROFIT BEFORE TAX")
    tax = find_financial_row(df, "TAX EXPENSE")
    pat = find_financial_row(df, "PROFIT AFTER TAX")

    if pbt is None or tax is None or pat is None:
        return {
            "check": "Profit After Tax Calculation",
            "status": "NOT APPLICABLE",
            "message": "Required profit or tax rows were not found."
        }

    results = []

    for column in df.columns:

        if column in ["Particulars", "Ref.", "Variance %"]:
            continue

        pbt_value = parse_financial_value(pbt[column])
        tax_value = parse_financial_value(tax[column])
        pat_value = parse_financial_value(pat[column])

        if any(v is None for v in [pbt_value, tax_value, pat_value]):
            continue

        expected_pat = pbt_value - tax_value
        difference = abs(expected_pat - pat_value)

        results.append({
            "column": str(column),
            "expected_pat": round(expected_pat, 2),
            "actual_pat": pat_value,
            "difference": round(difference, 2),
            "status": "PASSED" if difference <= 0.01 else "FAILED"
        })

    if not results:
        status = "NOT APPLICABLE"
        message = "No comparable numeric values were found."
    else:
        status = (
            "PASSED"
            if all(r["status"] == "PASSED" for r in results)
            else "FAILED"
        )
        message = "PAT should equal PBT minus Tax Expense."

    return {
        "check": "Profit After Tax Calculation",
        "status": status,
        "message": message,
        "details": results
    }

