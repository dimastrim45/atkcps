from argparse import ArgumentParser
from copy import deepcopy
from pathlib import Path
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph


parser = ArgumentParser()
parser.add_argument("input_docx", type=Path)
parser.add_argument("sequence_diagram", type=Path)
parser.add_argument("output_docx", type=Path)
args = parser.parse_args()


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def find_paragraph(document: Document, text: str) -> Paragraph:
    target = normalize(text)
    for paragraph in document.paragraphs:
        if normalize(paragraph.text) == target:
            return paragraph
    raise ValueError(f"Paragraph not found: {text}")


def clear_paragraph_content(paragraph: Paragraph) -> None:
    for child in list(paragraph._p):
        if child.tag != qn("w:pPr"):
            paragraph._p.remove(child)


def set_paragraph_text(paragraph: Paragraph, text: str) -> None:
    source_rpr = None
    for run in paragraph.runs:
        if run._r.rPr is not None:
            source_rpr = deepcopy(run._r.rPr)
            break
    clear_paragraph_content(paragraph)
    run = paragraph.add_run(text)
    if source_rpr is not None:
        if run._r.rPr is not None:
            run._r.remove(run._r.rPr)
        run._r.insert(0, source_rpr)


def replace_paragraph(document: Document, old: str, new: str) -> Paragraph:
    paragraph = find_paragraph(document, old)
    set_paragraph_text(paragraph, new)
    return paragraph


def replace_paragraph_starting_with(
    document: Document,
    prefix: str,
    new: str,
) -> Paragraph:
    target = normalize(prefix)
    for paragraph in document.paragraphs:
        if normalize(paragraph.text).startswith(target):
            set_paragraph_text(paragraph, new)
            return paragraph
    raise ValueError(f"Paragraph prefix not found: {prefix}")


def insert_after(paragraph: Paragraph, text: str, *, bold: bool) -> Paragraph:
    new_element = OxmlElement("w:p")
    paragraph._p.addnext(new_element)
    result = Paragraph(new_element, paragraph._parent)
    result.style = "Normal"
    run = result.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    r_fonts = run._element.get_or_add_rPr().get_or_add_rFonts()
    r_fonts.set(qn("w:ascii"), "Times New Roman")
    r_fonts.set(qn("w:hAnsi"), "Times New Roman")
    result.paragraph_format.left_indent = Pt(0)
    result.paragraph_format.first_line_indent = Pt(0)
    result.paragraph_format.line_spacing = 1.5
    result.paragraph_format.space_before = Pt(0)
    result.paragraph_format.space_after = Pt(10)
    result.paragraph_format.widow_control = True
    result.paragraph_format.keep_with_next = bold
    return result


def remove_blank_before_next_table(paragraph: Paragraph) -> None:
    cursor = paragraph._p.getnext()
    while cursor is not None and cursor.tag == qn("w:p"):
        text = "".join(cursor.xpath(".//w:t/text()")).strip()
        if text:
            break
        next_cursor = cursor.getnext()
        cursor.getparent().remove(cursor)
        cursor = next_cursor
    if cursor is None or cursor.tag != qn("w:tbl"):
        raise ValueError("Expected functional-requirements table after caption")


def replace_sequence_diagram(
    document: Document,
    caption_text: str,
    image_path: Path,
) -> None:
    caption = find_paragraph(document, caption_text)
    cursor = caption._p.getprevious()
    while cursor is not None and not cursor.xpath(".//w:drawing"):
        cursor = cursor.getprevious()
    if cursor is None:
        raise ValueError("Sequence diagram image paragraph not found")
    image_paragraph = next(
        paragraph for paragraph in document.paragraphs if paragraph._p is cursor
    )
    clear_paragraph_content(image_paragraph)
    image_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    image_paragraph.paragraph_format.left_indent = Pt(0)
    image_paragraph.paragraph_format.first_line_indent = Pt(0)
    image_paragraph.paragraph_format.space_before = Pt(0)
    image_paragraph.paragraph_format.space_after = Pt(0)
    image_paragraph.paragraph_format.line_spacing = 1.0
    image_paragraph.paragraph_format.keep_with_next = True
    run = image_paragraph.add_run()
    run.add_picture(str(image_path), width=Cm(14), height=Cm(7))


document = Document(args.input_docx)

# 1.6 Sistematika Penulisan: complete the structure through the appendices.
anchor = find_paragraph(
    document,
    "Berisi tentang metodologi kegiatan untuk pengembangan sistem.",
)
entries = [
    (
        "BAB IV.\tHASIL PENELITIAN",
        "Bab ini menyajikan hasil pengkodean dan implementasi sistem, serta hasil "
        "pengujian fungsional dengan Black Box Testing dan evaluasi kualitas "
        "menggunakan System Usability Scale (SUS) serta ISO 9126-3.",
    ),
    (
        "BAB V.\tKESIMPULAN DAN SARAN",
        "Bab ini memuat kesimpulan yang diperoleh dari hasil penelitian dan saran "
        "yang dapat digunakan untuk pengembangan sistem selanjutnya.",
    ),
    (
        "DAFTAR PUSTAKA",
        "Bagian ini memuat seluruh sumber pustaka yang digunakan sebagai rujukan "
        "dalam penyusunan penelitian.",
    ),
    (
        "LAMPIRAN",
        "Bagian ini memuat dokumen pendukung penelitian, termasuk instrumen "
        "wawancara dan data pendukung lainnya.",
    ),
]
for heading, description in entries:
    anchor = insert_after(anchor, heading, bold=True)
    anchor = insert_after(anchor, description, bold=False)

# Make the functional-requirements table a real, updateable Word caption.
functional_caption = replace_paragraph(
    document,
    "Tabel Kebutuhan Fungsional Sistem",
    "Tabel 3.2 Kebutuhan Fungsional Sistem",
)
functional_caption.style = "Caption Tabel"
functional_caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
functional_caption.paragraph_format.left_indent = Pt(0)
functional_caption.paragraph_format.first_line_indent = Pt(0)
functional_caption.paragraph_format.line_spacing = 1.0
functional_caption.paragraph_format.space_before = Pt(0)
functional_caption.paragraph_format.space_after = Pt(10)
functional_caption.paragraph_format.keep_with_next = True
functional_caption.paragraph_format.widow_control = True
remove_blank_before_next_table(functional_caption)
functional_heading = find_paragraph(document, "Kebutuhan Fungsional")
functional_heading.paragraph_format.page_break_before = True
functional_heading.paragraph_format.keep_with_next = True

# Shift the following BAB III table numbers so every caption remains unique.
caption_replacements = {
    "Tabel 3.2 Aktor Use Case": "Tabel 3.3 Aktor Use Case",
    "Tabel 3.3 Skenario Evaluasi Sistem Administrator":
        "Tabel 3.4 Skenario Evaluasi Sistem Administrator",
    "Tabel 3.4 Skenario Evaluasi Prototype":
        "Tabel 3.5 Skenario Evaluasi Prototype",
    "Tabel 3.5 Butir Pertanyaan": "Tabel 3.6 Butir Pertanyaan",
}
for old, new in caption_replacements.items():
    paragraph = replace_paragraph(document, old, new)
    paragraph.style = "Caption Tabel"
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.keep_with_next = True

reference_replacements = {
    "Tabel 3.2.": "Tabel 3.3.",
    "Tabel 3.3.": "Tabel 3.4.",
    "Tabel 3.4.": "Tabel 3.5.",
    "Tabel 3.5.": "Tabel 3.6.",
    "Tabel 3.x": "Tabel 3.4",
}
for paragraph in document.paragraphs:
    if paragraph.style and paragraph.style.name == "Table of Figures":
        continue
    original = paragraph.text
    updated = original
    for old, new in reference_replacements.items():
        if old in original:
            updated = original.replace(old, new)
            break
    if updated != original:
        set_paragraph_text(paragraph, updated)

# Replace the login sequence diagram with the actual Laravel authentication flow.
replace_sequence_diagram(
    document,
    "Gambar 2.2 Sequence diagram login",
    args.sequence_diagram,
)
sequence_caption = replace_paragraph(
    document,
    "Gambar 2.2 Sequence diagram login",
    "Gambar 2.2 Sequence Diagram Login",
)
sequence_caption.style = "Caption Gambar"
sequence_caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
sequence_caption.paragraph_format.keep_with_next = True

sequence_explanation = replace_paragraph(
    document,
    "Prosedur verifikasi hak akses pengguna saat akan memasuki sistem dipetakan "
    "dalam sequence diagram login. Alur ini diawali dari pembukaan halaman "
    "autentikasi dan input username serta password. Data masukan tersebut "
    "dikirimkan menuju sistem guna diperiksa keabsahannya di dalam database. "
    "Hasil verifikasi yang dikembalikan basis data menentukan respons sistem, "
    "di mana halaman dashboard dimuat apabila data sesuai, atau pesan kesalahan "
    "dimunculkan apabila data tidak valid.",
    "Sequence Diagram Login pada Gambar 2.2 memodelkan proses autentikasi yang "
    "diterapkan pada aplikasi. Pengguna membuka halaman login, mengisi alamat "
    "email dan password, kemudian halaman mengirimkan permintaan POST /login "
    "beserta token CSRF ke LoginController. Laravel Auth memvalidasi input, "
    "mengambil akun berdasarkan email dari database, dan memverifikasi password "
    "yang tersimpan dalam bentuk hash. Jika input atau kredensial tidak valid, "
    "sistem mengembalikan pesan kesalahan pada form login. Jika valid, sistem "
    "membuat sesi autentikasi dan memeriksa role (license) pengguna. "
    "Administrator, Staff, dan HR Admin diarahkan ke halaman homeadminit; "
    "Manager diarahkan ke halaman items; sedangkan akun tanpa role yang dikenali "
    "diarahkan ke halaman no_license.",
)
for run in sequence_explanation.runs:
    run.italic = False
sequence_explanation.paragraph_format.widow_control = True

# Align other login descriptions with the implemented email-based form.
replace_paragraph(
    document,
    "Input username & password benar → berhasil login",
    "Input email dan password benar → berhasil login",
)
replace_paragraph(
    document,
    "Input salah → gagal login",
    "Input email atau password salah → gagal login",
)
replace_paragraph(
    document,
    "Dashboard ditampilkan oleh sistem jika valid",
    "Halaman tujuan ditampilkan oleh sistem sesuai peran jika kredensial valid",
)
replace_paragraph(
    document,
    "Pesan eror ditampilka noleh sistem jika tidak valid",
    "Pesan kesalahan ditampilkan oleh sistem jika input atau kredensial tidak valid",
)
replace_paragraph(
    document,
    "Perancangan activity diagram menggambarkan alur administrator dalam "
    "melakukan proses login ke dalam system. Ketika administrator membuka "
    "aplikasi tersebut, aplikasi akan menampilkan halaman login berupa username "
    "dan password. Administrator menginputkan username dan password yang telah "
    "tersimpan didalam database. Ketika administrator benar dalam menginputkan "
    "username dan password sehingga system akan menyajikan tampilan utama dari "
    "aplikasi tersebut, pengembalian tampilan ke halaman login dilakukan oleh "
    "sistem jika proses verifikasi gagal, sehingga pengisian ulang kredensial "
    "yang tepat dapat dilakukan kembali. Activity diagram login dapat "
    "ditampilkan pada Gambar 3.3.",
    "Activity diagram login menggambarkan alur pengguna saat melakukan "
    "autentikasi. Sistem menampilkan form login, kemudian pengguna memasukkan "
    "alamat email dan password. Kredensial diverifikasi melalui sistem "
    "autentikasi dan database. Jika valid, pengguna diarahkan ke halaman tujuan "
    "sesuai perannya; jika tidak valid, sistem kembali menampilkan form login "
    "beserta pesan kesalahan. Activity diagram login ditampilkan pada Gambar 3.3.",
)
replace_paragraph(
    document,
    "Akses menuju ke dalam sistem dikendalikan melalui halaman ini dengan "
    "memasukkan username serta password yang valid pada database. Desain "
    "rancangan tampilan login tersebut dapat ditinjau pada Gambar 3.20.",
    "Akses menuju sistem dikendalikan melalui halaman ini dengan memasukkan "
    "alamat email dan password yang valid. Desain rancangan tampilan login "
    "tersebut dapat ditinjau pada Gambar 3.20.",
)
functional_table = None
for table in document.tables:
    if [normalize(cell.text) for cell in table.rows[0].cells] == [
        "No",
        "Fitur",
        "Subfitur",
        "Deskripsi",
    ]:
        for row in table.rows[1:]:
            if normalize(row.cells[2].text) == "Login":
                row.cells[3].text = (
                    "Sistem memverifikasi alamat email dan password pengguna "
                    "sebelum memberikan akses ke halaman sesuai perannya"
                )
                break
        functional_table = table
        break
else:
    raise ValueError("Functional-requirements table not found")

header_properties = functional_table.rows[0]._tr.get_or_add_trPr()
repeat_header = header_properties.find(qn("w:tblHeader"))
if repeat_header is None:
    repeat_header = OxmlElement("w:tblHeader")
    header_properties.append(repeat_header)
repeat_header.set(qn("w:val"), "true")
for cell in functional_table.rows[0].cells:
    for paragraph in cell.paragraphs:
        paragraph.paragraph_format.keep_with_next = True

# Rename BAB IV and align its introductory paragraph with the new title.
chapter_four = replace_paragraph(
    document,
    "BAB IV\nDEPLOYMENT, DELIVERY & FEEDBACK",
    "BAB IV\nHASIL PENELITIAN",
)
chapter_four.paragraph_format.page_break_before = True
replace_paragraph_starting_with(
    document,
    "Bab ini diawali dengan pengkodean sistem",
    "Bab ini menyajikan hasil penelitian dari pengembangan sistem informasi "
    "monitoring stok ATK. Hasil penelitian meliputi pengkodean dan implementasi "
    "fitur berdasarkan rancangan pada BAB III, pengujian fungsional menggunakan "
    "Black Box Testing, serta evaluasi kualitas sistem menggunakan System "
    "Usability Scale (SUS) dan ISO 9126-3.",
)

args.output_docx.parent.mkdir(parents=True, exist_ok=True)
document.save(args.output_docx)
print(args.output_docx)
