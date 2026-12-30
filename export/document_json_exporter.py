import json
from pathlib import Path
from typing import Any


def export_document_to_json(
    document: dict[str, Any],
    output_path: str,
) -> str:
    """
    Export the structured document as a JSON file.
    """

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            document,
            file,
            indent=4,
            ensure_ascii=False,
            default=str,
        )

    return str(path)