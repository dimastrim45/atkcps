from pathlib import Path
from zipfile import ZipFile

from lxml import etree


DOCX_PATH = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi/"
    "SKRIPSI DIMAS TRI M - WORKING.docx"
)
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}

with ZipFile(DOCX_PATH) as archive:
    document_root = etree.fromstring(archive.read("word/document.xml"))
    styles_root = etree.fromstring(archive.read("word/styles.xml"))

for style in styles_root.xpath(".//w:style", namespaces=NS):
    style_name = style.xpath("./w:name/@w:val", namespaces=NS)
    if style_name and (
        "Caption" in style_name[0]
        or style_name[0] in {"heading 5", "heading 6"}
    ):
        style_id = style.get(
            "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}styleId"
        )
        based_on = style.xpath("./w:basedOn/@w:val", namespaces=NS)
        outline = style.xpath("./w:pPr/w:outlineLvl/@w:val", namespaces=NS)
        print(
            "STYLE",
            style_id,
            style_name[0],
            "basedOn=",
            based_on,
            "outline=",
            outline,
        )

paragraphs = document_root.xpath(".//w:p", namespaces=NS)
for index, paragraph in enumerate(paragraphs):
    text = "".join(paragraph.xpath(".//w:t/text()", namespaces=NS)).strip()
    instructions = [
        value.strip()
        for value in paragraph.xpath(".//w:instrText/text()", namespaces=NS)
        if value.strip()
    ]
    style = paragraph.xpath("./w:pPr/w:pStyle/@w:val", namespaces=NS)
    if instructions or text in {"DAFTAR ISI", "DAFTAR GAMBAR", "DAFTAR TABEL"}:
        print(
            "PARA",
            index,
            "style=",
            style,
            "text=",
            repr(text[:180]),
            "field=",
            instructions,
        )
