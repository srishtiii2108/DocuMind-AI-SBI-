
import pandas as pd
from pathlib import Path


def export_to_excel(df: pd.DataFrame, output_path: str) -> str:
    """
    Export a single reconstructed table to Excel.
    """

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    df.to_excel(
        path,
        index=False,
        engine="openpyxl"
    )

    return str(path)


def export_table_groups_to_excel(
    groups: list,
    output_path: str,
    sheet_names: list = None
) -> str:
    """
    Export multiple reconstructed table groups
    into separate worksheets of one Excel workbook.
    """

    if not groups:
        raise ValueError("No reconstructed table groups available")

    if sheet_names is not None and len(sheet_names) != len(groups):
        raise ValueError(
            "Number of sheet names must match the number of table groups"
        )

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    used_names = set()

    with pd.ExcelWriter(
        path,
        engine="openpyxl"
    ) as writer:

        for index, group in enumerate(groups, start=1):

            df = group["data"]

            # Generate a default worksheet name if none is provided.
            if sheet_names is not None:
                sheet_name = str(sheet_names[index - 1])
            else:
                sheet_name = f"Table_{index}"

            # Excel worksheet names cannot exceed 31 characters.
            sheet_name = sheet_name[:31]

            # Ensure worksheet names are unique.
            base_name = sheet_name
            counter = 1

            while sheet_name.lower() in used_names:
                suffix = f"_{counter}"
                sheet_name = base_name[:31 - len(suffix)] + suffix
                counter += 1

            used_names.add(sheet_name.lower())

            # Export the current reconstructed table.
            df.to_excel(
                writer,
                sheet_name=sheet_name,
                index=False
            )

    return str(path)

