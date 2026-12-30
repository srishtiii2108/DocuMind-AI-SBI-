
from pathlib import Path
import pymupdf

pdf_path = Path(
    "datasets/extractbench/raw_pdfs/docs/medium/"
    "veralto_earnings_deck_q4fy25.pdf"
)

output_dir = Path("outputs/veralto_inspection")
output_dir.mkdir(parents=True, exist_ok=True)

selected_pages = [5, 10, 11, 17, 25, 32, 41]

with pymupdf.open(pdf_path) as doc:
    for page_number in selected_pages:
        page = doc[page_number - 1]

        pix = page.get_pixmap(
            matrix=pymupdf.Matrix(1.5, 1.5),
            alpha=False
        )

        output_path = output_dir / f"page_{page_number}.png"
        pix.save(output_path)

        print("Saved:", output_path)

print("\nVISUAL INSPECTION IMAGES CREATED")
