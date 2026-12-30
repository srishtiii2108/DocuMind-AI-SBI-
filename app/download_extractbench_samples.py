
from pathlib import Path
import pymupdf
from huggingface_hub import hf_hub_download

REPO_ID = "llamaindex/ExtractBench"
REVISION = "test-data"

PDF_FILES = [
    "docs/short/W14-Atascosa SWD Well No. 4 - W-14 (Updated 01.22.2025).pdf",
    "docs/short/bianco-2024.pdf",
    "docs/medium/real_pueblo_oct_2025.pdf",
    "docs/medium/veralto_earnings_deck_q4fy25.pdf",
    "docs/long/real_sm0801_eco_full.pdf",
]

OUTPUT_DIR = Path("datasets/extractbench/raw_pdfs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("EXTRACTBENCH SAMPLE DOWNLOAD")
print("=" * 60)

for filename in PDF_FILES:
    print(f"\nDownloading: {filename}")

    downloaded = hf_hub_download(
        repo_id=REPO_ID,
        repo_type="dataset",
        revision=REVISION,
        filename=filename,
        local_dir=str(OUTPUT_DIR),
    )

    pdf_path = Path(downloaded)

    with pymupdf.open(pdf_path) as doc:
        print("Saved:", pdf_path)
        print("Pages:", len(doc))
        print("Size (MB):", round(pdf_path.stat().st_size / (1024 * 1024), 2))

print("\nAll selected PDFs downloaded successfully!")
