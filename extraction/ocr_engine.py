
import os
from pathlib import Path

import pytesseract
from PIL import Image, ImageEnhance, ImageFilter, ImageOps


# ==========================================================
# 1. TESSERACT CONFIGURATION
# ==========================================================

DEFAULT_TESSERACT_PATH = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

pytesseract.pytesseract.tesseract_cmd = os.getenv(
    "TESSERACT_CMD",
    DEFAULT_TESSERACT_PATH
)


# ==========================================================
# 2. IMAGE LOADING AND VALIDATION
# ==========================================================

def load_image(image_input) -> Image.Image:
    """
    Load an image from a file path, Path object,
    or existing PIL Image object.
    """

    if isinstance(image_input, Image.Image):
        image = image_input.copy()

    elif isinstance(image_input, (str, Path)):
        image_path = Path(image_input)

        if not image_path.exists():
            raise FileNotFoundError(
                f"Image not found: {image_path}"
            )

        image = Image.open(image_path)

    else:
        raise TypeError(
            "Input must be a file path, Path object, "
            "or PIL Image."
        )

    if image.width == 0 or image.height == 0:
        raise ValueError("Invalid image dimensions.")

    return image.convert("RGB")


# ==========================================================
# 3. IMAGE PREPROCESSING
# ==========================================================

def preprocess_image(image_input) -> Image.Image:
    """
    Prepare an image for OCR by applying:
    - Grayscale conversion
    - Contrast enhancement
    - Sharpening
    """

    image = load_image(image_input)

    # Convert to grayscale
    image = ImageOps.grayscale(image)

    # Improve contrast
    image = ImageEnhance.Contrast(image).enhance(1.5)

    # Sharpen text edges
    image = image.filter(ImageFilter.SHARPEN)

    return image


# ==========================================================
# 4. PLAIN TEXT EXTRACTION
# ==========================================================

def extract_text_from_image(
    image_input,
    lang: str = "eng",
    config: str = "--psm 6",
    preprocess: bool = False
) -> str:
    """
    Extract plain text from an image.

    Parameters:
        image_input: Image path, Path object or PIL Image.
        lang: OCR language.
        config: Tesseract page segmentation configuration.
        preprocess: Whether to preprocess the image.
    """

    image = (
        preprocess_image(image_input)
        if preprocess
        else load_image(image_input)
    )

    extracted_text = pytesseract.image_to_string(
        image,
        lang=lang,
        config=config
    )

    return extracted_text.strip()


# ==========================================================
# 5. WORD EXTRACTION WITH POSITIONS AND CONFIDENCE
# ==========================================================

def extract_words_with_positions(
    image_input,
    lang: str = "eng",
    config: str = "--psm 6",
    min_confidence: float = -1,
    preprocess: bool = False
) -> list:
    """
    Extract individual words with bounding-box coordinates
    and OCR confidence scores.

    Coordinates:
        x, y: Top-left position.
        width, height: Bounding-box dimensions.

    Confidence:
        Tesseract OCR confidence score.
        It is not a calibrated probability.

    min_confidence:
        Optional filtering threshold.
        Default -1 retains all non-empty OCR words.
    """

    if not -1 <= min_confidence <= 100:
        raise ValueError(
            "min_confidence must be between -1 and 100."
        )

    image = (
        preprocess_image(image_input)
        if preprocess
        else load_image(image_input)
    )

    ocr_data = pytesseract.image_to_data(
        image,
        lang=lang,
        config=config,
        output_type=pytesseract.Output.DICT
    )

    words = []

    for i in range(len(ocr_data["text"])):

        word = ocr_data["text"][i].strip()

        if not word:
            continue

        confidence = float(ocr_data["conf"][i])

        # Ignore invalid or below-threshold confidence scores
        if confidence < min_confidence:
            continue

        words.append({
            "text": word,
            "x": int(ocr_data["left"][i]),
            "y": int(ocr_data["top"][i]),
            "width": int(ocr_data["width"][i]),
            "height": int(ocr_data["height"][i]),
            "confidence": confidence
        })

    return words
