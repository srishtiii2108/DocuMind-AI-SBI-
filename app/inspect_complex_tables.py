
from extraction.table_extractor import extract_tables

PDF_PATH = "sample_data/complex_banking_report.pdf"


def main():
    tables = extract_tables(PDF_PATH)

    print("\nCOMPLEX TABLE INSPECTION")
    print("=" * 65)

    for index, table in enumerate(tables, start=1):
        df = table["data"]

        print(f"\nTABLE {index}")
        print("-" * 65)
        print("Page:", table["page_number"])
        print("Shape:", df.shape)
        print("Headers:", list(df.columns))
        print("First 3 rows:")
        print(df.head(3).to_string(index=False))
        print("Last 3 rows:")
        print(df.tail(3).to_string(index=False))


if __name__ == "__main__":
    main()
