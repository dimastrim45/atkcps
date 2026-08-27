from pathlib import Path

from PIL import Image, ImageDraw


SOURCE = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/"
    "artifacts/skripsi/qa_class_diagram_final"
)
OUTPUT = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/"
    "artifacts/skripsi/qa_class_diagram_final_contact_sheets"
)
PAGE_NUMBERS = [
    *range(31, 40),
    45,
    77,
    *range(138, 155),
]

THUMB_WIDTH = 420
LABEL_HEIGHT = 34
COLUMNS = 2
ROWS = 2
PADDING = 14


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    pages = []

    for page_number in PAGE_NUMBERS:
        path = SOURCE / f"page-{page_number}.png"
        image = Image.open(path).convert("RGB")
        thumb_height = round(image.height * THUMB_WIDTH / image.width)
        thumbnail = image.resize(
            (THUMB_WIDTH, thumb_height), Image.Resampling.LANCZOS
        )
        pages.append((page_number, thumbnail))

    cell_width = THUMB_WIDTH + PADDING * 2
    cell_height = max(image.height for _, image in pages) + LABEL_HEIGHT + PADDING * 2
    sheet_width = cell_width * COLUMNS
    sheet_height = cell_height * ROWS

    for sheet_index in range(0, len(pages), COLUMNS * ROWS):
        sheet = Image.new("RGB", (sheet_width, sheet_height), "white")
        draw = ImageDraw.Draw(sheet)
        subset = pages[sheet_index : sheet_index + COLUMNS * ROWS]

        for position, (page_number, image) in enumerate(subset):
            column = position % COLUMNS
            row = position // COLUMNS
            x = column * cell_width + PADDING
            y = row * cell_height + PADDING
            draw.text((x, y), f"Page {page_number}", fill="black")
            sheet.paste(image, (x, y + LABEL_HEIGHT))

        output_path = OUTPUT / f"sheet-{sheet_index // (COLUMNS * ROWS) + 1}.png"
        sheet.save(output_path)
        print(output_path)


if __name__ == "__main__":
    main()
