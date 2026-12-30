
from pathlib import Path
from ingestion.pdf_loader import load_pdf

pdf_path = (
    "datasets/extractbench/raw_pdfs/docs/medium/"
    "veralto_earnings_deck_q4fy25.pdf"
)

selected_pages = {5, 10, 11, 17, 25, 32, 41}

result = load_pdf(pdf_path)

output = []

for table in result["extracted_tables"]:
    page = table["page_number"]

    if page not in selected_pages:
        continue

    df = table["data"]

    output.append("\n" + "=" * 70)
    output.append(f"PAGE: {page}")
    output.append(f"SOURCE: {table['source']}")
    output.append(f"SHAPE: {df.shape}")
    output.append(f"COLUMNS: {list(df.columns)}")
    output.append("-" * 70)
    output.append(df.to_string(index=False))

for page in result["pages"]:
    if page["page_number"] in selected_pages:
        output.append(
            f"\nPAGE STATUS: {page['page_number']} | "
            f"METHOD: {page['extraction_method']} | "
            f"OCR ERROR: {page['ocr_error']}"
        )

output_path = Path("outputs/veralto_table_audit.txt")
output_path.parent.mkdir(parents=True, exist_ok=True)
output_path.write_text("\n".join(output), encoding="utf-8")

print("Audit completed!")
print("Tables inspected:", sum(
    1 for t in result["extracted_tables"]
    if t["page_number"] in selected_pages
))
print("Saved:", output_path)
