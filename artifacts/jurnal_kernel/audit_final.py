from __future__ import annotations

from io import BytesIO
from pathlib import Path
import hashlib
import re
from zipfile import ZipFile

from docx import Document
from docx.oxml.ns import qn
from PIL import Image, ImageChops
from lxml import etree


DOCX = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Jurnal Kernel/"
    "JURNAL KERNEL DIMAS TRI MARTONO.docx"
)
TEMPLATE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Jurnal Kernel/Template .docx"
)


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+(?:[./-][A-Za-zÀ-ÖØ-öø-ÿ0-9]+)*", text)


doc = Document(DOCX)
assert len(doc.sections) == 1
section = doc.sections[0]
assert round(section.page_width.inches, 2) == 8.27
assert round(section.page_height.inches, 2) == 11.69
assert round(section.left_margin.inches, 2) == 1.18
assert round(section.right_margin.inches, 2) == 0.98
assert round(section.top_margin.inches, 2) == 1.18
assert round(section.bottom_margin.inches, 2) == 0.98
assert section.different_first_page_header_footer

title_table = doc.tables[0]
title = title_table.rows[0].cells[0].text.strip()
author_line = title_table.rows[1].cells[0].text.strip()
assert title == (
    "APLIKASI MONITORING STOK ALAT TULIS KANTOR BERBASIS WEB "
    "MENGGUNAKAN MODEL PROTOTYPE"
)
assert author_line == "Dimas Tri Martono1*, dan Rahmi Rizkiana Putri1"
title_runs = [
    run
    for run in title_table.rows[0].cells[0].paragraphs[0].runs
    if run.text.strip()
]
assert len(title_runs) == 1 and title_runs[0].font.size.pt == 13
assert doc.core_properties.author == "Dimas Tri Martono; Rahmi Rizkiana Putri"
assert doc.core_properties.last_modified_by == "Dimas Tri Martono"

english_cell = title_table.rows[3].cells[0]
english_abstract = " ".join(p.text for p in english_cell.paragraphs[1:]).strip()
indonesian_cell = title_table.rows[5].cells[2]
indonesian_abstract = " ".join(p.text for p in indonesian_cell.paragraphs).strip()
english_count = len(words(english_abstract))
indonesian_count = len(words(indonesian_abstract))
assert english_count <= 200
assert indonesian_count <= 200

keyword_text = title_table.rows[7].cells[0].text.strip().splitlines()
assert keyword_text == sorted(keyword_text, key=str.casefold)
assert len(keyword_text) == 5

with ZipFile(DOCX) as output_zip, ZipFile(TEMPLATE) as template_zip:
    document_xml = output_zip.read("word/document.xml")
    settings_xml = output_zip.read("word/settings.xml")
    relationships_xml = output_zip.read("word/_rels/document.xml.rels")
    assert "word/comments.xml" not in output_zip.namelist()
    assert not re.search(rb'w:w="-?\d+\.\d+"', document_xml)

    root = etree.fromstring(document_xml)
    namespaces = {
        "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
        "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    }
    assert not root.xpath(".//w:ins | .//w:del", namespaces=namespaces)
    body_tables = root.xpath("/w:document/w:body/w:tbl", namespaces=namespaces)[1:]
    assert len(body_tables) == 4
    for table in body_tables:
        header_rows = table.xpath("w:tr[1]/w:trPr/w:tblHeader", namespaces=namespaces)
        assert len(header_rows) == 1

    rel_root = etree.fromstring(relationships_xml)
    external_links = [
        node
        for node in rel_root
        if node.get("TargetMode") == "External"
        and node.get("Type", "").endswith("/hyperlink")
    ]
    assert len(external_links) == 10

    preserve_parts = {
        "_rels/.rels",
        "word/styles.xml",
        "word/numbering.xml",
        "word/settings.xml",
        "word/fontTable.xml",
        "word/theme/theme1.xml",
        "word/header1.xml",
        "word/header2.xml",
        "word/_rels/header1.xml.rels",
        "word/_rels/header2.xml.rels",
        "word/footer1.xml",
        "word/footer2.xml",
        "word/footer3.xml",
        "customXML/itemProps1.xml",
        "customXML/item1.xml",
        "customXML/_rels/item1.xml.rels",
    }
    for part in preserve_parts:
        assert hashlib.sha256(output_zip.read(part)).digest() == hashlib.sha256(
            template_zip.read(part)
        ).digest()

assert len(doc.inline_shapes) == 4
image_rows = []
for index, shape in enumerate(doc.inline_shapes, start=1):
    blip = shape._inline.graphic.graphicData.pic.blipFill.blip
    blob = doc.part.related_parts[blip.embed].blob
    image = Image.open(BytesIO(blob)).convert("RGB")
    width_inches = shape.width.inches
    height_inches = shape.height.inches
    dpi = min(image.width / width_inches, image.height / height_inches)
    r, g, b = image.split()
    grayscale = ImageChops.difference(r, g).getbbox() is None and ImageChops.difference(
        g, b
    ).getbbox() is None
    assert dpi >= 300
    assert grayscale
    image_rows.append((index, image.width, image.height, dpi, grayscale))

all_paragraph_text = "\n".join(paragraph.text for paragraph in doc.paragraphs)
reference_numbers = re.findall(r"^\[(\d+)\]", all_paragraph_text, flags=re.MULTILINE)
assert reference_numbers == [str(index) for index in range(1, 11)]
assert not re.search(r"^\s*\d+\.\d+(?:\.\d+)*\s+", all_paragraph_text, flags=re.MULTILINE)

print(f"pages_expected=7")
print(f"abstract_words_en={english_count}")
print(f"abstract_words_id={indonesian_count}")
print(f"authors={author_line}")
print(f"hyperlinks={len(external_links)}")
print(f"references={len(reference_numbers)}")
for index, width, height, dpi, grayscale in image_rows:
    print(
        f"image_{index}={width}x{height}; effective_dpi={dpi:.1f}; "
        f"grayscale={grayscale}"
    )
print("OK: final KERNEL manuscript audit passed")
