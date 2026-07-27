#!/usr/bin/env python3

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.shared import Cm, Pt


OUTPUT = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi/"
    "ABSTRAK DIMAS TRI MARTONO.docx"
)

TITLE = (
    "RANCANG BANGUN APLIKASI MONITORING ALAT TULIS KANTOR PADA "
    "PT. CATUR PILAR SEJAHTERA MENGGUNAKAN MODEL PROTOTYPE BERBASIS WEB"
)

ABSTRACT_TEXT = (
    "Pengelolaan persediaan alat tulis kantor (ATK) pada PT Catur Pilar "
    "Sejahtera sebelumnya masih dilakukan secara manual sehingga berisiko "
    "menimbulkan keterlambatan pencatatan, ketidaksesuaian stok, dan "
    "kesulitan menelusuri permintaan serta distribusi barang. Penelitian ini "
    "bertujuan merancang dan membangun aplikasi monitoring stok ATK berbasis "
    "web yang mendigitalisasi proses barang masuk, permintaan, pengeluaran, "
    "selisih stok, pelaporan, dan pengelolaan pengguna. Sistem dikembangkan "
    "menggunakan model prototype melalui tahapan pengumpulan kebutuhan, "
    "perancangan, pembuatan prototype, evaluasi pengguna, penyempurnaan, "
    "pengembangan, pengujian, serta pemeliharaan. Aplikasi dibangun dengan "
    "PHP dan framework Laravel serta basis data MySQL. Implementasi "
    "memungkinkan karyawan melihat jumlah stok yang tersedia sebelum "
    "mengajukan permintaan, sedangkan HR Admin dapat mengetahui secara "
    "langsung dan terdigitalisasi jumlah barang yang diminta. Pengujian "
    "fungsional menggunakan metode black box menunjukkan seluruh fungsi "
    "inti, meliputi autentikasi, pengelolaan barang masuk dan keluar, "
    "permintaan, pengguna, serta laporan, berjalan sesuai hasil yang "
    "diharapkan. Evaluasi terhadap delapan responden menghasilkan nilai "
    "rata-rata System Usability Scale (SUS) sebesar 87,5 dengan kategori A "
    "atau Sangat Bagus. Pengujian ISO 9126-3 memperoleh nilai functionality "
    "91%, usability 90%, dan efficiency 90,5%, yang seluruhnya termasuk "
    "kategori A. Hasil penelitian menunjukkan bahwa aplikasi layak digunakan "
    "dan mampu meningkatkan ketertelusuran, akurasi, serta efisiensi "
    "pencatatan stok dan permintaan ATK pada PT Catur Pilar Sejahtera."
)

EMAIL = "06.2019.1.07146@mhs.itats.ac.id"
KEYWORDS = "monitoring stok, alat tulis kantor, model prototype"


def set_run_font(run, size, *, bold=False, underline=False):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.underline = underline
    fonts = run._element.get_or_add_rPr().get_or_add_rFonts()
    for attribute in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(qn(f"w:{attribute}"), "Times New Roman")


def format_paragraph(
    paragraph,
    *,
    alignment=WD_ALIGN_PARAGRAPH.CENTER,
    line_spacing=1.0,
    before=0,
    after=0,
    keep_next=False,
):
    paragraph.alignment = alignment
    fmt = paragraph.paragraph_format
    fmt.line_spacing = line_spacing
    fmt.space_before = Pt(before)
    fmt.space_after = Pt(after)
    fmt.left_indent = Pt(0)
    fmt.right_indent = Pt(0)
    fmt.first_line_indent = Pt(0)
    fmt.keep_with_next = keep_next
    fmt.keep_together = True
    fmt.widow_control = True


def add_text(
    document,
    text,
    *,
    size=12,
    bold=False,
    underline=False,
    alignment=WD_ALIGN_PARAGRAPH.CENTER,
    line_spacing=1.0,
    before=0,
    after=0,
    keep_next=False,
):
    paragraph = document.add_paragraph()
    format_paragraph(
        paragraph,
        alignment=alignment,
        line_spacing=line_spacing,
        before=before,
        after=after,
        keep_next=keep_next,
    )
    run = paragraph.add_run(text)
    set_run_font(run, size, bold=bold, underline=underline)
    return paragraph


def add_email(document, email):
    paragraph = document.add_paragraph()
    format_paragraph(paragraph, after=12)

    relationship_id = paragraph.part.relate_to(
        f"mailto:{email}",
        RELATIONSHIP_TYPE.HYPERLINK,
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relationship_id)

    run = OxmlElement("w:r")
    properties = OxmlElement("w:rPr")
    fonts = OxmlElement("w:rFonts")
    for attribute in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(qn(f"w:{attribute}"), "Times New Roman")
    properties.append(fonts)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    properties.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    properties.append(underline)
    size = OxmlElement("w:sz")
    size.set(qn("w:val"), "24")
    properties.append(size)
    size_cs = OxmlElement("w:szCs")
    size_cs.set(qn("w:val"), "24")
    properties.append(size_cs)
    run.append(properties)
    text = OxmlElement("w:t")
    text.text = email
    run.append(text)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def set_document_defaults(document):
    section = document.sections[0]
    section.start_type = WD_SECTION.NEW_PAGE
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(4)
    section.right_margin = Cm(3)
    section.top_margin = Cm(3)
    section.bottom_margin = Cm(3)
    section.header_distance = Cm(1.25)
    section.footer_distance = Cm(1.25)

    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    core = document.core_properties
    core.title = "Abstrak Skripsi Dimas Tri Martono"
    core.subject = "Abstrak Bahasa Indonesia"
    core.author = "Dimas Tri Martono"
    core.keywords = KEYWORDS


def build_document():
    word_count = len(re.findall(r"\S+", ABSTRACT_TEXT))
    if word_count > 250:
        raise RuntimeError(f"Isi abstrak melebihi 250 kata: {word_count}")
    if len([item for item in KEYWORDS.split(",") if item.strip()]) != 3:
        raise RuntimeError("Kata kunci harus berjumlah tepat tiga")

    document = Document()
    set_document_defaults(document)

    add_text(
        document,
        TITLE,
        size=14,
        bold=True,
        line_spacing=1.5,
        after=18,
        keep_next=True,
    )
    add_text(document, "DIMAS TRI MARTONO", underline=True)
    add_text(document, "NPM 06.2019.1.07146")
    add_text(document, "Program Studi Teknik Informatika")
    add_text(document, "Institut Teknologi Adhi Tama Surabaya")
    add_email(document, EMAIL)

    add_text(document, "Pembimbing:", underline=True, keep_next=True)
    add_text(
        document,
        "Dr. Rahmi Rizkiana Putri, S.ST., M.Kom.",
        underline=True,
        keep_next=True,
    )
    add_text(document, "NIP. 412111170110", after=12)

    add_text(document, "ABSTRAK", bold=True, after=10, keep_next=True)
    add_text(
        document,
        ABSTRACT_TEXT,
        alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
        after=10,
    )

    keyword_paragraph = document.add_paragraph()
    format_paragraph(keyword_paragraph, alignment=WD_ALIGN_PARAGRAPH.LEFT)
    label = keyword_paragraph.add_run("Kata kunci: ")
    set_run_font(label, 12, bold=True)
    values = keyword_paragraph.add_run(KEYWORDS)
    set_run_font(values, 12)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document.save(OUTPUT)
    print(f"output={OUTPUT}")
    print(f"abstract_words={word_count}")
    print("keywords=3")


if __name__ == "__main__":
    build_document()
