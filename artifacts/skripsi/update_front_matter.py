from pathlib import Path
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from pypdf import PdfReader


BASE_DIR = Path("/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi")
INPUT_PATH = BASE_DIR / "SKRIPSI DIMAS TRI M - UPDATED BAB IV.docx"
PDF_PATH = (
    BASE_DIR
    / "render_draft2"
    / "SKRIPSI DIMAS TRI M - UPDATED BAB IV.pdf"
)
OUTPUT_PATH = BASE_DIR / "SKRIPSI DIMAS TRI M FIXX - UPDATED BAB IV.docx"


def normalize(text):
    return re.sub(r"\s+", " ", text or "").strip()


def roman(number):
    values = [
        (1000, "m"),
        (900, "cm"),
        (500, "d"),
        (400, "cd"),
        (100, "c"),
        (90, "xc"),
        (50, "l"),
        (40, "xl"),
        (10, "x"),
        (9, "ix"),
        (5, "v"),
        (4, "iv"),
        (1, "i"),
    ]
    result = []
    for value, symbol in values:
        while number >= value:
            result.append(symbol)
            number -= value
    return "".join(result)


def find_paragraph(document, text):
    for paragraph in document.paragraphs:
        if normalize(paragraph.text) == normalize(text):
            return paragraph
    raise ValueError(f"Paragraph not found: {text}")


def remove_between(start_paragraph, end_paragraph):
    cursor = start_paragraph._p.getnext()
    while cursor is not None and cursor != end_paragraph._p:
        next_cursor = cursor.getnext()
        cursor.getparent().remove(cursor)
        cursor = next_cursor


def add_entry_before(
    target,
    title,
    page_number,
    style_name,
    *,
    use_dot_leader=True,
    list_layout=False,
):
    paragraph = target.insert_paragraph_before(style=style_name)
    paragraph.paragraph_format.line_spacing = 1.6
    paragraph.paragraph_format.space_after = Pt(0)
    if use_dot_leader:
        paragraph.paragraph_format.tab_stops.add_tab_stop(
            Inches(5.45),
            WD_TAB_ALIGNMENT.RIGHT,
            WD_TAB_LEADER.DOTS,
        )
    else:
        paragraph.paragraph_format.tab_stops.add_tab_stop(
            Inches(5.45),
            WD_TAB_ALIGNMENT.RIGHT,
        )
    title_run = paragraph.add_run(normalize(title))
    paragraph.add_run("\t")
    page_run = paragraph.add_run(str(page_number))
    if list_layout:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        paragraph.paragraph_format.left_indent = Inches(0.95)
        paragraph.paragraph_format.first_line_indent = Inches(0)
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.4
        for run in (title_run, page_run):
            run.font.name = "Times New Roman"
            run._element.get_or_add_rPr().get_or_add_rFonts().set(
                qn("w:ascii"), "Times New Roman"
            )
            run._element.get_or_add_rPr().get_or_add_rFonts().set(
                qn("w:hAnsi"), "Times New Roman"
            )
            run.font.size = Pt(12)
            run.bold = False
            run.italic = False
            run.font.all_caps = False
    return paragraph


document = Document(INPUT_PATH)
reader = PdfReader(PDF_PATH)
page_texts = [normalize(page.extract_text() or "") for page in reader.pages]

body_candidates = [
    index + 1
    for index, text in enumerate(page_texts)
    if "BAB I PENDAHULUAN" in text
]
body_start = max(body_candidates)


def matching_pages(text):
    needle = normalize(text)
    return [
        index + 1
        for index, page_text in enumerate(page_texts)
        if needle and needle in page_text
    ]


def body_page(text):
    candidates = [page for page in matching_pages(text) if page >= body_start]
    if not candidates:
        raise ValueError(f"Body page not found for: {text}")
    physical_page = min(candidates)
    return physical_page - body_start + 1


def heading_page(text):
    normalized = normalize(text)
    if normalized == "KATA PENGANTAR":
        physical_page = min(matching_pages(text))
        return roman(physical_page)
    if normalized in {"DAFTAR ISI", "DAFTAR GAMBAR", "DAFTAR TABEL"}:
        candidates = [
            page for page in matching_pages(text) if page < body_start
        ]
        physical_page = max(candidates)
        return roman(physical_page)
    return body_page(text)


heading_entries = []
for paragraph in document.paragraphs:
    style_name = paragraph.style.name if paragraph.style else ""
    if style_name not in {"Heading 1", "Heading 2", "Heading 3"}:
        continue
    title = normalize(paragraph.text)
    if not title:
        continue
    level = int(style_name.rsplit(" ", 1)[1])
    heading_entries.append((title, heading_page(title), level))

figure_entries = []
table_entries = []
for paragraph in document.paragraphs:
    style_name = paragraph.style.name if paragraph.style else ""
    title = normalize(paragraph.text)
    if style_name == "Caption Gambar" and title:
        figure_entries.append((title, body_page(title)))
    elif style_name == "Caption Tabel" and title:
        table_entries.append((title, body_page(title)))

toc_heading = find_paragraph(document, "DAFTAR ISI")
figures_heading = find_paragraph(document, "DAFTAR GAMBAR")
tables_heading = find_paragraph(document, "DAFTAR TABEL")
chapter_one_heading = find_paragraph(document, "BAB I\nPENDAHULUAN")
preface_heading = find_paragraph(document, "KATA PENGANTAR")

for heading in (
    preface_heading,
    toc_heading,
    figures_heading,
    tables_heading,
    chapter_one_heading,
):
    heading.paragraph_format.page_break_before = True

remove_between(tables_heading, chapter_one_heading)
for title, page_number in table_entries:
    add_entry_before(
        chapter_one_heading,
        title,
        page_number,
        "Normal",
        use_dot_leader=False,
        list_layout=True,
    )

remove_between(figures_heading, tables_heading)
for title, page_number in figure_entries:
    add_entry_before(
        tables_heading,
        title,
        page_number,
        "Normal",
        use_dot_leader=False,
        list_layout=True,
    )

remove_between(toc_heading, figures_heading)
for title, page_number, level in heading_entries:
    add_entry_before(
        figures_heading,
        title,
        page_number,
        f"toc {min(level, 3)}",
    )

document.save(OUTPUT_PATH)

print(f"body_start={body_start}")
print(f"toc_entries={len(heading_entries)}")
print(f"figure_entries={len(figure_entries)}")
print(f"table_entries={len(table_entries)}")
print(OUTPUT_PATH)
