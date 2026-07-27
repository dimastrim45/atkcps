from pathlib import Path
from zipfile import ZipFile
import json
import re

from docx import Document
from docx.oxml.ns import qn


DOCX_PATH = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi/"
    "SKRIPSI DIMAS TRI M - WORKING.docx"
)


def paragraph_field_codes(paragraph):
    codes = []
    for instr in paragraph._p.iter(qn("w:instrText")):
        if instr.text:
            codes.append(instr.text.strip())
    return codes


doc = Document(DOCX_PATH)

paragraphs = []
for index, paragraph in enumerate(doc.paragraphs):
    text = paragraph.text.strip()
    fields = paragraph_field_codes(paragraph)
    drawings = list(paragraph._p.iter(qn("w:drawing")))
    pictures = list(paragraph._p.iter(qn("w:pict")))
    if text or fields or drawings or pictures:
        paragraphs.append(
            {
                "index": index,
                "style": paragraph.style.name if paragraph.style else "",
                "text": text,
                "fields": fields,
                "drawings": len(drawings),
                "pictures": len(pictures),
            }
        )

markers = []
marker_pattern = re.compile(
    r"^(BAB\s+[IVX]+|DAFTAR\s+GAMBAR|IMPLEMENTASI|4\.\d+|Gambar\s+4\.)",
    re.IGNORECASE,
)
for item in paragraphs:
    if marker_pattern.search(item["text"]):
        markers.append(item)

heading_like = [
    item
    for item in paragraphs
    if item["style"].lower().startswith("heading")
    or re.match(r"^\d+(?:\.\d+){0,4}\s+\S", item["text"])
    or re.match(r"^BAB\s+[IVX]+", item["text"], re.IGNORECASE)
]

with ZipFile(DOCX_PATH) as archive:
    names = archive.namelist()
    media = sorted(name for name in names if name.startswith("word/media/"))
    document_xml = archive.read("word/document.xml").decode("utf-8", "ignore")
    field_codes = sorted(
        set(
            re.sub(r"<[^>]+>", "", match).strip()
            for match in re.findall(
                r"<w:instrText[^>]*>.*?</w:instrText>",
                document_xml,
                flags=re.DOTALL,
            )
        )
    )

summary = {
    "paragraph_count": len(doc.paragraphs),
    "table_count": len(doc.tables),
    "section_count": len(doc.sections),
    "inline_shape_count": len(doc.inline_shapes),
    "media_count": len(media),
    "media": media,
    "field_codes": field_codes,
    "markers": markers,
    "heading_like": heading_like,
    "front_matter": [
        item for item in paragraphs if 80 <= item["index"] <= 100
    ],
    "chapter_4": [
        item for item in paragraphs if 670 <= item["index"] <= 755
    ],
}

print(json.dumps(summary, ensure_ascii=False, indent=2))
