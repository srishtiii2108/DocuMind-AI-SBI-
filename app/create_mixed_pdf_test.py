
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageFont


# ============================================================
# CONFIGURATION
# ============================================================

OUTPUT_DIR = Path("sample_data")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PDF = OUTPUT_DIR / "mixed_native_scanned_test.pdf"

PAGE_WIDTH = 595
PAGE_HEIGHT = 842


# ============================================================
# FONT HELPER
# ============================================================

def get_font(size=24, bold=False):
    """
    Load a Windows font, with a fallback to PIL's default font.
    """

    font_names = (
        ["arialbd.ttf", "Arial Bold.ttf"]
        if bold
        else ["arial.ttf", "Arial.ttf"]
    )

    for font_name in font_names:
        try:
            return ImageFont.truetype(font_name, size)
        except OSError:
            continue

    return ImageFont.load_default()


# ============================================================
# NATIVE PDF TABLE CREATION
# ============================================================

def create_native_page(pdf, page_number, records, title):
    """
    Create a text-based PDF page containing a bordered table.

    Text and table lines remain native PDF elements.
    """

    page = pdf.new_page(
        width=PAGE_WIDTH,
        height=PAGE_HEIGHT
    )

    page.insert_text(
        (50, 65),
        "SYNTHETIC BANKING REPORT",
        fontsize=20,
        fontname="helv"
    )

    page.insert_text(
        (50, 105),
        f"Page {page_number} | {title}",
        fontsize=12,
        fontname="helv"
    )

    page.insert_text(
        (50, 135),
        "SYNTHETIC DATA - NOT REAL CUSTOMER RECORDS",
        fontsize=10,
        fontname="helv"
    )

    headers = [
        "Customer ID",
        "Customer Name",
        "Loan Amount",
        "Status"
    ]

    rows = [headers] + records

    # Table geometry
    x_positions = [50, 170, 330, 455, 545]
    y_start = 180
    row_height = 42

    # Draw horizontal lines
    for row_index in range(len(rows) + 1):
        y = y_start + row_index * row_height

        page.draw_line(
            (x_positions[0], y),
            (x_positions[-1], y),
            color=(0, 0, 0),
            width=1
        )

    # Draw vertical lines
    for x in x_positions:
        page.draw_line(
            (x, y_start),
            (x, y_start + len(rows) * row_height),
            color=(0, 0, 0),
            width=1
        )

    # Insert table text
    for row_index, row in enumerate(rows):

        for col_index, value in enumerate(row):

            page.insert_text(
                (
                    x_positions[col_index] + 5,
                    y_start + row_index * row_height + 26
                ),
                str(value),
                fontsize=9,
                fontname="hebo" if row_index == 0 else "helv"
            )


# ============================================================
# SCANNED IMAGE TABLE CREATION
# ============================================================

def create_scanned_table_image():
    """
    Create a table as a raster image.

    The PDF will contain this image rather than native table text.
    """

    image = Image.new(
        "RGB",
        (1600, 900),
        "white"
    )

    draw = ImageDraw.Draw(image)

    title_font = get_font(38, bold=True)
    header_font = get_font(28, bold=True)
    body_font = get_font(26)

    draw.text(
        (100, 60),
        "SYNTHETIC BANKING REPORT",
        fill="black",
        font=title_font
    )

    draw.text(
        (100, 120),
        "Page 2 | Customer Loan Details",
        fill="black",
        font=body_font
    )

    draw.text(
        (100, 170),
        "SYNTHETIC DATA - NOT REAL CUSTOMER RECORDS",
        fill="black",
        font=body_font
    )

    headers = [
        "Customer ID",
        "Customer Name",
        "Loan Amount",
        "Status"
    ]

    records = [
    ["1005", "Aarav Mehta", "420000", "Active"],
    ["1006", "Diya Shah", "380000", "Active"],
    ["1007", "Vivaan Rao", "520000", "Closed"],
    ["1008", "Anaya Patel", "610000", "Active"]
]

    rows = [headers] + records

    x_positions = [100, 390, 800, 1200, 1500]
    y_start = 270
    row_height = 105

    # Draw horizontal lines
    for row_index in range(len(rows) + 1):
        y = y_start + row_index * row_height

        draw.line(
            (x_positions[0], y, x_positions[-1], y),
            fill="black",
            width=3
        )

    # Draw vertical lines
    for x in x_positions:
        draw.line(
            (
                x,
                y_start,
                x,
                y_start + len(rows) * row_height
            ),
            fill="black",
            width=3
        )

    # Draw text
    for row_index, row in enumerate(rows):

        for col_index, value in enumerate(row):

            font = (
                header_font
                if row_index == 0
                else body_font
            )

            draw.text(
                (
                    x_positions[col_index] + 12,
                    y_start + row_index * row_height + 32
                ),
                str(value),
                fill="black",
                font=font
            )

    return image


# ============================================================
# MIXED PDF GENERATION
# ============================================================

def create_mixed_pdf():

    pdf = pymupdf.open()

    # --------------------------------------------------------
    # PAGE 1: NATIVE PDF TABLE
    # --------------------------------------------------------

    page_1_records = [
        ["1001", "Rahul Sharma", "500000", "Active"],
        ["1002", "Priya Mehta", "300000", "Active"],
        ["1003", "Amit Shah", "450000", "Closed"],
        ["1004", "Neha Patel", "600000", "Active"]
    ]

    create_native_page(
        pdf,
        page_number=1,
        records=page_1_records,
        title="Native Customer Records"
    )

    # --------------------------------------------------------
    # PAGE 2: SCANNED / IMAGE-BASED TABLE
    # --------------------------------------------------------

    scanned_image = create_scanned_table_image()

    image_bytes_path = OUTPUT_DIR / "mixed_scanned_page.png"

    scanned_image.save(image_bytes_path)

    page_2 = pdf.new_page(
        width=PAGE_WIDTH,
        height=PAGE_HEIGHT
    )

    page_2.insert_image(
        page_2.rect,
        filename=str(image_bytes_path)
    )

    # --------------------------------------------------------
    # PAGE 3: NATIVE PDF TABLE
    # --------------------------------------------------------

    page_3_records = [
    ["1009", "Kabir Verma", "750000", "Active"],
    ["1010", "Ira Kapoor", "290000", "Closed"],
    ["1011", "Arjun Das", "850000", "Active"],
    ["1012", "Myra Singh", "410000", "Active"]
]

    create_native_page(
        pdf,
        page_number=3,
        records=page_3_records,
        title="Native Customer Records - Continued"
    )

    # --------------------------------------------------------
    # SAVE PDF
    # --------------------------------------------------------

    pdf.save(OUTPUT_PDF)
    pdf.close()

    print("\n" + "=" * 55)
    print("MIXED PDF CREATED SUCCESSFULLY")
    print("=" * 55)

    print("Output:", OUTPUT_PDF.resolve())
    print("Total pages: 3")
    print("Page 1: Native PDF table")
    print("Page 2: Scanned image table")
    print("Page 3: Native PDF table")


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    create_mixed_pdf()
