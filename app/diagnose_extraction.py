
from pathlib import Path
from extraction.table_extractor import extract_tables

pdf_path = (
    Path(__file__).resolve().parents[1]
    / "sample_data"
    / "complex_banking_report.pdf"
)

tables = extract_tables(str(pdf_path))

print("\nTOTAL TABLES:", len(tables))

for table in tables:
    df = table["data"]

    print("\n" + "=" * 55)
    print("PAGE:", table["page_number"])
    print("TABLE:", table["table_number"])
    print("METHOD:", table.get("extraction_method", "BORDERED"))
    print("SHAPE:", df.shape)
    print("COLUMNS:", list(df.columns))
    print(df.head(5).to_string(index=False))
