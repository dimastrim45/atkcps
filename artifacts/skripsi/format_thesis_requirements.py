from __future__ import annotations

from argparse import ArgumentParser
from copy import deepcopy
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from lxml import etree


parser = ArgumentParser()
parser.add_argument("input_docx", type=Path)
parser.add_argument("output_docx", type=Path)
args = parser.parse_args()


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS, "m": "http://schemas.openxmlformats.org/officeDocument/2006/math"}


def normalized(text: str) -> str:
    return " ".join((text or "").split())


def paragraph_named(document: Document, text: str):
    target = normalized(text)
    for paragraph in document.paragraphs:
        if normalized(paragraph.text) == target:
            return paragraph
    raise ValueError(f"Paragraph not found: {text}")


def paragraph_index(document: Document, text: str) -> int:
    target = normalized(text)
    for index, paragraph in enumerate(document.paragraphs):
        if normalized(paragraph.text) == target:
            return index
    raise ValueError(f"Paragraph not found: {text}")


def has_section_properties(paragraph_element) -> bool:
    p_pr = paragraph_element.find(qn("w:pPr"))
    return p_pr is not None and p_pr.find(qn("w:sectPr")) is not None


def ensure_front_matter_section(document: Document) -> None:
    chapter_one = paragraph_named(document, "BAB I\nPENDAHULUAN")
    tables_heading = paragraph_named(document, "DAFTAR TABEL")

    cursor = tables_heading._p.getnext()
    existing_break = None
    while cursor is not None and cursor is not chapter_one._p:
        if cursor.tag == qn("w:p") and has_section_properties(cursor):
            existing_break = cursor
            break
        cursor = cursor.getnext()

    if existing_break is None:
        section_properties = deepcopy(document.sections[0]._sectPr)
        for page_number_type in section_properties.findall(qn("w:pgNumType")):
            section_properties.remove(page_number_type)
        section_type = section_properties.find(qn("w:type"))
        if section_type is None:
            section_type = OxmlElement("w:type")
            section_properties.insert(0, section_type)
        section_type.set(qn("w:val"), "nextPage")

        existing_break = OxmlElement("w:p")
        p_pr = OxmlElement("w:pPr")
        p_pr.append(section_properties)
        existing_break.append(p_pr)
    else:
        existing_break.getparent().remove(existing_break)

    # The section break must remain after every List of Tables entry and
    # immediately before BAB I.
    chapter_one._p.addprevious(existing_break)


def replace_page_number_type(section, number_format: str, start: int | None) -> None:
    sect_pr = section._sectPr
    for existing in sect_pr.findall(qn("w:pgNumType")):
        sect_pr.remove(existing)
    page_number_type = OxmlElement("w:pgNumType")
    page_number_type.set(qn("w:fmt"), number_format)
    if start is not None:
        page_number_type.set(qn("w:start"), str(start))
    sect_pr.append(page_number_type)


def clear_paragraph(paragraph) -> None:
    for child in list(paragraph._p):
        if child.tag != qn("w:pPr"):
            paragraph._p.remove(child)


def add_page_field(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    begin_run = OxmlElement("w:r")
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    begin_run.append(begin)

    instruction_run = OxmlElement("w:r")
    instruction = OxmlElement("w:instrText")
    instruction.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    instruction.text = " PAGE "
    instruction_run.append(instruction)

    separate_run = OxmlElement("w:r")
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    separate_run.append(separate)

    value_run = OxmlElement("w:r")
    value = OxmlElement("w:t")
    value.text = "1"
    value_run.append(value)

    end_run = OxmlElement("w:r")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    end_run.append(end)

    for element in (begin_run, instruction_run, separate_run, value_run, end_run):
        paragraph._p.append(element)


def configure_sections(document: Document) -> None:
    if len(document.sections) < 4:
        raise ValueError(
            f"Expected front matter + portrait + landscape + portrait sections; "
            f"found {len(document.sections)}"
        )

    for section in document.sections:
        section.left_margin = Cm(4)
        section.top_margin = Cm(3)
        section.right_margin = Cm(3)
        section.bottom_margin = Cm(3)
        section.footer_distance = Cm(1.5)
        section.different_first_page_header_footer = False

    replace_page_number_type(document.sections[0], "lowerRoman", 1)
    replace_page_number_type(document.sections[1], "decimal", 1)
    for section in document.sections[2:]:
        replace_page_number_type(section, "decimal", None)

    first_footer = document.sections[0].footer
    first_footer.is_linked_to_previous = False
    if not first_footer.paragraphs:
        footer_paragraph = first_footer.add_paragraph()
    else:
        footer_paragraph = first_footer.paragraphs[0]
    for extra_paragraph in list(first_footer.paragraphs[1:]):
        extra_paragraph._element.getparent().remove(extra_paragraph._element)
    clear_paragraph(footer_paragraph)
    add_page_field(footer_paragraph)

    for section in document.sections[1:]:
        section.footer.is_linked_to_previous = True


def contains_math(paragraph) -> bool:
    return bool(paragraph._p.xpath(".//m:oMath | .//m:oMathPara"))


def contains_drawing(paragraph) -> bool:
    return bool(paragraph._p.xpath(".//w:drawing | .//w:pict"))


def is_numbered(paragraph) -> bool:
    return (
        paragraph._p.pPr is not None
        and paragraph._p.pPr.find(qn("w:numPr")) is not None
    )


def set_common_paragraph_controls(paragraph) -> None:
    paragraph.paragraph_format.widow_control = True


def remove_leading_whitespace(paragraph) -> None:
    still_leading = True
    for run in paragraph._p.findall(qn("w:r")):
        for child in list(run):
            if not still_leading:
                return
            if child.tag == qn("w:tab"):
                run.remove(child)
            elif child.tag == qn("w:t"):
                child.text = (child.text or "").lstrip()
                if child.text:
                    still_leading = False


def format_body_paragraph(paragraph) -> None:
    style_name = paragraph.style.name if paragraph.style else ""
    text = paragraph.text.strip()
    if not text:
        return

    set_common_paragraph_controls(paragraph)
    paragraph.paragraph_format.space_before = Pt(0)

    if style_name.startswith("Heading"):
        paragraph.paragraph_format.left_indent = Pt(0)
        paragraph.paragraph_format.first_line_indent = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.5
        paragraph.paragraph_format.keep_with_next = True
        paragraph.paragraph_format.keep_together = True
        return

    if style_name in {"Caption Gambar", "Caption Tabel"}:
        paragraph.paragraph_format.left_indent = Pt(0)
        paragraph.paragraph_format.first_line_indent = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.0
        paragraph.paragraph_format.space_after = Pt(10)
        paragraph.paragraph_format.keep_together = True
        remove_leading_whitespace(paragraph)
        return

    is_block = (
        style_name in {"Quote", "Intense Quote"}
        or contains_math(paragraph)
        or text.startswith("\t=")
        or text.startswith("=")
    )
    if is_block:
        paragraph.paragraph_format.line_spacing = 1.0
        paragraph.paragraph_format.space_after = Pt(10)
        paragraph.paragraph_format.keep_together = True
        return

    paragraph.paragraph_format.line_spacing = 1.5
    paragraph.paragraph_format.space_after = Pt(10)
    if not is_numbered(paragraph):
        paragraph.paragraph_format.left_indent = Pt(0)
        paragraph.paragraph_format.first_line_indent = Pt(0)
        remove_leading_whitespace(paragraph)


def format_document_paragraphs(document: Document) -> None:
    paragraphs = document.paragraphs
    chapter_one_index = paragraph_index(document, "BAB I\nPENDAHULUAN")
    bibliography_index = paragraph_index(document, "DAFTAR PUSTAKA")
    appendix_index = paragraph_index(document, "LAMPIRAN")

    # Formal statement and preface prose are narrative paragraphs, but designed
    # cover, approval, signature, and generated-list layouts are left intact.
    for lead in (
        "Dengan ini saya menyatakan bahwa skripsi ini",
        "Apabila ditemukan suatu penjiplakan atau plagiat",
    ):
        for paragraph in paragraphs:
            if normalized(paragraph.text).startswith(lead):
                format_body_paragraph(paragraph)

    preface_start = paragraph_index(document, "KATA PENGANTAR")
    toc_start = paragraph_index(document, "DAFTAR ISI")
    for paragraph in paragraphs[preface_start:toc_start]:
        if (
            paragraph.text.strip()
            and paragraph.alignment != WD_ALIGN_PARAGRAPH.RIGHT
        ):
            format_body_paragraph(paragraph)

    for paragraph in paragraphs[chapter_one_index:bibliography_index]:
        if contains_drawing(paragraph) and not paragraph.text.strip():
            set_common_paragraph_controls(paragraph)
            continue
        format_body_paragraph(paragraph)

    bibliography_heading = paragraphs[bibliography_index]
    format_body_paragraph(bibliography_heading)
    for paragraph in paragraphs[bibliography_index + 1 : appendix_index]:
        if not paragraph.text.strip():
            continue
        set_common_paragraph_controls(paragraph)
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(10)
        paragraph.paragraph_format.line_spacing = 1.0
        # A hanging indent keeps the reference number at the left margin while
        # subsequent lines remain easy to scan.
        paragraph.paragraph_format.left_indent = Pt(21.25)
        paragraph.paragraph_format.first_line_indent = Pt(-21.25)

    for paragraph in paragraphs[appendix_index:]:
        if contains_drawing(paragraph) and not paragraph.text.strip():
            set_common_paragraph_controls(paragraph)
            continue
        format_body_paragraph(paragraph)

    for formal_heading_text in (
        "LEMBAR PENGESAHAN",
        "LEMBAR PERSETUJUAN",
        "SURAT PERNYATAAN KEASLIAN SKRIPSI",
    ):
        formal_heading = paragraph_named(document, formal_heading_text)
        formal_heading.paragraph_format.page_break_before = True
        formal_heading.paragraph_format.keep_with_next = True
        formal_heading.paragraph_format.keep_together = True
        formal_heading.paragraph_format.widow_control = True

    # These labels act as headings inside the Systematics section even though
    # their source style is Normal.
    for paragraph in paragraphs:
        label = normalized(paragraph.text)
        if label in {
            "BAB I. PENDAHULUAN",
            "BAB II. LANDASAN TEORI",
            "BAB III. METODOLOGI",
        }:
            paragraph.paragraph_format.keep_with_next = True
            paragraph.paragraph_format.keep_together = True
            paragraph.paragraph_format.widow_control = True


def format_note_part(xml_bytes: bytes) -> bytes:
    root = etree.fromstring(xml_bytes)
    for note in root.xpath("./w:footnote | ./w:endnote", namespaces=NS):
        note_id = note.get(qn("w:id"))
        if note_id in {"-1", "0"}:
            continue
        for paragraph in note.xpath(".//w:p", namespaces=NS):
            p_pr = paragraph.find(qn("w:pPr"))
            if p_pr is None:
                p_pr = etree.Element(qn("w:pPr"))
                paragraph.insert(0, p_pr)
            spacing = p_pr.find(qn("w:spacing"))
            if spacing is None:
                spacing = etree.SubElement(p_pr, qn("w:spacing"))
            spacing.set(qn("w:before"), "0")
            spacing.set(qn("w:after"), "0")
            spacing.set(qn("w:line"), "240")
            spacing.set(qn("w:lineRule"), "auto")
            if p_pr.find(qn("w:widowControl")) is None:
                etree.SubElement(p_pr, qn("w:widowControl"))
    return etree.tostring(
        root,
        xml_declaration=True,
        encoding="UTF-8",
        standalone=True,
    )


def patch_note_parts(docx_path: Path) -> None:
    with NamedTemporaryFile(
        suffix=".docx",
        delete=False,
        dir=docx_path.parent,
    ) as temporary:
        temporary_path = Path(temporary.name)
    try:
        with ZipFile(docx_path, "r") as source, ZipFile(
            temporary_path,
            "w",
            ZIP_DEFLATED,
        ) as target:
            for item in source.infolist():
                payload = source.read(item.filename)
                if item.filename in {"word/footnotes.xml", "word/endnotes.xml"}:
                    payload = format_note_part(payload)
                target.writestr(item, payload)
        temporary_path.replace(docx_path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()


args.output_docx.parent.mkdir(parents=True, exist_ok=True)
document = Document(args.input_docx)
ensure_front_matter_section(document)

with NamedTemporaryFile(
    suffix=".docx",
    delete=False,
    dir=args.output_docx.parent,
) as first_temporary:
    first_temporary_path = Path(first_temporary.name)

try:
    document.save(first_temporary_path)
    document = Document(first_temporary_path)
    configure_sections(document)
    format_document_paragraphs(document)
    document.save(args.output_docx)
finally:
    if first_temporary_path.exists():
        first_temporary_path.unlink()

patch_note_parts(args.output_docx)
print(args.output_docx)
