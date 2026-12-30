from typing import Any


def render_table_markdown(table: dict[str, Any]) -> str:
    """Render positional table cells without losing duplicate headers."""

    structure = table.get("structure", {})
    headers = structure.get("headers", [])
    rows = structure.get("rows", [])

    if not headers:
        return ""

    def clean(value):
        if value is None:
            return ""
        return str(value).replace("|", "\\|").replace("\n", " ").strip()

    lines = [
        "| " + " | ".join(clean(h) for h in headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]

    for row in rows:
        cells = row.get("cells", [])

        values = [
            clean(cells[i]) if i < len(cells) else ""
            for i in range(len(headers))
        ]

        lines.append("| " + " | ".join(values) + " |")

    return "\n".join(lines)

def render_document_markdown(document_data: dict[str, Any]) -> str:
    """Convert structured document JSON into readable Markdown."""

    document = document_data.get("document", {})
    file_name = document.get("file_name", "Untitled Document")

    lines = [
        f"# {file_name}",
        "",
        f"**Total Pages:** {document.get('total_pages', 0)}",
        "",
        "---",
        "",
    ]

    tables_by_page = {}

    for table in document.get("tables", []):
        page = table.get("start_page")
        if page is not None:
            tables_by_page.setdefault(page, []).append(table)

    for page in document.get("pages", []):
        page_number = page.get("page_number")

        lines.extend([
            f"## Page {page_number}",
            "",
        ])

        for block in page.get("blocks", []):
            text = block.get("text", "").strip()

            if text:
                lines.extend([
                    text,
                    "",
                ])

        for table in tables_by_page.get(page_number, []):
            lines.extend([
                f"### Table {table.get('table_id', '')}",
                "",
                render_table_markdown(table),
                "",
            ])

            if table.get("review_required"):
                lines.extend([
                    "> **Review required:** "
                    + "; ".join(table.get("review_reasons", [])),
                    "",
                ])

        lines.extend(["---", ""])

    return "\n".join(lines).strip() + "\n"