from __future__ import annotations

from io import BytesIO
from pathlib import Path
import json
import re
import zipfile

from docx import Document
from docx.oxml.ns import qn
from PIL import Image, ImageChops


NAMED = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Jurnal Integer/1/"
    "JURNAL INTEGER DIMAS TRI MARTONO - REVISI SESUAI PEDOMAN.docx"
)
BLIND = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Jurnal Integer/1/"
    "JURNAL INTEGER - REVISI BLIND REVIEW.docx"
)
IDENTITY_TERMS = (
    "Dimas Tri Martono",
    "Eko Setyo Murdoyo",
    "Rahmi Rizkiana Putri",
    "dimastm45",
    "Institut Teknologi Adhi Tama",
    "Program Studi Teknik Informatika",
    "Jl. Arief Rachman Hakim",
)


def inherited_size_pt(paragraph):
    sizes = [run.font.size.pt for run in paragraph.runs if run.font.size]
    if sizes:
        return sorted(set(round(size, 2) for size in sizes))
    if paragraph.style and paragraph.style.font.size:
        return [round(paragraph.style.font.size.pt, 2)]
    return []


def image_is_grayscale(image: Image.Image) -> bool:
    rgb = image.convert("RGB")
    red, green, blue = rgb.split()
    return (
        ImageChops.difference(red, green).getbbox() is None
        and ImageChops.difference(red, blue).getbbox() is None
    )


def audit(path: Path):
    doc = Document(path)
    text = "\n".join(p.text for p in doc.paragraphs)
    sections = []
    for section in doc.sections:
        sections.append(
            {
                "page_cm": [round(section.page_width.cm, 2), round(section.page_height.cm, 2)],
                "margins_cm": {
                    "top": round(section.top_margin.cm, 2),
                    "left": round(section.left_margin.cm, 2),
                    "bottom": round(section.bottom_margin.cm, 2),
                    "right": round(section.right_margin.cm, 2),
                },
            }
        )

    title = next(p for p in doc.paragraphs if p.text.strip().startswith("APLIKASI MONITORING"))
    abstract_en = next(p for p in doc.paragraphs if p.text.strip().startswith("Abstract."))
    abstract_id = next(p for p in doc.paragraphs if p.text.strip().startswith("Abstrak."))
    keywords_en = next(p for p in doc.paragraphs if p.text.strip().startswith("Keywords:"))
    keywords_id = next(p for p in doc.paragraphs if p.text.strip().startswith("Kata kunci:"))

    pictures = []
    for index, shape in enumerate(doc.inline_shapes, start=1):
        blip = shape._inline.graphic.graphicData.pic.blipFill.blip
        image_part = doc.part.related_parts[blip.embed]
        with Image.open(BytesIO(image_part.blob)) as image:
            width_in = shape.width.inches
            height_in = shape.height.inches
            pictures.append(
                {
                    "index": index,
                    "pixels": list(image.size),
                    "display_inches": [round(width_in, 2), round(height_in, 2)],
                    "effective_dpi": [
                        round(image.width / width_in),
                        round(image.height / height_in),
                    ],
                    "grayscale": image_is_grayscale(image),
                }
            )

    with zipfile.ZipFile(path) as archive:
        archive_names = set(archive.namelist())
        xml = "\n".join(
            archive.read(name).decode("utf-8", errors="ignore")
            for name in archive.namelist()
            if name.endswith((".xml", ".rels"))
        )
        core_xml = archive.read("docProps/core.xml").decode("utf-8", errors="ignore")

    references = [p for p in doc.paragraphs if re.match(r"^\[\d+\]", p.text.strip())]
    hyperlinks = len(doc.element.body.xpath(".//w:hyperlink"))
    return {
        "path": str(path),
        "sections": sections,
        "title_word_count": len(re.findall(r"\b\w+\b", title.text)),
        "title_sizes_pt": inherited_size_pt(title),
        "abstract_en_sizes_pt": inherited_size_pt(abstract_en),
        "abstract_id_sizes_pt": inherited_size_pt(abstract_id),
        "abstract_en_line_spacing": abstract_en.paragraph_format.line_spacing,
        "abstract_id_line_spacing": abstract_id.paragraph_format.line_spacing,
        "normal_style_font": doc.styles["Normal"].font.name,
        "normal_style_size_pt": (
            round(doc.styles["Normal"].font.size.pt, 2)
            if doc.styles["Normal"].font.size
            else None
        ),
        "keywords_en_count": len(keywords_en.text.split(":", 1)[1].split(",")),
        "keywords_id_count": len(keywords_id.text.split(":", 1)[1].split(",")),
        "paragraphs": len(doc.paragraphs),
        "tables": len(doc.tables),
        "inline_pictures": pictures,
        "reference_count": len(references),
        "hyperlink_count": hyperlinks,
        "tracked_changes_present": bool(
            re.search(r"<w:(?:ins|del)(?:\s|>)", xml)
        ),
        "comments_present": "word/comments.xml" in archive_names,
        "identity_terms_found": [term for term in IDENTITY_TERMS if term.lower() in xml.lower()],
        "core_author_present": "<dc:creator></dc:creator>" not in core_xml
        and "<dc:creator/>" not in core_xml,
    }


print(json.dumps({"named": audit(NAMED), "blind": audit(BLIND)}, indent=2, default=str))
