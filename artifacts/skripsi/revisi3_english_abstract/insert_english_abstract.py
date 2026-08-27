from pathlib import Path

from PIL import Image, ImageChops
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


SOURCE_DOCX = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/3/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146.docx"
)
SOURCE_PAGE = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi/"
    "revisi3_english_abstract/pdf_source/english_abstract_300.png"
)
CROPPED_PAGE = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi/"
    "revisi3_english_abstract/pdf_source/english_abstract_cropped.png"
)
OUTPUT_DOCX = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/3/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - "
    "REVISI ABSTRAK BAHASA INGGRIS FINAL.docx"
)


def crop_pdf_page() -> None:
    """Crop only the PDF's unused outer whitespace; retain all certified content."""
    image = Image.open(SOURCE_PAGE).convert("RGB")
    white = Image.new("RGB", image.size, "white")
    difference = ImageChops.difference(image, white).convert("L")
    mask = difference.point(lambda value: 255 if value > 18 else 0)
    bbox = mask.getbbox()
    if bbox is None:
        raise RuntimeError("The rendered English abstract page appears blank.")

    padding = 28
    left = max(0, bbox[0] - padding)
    top = max(0, bbox[1] - padding)
    right = min(image.width, bbox[2] + padding)
    bottom = min(image.height, bbox[3] + padding)
    image.crop((left, top, right, bottom)).save(CROPPED_PAGE, dpi=(300, 300))


def set_update_fields(document: Document) -> None:
    """Ask Microsoft Word to refresh page-sensitive fields when the file opens."""
    settings = document.settings._element
    update_fields = settings.find(qn("w:updateFields"))
    if update_fields is None:
        update_fields = OxmlElement("w:updateFields")
        settings.append(update_fields)
    update_fields.set(qn("w:val"), "true")


def update_front_matter_toc_results(document: Document) -> None:
    """Keep the displayed TOC page results correct before Word refreshes fields."""
    replacements = {
        "KATA PENGANTAR": ("vi", "vii"),
        "DAFTAR ISI": ("viii", "ix"),
        "DAFTAR GAMBAR": ("x", "xi"),
        "DAFTAR TABEL": ("xiii", "xiv"),
    }
    changed = set()
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        for label, (old_page, new_page) in replacements.items():
            if text != f"{label}\t{old_page}":
                continue
            text_nodes = paragraph._p.xpath(".//w:t")
            for text_node in reversed(text_nodes):
                if text_node.text == old_page:
                    text_node.text = new_page
                    changed.add(label)
                    break

    missing = sorted(set(replacements) - changed)
    if missing:
        raise RuntimeError(
            "The following front-matter TOC entries were not updated: "
            + ", ".join(missing)
        )


def main() -> None:
    crop_pdf_page()
    document = Document(SOURCE_DOCX)

    kata_pengantar = None
    for paragraph in document.paragraphs:
        if " ".join(paragraph.text.split()).upper() == "KATA PENGANTAR":
            kata_pengantar = paragraph
            break
    if kata_pengantar is None:
        raise RuntimeError("Heading KATA PENGANTAR was not found.")

    abstract_page = kata_pengantar.insert_paragraph_before()
    abstract_page.paragraph_format.page_break_before = True
    abstract_page.paragraph_format.space_before = Pt(0)
    abstract_page.paragraph_format.space_after = Pt(0)
    abstract_page.paragraph_format.line_spacing = 1
    abstract_page.alignment = WD_ALIGN_PARAGRAPH.CENTER

    run = abstract_page.add_run()
    inline_shape = run.add_picture(str(CROPPED_PAGE), width=Cm(13.95))
    inline_shape._inline.docPr.set(
        "descr",
        "English abstract certified and signed by ITATS Language Center",
    )

    update_front_matter_toc_results(document)
    set_update_fields(document)
    document.save(OUTPUT_DOCX)
    print(OUTPUT_DOCX)


if __name__ == "__main__":
    main()
