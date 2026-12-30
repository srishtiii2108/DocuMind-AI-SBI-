
import pandas as pd


def merge_ocr_tables(pages: list) -> pd.DataFrame:
    """
    Merge reconstructed OCR tables from multiple PDF pages.

    Only tables with matching column structures
    are merged.
    """

    tables = []

    for page in pages:

        table_data = page.get("ocr_table")

        if not table_data:
            continue

        df = pd.DataFrame(
            table_data["data"],
            columns=table_data["columns"]
        )

        df["source_page"] = page["page_number"]

        tables.append(df)

    if not tables:
        return pd.DataFrame()

    reference_columns = [
        column for column in tables[0].columns
        if column != "source_page"
    ]

    for df in tables[1:]:

        current_columns = [
            column for column in df.columns
            if column != "source_page"
        ]

        if current_columns != reference_columns:
            raise ValueError(
                "Incompatible table structures detected."
            )

    merged_df = pd.concat(
        tables,
        ignore_index=True
    )

    merged_df = merged_df.drop_duplicates()

    return merged_df
