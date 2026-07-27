from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import re

from docx import Document
from docx.oxml.ns import qn
from lxml import etree
from pypdf import PdfReader


parser = ArgumentParser()
parser.add_argument("docx", type=Path)
parser.add_argument("pdf", type=Path)
args = parser.parse_args()


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def roman(number: int) -> str:
    values = [
        (1000, "m"), (900, "cm"), (500, "d"), (400, "cd"),
        (100, "c"), (90, "xc"), (50, "l"), (40, "xl"),
        (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i"),
    ]
    result = []
    for value, symbol in values:
        while number >= value:
            result.append(symbol)
            number -= value
    return "".join(result)


document = Document(args.docx)
paragraphs = document.paragraphs
reader = PdfReader(args.pdf)
page_texts = [normalize(page.extract_text() or "") for page in reader.pages]


def paragraph_index(text: str) -> int:
    target = normalize(text)
    for index, paragraph in enumerate(paragraphs):
        if normalize(paragraph.text) == target:
            return index
    raise ValueError(text)


def entries_between(start_text: str, end_text: str):
    start = paragraph_index(start_text)
    end = paragraph_index(end_text)
    entries = []
    for paragraph in paragraphs[start + 1:end]:
        if "\t" not in paragraph.text:
            continue
        title, page = paragraph.text.rsplit("\t", 1)
        entries.append((normalize(title), normalize(page)))
    return entries


def matching_pages(text: str):
    needle = normalize(text)
    return [
        index + 1
        for index, page_text in enumerate(page_texts)
        if needle and needle in page_text
    ]


body_start = max(matching_pages("BAB I PENDAHULUAN"))


def body_page(text: str) -> str:
    candidates = [page for page in matching_pages(text) if page >= body_start]
    if not candidates:
        raise ValueError(f"Missing in rendered body: {text}")
    return str(min(candidates) - body_start + 1)


def heading_page(text: str) -> str:
    if text in {"ABSTRAK", "KATA PENGANTAR"}:
        return roman(min(matching_pages(text)))
    if text in {"DAFTAR ISI", "DAFTAR GAMBAR", "DAFTAR TABEL"}:
        candidates = [page for page in matching_pages(text) if page < body_start]
        return roman(max(candidates))
    if text in {"DAFTAR PUSTAKA", "LAMPIRAN"}:
        candidates = [page for page in matching_pages(text) if page >= body_start]
        return str(max(candidates) - body_start + 1)
    return body_page(text)


toc_entries = entries_between("DAFTAR ISI", "DAFTAR GAMBAR")
figure_entries = entries_between("DAFTAR GAMBAR", "DAFTAR TABEL")
table_entries = entries_between("DAFTAR TABEL", "BAB I\nPENDAHULUAN")

mismatches = []
for kind, entries, resolver in (
    ("TOC", toc_entries, heading_page),
    ("FIGURE", figure_entries, body_page),
    ("TABLE", table_entries, body_page),
):
    for title, stored_page in entries:
        actual_page = resolver(title)
        if stored_page.lower() != actual_page.lower():
            mismatches.append((kind, title, stored_page, actual_page))

functional_caption = next(
    paragraph
    for paragraph in paragraphs
    if normalize(paragraph.text) == "Tabel 3.2 Kebutuhan Fungsional Sistem"
)
functional_seq = bool(
    functional_caption._p.xpath(
        './/w:instrText[contains(., "SEQ Tabel")]'
    )
)

section_widths = [
    round(
        section.page_width.twips
        - section.left_margin.twips
        - section.right_margin.twips
    )
    for section in document.sections
]
table_overflows = []
for index, table in enumerate(document.tables):
    widths = [
        int(column.get(qn("w:w")))
        for column in table._tbl.tblGrid.findall(qn("w:gridCol"))
    ]
    if widths and sum(widths) > max(section_widths):
        table_overflows.append((index, sum(widths), max(section_widths)))

with ZipFile(args.docx) as archive:
    settings = etree.fromstring(archive.read("word/settings.xml"))
    document_xml = etree.fromstring(archive.read("word/document.xml"))
    namespaces = {
        "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    }
    instructions = [
        normalize(node.text)
        for node in document_xml.xpath(".//w:instrText", namespaces=namespaces)
    ]
    update_fields = settings.xpath(
        ".//w:updateFields[@w:val='true' or @w:val='1']",
        namespaces=namespaces,
    )

required_fields = {
    'TOC \\o "1-3" \\h \\z \\u',
    'TOC \\c "Gambar" \\h \\z',
    'TOC \\c "Tabel" \\h \\z',
}

assert not mismatches, mismatches
assert functional_seq
assert any(
    title == "Tabel 3.2 Kebutuhan Fungsional Sistem"
    for title, _ in table_entries
)
assert not table_overflows, table_overflows
assert required_fields.issubset(set(instructions)), instructions
assert update_fields
assert matching_pages("BAB IV HASIL PENELITIAN")
assert matching_pages("Gambar 2.2 Sequence Diagram Login")
assert matching_pages("BAB V. KESIMPULAN DAN SARAN")
assert matching_pages("LAMPIRAN")

print(f"pages={len(reader.pages)}")
print(f"body_start={body_start}")
print(f"toc_entries={len(toc_entries)}")
print(f"figure_entries={len(figure_entries)}")
print(f"table_entries={len(table_entries)}")
print("mismatches=0")
print("functional_caption_seq=true")
print("native_update_fields=true")
print("table_overflows=0")
