
import pymupdf
from pathlib import Path
from PIL import Image
import pytesseract
import io


# Configure Tesseract executable.
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def load_scanned_pdf(pdf_path: str) -> dict:
    """
    Convert scanned PDF pages into images
    and extract text using Tesseract OCR.
    """

    path = Path(pdf_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Input must be a PDF file")

    document = pymupdf.open(path)

    pages = []

    try:
        for page_number, page in enumerate(document, start=1):

            # Render PDF page as an image.
            pix = page.get_pixmap(
                matrix=pymupdf.Matrix(2, 2),
                alpha=False
            )

            # Convert rendered page into a PIL image.
            image = Image.open(
                io.BytesIO(pix.tobytes("png"))
            )

            # Extract text using OCR.
            extracted_text = pytesseract.image_to_string(
                image,
                lang="eng"
            )

            pages.append({
                "page_number": page_number,
                "text": extracted_text.strip(),
                "width": page.rect.width,
                "height": page.rect.height,
                "has_text": bool(extracted_text.strip())
            })

    finally:
        document.close()

    return {
        "file_name": path.name,
        "total_pages": len(pages),
        "pages": pages
    }
