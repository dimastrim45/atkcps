from argparse import ArgumentParser
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


parser = ArgumentParser()
parser.add_argument("render_dir", type=Path)
parser.add_argument("output_dir", type=Path)
parser.add_argument("--start", type=int, default=1)
parser.add_argument("--end", type=int)
parser.add_argument("--per-sheet", type=int, default=12)
parser.add_argument("--columns", type=int, default=3)
parser.add_argument("--thumb-width", type=int, default=360)
args = parser.parse_args()

args.output_dir.mkdir(parents=True, exist_ok=True)
page_paths = sorted(
    args.render_dir.glob("page-*.png"),
    key=lambda path: int(path.stem.split("-")[1]),
)
if args.end is None and page_paths:
    args.end = int(page_paths[-1].stem.split("-")[1])
page_paths = [
    path
    for path in page_paths
    if args.start <= int(path.stem.split("-")[1]) <= args.end
]

padding = 14
label_height = 26
font = ImageFont.load_default()

for sheet_index in range(0, len(page_paths), args.per_sheet):
    group = page_paths[sheet_index : sheet_index + args.per_sheet]
    with Image.open(group[0]) as first:
        ratio = first.height / first.width
    thumb_height = round(args.thumb_width * ratio)
    rows = (len(group) + args.columns - 1) // args.columns
    canvas_width = args.columns * args.thumb_width + (args.columns + 1) * padding
    canvas_height = rows * (thumb_height + label_height) + (rows + 1) * padding
    canvas = Image.new("RGB", (canvas_width, canvas_height), "white")
    draw = ImageDraw.Draw(canvas)

    for index, path in enumerate(group):
        row, column = divmod(index, args.columns)
        x = padding + column * (args.thumb_width + padding)
        y = padding + row * (thumb_height + label_height + padding)
        with Image.open(path) as image:
            image = image.convert("RGB")
            image.thumbnail((args.thumb_width, thumb_height))
            canvas.paste(image, (x, y))
        draw.text((x, y + thumb_height + 5), path.stem, fill="black", font=font)

    first_page = int(group[0].stem.split("-")[1])
    last_page = int(group[-1].stem.split("-")[1])
    output = args.output_dir / f"pages-{first_page:03d}-{last_page:03d}.jpg"
    canvas.save(output, quality=88)
    print(output)
