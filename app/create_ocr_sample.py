
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

output_path = Path("sample_data/ocr_test.png")
output_path.parent.mkdir(parents=True, exist_ok=True)

image = Image.new("RGB", (1200, 500), "white")
draw = ImageDraw.Draw(image)

font = ImageFont.truetype(
    r"C:\Windows\Fonts\arial.ttf",
    32
)

lines = [
    "SYNTHETIC BANKING REPORT",
    "Customer ID: 1001",
    "Customer Name: Rahul Sharma",
    "Loan Amount: Rs. 500000",
    "Interest Rate: 8.5%",
    "Account Status: Active"
]

y = 50

for line in lines:
    draw.text((50, y), line, fill="black", font=font)
    y += 65

image.save(output_path)

print("Sample OCR image created:", output_path)
