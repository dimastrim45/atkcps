#!/usr/bin/env python3

import argparse
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.shared import Pt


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

STUDENT_EMAIL = "06.2019.1.07146@mhs.itats.ac.id"
KEYWORDS = "monitoring stok, alat tulis kantor, model prototype"


def normalized_text(paragraph):
    return " ".join(paragraph.text.split())


def set_run_font(run, size, *, bold=False, underline=False):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.underline = underline
    r_pr = run._element.get_or_add_rPr()
    r_fonts = r_pr.get_or_add_rFonts()
    for attribute in ("ascii", "hAnsi", "eastAsia"):
        r_fonts.set(qn(f"w:{attribute}"), "Times New Roman")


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


def insert_text_paragraph(
    anchor,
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
    style=None,
):
    paragraph = anchor.insert_paragraph_before()
    if style is not None:
        paragraph.style = style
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


def insert_email_paragraph(anchor, email):
    paragraph = anchor.insert_paragraph_before()
    format_paragraph(paragraph, after=12)

    relationship_id = paragraph.part.relate_to(
        f"mailto:{email}",
        RELATIONSHIP_TYPE.HYPERLINK,
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relationship_id)

    run = OxmlElement("w:r")
    run_properties = OxmlElement("w:rPr")
    run_fonts = OxmlElement("w:rFonts")
    for attribute in ("ascii", "hAnsi", "eastAsia"):
        run_fonts.set(qn(f"w:{attribute}"), "Times New Roman")
    run_properties.append(run_fonts)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    run_properties.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    run_properties.append(underline)
    size = OxmlElement("w:sz")
    size.set(qn("w:val"), "24")
    run_properties.append(size)
    size_cs = OxmlElement("w:szCs")
    size_cs.set(qn("w:val"), "24")
    run_properties.append(size_cs)
    run.append(run_properties)
    text = OxmlElement("w:t")
    text.text = email
    run.append(text)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)
    return paragraph


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_docx")
    parser.add_argument("output_docx")
    args = parser.parse_args()

    word_count = len(re.findall(r"\S+", ABSTRACT_TEXT))
    if word_count > 250:
        raise RuntimeError(f"Abstrak melebihi 250 kata: {word_count}")

    document = Document(args.input_docx)
    if any(normalized_text(p) == "ABSTRAK" for p in document.paragraphs):
        raise RuntimeError("Dokumen sudah memuat bagian ABSTRAK")

    preface = next(
        p
        for p in document.paragraphs
        if normalized_text(p) == "KATA PENGANTAR"
    )

    title = insert_text_paragraph(
        preface,
        TITLE,
        size=14,
        bold=True,
        line_spacing=1.5,
        after=18,
        keep_next=True,
    )
    title.paragraph_format.page_break_before = True

    insert_text_paragraph(
        preface,
        "DIMAS TRI MARTONO",
        underline=True,
    )
    insert_text_paragraph(preface, "NPM 06.2019.1.07146")
    insert_text_paragraph(preface, "Program Studi Teknik Informatika")
    insert_text_paragraph(
        preface,
        "Institut Teknologi Adhi Tama Surabaya",
    )
    insert_email_paragraph(preface, STUDENT_EMAIL)

    insert_text_paragraph(
        preface,
        "Pembimbing:",
        underline=True,
        keep_next=True,
    )
    insert_text_paragraph(
        preface,
        "Dr. Rahmi Rizkiana Putri, S.ST., M.Kom.",
        underline=True,
        keep_next=True,
    )
    insert_text_paragraph(
        preface,
        "NIP. 412111170110",
        after=12,
    )

    abstract_heading = insert_text_paragraph(
        preface,
        "ABSTRAK",
        bold=True,
        after=10,
        keep_next=True,
        style="Heading 1",
    )
    abstract_heading.paragraph_format.page_break_before = False

    insert_text_paragraph(
        preface,
        ABSTRACT_TEXT,
        alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
        after=10,
    )

    keyword_paragraph = preface.insert_paragraph_before()
    format_paragraph(
        keyword_paragraph,
        alignment=WD_ALIGN_PARAGRAPH.LEFT,
    )
    label = keyword_paragraph.add_run("Kata kunci: ")
    set_run_font(label, 12, bold=True)
    values = keyword_paragraph.add_run(KEYWORDS)
    set_run_font(values, 12)

    document.save(args.output_docx)
    print(f"abstract_words={word_count}")
    print(f"email={STUDENT_EMAIL}")
    print(args.output_docx)


if __name__ == "__main__":
    main()
