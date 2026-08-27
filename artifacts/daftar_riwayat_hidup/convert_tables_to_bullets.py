from copy import deepcopy
from pathlib import Path
import shutil

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.text.paragraph import Paragraph


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/"
    "Daftar Riwayat Hidup/DAFTAR RIWAYAT HIDUP DIMAS TRI MARTONO.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/"
    "Daftar Riwayat Hidup/"
    "DAFTAR RIWAYAT HIDUP DIMAS TRI MARTONO - REVISI LIST RADIO.docx"
)


def add_round_bullet_numbering(document: Document) -> int:
    """Create a document-level, single-level round-bullet numbering definition."""
    numbering = document.part.numbering_part.element

    abstract_ids = [
        int(element.get(qn("w:abstractNumId")))
        for element in numbering.findall(qn("w:abstractNum"))
        if element.get(qn("w:abstractNumId")) is not None
    ]
    num_ids = [
        int(element.get(qn("w:numId")))
        for element in numbering.findall(qn("w:num"))
        if element.get(qn("w:numId")) is not None
    ]
    abstract_id = max(abstract_ids, default=-1) + 1
    num_id = max(num_ids, default=0) + 1

    abstract_num = OxmlElement("w:abstractNum")
    abstract_num.set(qn("w:abstractNumId"), str(abstract_id))

    multi_level_type = OxmlElement("w:multiLevelType")
    multi_level_type.set(qn("w:val"), "singleLevel")
    abstract_num.append(multi_level_type)

    level = OxmlElement("w:lvl")
    level.set(qn("w:ilvl"), "0")

    start = OxmlElement("w:start")
    start.set(qn("w:val"), "1")
    level.append(start)

    num_format = OxmlElement("w:numFmt")
    num_format.set(qn("w:val"), "bullet")
    level.append(num_format)

    level_text = OxmlElement("w:lvlText")
    level_text.set(qn("w:val"), "•")
    level.append(level_text)

    level_justification = OxmlElement("w:lvlJc")
    level_justification.set(qn("w:val"), "left")
    level.append(level_justification)

    paragraph_properties = OxmlElement("w:pPr")
    tabs = OxmlElement("w:tabs")
    tab = OxmlElement("w:tab")
    tab.set(qn("w:val"), "num")
    tab.set(qn("w:pos"), "420")
    tabs.append(tab)
    paragraph_properties.append(tabs)

    indent = OxmlElement("w:ind")
    indent.set(qn("w:left"), "420")
    indent.set(qn("w:hanging"), "240")
    paragraph_properties.append(indent)
    level.append(paragraph_properties)

    run_properties = OxmlElement("w:rPr")
    run_fonts = OxmlElement("w:rFonts")
    run_fonts.set(qn("w:ascii"), "Arial")
    run_fonts.set(qn("w:hAnsi"), "Arial")
    run_properties.append(run_fonts)
    level.append(run_properties)

    abstract_num.append(level)
    numbering.append(abstract_num)

    num = OxmlElement("w:num")
    num.set(qn("w:numId"), str(num_id))
    abstract_num_id = OxmlElement("w:abstractNumId")
    abstract_num_id.set(qn("w:val"), str(abstract_id))
    num.append(abstract_num_id)
    numbering.append(num)

    return num_id


def apply_bullet(paragraph: Paragraph, num_id: int) -> None:
    paragraph.style = "Normal"
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.line_spacing = 1.5
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(6)
    paragraph.paragraph_format.keep_together = True

    paragraph_properties = paragraph._p.get_or_add_pPr()
    num_properties = OxmlElement("w:numPr")
    level = OxmlElement("w:ilvl")
    level.set(qn("w:val"), "0")
    num_properties.append(level)
    number_id = OxmlElement("w:numId")
    number_id.set(qn("w:val"), str(num_id))
    num_properties.append(number_id)
    paragraph_properties.append(num_properties)


def add_formatted_run(
    paragraph: Paragraph, text: str, *, bold: bool = False
) -> None:
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    run_properties = run._element.get_or_add_rPr()
    run_fonts = run_properties.rFonts
    if run_fonts is None:
        run_fonts = OxmlElement("w:rFonts")
        run_properties.insert(0, run_fonts)
    run_fonts.set(qn("w:ascii"), "Times New Roman")
    run_fonts.set(qn("w:hAnsi"), "Times New Roman")
    run_fonts.set(qn("w:eastAsia"), "Times New Roman")


def insert_bullet_before_table(
    table, num_id: int, title: str, organization: str, period: str, *,
    organization_bold: bool
) -> None:
    paragraph_element = OxmlElement("w:p")
    table._tbl.addprevious(paragraph_element)
    paragraph = Paragraph(paragraph_element, table._parent)
    apply_bullet(paragraph, num_id)

    add_formatted_run(paragraph, title.strip(), bold=True)
    if organization.strip():
        add_formatted_run(paragraph, " — ")
        add_formatted_run(
            paragraph, organization.strip(), bold=organization_bold
        )
    if period.strip():
        add_formatted_run(paragraph, f" ({period.strip()})")


def table_rows(table):
    return [
        tuple(cell.text.strip() for cell in row.cells[:3])
        for row in table.rows
    ]


shutil.copy2(SOURCE, OUTPUT)
doc = Document(OUTPUT)

if len(doc.tables) != 3:
    raise RuntimeError(
        f"Expected three tables in the manually edited document, found {len(doc.tables)}."
    )

education_table = doc.tables[1]
experience_table = doc.tables[2]
education_rows = table_rows(education_table)
experience_rows = table_rows(experience_table)

bullet_num_id = add_round_bullet_numbering(doc)

for title, organization, period in education_rows:
    insert_bullet_before_table(
        education_table,
        bullet_num_id,
        title,
        organization,
        period,
        organization_bold=False,
    )

for title, organization, period in experience_rows:
    insert_bullet_before_table(
        experience_table,
        bullet_num_id,
        title,
        organization,
        period,
        organization_bold=True,
    )

education_table._element.getparent().remove(education_table._element)
experience_table._element.getparent().remove(experience_table._element)

doc.save(OUTPUT)
print(OUTPUT)
