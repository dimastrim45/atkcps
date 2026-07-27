from pathlib import Path
import re

from docx import Document
from pypdf import PdfReader


BASE_DIR = Path("/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi")
DOCX_PATH = BASE_DIR / "SKRIPSI DIMAS TRI M FIXX - UPDATED BAB IV.docx"
PDF_PATH = (
    BASE_DIR
    / "render_final5"
    / "SKRIPSI DIMAS TRI M FIXX - UPDATED BAB IV.pdf"
)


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


document = Document(DOCX_PATH)
paragraphs = document.paragraphs
reader = PdfReader(PDF_PATH)
page_texts = [normalize(page.extract_text() or "") for page in reader.pages]


def paragraph_index(text):
    target = normalize(text)
    for index, paragraph in enumerate(paragraphs):
        if normalize(paragraph.text) == target:
            return index
    raise ValueError(text)


def entries_between(start_text, end_text):
    start = paragraph_index(start_text)
    end = paragraph_index(end_text)
    entries = []
    for paragraph in paragraphs[start + 1 : end]:
        if "\t" not in paragraph.text:
            continue
        title, page = paragraph.text.rsplit("\t", 1)
        entries.append((normalize(title), normalize(page)))
    return entries


def matching_pages(text):
    needle = normalize(text)
    return [
        index + 1
        for index, page_text in enumerate(page_texts)
        if needle in page_text
    ]


body_start = max(matching_pages("BAB I PENDAHULUAN"))


def body_page(text):
    candidates = [page for page in matching_pages(text) if page >= body_start]
    if not candidates:
        raise ValueError(f"Missing in rendered body: {text}")
    return str(min(candidates) - body_start + 1)


def heading_page(text):
    if text == "KATA PENGANTAR":
        return roman(min(matching_pages(text)))
    if text in {"DAFTAR ISI", "DAFTAR GAMBAR", "DAFTAR TABEL"}:
        return roman(max(page for page in matching_pages(text) if page < body_start))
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
            mismatches.append(
                {
                    "kind": kind,
                    "title": title,
                    "stored": stored_page,
                    "actual": actual_page,
                }
            )

print(f"body_start={body_start}")
print(f"toc_entries={len(toc_entries)}")
print(f"figure_entries={len(figure_entries)}")
print(f"table_entries={len(table_entries)}")
print(f"mismatches={len(mismatches)}")
for mismatch in mismatches:
    print(mismatch)
