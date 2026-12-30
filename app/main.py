
from ingestion.pdf_loader import load_pdf


def main():

    print("=" * 55)
    print(" SBI INTELLIGENT TABLE EXTRACTION SYSTEM")
    print("=" * 55)

    pdf_path = input("\nEnter PDF path: ").strip().strip('"')

    try:
        result = load_pdf(pdf_path)

        print("\nPDF PROCESSING SUCCESSFUL")
        print("-" * 55)

        print("File:", result["file_name"])
        print("Total Pages:", result["total_pages"])

        for page in result["pages"]:

            print(f"\nPage {page['page_number']}")

            print("Text available:", page["has_text"])
            print("Extraction Method:", page["extraction_method"])

            print(
                "Dimensions:",
                page["width"],
                "x",
                page["height"]
            )

            print("\nExtracted text preview:")
            print(page["text"][:300])

        print("\nPDF processing completed!")

    except Exception as error:
        print("\nERROR:", error)


if __name__ == "__main__":
    main()
