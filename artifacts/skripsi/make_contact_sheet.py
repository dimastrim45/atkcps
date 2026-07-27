from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


SCREENSHOT_DIR = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi/screenshots"
)
OUTPUT_PATH = SCREENSHOT_DIR.parent / "screenshots-contact-sheet.jpg"

files = sorted(SCREENSHOT_DIR.glob("*.png"))
columns = 3
thumb_width = 400
thumb_height = 225
label_height = 30
padding = 12
rows = (len(files) + columns - 1) // columns

canvas_width = columns * thumb_width + (columns + 1) * padding
canvas_height = rows * (thumb_height + label_height) + (rows + 1) * padding
canvas = Image.new("RGB", (canvas_width, canvas_height), "white")
draw = ImageDraw.Draw(canvas)
font = ImageFont.load_default()

for index, path in enumerate(files):
    row, column = divmod(index, columns)
    x = padding + column * (thumb_width + padding)
    y = padding + row * (thumb_height + label_height + padding)
    with Image.open(path) as image:
        image = image.convert("RGB")
        image.thumbnail((thumb_width, thumb_height))
        image_x = x + (thumb_width - image.width) // 2
        image_y = y + (thumb_height - image.height) // 2
        canvas.paste(image, (image_x, image_y))
    draw.text((x, y + thumb_height + 7), path.name, fill="black", font=font)

canvas.save(OUTPUT_PATH, quality=90)
print(OUTPUT_PATH)
