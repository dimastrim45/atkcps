from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile
import re

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import (
    WD_ALIGN_PARAGRAPH,
    WD_TAB_ALIGNMENT,
    WD_TAB_LEADER,
)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from docx.text.paragraph import Paragraph
from lxml import etree


parser = ArgumentParser()
parser.add_argument("input_docx", type=Path)
parser.add_argument("output_docx", type=Path)
args = parser.parse_args()


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS}


def normalize(text: str) -> str:
    return " ".join((text or "").split())


def find_paragraph(document: Document, text: str):
    target = normalize(text)
    for paragraph in document.paragraphs:
        if normalize(paragraph.text) == target:
            return paragraph
    raise ValueError(f"Paragraph not found: {text}")


def paragraph_range(document: Document, start_text: str, end_text: str):
    paragraphs = document.paragraphs
    start = next(
        index
        for index, paragraph in enumerate(paragraphs)
        if normalize(paragraph.text) == normalize(start_text)
    )
    end = next(
        index
        for index, paragraph in enumerate(paragraphs)
        if normalize(paragraph.text) == normalize(end_text)
    )
    return paragraphs[start + 1 : end]


def set_width(parent, tag: str, width: int) -> None:
    element = parent.find(qn(tag))
    if element is None:
        element = OxmlElement(tag)
        parent.append(element)
    element.set(qn("w:type"), "dxa")
    element.set(qn("w:w"), str(int(width)))


def proportional_widths(widths: list[int], target: int) -> list[int]:
    total = sum(widths)
    scaled = [max(1, round(width * target / total)) for width in widths]
    scaled[-1] += target - sum(scaled)
    return scaled


def set_table_geometry(table, widths: list[int], indent: int = 0) -> None:
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    tbl = table._tbl
    tbl_pr = tbl.tblPr

    set_width(tbl_pr, "w:tblW", sum(widths))
    set_width(tbl_pr, "w:tblInd", indent)

    layout = tbl_pr.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        tbl_pr.append(layout)
    layout.set(qn("w:type"), "fixed")

    alignment = tbl_pr.find(qn("w:jc"))
    if alignment is None:
        alignment = OxmlElement("w:jc")
        tbl_pr.append(alignment)
    alignment.set(qn("w:val"), "left")

    floating = tbl_pr.find(qn("w:tblpPr"))
    if floating is not None:
        tbl_pr.remove(floating)

    grid = tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        grid_column = OxmlElement("w:gridCol")
        grid_column.set(qn("w:w"), str(width))
        grid.append(grid_column)

    for row in tbl.findall(qn("w:tr")):
        tr_pr = row.find(qn("w:trPr"))
        if tr_pr is not None:
            for row_height in tr_pr.findall(qn("w:trHeight")):
                if row_height.get(qn("w:hRule")) == "exact":
                    tr_pr.remove(row_height)

        column_index = 0
        for cell in row.findall(qn("w:tc")):
            cell_pr = cell.find(qn("w:tcPr"))
            if cell_pr is None:
                cell_pr = OxmlElement("w:tcPr")
                cell.insert(0, cell_pr)
            span_element = cell_pr.find(qn("w:gridSpan"))
            span = (
                int(span_element.get(qn("w:val"), "1"))
                if span_element is not None
                else 1
            )
            width = sum(widths[column_index : column_index + span])
            set_width(cell_pr, "w:tcW", width)
            column_index += span


def table_section_indices(document: Document) -> dict[int, int]:
    mapping: dict[int, int] = {}
    table_elements = {table._tbl: index for index, table in enumerate(document.tables)}
    current_section = 0
    for child in document._body._body.iterchildren():
        if child.tag == qn("w:tbl") and child in table_elements:
            mapping[table_elements[child]] = current_section
        if child.tag == qn("w:p"):
            p_pr = child.find(qn("w:pPr"))
            if p_pr is not None and p_pr.find(qn("w:sectPr")) is not None:
                current_section += 1
    return mapping


def fix_overflowing_tables(document: Document) -> list[tuple[int, int, int]]:
    section_for_table = table_section_indices(document)
    section_widths = [
        round(
            section.page_width.twips
            - section.left_margin.twips
            - section.right_margin.twips
        )
        for section in document.sections
    ]
    changes = []
    for index, table in enumerate(document.tables):
        grid = [
            int(column.get(qn("w:w")))
            for column in table._tbl.tblGrid.findall(qn("w:gridCol"))
        ]
        if not grid:
            continue
        tbl_ind = table._tbl.tblPr.find(qn("w:tblInd"))
        indent = (
            int(tbl_ind.get(qn("w:w"), "0"))
            if tbl_ind is not None
            and tbl_ind.get(qn("w:type"), "dxa") == "dxa"
            else 0
        )
        section_index = section_for_table.get(index, len(document.sections) - 1)
        content_width = section_widths[section_index]
        if sum(grid) + indent <= content_width:
            continue
        old_total = sum(grid) + indent
        widths = proportional_widths(grid, content_width)
        first_row = [normalize(cell.text) for cell in table.rows[0].cells]
        if first_row == ["No", "Fitur", "Subfitur", "Deskripsi"]:
            minimum_number_width = 600
            width_delta = minimum_number_width - widths[0]
            if width_delta > 0:
                widths[0] = minimum_number_width
                widths[-1] -= width_delta
        set_table_geometry(table, widths, indent=0)
        changes.append((index, old_total, content_width))
    return changes


def insert_after(paragraph, text: str, style: str):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    result = Paragraph(new_p, paragraph._parent)
    result.style = style
    result.add_run(text)
    return result


def ensure_testing_table_caption(document: Document) -> None:
    target_table = None
    for table in document.tables:
        first_row = [normalize(cell.text) for cell in table.rows[0].cells]
        if first_row[:3] == [
            "No",
            "Antarmuka yang Diuji",
            "Cara Pengujian",
        ]:
            target_table = table
            break
    if target_table is None:
        raise ValueError("Rancangan Pengujian table not found")

    previous = target_table._tbl.getprevious()
    while previous is not None and previous.tag != qn("w:p"):
        previous = previous.getprevious()
    if previous is None:
        raise ValueError("Paragraph before Rancangan Pengujian table not found")

    explanatory = next(
        paragraph for paragraph in document.paragraphs if paragraph._p is previous
    )
    caption_text = "Tabel 3.4 Skenario Evaluasi Sistem Administrator"
    if normalize(explanatory.text) == caption_text:
        return

    existing_caption = None
    for paragraph in document.paragraphs:
        if normalize(paragraph.text) == caption_text:
            existing_caption = paragraph
            break

    suffix = "Skenario Evaluasi Sistem Administrator"
    if explanatory.text.rstrip().endswith(suffix):
        remaining = len(suffix)
        for run in reversed(explanatory.runs):
            if remaining <= 0:
                break
            current = run.text
            take = min(len(current), remaining)
            run.text = current[:-take]
            remaining -= take
        for run in reversed(explanatory.runs):
            if run.text:
                run.text = run.text.rstrip()
                break

    explanatory.style = "Normal"
    explanatory.paragraph_format.left_indent = Pt(0)
    explanatory.paragraph_format.first_line_indent = Pt(0)
    explanatory.paragraph_format.line_spacing = 1.5
    explanatory.paragraph_format.space_before = Pt(0)
    explanatory.paragraph_format.space_after = Pt(10)
    explanatory.paragraph_format.widow_control = True

    if existing_caption is None:
        caption = insert_after(explanatory, caption_text, "Caption Tabel")
    else:
        caption = existing_caption
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.paragraph_format.left_indent = Pt(0)
    caption.paragraph_format.first_line_indent = Pt(0)
    caption.paragraph_format.line_spacing = 1.0
    caption.paragraph_format.space_before = Pt(0)
    caption.paragraph_format.space_after = Pt(10)
    caption.paragraph_format.keep_together = True
    caption.paragraph_format.widow_control = True


def make_run() -> OxmlElement:
    return OxmlElement("w:r")


def field_character(kind: str, *, dirty: bool = False) -> OxmlElement:
    run = make_run()
    character = OxmlElement("w:fldChar")
    character.set(qn("w:fldCharType"), kind)
    if dirty:
        character.set(qn("w:dirty"), "true")
    run.append(character)
    return run


def field_instruction(instruction: str) -> OxmlElement:
    run = make_run()
    text = OxmlElement("w:instrText")
    text.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    text.text = f" {instruction} "
    run.append(text)
    return run


def cached_text_run(text: str) -> OxmlElement:
    run = make_run()
    value = OxmlElement("w:t")
    if text[:1].isspace() or text[-1:].isspace():
        value.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    value.text = text
    run.append(value)
    return run


def replace_caption_number_with_seq(paragraph, label: str) -> bool:
    if paragraph._p.xpath(
        f'.//w:instrText[contains(., "SEQ {label}")]'
    ):
        return False
    match = re.match(
        rf"^{re.escape(label)}\s+(\d+)\.(\d+)\s+(.+)$",
        normalize(paragraph.text),
    )
    if not match:
        return False
    chapter, item, description = match.groups()

    for child in list(paragraph._p):
        if child.tag != qn("w:pPr"):
            paragraph._p.remove(child)

    paragraph._p.append(cached_text_run(f"{label} {chapter}."))
    paragraph._p.append(field_character("begin", dirty=True))
    paragraph._p.append(
        field_instruction(f"SEQ {label} \\r {item} \\* ARABIC")
    )
    paragraph._p.append(field_character("separate"))
    paragraph._p.append(cached_text_run(item))
    paragraph._p.append(field_character("end"))
    paragraph._p.append(cached_text_run(f" {description}"))
    return True


def make_captions_updateable(document: Document) -> tuple[int, int]:
    figures = 0
    tables = 0
    for paragraph in document.paragraphs:
        style_name = paragraph.style.name if paragraph.style else ""
        if style_name == "Caption Gambar":
            figures += int(replace_caption_number_with_seq(paragraph, "Gambar"))
        elif style_name == "Caption Tabel":
            tables += int(replace_caption_number_with_seq(paragraph, "Tabel"))
    return figures, tables


def strip_existing_list_field_markers(paragraphs) -> None:
    for paragraph in paragraphs:
        for run in list(paragraph._p.findall(qn("w:r"))):
            has_toc_instruction = any(
                "TOC" in (node.text or "")
                for node in run.findall(qn("w:instrText"))
            )
            field_chars = run.findall(qn("w:fldChar"))
            if has_toc_instruction or field_chars:
                paragraph._p.remove(run)


def wrap_list_as_field(paragraphs, instruction: str) -> None:
    entries = [paragraph for paragraph in paragraphs if paragraph.text.strip()]
    if not entries:
        raise ValueError(f"No entries available for field: {instruction}")
    strip_existing_list_field_markers(entries)
    first = entries[0]
    insertion_index = 1 if first._p.pPr is not None else 0
    for element in reversed(
        [
            field_character("begin", dirty=True),
            field_instruction(instruction),
            field_character("separate"),
        ]
    ):
        first._p.insert(insertion_index, element)
    entries[-1]._p.append(field_character("end"))


def ensure_table_of_figures_style(document: Document) -> None:
    try:
        style = document.styles["Table of Figures"]
    except KeyError:
        style = document.styles.add_style(
            "Table of Figures",
            WD_STYLE_TYPE.PARAGRAPH,
        )
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    style.paragraph_format.left_indent = Pt(0)
    style.paragraph_format.first_line_indent = Pt(0)
    style.paragraph_format.space_before = Pt(0)
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.line_spacing = 1.4
    style.paragraph_format.tab_stops.clear_all()
    style.paragraph_format.tab_stops.add_tab_stop(
        Inches(5.45),
        WD_TAB_ALIGNMENT.RIGHT,
        WD_TAB_LEADER.DOTS,
    )


def make_front_lists_updateable(document: Document) -> None:
    toc_entries = paragraph_range(document, "DAFTAR ISI", "DAFTAR GAMBAR")
    figure_entries = paragraph_range(document, "DAFTAR GAMBAR", "DAFTAR TABEL")
    table_entries = paragraph_range(
        document,
        "DAFTAR TABEL",
        "BAB I\nPENDAHULUAN",
    )

    wrap_list_as_field(
        toc_entries,
        'TOC \\o "1-3" \\h \\z \\u',
    )
    wrap_list_as_field(
        figure_entries,
        'TOC \\c "Gambar" \\h \\z',
    )
    wrap_list_as_field(
        table_entries,
        'TOC \\c "Tabel" \\h \\z',
    )

    ensure_table_of_figures_style(document)
    for paragraph in figure_entries + table_entries:
        if not paragraph.text.strip():
            continue
        paragraph.style = "Table of Figures"
        paragraph.paragraph_format.left_indent = Pt(0)
        paragraph.paragraph_format.first_line_indent = Pt(0)
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.4

    update_fields = document.settings._element.find(qn("w:updateFields"))
    if update_fields is None:
        update_fields = OxmlElement("w:updateFields")
        document.settings._element.append(update_fields)
    update_fields.set(qn("w:val"), "true")


def align_visible_footer_numbers_right(document: Document) -> None:
    for section in document.sections:
        for paragraph in section.footer.paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT


def patch_all_footer_parts_right(docx_path: Path) -> None:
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
                if re.fullmatch(r"word/footer\d+\.xml", item.filename):
                    root = etree.fromstring(payload)
                    for paragraph in root.xpath(".//w:p", namespaces=NS):
                        p_pr = paragraph.find(qn("w:pPr"))
                        if p_pr is None:
                            p_pr = etree.Element(qn("w:pPr"))
                            paragraph.insert(0, p_pr)
                        alignment = p_pr.find(qn("w:jc"))
                        if alignment is None:
                            alignment = etree.SubElement(p_pr, qn("w:jc"))
                        alignment.set(qn("w:val"), "right")
                    payload = etree.tostring(
                        root,
                        xml_declaration=True,
                        encoding="UTF-8",
                        standalone=True,
                    )
                target.writestr(item, payload)
        temporary_path.replace(docx_path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()


document = Document(args.input_docx)
ensure_testing_table_caption(document)
table_changes = fix_overflowing_tables(document)
caption_changes = make_captions_updateable(document)
make_front_lists_updateable(document)
align_visible_footer_numbers_right(document)

args.output_docx.parent.mkdir(parents=True, exist_ok=True)
document.save(args.output_docx)
patch_all_footer_parts_right(args.output_docx)

print(f"tables_resized={table_changes}")
print(
    f"caption_fields_added=Gambar:{caption_changes[0]},"
    f"Tabel:{caption_changes[1]}"
)
print(args.output_docx)
