from __future__ import annotations

from copy import deepcopy
from io import BytesIO
from pathlib import Path
import hashlib
import re
import sys
from zipfile import ZIP_DEFLATED, ZipFile

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor
from lxml import etree


TEMPLATE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Jurnal Kernel/Template .docx"
)
INTEGER_SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Jurnal Integer/1/"
    "JURNAL INTEGER DIMAS TRI MARTONO - REVISI SESUAI PEDOMAN.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Jurnal Kernel/"
    "JURNAL KERNEL DIMAS TRI MARTONO.docx"
)
EXPECTED_TEMPLATE_SHA = "8e63b88313337dfa55d985dbd9d9ad3335ef66ed5a7892a449f6c37aebff00a9"

SKILL_SCRIPTS = Path(
    "/Users/itcps/.codex/plugins/cache/openai-primary-runtime/documents/"
    "26.802.11031/skills/documents/scripts"
)
sys.path.insert(0, str(SKILL_SCRIPTS))
from table_geometry import (  # noqa: E402
    apply_table_geometry,
    column_widths_from_weights,
    section_content_width_dxa,
)


TITLE = (
    "APLIKASI MONITORING STOK ALAT TULIS KANTOR BERBASIS WEB "
    "MENGGUNAKAN MODEL PROTOTYPE"
)

ABSTRACT_EN = (
    "Office stationery inventory at PT Catur Pilar Sejahtera was previously managed "
    "manually, causing delayed recording, stock discrepancies, and difficulty tracing "
    "requests and distribution. This study designs and implements a web-based stock "
    "monitoring application that digitizes goods receipts, requests, issues, stock "
    "variances, reporting, and user management. The system was developed using the "
    "prototype model through requirements collection, rapid design, prototype construction, "
    "user evaluation, refinement, implementation, testing, and maintenance. The application "
    "uses PHP 8.1, Laravel 10, Blade, Bootstrap, and MySQL. Employees can view the recorded "
    "available quantity before submitting a request, while the HR Admin can immediately view "
    "the requester, item, and requested quantity after the transaction is stored. Black-box "
    "testing of 23 core scenarios showed that all expected functions operated correctly. "
    "Eight respondents produced an average System Usability Scale score of 87.5. ISO/IEC "
    "9126-3 evaluation yielded 91% for functionality, 90% for usability, and 90.5% for "
    "efficiency. The results indicate that the application improves traceability, accuracy, "
    "and efficiency of stationery-stock and request recording."
)

ABSTRACT_ID = (
    "Pengelolaan persediaan alat tulis kantor (ATK) pada PT Catur Pilar Sejahtera "
    "sebelumnya masih dilakukan secara manual sehingga berisiko menimbulkan keterlambatan "
    "pencatatan, ketidaksesuaian stok, dan kesulitan menelusuri permintaan serta distribusi "
    "barang. Penelitian ini merancang dan membangun aplikasi monitoring stok ATK berbasis web "
    "yang mendigitalisasi proses barang masuk, permintaan, pengeluaran, selisih stok, "
    "pelaporan, dan pengelolaan pengguna. Sistem dikembangkan menggunakan model prototype "
    "melalui pengumpulan kebutuhan, perancangan cepat, pembuatan prototype, evaluasi pengguna, "
    "penyempurnaan, implementasi, pengujian, dan pemeliharaan. Aplikasi menggunakan PHP 8.1, "
    "Laravel 10, Blade, Bootstrap, dan MySQL. Karyawan dapat melihat jumlah stok yang tercatat "
    "sebelum mengajukan permintaan, sedangkan HR Admin dapat segera mengetahui identitas "
    "pemohon, jenis barang, dan jumlah yang diminta setelah transaksi tersimpan. Pengujian "
    "black box terhadap 23 skenario menunjukkan seluruh fungsi berjalan sesuai harapan. "
    "Delapan responden menghasilkan nilai rata-rata System Usability Scale sebesar 87,5. "
    "Evaluasi ISO/IEC 9126-3 memperoleh functionality 91%, usability 90%, dan efficiency 90,5%. "
    "Hasil penelitian menunjukkan aplikasi meningkatkan ketertelusuran, akurasi, dan efisiensi "
    "pencatatan stok serta permintaan ATK."
)


def set_cell_margins(cell, top=70, start=90, bottom=70, end=90):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for side, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def force_font(run, size=11, *, bold=None, italic=None, color=None):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor(*color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        rfonts.set(qn(f"w:{attr}"), "Times New Roman")


def format_paragraph(paragraph, *, alignment=None, first_indent=None, before=0, after=0, line=1.0, keep_next=None):
    if alignment is not None:
        paragraph.alignment = alignment
    pf = paragraph.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.first_line_indent = Cm(first_indent) if first_indent is not None else None
    pf.widow_control = True
    if keep_next is not None:
        pf.keep_with_next = keep_next


def clear_cell(cell):
    cell.text = ""
    return cell.paragraphs[0]


def add_run(paragraph, text, *, size=11, bold=None, italic=None, superscript=None):
    run = paragraph.add_run(text)
    force_font(run, size, bold=bold, italic=italic)
    if superscript is not None:
        run.font.superscript = superscript
    return run


def add_hyperlink(paragraph, text, url, *, size=10):
    part = paragraph.part
    rel_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), rel_id)
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rfonts = OxmlElement("w:rFonts")
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        rfonts.set(qn(f"w:{attr}"), "Times New Roman")
    rpr.append(rfonts)
    size_node = OxmlElement("w:sz")
    size_node.set(qn("w:val"), str(int(size * 2)))
    rpr.append(size_node)
    size_cs = OxmlElement("w:szCs")
    size_cs.set(qn("w:val"), str(int(size * 2)))
    rpr.append(size_cs)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0000FF")
    rpr.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    rpr.append(underline)
    run.append(rpr)
    text_node = OxmlElement("w:t")
    text_node.text = text
    run.append(text_node)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def set_major_heading(doc, text):
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.page_break_before = False
    format_paragraph(p, before=14, after=5, line=1.0, keep_next=True)
    add_run(p, text.upper(), size=11, bold=True)
    return p


def set_subheading(doc, text):
    p = doc.add_paragraph(style="Heading 2")
    format_paragraph(p, before=8, after=3, line=1.0, keep_next=True)
    add_run(p, text, size=11, bold=True)
    return p


def add_body(doc, text, *, fragments=None):
    p = doc.add_paragraph(style="Normal")
    format_paragraph(
        p,
        alignment=WD_ALIGN_PARAGRAPH.JUSTIFY,
        first_indent=1.27,
        before=0,
        after=0,
        line=1.0,
    )
    if fragments is None:
        add_run(p, text, size=11)
    else:
        for fragment, italic, bold in fragments:
            add_run(p, fragment, size=11, italic=italic, bold=bold)
    return p


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def prevent_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def set_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "bottom"):
        node = borders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            borders.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), "10")
        node.set(qn("w:color"), "000000")
    for edge in ("left", "right", "insideV", "insideH"):
        node = borders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            borders.append(node)
        node.set(qn("w:val"), "nil")


def set_cell_bottom_border(cell, size=8):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    bottom = borders.find(qn("w:bottom"))
    if bottom is None:
        bottom = OxmlElement("w:bottom")
        borders.append(bottom)
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:color"), "000000")


def add_table_caption(doc, text):
    p = doc.add_paragraph(style="Normal")
    format_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, before=5, after=2, line=1.0, keep_next=True)
    add_run(p, text, size=10)
    return p


def add_data_table(doc, headers, rows, weights, alignments=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.autofit = False
    total_width = section_content_width_dxa(doc.sections[0])
    widths = column_widths_from_weights(weights, total_width)
    apply_table_geometry(
        table,
        widths,
        table_width_dxa=total_width,
        indent_dxa=75,
        cell_margins_dxa={"top": 55, "bottom": 55, "start": 75, "end": 75},
    )
    set_table_borders(table)
    header_row = table.rows[0]
    set_repeat_table_header(header_row)
    prevent_row_split(header_row)
    for ci, value in enumerate(headers):
        cell = header_row.cells[ci]
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = clear_cell(cell)
        format_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, line=1.0)
        add_run(p, value, size=9.5, bold=True)
        set_cell_bottom_border(cell)
    for row_values in rows:
        row = table.add_row()
        prevent_row_split(row)
        for ci, value in enumerate(row_values):
            cell = row.cells[ci]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = clear_cell(cell)
            alignment = (
                alignments[ci]
                if alignments is not None
                else WD_ALIGN_PARAGRAPH.LEFT
            )
            format_paragraph(p, alignment=alignment, line=1.0)
            add_run(p, str(value), size=9.5)
    # Geometry must be re-applied after all rows are present.
    apply_table_geometry(
        table,
        widths,
        table_width_dxa=total_width,
        indent_dxa=75,
        cell_margins_dxa={"top": 55, "bottom": 55, "start": 75, "end": 75},
    )
    for row in table.rows:
        row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    return table


def add_figure(doc, blob, width_inches, caption):
    p = doc.add_paragraph(style="Normal")
    format_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, before=5, after=2, line=1.0, keep_next=True)
    run = p.add_run()
    shape = run.add_picture(BytesIO(blob), width=Inches(width_inches))
    shape._inline.docPr.set("title", caption)
    shape._inline.docPr.set("descr", caption)
    cap = doc.add_paragraph(style="Normal")
    format_paragraph(cap, alignment=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=3, line=1.0)
    add_run(cap, caption, size=10)


def add_reference(doc, number, lead, *, italic_text=None, tail="", url=None):
    p = doc.add_paragraph(style="Normal")
    format_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=0, line=1.0)
    p.paragraph_format.left_indent = Cm(0.65)
    p.paragraph_format.first_line_indent = Cm(-0.65)
    add_run(p, f"[{number}] ", size=10)
    add_run(p, lead, size=10)
    if italic_text:
        add_run(p, italic_text, size=10, italic=True)
    if tail:
        add_run(p, tail, size=10)
    if url:
        add_hyperlink(p, url, url, size=10)
    return p


if hashlib.sha256(TEMPLATE.read_bytes()).hexdigest() != EXPECTED_TEMPLATE_SHA:
    raise RuntimeError("Template changed after distillation; rebuild the artifact contract first.")

doc = Document(TEMPLATE)
source = Document(INTEGER_SOURCE)

# Keep the retained title/abstract table and section properties; remove all
# instructional/sample body content after the first table.
body = doc._body._element
title_table = doc.tables[0]
seen_title_table = False
for element in list(body):
    if element is title_table._tbl:
        seen_title_table = True
        continue
    if element.tag == qn("w:sectPr"):
        continue
    if seen_title_table:
        body.remove(element)

# Populate first-page title and author slots.
cell = title_table.rows[0].cells[0]
p = clear_cell(cell)
format_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=3, line=1.0, keep_next=True)
add_run(p, TITLE, size=13, bold=True)

cell = title_table.rows[1].cells[0]
p = clear_cell(cell)
format_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=0, line=1.0, keep_next=True)
add_run(p, "Dimas Tri Martono", size=11, italic=True)
add_run(p, "1*", size=8, italic=True, superscript=True)
add_run(p, ", dan Rahmi Rizkiana Putri", size=11, italic=True)
add_run(p, "1", size=8, italic=True, superscript=True)

cell = title_table.rows[2].cells[0]
p = clear_cell(cell)
format_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=0, line=1.0, keep_next=True)
add_run(p, "1", size=8, italic=True, superscript=True)
add_run(
    p,
    "Program Studi Teknik Informatika, Fakultas Teknik Elektro dan Teknologi Informasi, "
    "Institut Teknologi Adhi Tama Surabaya",
    size=11,
    italic=True,
)
p2 = cell.add_paragraph()
format_paragraph(p2, alignment=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=3, line=1.0, keep_next=True)
add_run(p2, "*Penulis Korespondensi: dimastm45@gmail.com", size=11, italic=True)

# English abstract panel.
cell = title_table.rows[3].cells[0]
p = clear_cell(cell)
format_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.CENTER, before=2, after=2, line=1.0, keep_next=True)
add_run(p, "ABSTRACT", size=10, bold=True, italic=True)
p2 = cell.add_paragraph()
format_paragraph(p2, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=2, line=1.0)
add_run(p2, ABSTRACT_EN, size=10, italic=True)

# Article history rail.
cell = title_table.rows[4].cells[0]
p = clear_cell(cell)
format_paragraph(p, before=1, after=1, line=1.0, keep_next=True)
add_run(p, "Article History", size=10, bold=True, italic=True)
cell = title_table.rows[5].cells[0]
p = clear_cell(cell)
format_paragraph(p, line=1.0)
for index, label in enumerate(("Received:", "Revised:", "Accepted:")):
    if index:
        p.add_run().add_break()
    add_run(p, label, size=9)

# Keyword rail, ordered alphabetically as required by the template.
cell = title_table.rows[6].cells[0]
p = clear_cell(cell)
format_paragraph(p, before=1, after=1, line=1.0, keep_next=True)
add_run(p, "Keywords", size=10, bold=True, italic=True)
cell = title_table.rows[7].cells[0]
p = clear_cell(cell)
format_paragraph(p, line=1.0)
for index, keyword in enumerate(
    ("Laravel", "Office stationery", "Prototype model", "Stock monitoring", "Usability")
):
    if index:
        p.add_run().add_break()
    add_run(p, keyword, size=9)

# Indonesian abstract panel. Row 5 column 2 is the start of the vertically
# merged abstract cell in the retained template.
cell = title_table.rows[4].cells[2]
p = clear_cell(cell)
format_paragraph(p, before=1, after=1, line=1.0, keep_next=True)
add_run(p, "ABSTRAK", size=10, bold=True)
cell = title_table.rows[5].cells[2]
p = clear_cell(cell)
format_paragraph(p, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, line=1.0)
add_run(p, ABSTRACT_ID, size=10)

for row in title_table.rows:
    row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
    for cell in row.cells:
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
        set_cell_margins(cell, top=45, start=80, bottom=45, end=80)

# Preserve the template's dedicated first-page front matter.
break_p = doc.add_paragraph(style="Normal")
break_p.add_run().add_break(WD_BREAK.PAGE)

# Source research figures, retained as inline grayscale images.
image_blobs = []
for shape in source.inline_shapes:
    blip = shape._inline.graphic.graphicData.pic.blipFill.blip
    image_blobs.append(source.part.related_parts[blip.embed].blob)
if len(image_blobs) < 4:
    raise RuntimeError("Expected four research figures in the INTEGER source document.")

set_major_heading(doc, "PENDAHULUAN")
add_body(
    doc,
    "Persediaan alat tulis kantor mendukung kegiatan administrasi, dokumentasi, dan "
    "operasional harian perusahaan. Pencatatan barang masuk, permintaan, dan pengeluaran "
    "yang dilakukan pada media terpisah dapat menyebabkan keterlambatan pembaruan stok dan "
    "menyulitkan penelusuran riwayat transaksi. Penelitian mengenai sistem persediaan "
    "berbasis web menunjukkan bahwa integrasi transaksi dalam satu basis data membantu "
    "petugas memantau ketersediaan dan menyusun laporan secara lebih terstruktur [1], [2].",
)
add_body(
    doc,
    "PT Catur Pilar Sejahtera sebelumnya mencatat persediaan ATK secara manual. Kondisi "
    "tersebut menimbulkan keterlambatan rekapitulasi, perbedaan antara catatan dan transaksi "
    "aktual, serta kesulitan mengetahui pihak yang meminta dan menerima barang. Informasi "
    "persediaan seharusnya tidak hanya menunjukkan saldo akhir, tetapi juga sumber perubahan, "
    "waktu transaksi, pemohon, petugas, dan dokumen pendukung. Pengendalian persediaan dan "
    "peramalan kebutuhan dapat membantu keputusan pengadaan [5], [6], sedangkan penelitian "
    "ini memusatkan perhatian pada digitalisasi transaksi aktual sebagai fondasi data yang "
    "konsisten.",
)
add_body(
    doc,
    "Aplikasi web dipilih agar fungsi dapat digunakan melalui peramban pada jaringan "
    "perusahaan tanpa pemasangan aplikasi khusus. Laravel menyediakan pengelolaan rute, "
    "autentikasi, validasi, serta pola model-view-controller yang mendukung pemisahan logika "
    "transaksi dan antarmuka [3], [4]. Perancangan antarmuka juga memperhatikan konsistensi "
    "formulir, navigasi, dan umpan balik proses sebagaimana dibutuhkan pada pengembangan "
    "aplikasi web [7].",
)
add_body(
    doc,
    "Model prototype digunakan agar rancangan formulir, peran pengguna, dan urutan "
    "persetujuan dapat dievaluasi sejak awal sebelum seluruh fungsi diselesaikan. Pendekatan "
    "iteratif tersebut memungkinkan kebutuhan pengguna dikoreksi melalui prototype yang "
    "diperlihatkan dan diperbaiki berulang [8]. Penelitian ini bertujuan membangun aplikasi "
    "monitoring stok ATK berbasis web, menerapkan model prototype, serta menguji kualitas "
    "fungsi dan kemudahan penggunaan sistem.",
)
add_body(
    doc,
    "Istilah real time pada penelitian ini dibatasi pada keterlihatan data transaksi yang "
    "telah tersimpan di basis data. Karyawan dapat melihat jumlah stok tercatat sebelum "
    "menentukan kuantitas permintaan. Setelah permintaan dikirim, HR Admin dapat langsung "
    "melihat identitas pemohon, jenis barang, dan jumlah yang diminta tanpa menunggu "
    "rekapitulasi manual. Real time tidak berarti aplikasi membaca stok fisik menggunakan "
    "sensor atau memberikan kewenangan perubahan stok kepada karyawan biasa.",
)

set_major_heading(doc, "METODE")
set_subheading(doc, "Pengumpulan Kebutuhan")
add_body(
    doc,
    "Kebutuhan sistem diperoleh melalui observasi proses pengelolaan ATK, wawancara dengan "
    "pihak terkait, dan penelaahan dokumen pencatatan. Observasi diarahkan pada penerimaan "
    "barang, pengajuan permintaan, persetujuan, distribusi, pencatatan selisih, dan pembuatan "
    "laporan. Hasilnya diterjemahkan menjadi kebutuhan fungsional dan batas akses untuk "
    "Administrator, Manager, HR Admin, dan Staff. Data uji disiapkan pada master item, item "
    "group, plant, pengguna, dan transaksi, termasuk kondisi kesalahan seperti kredensial "
    "tidak sesuai, kolom wajib kosong, kuantitas tidak valid, dan data duplikat.",
)

set_subheading(doc, "Tahapan Pengembangan Prototype")
add_body(
    doc,
    "Tahap komunikasi menghasilkan daftar masalah, kebutuhan data, dan aktor sistem. "
    "Perancangan cepat membentuk navigasi, formulir, model data, use case, activity diagram, "
    "sequence diagram, dan class diagram. Prototype awal kemudian dievaluasi oleh calon "
    "pengguna untuk menilai kejelasan istilah, urutan input, kelengkapan kolom, dan kecocokan "
    "keluaran. Setelah disetujui, pengembangan dilakukan per modul, diuji pada skenario normal "
    "dan kesalahan, lalu diperbaiki sebelum pemeliharaan.",
)
add_figure(
    doc,
    image_blobs[0],
    3.55,
    "Gambar 1. Tahapan pengembangan sistem menggunakan model prototype.",
)

set_subheading(doc, "Perancangan Aktor dan Alur Sistem")
add_body(
    doc,
    "Pembagian fungsi didasarkan pada tanggung jawab operasional. Administrator mengelola "
    "konfigurasi dan data dasar; Manager memantau transaksi serta memberikan persetujuan; HR "
    "Admin menjalankan proses inventori dan laporan; sedangkan Staff melihat stok, mengajukan "
    "permintaan, serta memantau transaksi miliknya. Pembatasan ini mencegah perubahan saldo "
    "dilakukan oleh pihak yang hanya berkepentingan melihat atau meminta barang.",
)
add_figure(
    doc,
    image_blobs[1],
    5.35,
    "Gambar 2. Use case aplikasi monitoring stok ATK.",
)
add_table_caption(doc, "Tabel 1. Peran dan batas akses pengguna")
add_data_table(
    doc,
    ("Aktor", "Fungsi utama", "Batas akses"),
    (
        ("Administrator", "Mengelola pengguna, plant, item, transaksi, dan laporan.", "Akses konfigurasi dan operasional penuh."),
        ("Manager", "Memantau dashboard, transaksi, persetujuan selisih, dan laporan.", "Berfokus pada pemantauan dan keputusan manajerial."),
        ("HR Admin", "Mengelola item, barang masuk, pengeluaran, batch, selisih, dan laporan.", "Administrasi inventori tanpa mengubah konfigurasi akun utama."),
        ("Staff", "Melihat stok, mengajukan permintaan, melihat pengeluaran, dan memberi feedback.", "Tidak dapat mengubah saldo inventori secara langsung."),
    ),
    (0.18, 0.43, 0.39),
)

set_subheading(doc, "Teknik Pengujian")
add_body(
    doc,
    "Pengujian black box dilakukan dengan memberikan input dan membandingkan keluaran aktual "
    "terhadap hasil yang diharapkan tanpa menilai struktur kode internal. Evaluasi System "
    "Usability Scale (SUS) melibatkan delapan responden yang menggunakan fungsi sesuai peran, "
    "kemudian menjawab sepuluh pernyataan. Kontribusi pernyataan ganjil diperoleh dari jawaban "
    "dikurangi satu, sedangkan kontribusi pernyataan genap diperoleh dari lima dikurangi "
    "jawaban; jumlah kontribusi dikalikan 2,5 sehingga menghasilkan rentang 0-100 [9]. Evaluasi "
    "ISO/IEC 9126-3 menggunakan karakteristik functionality, usability, dan efficiency [10].",
)

set_major_heading(doc, "HASIL DAN PEMBAHASAN")
set_subheading(doc, "Implementasi Sistem")
add_body(
    doc,
    "Hasil implementasi berupa aplikasi web ATK CPS dengan menu yang berubah sesuai peran "
    "pengguna. Login memeriksa alamat surel dan kata sandi, kemudian middleware membatasi "
    "akses halaman. Master data meliputi pengguna, plant, item group, dan item. Modul transaksi "
    "meliputi barang masuk, batch persediaan, permintaan, pengeluaran, selisih stok, feedback, "
    "dan chat. Modul pelaporan menyediakan rekap pengguna, item, barang masuk, permintaan, "
    "pengeluaran, selisih, minimum stok, dan moving average dalam tampilan, PDF, atau Excel.",
)
add_body(
    doc,
    "Validasi diterapkan pada sisi server sehingga permintaan tanpa data wajib, kuantitas tidak "
    "sesuai, atau referensi transaksi yang tidak tersedia tidak langsung mengubah basis data. "
    "Pesan kesalahan ditempatkan dekat kolom bermasalah agar pengguna mengetahui tindakan "
    "koreksi. Operasi yang memengaruhi lebih dari satu tabel dijalankan sebagai satu rangkaian "
    "transaksi untuk menjaga konsistensi saldo, dokumen, dan detail item.",
)

set_subheading(doc, "Visibilitas Stok dan Permintaan")
add_body(
    doc,
    "Halaman tambah permintaan menampilkan item group, nama item, jumlah tersedia, satuan, "
    "harga, jumlah yang diminta, tanggal kebutuhan, dan keterangan. Pada Gambar 3, sistem "
    "menampilkan stok tercatat sebanyak 56 unit sebelum pengguna memasukkan permintaan 10 "
    "unit. Informasi tersebut membantu pengguna menyesuaikan kebutuhan dengan ketersediaan. "
    "Sistem tetap melakukan validasi saat data dikirim agar perubahan stok yang terjadi "
    "bersamaan tidak menghasilkan transaksi melebihi saldo.",
)
add_figure(
    doc,
    image_blobs[2],
    4.25,
    "Gambar 3. Tampilan jumlah stok sebelum pengguna mengajukan permintaan.",
)
add_body(
    doc,
    "Setelah tombol submit diproses, dokumen permintaan dan detail item tersimpan bersama "
    "identitas pemohon. HR Admin dapat membuka daftar permintaan dan langsung mengetahui "
    "barang serta kuantitas yang diminta. Apabila permintaan disetujui dan barang diserahkan, "
    "transaksi pengeluaran mengurangi stok dan menautkan riwayat distribusi ke dokumen "
    "permintaan. Dengan demikian, ketersediaan informasi transaksi terjadi segera setelah "
    "pencatatan, bukan melalui pemantauan fisik otomatis.",
)

set_subheading(doc, "Hasil Pengujian Black Box")
add_body(
    doc,
    "Pengujian mencakup 23 skenario pada lima kelompok fungsi. Login diuji menggunakan "
    "kredensial benar, kata sandi salah, dan akun tanpa hak akses. Barang masuk, barang keluar, "
    "permintaan, serta pengelolaan pengguna diuji terhadap pembuatan dokumen, validasi data, "
    "pembatalan, perubahan status, persetujuan, dan keterkaitan item.",
)
add_table_caption(doc, "Tabel 2. Ringkasan hasil pengujian black box")
add_data_table(
    doc,
    ("Kelompok fungsi", "Jumlah skenario", "Sesuai", "Keberhasilan"),
    (
        ("Login", "3", "3", "100%"),
        ("Barang masuk", "6", "6", "100%"),
        ("Barang keluar", "5", "5", "100%"),
        ("Permintaan", "5", "5", "100%"),
        ("Pengelolaan pengguna", "4", "4", "100%"),
        ("Total", "23", "23", "100%"),
    ),
    (0.42, 0.21, 0.17, 0.20),
    (
        WD_ALIGN_PARAGRAPH.LEFT,
        WD_ALIGN_PARAGRAPH.CENTER,
        WD_ALIGN_PARAGRAPH.CENTER,
        WD_ALIGN_PARAGRAPH.CENTER,
    ),
)
add_body(
    doc,
    "Seluruh skenario menghasilkan keluaran sesuai harapan. Hasil tersebut menunjukkan fungsi "
    "inti mampu menerima data yang benar, menolak data yang tidak memenuhi aturan, dan "
    "mempertahankan hubungan antartransaksi. Keberhasilan 100% pada skenario yang diuji tidak "
    "berarti sistem bebas dari seluruh kemungkinan kesalahan; pengujian lanjutan tetap "
    "diperlukan ketika volume data, pengguna serentak, lingkungan server, atau aturan bisnis "
    "berubah.",
)

set_subheading(doc, "Hasil System Usability Scale")
add_body(
    doc,
    "Perhitungan SUS dilakukan untuk setiap responden. Nilai rata-rata 87,5 menunjukkan "
    "penerimaan yang sangat baik. Nilai terendah adalah 80,0 dan nilai tertinggi 92,5. "
    "Walaupun jumlah responden terbatas, keterlibatan beberapa peran memberikan gambaran awal "
    "mengenai kemudahan penggunaan fungsi administratif maupun operasional.",
)
add_table_caption(doc, "Tabel 3. Hasil perhitungan System Usability Scale")
add_data_table(
    doc,
    ("Responden", "Peran", "Nilai SUS", "Kategori"),
    (
        ("R1", "Administrator", "92,5", "A / Sangat bagus"),
        ("R2", "Administrator", "80,0", "A / Sangat bagus"),
        ("R3", "Pegawai operasional", "90,0", "A / Sangat bagus"),
        ("R4", "Pegawai keuangan", "82,5", "A / Sangat bagus"),
        ("R5", "Pegawai HR", "90,0", "A / Sangat bagus"),
        ("R6", "Pegawai IT", "90,0", "A / Sangat bagus"),
        ("R7", "Manager operasional", "82,5", "A / Sangat bagus"),
        ("R8", "Manager HR", "92,5", "A / Sangat bagus"),
        ("Rata-rata", "Delapan responden", "87,5", "A / Sangat bagus"),
    ),
    (0.17, 0.35, 0.18, 0.30),
    (
        WD_ALIGN_PARAGRAPH.CENTER,
        WD_ALIGN_PARAGRAPH.LEFT,
        WD_ALIGN_PARAGRAPH.CENTER,
        WD_ALIGN_PARAGRAPH.CENTER,
    ),
)

set_subheading(doc, "Hasil Evaluasi ISO/IEC 9126-3")
add_body(
    doc,
    "Evaluasi kualitas menghasilkan nilai rata-rata functionality 91%, usability 90%, dan "
    "efficiency 90,5%. Pada functionality, suitability memperoleh 95%, accuracy 87,5%, "
    "interoperability 90%, security 92,5%, dan compliance 90%. Pada usability, "
    "understandability memperoleh 90%, learnability 92,5%, operability 87,5%, attractiveness "
    "85%, dan compliance 95%. Pada efficiency, time behavior memperoleh 89%, resource "
    "utilization 90%, dan compliance 92,5%.",
)
add_table_caption(doc, "Tabel 4. Ringkasan evaluasi ISO/IEC 9126-3")
add_data_table(
    doc,
    ("Karakteristik", "Subaspek yang dinilai", "Rata-rata", "Kategori"),
    (
        ("Functionality", "Suitability, accuracy, interoperability, security, dan compliance.", "91,0%", "A"),
        ("Usability", "Understandability, learnability, operability, attractiveness, dan compliance.", "90,0%", "A"),
        ("Efficiency", "Time behavior, resource utilization, dan compliance.", "90,5%", "A"),
    ),
    (0.20, 0.51, 0.17, 0.12),
    (
        WD_ALIGN_PARAGRAPH.LEFT,
        WD_ALIGN_PARAGRAPH.LEFT,
        WD_ALIGN_PARAGRAPH.CENTER,
        WD_ALIGN_PARAGRAPH.CENTER,
    ),
)
add_figure(
    doc,
    image_blobs[3],
    5.35,
    "Gambar 4. Ringkasan nilai SUS dan ISO/IEC 9126-3.",
)
add_body(
    doc,
    "Ketiga karakteristik berada pada kategori A. Nilai functionality yang tinggi konsisten "
    "dengan keberhasilan skenario black box. Nilai usability sejalan dengan hasil SUS dan "
    "menunjukkan antarmuka dapat dipahami serta dipelajari oleh peran berbeda. Nilai "
    "efficiency menunjukkan waktu respons dan penggunaan sumber daya dinilai memadai pada "
    "lingkungan pengujian. Aspek attractiveness memiliki nilai terendah, yaitu 85%, sehingga "
    "penyempurnaan tampilan visual dan konsistensi istilah masih menjadi ruang pengembangan.",
)
add_body(
    doc,
    "Keterbatasan penelitian mencakup jumlah responden yang masih delapan orang, pengujian pada "
    "lingkungan perusahaan yang terbatas, dan belum adanya integrasi dengan pemindaian barcode "
    "atau sistem pengadaan eksternal. Sistem juga belum melakukan sinkronisasi dengan sensor "
    "stok fisik. Penelitian lanjutan dapat menambah pengujian beban, audit keamanan, notifikasi "
    "stok minimum, dan analisis pola konsumsi per plant.",
)

set_major_heading(doc, "KESIMPULAN")
add_body(
    doc,
    "Aplikasi monitoring stok ATK berbasis web berhasil mengintegrasikan data pengguna, plant, "
    "item, barang masuk, permintaan, pengeluaran, selisih, feedback, dan laporan. Seluruh 23 "
    "skenario black box berjalan sesuai hasil yang diharapkan. Aplikasi menampilkan stok "
    "tercatat sebelum permintaan dibuat dan menyediakan informasi pemohon, barang, serta "
    "kuantitas kepada HR Admin segera setelah transaksi tersimpan. Mekanisme tersebut "
    "meningkatkan ketertelusuran tanpa memberikan kewenangan perubahan stok kepada karyawan "
    "biasa.",
)
add_body(
    doc,
    "Penerapan model prototype mendukung penyempurnaan kebutuhan dan antarmuka secara iteratif. "
    "Hasil SUS sebesar 87,5 menunjukkan kategori A atau sangat bagus. Evaluasi ISO/IEC 9126-3 "
    "menghasilkan functionality 91%, usability 90%, dan efficiency 90,5%, yang seluruhnya "
    "berada pada kategori A. Dengan hasil tersebut, sistem layak digunakan sebagai sarana "
    "pencatatan dan monitoring persediaan ATK di PT Catur Pilar Sejahtera. Pengembangan "
    "selanjutnya disarankan mencakup integrasi barcode, notifikasi stok minimum, pengujian "
    "keamanan dan beban, serta integrasi dengan proses pengadaan.",
)

set_major_heading(doc, "DAFTAR PUSTAKA")
add_reference(
    doc,
    1,
    'M. K. Hidayat, “Rancang bangun sistem informasi persediaan obat pada Puskesmas Babelan I Kabupaten Bekasi,” ',
    italic_text="JIMP - Jurnal Informatika Merdeka Pasuruan",
    tail=", vol. 4, no. 1, pp. 8-17, 2019. [Online]. Available: ",
    url="https://doi.org/10.37438/jimp.v4i1.193",
)
add_reference(
    doc,
    2,
    'S. Monalisa, E. D. P. Putra, and F. Kurnia, “Rancang bangun sistem informasi inventory obat pada Rumah Sakit Jiwa Tampan berbasis web,” ',
    italic_text="Query: Journal of Information Systems",
    tail=", vol. 2, no. 2, pp. 58-65, 2018. [Online]. Available: ",
    url="https://doi.org/10.58836/query.v2i2.2610",
)
add_reference(
    doc,
    3,
    'Fitriyana and A. Sucipto, “Sistem informasi penjualan oleh sales marketing pada PT Erlangga Mahameru,” ',
    italic_text="Jurnal Teknologi dan Sistem Informasi",
    tail=", vol. 1, no. 1, pp. 105-110, 2020. [Online]. Available: ",
    url="https://doi.org/10.33365/jtsi.v1i1.239",
)
add_reference(
    doc,
    4,
    'G. R. U. Sinaga and Samsudin, “Implementasi framework Laravel dalam sistem reservasi pada Restoran Cindelaras Kota Medan,” ',
    italic_text="Jurnal Janitra Informatika dan Sistem Informasi",
    tail=", vol. 1, no. 2, pp. 73-84, 2021. [Online]. Available: ",
    url="https://doi.org/10.25008/janitra.v1i2.131",
)
add_reference(
    doc,
    5,
    'A. F. Amrillah, Z. A. Zahroh, and M. G. W. E. N. Pamungkas, “Analisis metode economic order quantity sebagai dasar pengendalian persediaan bahan baku pembantu,” ',
    italic_text="Jurnal Administrasi Bisnis",
    tail=", vol. 33, no. 1, pp. 35-42, 2016. [Online]. Available: ",
    url="https://download.garuda.kemdikbud.go.id/article.php?article=405232",
)
add_reference(
    doc,
    6,
    "A. A. Azzahra, ",
    italic_text="Sistem prediksi pengadaan stok barang dengan metode single exponential smoothing",
    tail=", Undergraduate thesis, Universitas Muhammadiyah Magelang, Magelang, Indonesia, 2022. [Online]. Available: ",
    url="https://repositori.unimma.ac.id/3742/",
)
add_reference(
    doc,
    7,
    'F. L. D. Cahyanti, F. Sarasati, W. Widiastuti, and E. Firasari, “Perancangan e-commerce sebagai media pemasaran kerajinan bambu,” ',
    italic_text="Edumatic: Jurnal Pendidikan Informatika",
    tail=", vol. 5, no. 1, pp. 70-79, 2021. [Online]. Available: ",
    url="https://doi.org/10.29408/edumatic.v5i1.3275",
)
add_reference(
    doc,
    8,
    'J. R. Sagala, “Model rapid application development dalam pengembangan sistem informasi penjadwalan belajar mengajar,” ',
    italic_text="Jurnal Mantik Penusa",
    tail=", vol. 2, no. 1, pp. 87-90, 2018. [Online]. Available: ",
    url="https://e-jurnal.pelitanusantara.ac.id/index.php/mantik/article/view/454",
)
add_reference(
    doc,
    9,
    'J. Brooke, “SUS: A quick and dirty usability scale,” in ',
    italic_text="Usability Evaluation in Industry",
    tail=", P. W. Jordan, B. Thomas, B. A. Weerdmeester, and A. L. McClelland, Eds. London, U.K.: Taylor & Francis, 1996, pp. 189-194. [Online]. Available: ",
    url="https://doi.org/10.1201/9781498710411-35",
)
add_reference(
    doc,
    10,
    "ISO/IEC, ",
    italic_text="Software Engineering - Product Quality - Part 3: Internal Metrics",
    tail=", ISO/IEC TR 9126-3:2003, 2003. [Online]. Available: ",
    url="https://www.iso.org/standard/22891.html",
)

doc.core_properties.title = TITLE.title()
doc.core_properties.subject = "Jurnal KERNEL - monitoring stok alat tulis kantor"
doc.core_properties.author = "Dimas Tri Martono; Rahmi Rizkiana Putri"
doc.core_properties.last_modified_by = "Dimas Tri Martono"
doc.core_properties.comments = ""

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUTPUT)

# python-docx reserializes package parts that were not intentionally edited.
# Restore the retained template's preserve-only parts byte-for-byte while
# keeping document.xml, its relationships, PNG content types, and metadata from
# the newly authored manuscript.
preserve_parts = {
    "_rels/.rels",
    "word/styles.xml",
    "word/numbering.xml",
    "word/settings.xml",
    "word/fontTable.xml",
    "word/theme/theme1.xml",
    "word/header1.xml",
    "word/header2.xml",
    "word/_rels/header1.xml.rels",
    "word/_rels/header2.xml.rels",
    "word/footer1.xml",
    "word/footer2.xml",
    "word/footer3.xml",
    "customXML/itemProps1.xml",
    "customXML/item1.xml",
    "customXML/_rels/item1.xml.rels",
}
temp_output = OUTPUT.with_name(OUTPUT.stem + " - package-patch.docx")
with ZipFile(TEMPLATE) as template_zip, ZipFile(OUTPUT) as output_zip, ZipFile(
    temp_output, "w", ZIP_DEFLATED
) as patched_zip:
    document_data = output_zip.read("word/document.xml")
    document_root = etree.fromstring(document_data)

    # Word tolerates decimal values in twip-width attributes, but the OOXML
    # simple type is integral. Normalize inherited/template decimals so
    # validators and downstream publishing tools agree.
    width_attr = qn("w:w")
    for element in document_root.iter():
        value = element.get(width_attr)
        if value is not None and re.fullmatch(r"-?\d+\.\d+", value):
            element.set(width_attr, str(int(round(float(value)))))
    document_data = etree.tostring(
        document_root,
        xml_declaration=True,
        encoding="UTF-8",
        standalone=True,
    )

    # Removing the template's example content leaves orphan hyperlinks and
    # image relationships. Keep only the relationships actually referenced by
    # the authored document so submission systems do not ingest sample URLs.
    relationship_namespace = (
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    )
    used_relationship_ids = {
        value
        for element in document_root.iter()
        for attribute, value in element.attrib.items()
        if etree.QName(attribute).namespace == relationship_namespace
    }
    relationships_data = output_zip.read("word/_rels/document.xml.rels")
    relationships_root = etree.fromstring(relationships_data)
    for relationship in list(relationships_root):
        rel_type = relationship.get("Type", "")
        rel_id = relationship.get("Id")
        if (
            rel_type.endswith("/hyperlink") or rel_type.endswith("/image")
        ) and rel_id not in used_relationship_ids:
            relationships_root.remove(relationship)
    relationships_data = etree.tostring(
        relationships_root,
        xml_declaration=True,
        encoding="UTF-8",
        standalone=True,
    )

    for info in output_zip.infolist():
        if info.filename == "word/document.xml":
            data = document_data
        elif info.filename == "word/_rels/document.xml.rels":
            data = relationships_data
        else:
            data = (
                template_zip.read(info.filename)
                if info.filename in preserve_parts
                else output_zip.read(info.filename)
            )
        patched_zip.writestr(info, data)
temp_output.replace(OUTPUT)
print(OUTPUT)
