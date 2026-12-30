
import pymupdf
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

output_path = Path("sample_data/scanned_banking_report.pdf")

# Create an image containing banking report text.
image = Image.new("RGB", (1200, 800), "white")
draw = ImageDraw.Draw(image)

font = ImageFont.truetype(
    r"C:\Windows\Fonts\arial.ttf",
    32
)

lines = [
    "SYNTHETIC BANKING REPORT",
    "",
    "Customer ID: 1001",
    "Customer Name: Rahul Sharma",
    "Loan Amount: Rs. 500000",
    "Interest Rate: 8.5%",
    "Account Status: Active",
    "",
    "Customer ID: 1002",
    "Customer Name: Priya Mehta",
    "Loan Amount: Rs. 300000",
    "Interest Rate: 9.0%",
    "Account Status: Active"
]

y = 50

for line in lines:
    draw.text((50, y), line, fill="black", font=font)
    y += 55

# Save the image temporarily in memory.
import io

image_buffer = io.BytesIO()
image.save(image_buffer, format="PNG")

# Create a PDF containing the image, not selectable text.
document = pymupdf.open()
page = document.new_page(width=595, height=842)

page.insert_image(
    page.rect,
    stream=image_buffer.getvalue()
)

document.save(output_path)
document.close()

print("Scanned PDF created:", output_path)
