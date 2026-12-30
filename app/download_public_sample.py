
from pathlib import Path

import pymupdf
from huggingface_hub import hf_hub_download

# Public dataset details
REPO_ID = "G4KMU/t2-ragbench"

PDF_FILES = [
    "data/ConvFinQA/pdf/AAPL/2007/page_83.pdf",
    "data/ConvFinQA/pdf/AAPL/2007/page_84.pdf",
]

OUTPUT_DIR = Path("sample_data/public_financial")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

downloaded_files = []

print("Downloading public financial report pages...")

for filename in PDF_FILES:
    local_path = hf_hub_download(
        repo_id=REPO_ID,
        repo_type="dataset",
        filename=filename,
        local_dir=str(OUTPUT_DIR)
    )

    downloaded_files.append(Path(local_path))
    print("Downloaded:", filename)

# Combine both PDFs
combined_pdf = pymupdf.open()

for pdf_path in downloaded_files:
    source_pdf = pymupdf.open(pdf_path)
    combined_pdf.insert_pdf(source_pdf)
    source_pdf.close()

output_path = OUTPUT_DIR / "AAPL_2007_pages_83_84.pdf"

combined_pdf.save(output_path)
combined_pdf.close()

print("\nPublic financial sample created successfully!")
print("Output:", output_path)
print("Pages combined:", len(PDF_FILES))
