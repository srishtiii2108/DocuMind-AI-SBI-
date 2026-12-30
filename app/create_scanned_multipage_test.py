
import io
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageFont


OUTPUT_DIR = Path("sample_data")
OUTPUT_DIR.mkdir(exist_ok=True)

PAGE_SIZE = (1600, 1200)


def get_font(size):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def create_report_page(page_number, rows):
    image = Image.new("RGB", PAGE_SIZE, "white")
    draw = ImageDraw.Draw(image)

    title_font = get_font(38)
    text_font = get_font(27)
    header_font = get_font(28)

    draw.text(
        (70, 50),
        "SYNTHETIC BANKING REPORT",
        fill="black",
        font=title_font
    )

    draw.text(
        (70, 110),
        f"Page {page_number} | Customer Loan Details",
        fill="black",
        font=text_font
    )

    draw.text(
        (70, 160),
        "SYNTHETIC DATA - NOT REAL CUSTOMER RECORDS",
        fill="black",
        font=text_font
    )

    columns = [70, 400, 850, 1200]

    headers = [
        "Customer ID",
        "Customer Name",
        "Loan Amount",
        "Status"
    ]

    y = 280

    # Draw table headers
    for x, header in zip(columns, headers):
        draw.text(
            (x, y),
            header,
            fill="black",
            font=header_font
        )

    y += 80

    # Draw table records
    for row in rows:
        for x, value in zip(columns, row):
            draw.text(
                (x, y),
                str(value),
                fill="black",
                font=text_font
            )

        y += 75

    return image


def main():

    page1_rows = [
        ("1001", "Rahul Sharma", "500000", "Active"),
        ("1002", "Priya Mehta", "300000", "Active"),
        ("1003", "Amit Shah", "450000", "Closed"),
        ("1004", "Neha Patel", "600000", "Active"),
    ]

    page2_rows = [
        ("1005", "Karan Verma", "350000", "Active"),
        ("1006", "Ananya Rao", "700000", "Active"),
        ("1007", "Rohan Das", "250000", "Closed"),
        ("1008", "Isha Kapoor", "550000", "Active"),
    ]

    image1 = create_report_page(1, page1_rows)
    image2 = create_report_page(2, page2_rows)

    pdf = pymupdf.open()

    # Convert both images into scanned PDF pages
    for image in [image1, image2]:

        page = pdf.new_page(width=800, height=600)

        image_buffer = io.BytesIO()
        image.save(image_buffer, format="PNG")

        page.insert_image(
            page.rect,
            stream=image_buffer.getvalue()
        )

    output_path = (
        OUTPUT_DIR / "scanned_multipage_banking_report.pdf"
    )

    pdf.save(output_path)
    pdf.close()

    print("\nSCANNED MULTI-PAGE PDF CREATED!")
    print(f"File: {output_path}")
    print("Total pages: 2")
    print("Page 1 records: 4")
    print("Page 2 records: 4")
    print("Expected total records: 8")


if __name__ == "__main__":
    main()
