from __future__ import annotations

from pathlib import Path
import hashlib
from zipfile import ZipFile

from lxml import etree


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/5/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/5/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI DAFTAR ISI ROMAWI "
    "DAN LAMPIRAN.docx"
)

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}


def text(paragraph: etree._Element) -> str:
    return "".join(paragraph.xpath(".//w:t/text()", namespaces=NS)).strip()


def style(paragraph: etree._Element) -> str:
    values = paragraph.xpath("./w:pPr/w:pStyle/@w:val", namespaces=NS)
    return values[0] if values else ""


with ZipFile(SOURCE) as source_zip, ZipFile(OUTPUT) as output_zip:
    assert set(source_zip.namelist()) == set(output_zip.namelist())
    intentionally_changed = {
        "word/document.xml",
        "word/styles.xml",
        "word/settings.xml",
    }
    for part in source_zip.namelist():
        if part in intentionally_changed:
            continue
        assert hashlib.sha256(source_zip.read(part)).digest() == hashlib.sha256(
            output_zip.read(part)
        ).digest(), part

    document_root = etree.fromstring(output_zip.read("word/document.xml"))
    styles_root = etree.fromstring(output_zip.read("word/styles.xml"))
    settings_root = etree.fromstring(output_zip.read("word/settings.xml"))

paragraphs = document_root.xpath("/w:document/w:body/w:p", namespaces=NS)

statement_title = [
    paragraph
    for paragraph in paragraphs
    if text(paragraph) == "SURAT PERNYATAAN KEASLIAN SKRIPSI"
]
assert len(statement_title) == 1
statement_instruction = "".join(
    statement_title[0].xpath(".//w:instrText/text()", namespaces=NS)
)
assert statement_instruction == (
    ' TC "SURAT PERNYATAAN KEASLIAN SKRIPSI" \\f C \\l "1" '
)
assert statement_title[0].xpath(
    './/w:bookmarkStart[@w:name="_TocCodexRomanIV"]', namespaces=NS
)

statement_entries = [
    paragraph
    for paragraph in paragraphs
    if style(paragraph) == "TOC1"
    and text(paragraph) == "SURAT PERNYATAAN KEASLIAN SKRIPSIiv"
]
assert len(statement_entries) == 1
assert statement_entries[0].xpath(
    './w:hyperlink[@w:anchor="_TocCodexRomanIV"]', namespaces=NS
)
assert "PAGEREF _TocCodexRomanIV" in "".join(
    statement_entries[0].xpath(".//w:instrText/text()", namespaces=NS)
)

lampiran_heading = [
    paragraph
    for paragraph in paragraphs
    if style(paragraph) == "LampiranNoTOC" and text(paragraph) == "LAMPIRAN"
]
assert len(lampiran_heading) == 1
lampiran_instruction = "".join(
    lampiran_heading[0].xpath(".//w:instrText/text()", namespaces=NS)
)
assert lampiran_instruction == ' TC "LAMPIRAN" \\f C \\l "1" \\n '

lampiran_entries = [
    paragraph
    for paragraph in paragraphs
    if style(paragraph) == "TOC1" and text(paragraph) == "LAMPIRAN"
]
assert len(lampiran_entries) == 1
assert not lampiran_entries[0].xpath(".//w:tab", namespaces=NS)
assert not lampiran_entries[0].xpath(".//w:instrText", namespaces=NS)

custom_styles = styles_root.xpath(
    './w:style[@w:styleId="LampiranNoTOC"]', namespaces=NS
)
assert len(custom_styles) == 1
assert custom_styles[0].xpath(
    './w:basedOn[@w:val="Heading1"]', namespaces=NS
)
assert custom_styles[0].xpath('./w:pPr/w:outlineLvl[@w:val="9"]', namespaces=NS)

update_fields = settings_root.xpath('./w:updateFields[@w:val="true"]', namespaces=NS)
assert len(update_fields) == 1
toc_begin = document_root.xpath(
    './/w:p[.//w:instrText[contains(., "TOC \\o")]]/'
    'w:r/w:fldChar[@w:fldCharType="begin"][@w:dirty="true"]',
    namespaces=NS,
)
assert len(toc_begin) == 1

tc_instructions = [
    value.strip()
    for value in document_root.xpath(".//w:instrText/text()", namespaces=NS)
    if value.strip().startswith("TC ")
]
assert len(tc_instructions) == 6

print("statement_toc_entry=SURAT PERNYATAAN KEASLIAN SKRIPSI / iv")
print("lampiran_toc_entry=LAMPIRAN / no page number")
print(f"tc_fields={len(tc_instructions)}")
print("update_fields_on_open=true")
print("OK: TOC structure audit passed")
