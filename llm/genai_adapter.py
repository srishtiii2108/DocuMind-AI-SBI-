
import pandas as pd

from llm.table_reconstruction import analyze_table_relationship




def dataframe_to_genai_input(table: dict) -> dict:
    """
    Convert an extracted table into the format
    expected by the GenAI reconstruction module.
    Preserve extraction metadata.
    """

    df = table["data"]

    if not isinstance(df, pd.DataFrame):
        raise TypeError("Table data must be a pandas DataFrame.")

    return {
        "page_number": table["page_number"],
        "table_number": table.get("table_number"),
        "source": table.get("source", "UNKNOWN"),
        "ocr_method": table.get("ocr_method"),
        "ocr_confidence": table.get("ocr_confidence"),
        "header_confidence": table.get("header_confidence"),
        "row_count": len(df),
        "column_count": len(df.columns),
        "columns": [str(column) for column in df.columns],
        "rows": df.fillna("").astype(str).values.tolist()
    }




def analyze_with_genai(
    previous_table: dict,
    current_table: dict,
    enabled: bool = False
) -> dict:
    """
    Optional GenAI relationship analysis.

    Rule-based reconstruction remains the fallback.
    This function does not merge or modify table data.
    """

    if not enabled:
        return {
            "enabled": False,
            "status": "SKIPPED",
            "needs_human_review": False,
            "reason": "GenAI analysis is disabled."
        }

    try:
        previous_input = dataframe_to_genai_input(
            previous_table
        )

        current_input = dataframe_to_genai_input(
            current_table
        )

        result = analyze_table_relationship(
            previous_input,
            current_input
        )

        return {
            "enabled": True,
            "status": "SUCCESS",
            "analysis": result,
            "needs_human_review": result["needs_human_review"]
        }

    except Exception as error:
        return {
            "enabled": True,
            "status": "FALLBACK",
            "needs_human_review": True,
            "reason": str(error)
        }
