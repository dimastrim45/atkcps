import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


parser = argparse.ArgumentParser()
parser.add_argument("input_dir", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--columns", type=int, default=3)
parser.add_argument("--thumb-width", type=int, default=400)
parser.add_argument("--thumb-height", type=int, default=225)
args = parser.parse_args()

files = sorted(args.input_dir.glob("*.png"))
label_height = 30
padding = 12
rows = (len(files) + args.columns - 1) // args.columns
canvas_width = args.columns * args.thumb_width + (args.columns + 1) * padding
canvas_height = rows * (args.thumb_height + label_height) + (rows + 1) * padding
canvas = Image.new("RGB", (canvas_width, canvas_height), "white")
draw = ImageDraw.Draw(canvas)
font = ImageFont.load_default()

for index, path in enumerate(files):
    row, column = divmod(index, args.columns)
    x = padding + column * (args.thumb_width + padding)
    y = padding + row * (args.thumb_height + label_height + padding)
    with Image.open(path) as image:
        image = image.convert("RGB")
        image.thumbnail((args.thumb_width, args.thumb_height))
        image_x = x + (args.thumb_width - image.width) // 2
        image_y = y + (args.thumb_height - image.height) // 2
        canvas.paste(image, (image_x, image_y))
    draw.text((x, y + args.thumb_height + 7), path.name, fill="black", font=font)

args.output.parent.mkdir(parents=True, exist_ok=True)
canvas.save(args.output, quality=92)
print(args.output)
