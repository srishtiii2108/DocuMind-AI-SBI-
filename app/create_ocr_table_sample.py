
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

output_path = Path("sample_data/ocr_table_test.png")
output_path.parent.mkdir(parents=True, exist_ok=True)

image = Image.new("RGB", (1400, 600), "white")
draw = ImageDraw.Draw(image)

font = ImageFont.truetype(
    r"C:\Windows\Fonts\arial.ttf",
    30
)

rows = [
    ["Customer ID", "Customer Name", "Loan Amount"],
    ["1001", "Rahul Sharma", "500000"],
    ["1002", "Priya Mehta", "300000"],
    ["1003", "Amit Shah", "450000"],
    ["1004", "Neha Patel", "600000"]
]

x_positions = [60, 400, 900]
y = 80

for row in rows:
    for x, value in zip(x_positions, row):
        draw.text((x, y), value, fill="black", font=font)

    y += 90

image.save(output_path)

print("OCR table sample created:", output_path)
