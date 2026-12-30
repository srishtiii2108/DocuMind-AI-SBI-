
from pathlib import Path
import pymupdf
import pdfplumber

ROOT = Path("datasets/extractbench/raw_pdfs")

pdf_files = sorted(ROOT.rglob("*.pdf"))

print("=" * 75)
print("EXTRACTBENCH DOCUMENT INSPECTION")
print("=" * 75)

for pdf_path in pdf_files:
    print(f"\nDOCUMENT: {pdf_path.name}")

    with pymupdf.open(pdf_path) as doc:
        print("TOTAL PAGES:", len(doc))

        with pdfplumber.open(pdf_path) as plumber_pdf:
            for index, page in enumerate(doc):
                text = page.get_text("text").strip()
                image_count = len(page.get_images(full=True))
                table_count = len(plumber_pdf.pages[index].find_tables())

                if len(text) < 30 and image_count > 0:
                    page_type = "POSSIBLY SCANNED"
                elif len(text) >= 30:
                    page_type = "TEXT-BASED / MIXED"
                else:
                    page_type = "LOW TEXT CONTENT"

                print(
                    f"Page {index + 1:02d} | "
                    f"Text chars: {len(text):4d} | "
                    f"Images: {image_count:2d} | "
                    f"Detected tables: {table_count:2d} | "
                    f"{page_type}"
                )

print("\nINSPECTION COMPLETED")

