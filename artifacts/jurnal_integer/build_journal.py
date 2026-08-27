from __future__ import annotations

import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path("/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/jurnal_integer")
TEMPLATE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Jurnal Integer/"
    "Format Penulisan Integer Journal.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Jurnal Integer/"
    "JURNAL INTEGER DIMAS TRI MARTONO.docx"
)
WORKING = ROOT / "JURNAL INTEGER DIMAS TRI MARTONO - working.docx"
MEDIA = ROOT / "source_media"
PROCESSED = ROOT / "processed_media"
PROCESSED.mkdir(parents=True, exist_ok=True)

FONT = "Times New Roman"
BODY_WIDTH_CM = 15.5


def set_run_font(run, size=None, bold=None, italic=None, color=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:ascii"), FONT)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run._element.rPr.rFonts.set(qn("w:cs"), FONT)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def set_paragraph_font(paragraph, size, bold=False, italic=False):
    for run in paragraph.runs:
        set_run_font(run, size=size, bold=bold, italic=italic)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = tr_pr.find(qn("w:tblHeader"))
    if tbl_header is None:
        tbl_header = OxmlElement("w:tblHeader")
        tr_pr.append(tbl_header)
    tbl_header.set(qn("w:val"), "true")


def prevent_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = tr_pr.find(qn("w:cantSplit"))
    if cant_split is None:
        cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(cant_split)


def set_cell_margins(cell, top=60, start=70, bottom=60, end=70):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.find(qn("w:tblBorders"))
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "insideH", "bottom"):
        node = borders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            borders.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), "6")
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), "000000")
    for edge in ("left", "insideV", "right"):
        node = borders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            borders.append(node)
        node.set(qn("w:val"), "nil")


def set_table_fixed_layout(table):
    tbl_pr = table._tbl.tblPr
    layout = tbl_pr.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        tbl_pr.append(layout)
    layout.set(qn("w:type"), "fixed")
    table.autofit = False


def set_keep_with_next(paragraph, value=True):
    p_pr = paragraph._p.get_or_add_pPr()
    keep = p_pr.find(qn("w:keepNext"))
    if value and keep is None:
        keep = OxmlElement("w:keepNext")
        p_pr.append(keep)
    elif not value and keep is not None:
        p_pr.remove(keep)


def set_keep_lines(paragraph):
    p_pr = paragraph._p.get_or_add_pPr()
    keep = p_pr.find(qn("w:keepLines"))
    if keep is None:
        keep = OxmlElement("w:keepLines")
        p_pr.append(keep)


def add_page_field(paragraph):
    run = paragraph.add_run()
    set_run_font(run, size=10, italic=True)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, separate, text, end])


def clear_container(element):
    for child in list(element):
        element.remove(child)


def get_or_add_style(doc, name, style_type=WD_STYLE_TYPE.PARAGRAPH):
    try:
        return doc.styles[name]
    except KeyError:
        return doc.styles.add_style(name, style_type)


def configure_styles(doc):
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal._element.rPr.rFonts.set(qn("w:ascii"), FONT)
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.font.size = Pt(11)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing = 1.0
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.widow_control = True

    styles = {
        "Journal Title": (14, True, False, WD_ALIGN_PARAGRAPH.CENTER),
        "Journal Author": (12, True, False, WD_ALIGN_PARAGRAPH.CENTER),
        "Journal Affiliation": (12, False, False, WD_ALIGN_PARAGRAPH.CENTER),
        "Abstract EN": (10, False, True, WD_ALIGN_PARAGRAPH.JUSTIFY),
        "Abstract ID": (10, False, False, WD_ALIGN_PARAGRAPH.JUSTIFY),
        "Journal Heading 1": (11, True, False, WD_ALIGN_PARAGRAPH.LEFT),
        "Journal Heading 2": (11, True, False, WD_ALIGN_PARAGRAPH.LEFT),
        "Journal Body": (11, False, False, WD_ALIGN_PARAGRAPH.JUSTIFY),
        "Journal Caption": (10, True, False, WD_ALIGN_PARAGRAPH.CENTER),
        "Journal Reference": (10, False, False, WD_ALIGN_PARAGRAPH.LEFT),
    }
    for name, (size, bold, italic, alignment) in styles.items():
        style = get_or_add_style(doc, name)
        style.font.name = FONT
        style._element.rPr.rFonts.set(qn("w:ascii"), FONT)
        style._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
        style._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        style._element.rPr.rFonts.set(qn("w:cs"), FONT)
        style.font.size = Pt(size)
        style.font.bold = bold
        style.font.italic = italic
        pf = style.paragraph_format
        pf.alignment = alignment
        pf.line_spacing = 1.0
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.widow_control = True

    doc.styles["Journal Title"].paragraph_format.space_after = Pt(8)
    doc.styles["Journal Author"].paragraph_format.space_after = Pt(2)
    doc.styles["Journal Affiliation"].paragraph_format.space_after = Pt(0)

    for name in ("Abstract EN", "Abstract ID"):
        pf = doc.styles[name].paragraph_format
        pf.left_indent = Cm(1)
        pf.right_indent = Cm(1)
        pf.first_line_indent = Cm(0)
        pf.space_after = Pt(5)

    h1 = doc.styles["Journal Heading 1"].paragraph_format
    h1.space_before = Pt(7)
    h1.space_after = Pt(3)
    h1.keep_with_next = True

    h2 = doc.styles["Journal Heading 2"].paragraph_format
    h2.space_before = Pt(5)
    h2.space_after = Pt(2)
    h2.keep_with_next = True

    body = doc.styles["Journal Body"].paragraph_format
    body.first_line_indent = Cm(1.27)
    body.space_after = Pt(0)

    caption = doc.styles["Journal Caption"].paragraph_format
    caption.space_before = Pt(2)
    caption.space_after = Pt(5)
    caption.keep_together = True

    ref = doc.styles["Journal Reference"].paragraph_format
    ref.left_indent = Cm(0.75)
    ref.first_line_indent = Cm(-0.75)
    ref.space_after = Pt(2)


def configure_document(doc):
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(3)
    section.left_margin = Cm(3)
    section.bottom_margin = Cm(2.5)
    section.right_margin = Cm(2.5)
    section.header_distance = Cm(1.75)
    section.footer_distance = Cm(0.75)
    section.different_first_page_header_footer = False

    settings = doc.settings.element
    even_odd = settings.find(qn("w:evenAndOddHeaders"))
    if even_odd is not None:
        settings.remove(even_odd)
    do_not_compress = settings.find(qn("w:doNotAutoCompressPictures"))
    if do_not_compress is None:
        do_not_compress = OxmlElement("w:doNotAutoCompressPictures")
        settings.append(do_not_compress)

    header = section.header
    clear_container(header._element)
    hp = header.add_paragraph()
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.paragraph_format.space_after = Pt(0)
    run = hp.add_run("Martono, Aplikasi Monitoring Stok ATK Berbasis Web  ")
    set_run_font(run, size=10, italic=True)
    add_page_field(hp)

    clear_container(section.footer._element)
    section.footer.add_paragraph()

    # Clear the instructional body while retaining the section properties.
    body = doc._body._element
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)

    doc.core_properties.title = (
        "Aplikasi Monitoring Stok Alat Tulis Kantor Berbasis Web dengan Model Prototype"
    )
    doc.core_properties.subject = "Naskah Jurnal INTEGER"
    doc.core_properties.author = "Dimas Tri Martono; Rahmi Rizkiana Putri"
    doc.core_properties.keywords = (
        "monitoring stok; alat tulis kantor; model prototype; Laravel; usabilitas"
    )


def add_title_block(doc):
    p = doc.add_paragraph(style="Journal Title")
    p.add_run(
        "APLIKASI MONITORING STOK ALAT TULIS KANTOR BERBASIS WEB "
        "DENGAN MODEL PROTOTYPE"
    )
    set_paragraph_font(p, 14, bold=True)
    set_keep_lines(p)

    p = doc.add_paragraph(style="Journal Author")
    r = p.add_run("Dimas Tri Martono")
    set_run_font(r, 12, bold=True)
    marker = p.add_run("1")
    set_run_font(marker, 9, bold=True)
    marker.font.superscript = True
    r = p.add_run(", Rahmi Rizkiana Putri")
    set_run_font(r, 12, bold=True)
    marker = p.add_run("1")
    set_run_font(marker, 9, bold=True)
    marker.font.superscript = True

    affiliation_lines = [
        "1Program Studi Teknik Informatika, Fakultas Teknik Elektro dan Teknologi Informasi",
        "Institut Teknologi Adhi Tama Surabaya",
        "Jl. Arief Rachman Hakim No. 100, Surabaya 60117, Indonesia",
        "Email: dimastm45@gmail.com",
    ]
    for idx, text in enumerate(affiliation_lines):
        p = doc.add_paragraph(style="Journal Affiliation")
        if idx == 0:
            marker = p.add_run("1")
            set_run_font(marker, 9)
            marker.font.superscript = True
            text = text[1:]
        p.add_run(text)
        set_paragraph_font(p, 12)
        if idx == len(affiliation_lines) - 1:
            p.paragraph_format.space_after = Pt(8)


def add_labeled_abstract(doc, label, text, keywords_label, keywords, english=False):
    style = "Abstract EN" if english else "Abstract ID"
    p = doc.add_paragraph(style=style)
    lead = p.add_run(f"{label}. ")
    set_run_font(lead, 10, bold=True, italic=english)
    body = p.add_run(text)
    set_run_font(body, 10, italic=english)

    p = doc.add_paragraph(style=style)
    lead = p.add_run(f"{keywords_label}: ")
    set_run_font(lead, 10, bold=True, italic=english)
    body = p.add_run(keywords)
    set_run_font(body, 10, italic=english)
    p.paragraph_format.space_after = Pt(7)


def add_heading(doc, text, level=1):
    style = "Journal Heading 1" if level == 1 else "Journal Heading 2"
    p = doc.add_paragraph(text, style=style)
    set_paragraph_font(p, 11, bold=True)
    set_keep_with_next(p, True)
    return p


def add_body(doc, text):
    p = doc.add_paragraph(text, style="Journal Body")
    set_paragraph_font(p, 11)
    return p


def add_caption(doc, text):
    p = doc.add_paragraph(text, style="Journal Caption")
    set_paragraph_font(p, 10, bold=True)
    return p


def add_figure(doc, image_path, width_cm, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(image_path), width=Cm(width_cm))
    add_caption(doc, caption)


def add_table(doc, caption, headers, rows, widths_cm, aligns=None):
    cap = doc.add_paragraph(caption, style="Journal Caption")
    set_paragraph_font(cap, 10, bold=True)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(5)
    cap.paragraph_format.space_after = Pt(2)
    set_keep_with_next(cap, True)

    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed_layout(table)
    set_table_borders(table)
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    prevent_row_split(hdr)

    for idx, (cell, header) in enumerate(zip(hdr.cells, headers)):
        cell.width = Cm(widths_cm[idx])
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(header)
        set_run_font(r, 9, bold=True)

    for row_data in rows:
        row = table.add_row()
        prevent_row_split(row)
        for idx, (cell, value) in enumerate(zip(row.cells, row_data)):
            cell.width = Cm(widths_cm[idx])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            set_cell_margins(cell)
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(0)
            p.alignment = (
                aligns[idx] if aligns and idx < len(aligns)
                else WD_ALIGN_PARAGRAPH.LEFT
            )
            r = p.add_run(str(value))
            set_run_font(r, 9)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.line_spacing = 0.6
    return table


def grayscale_image(source, destination, contrast=True):
    with Image.open(source) as img:
        img = img.convert("L")
        if contrast:
            img = ImageOps.autocontrast(img, cutoff=1)
        img.save(destination, "PNG", dpi=(300, 300), optimize=True)


def build_evaluation_chart(destination):
    labels = ["SUS", "Functionality", "Usability", "Efficiency"]
    values = [87.5, 91.0, 90.0, 90.5]
    canvas = Image.new("L", (2010, 900), 255)
    draw = ImageDraw.Draw(canvas)
    regular_path = Path("/System/Library/Fonts/Supplemental/Times New Roman.ttf")
    bold_path = Path("/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf")
    try:
        regular = ImageFont.truetype(str(regular_path), 34)
        small = ImageFont.truetype(str(regular_path), 30)
        bold = ImageFont.truetype(str(bold_path), 39)
    except OSError:
        regular = ImageFont.load_default()
        small = regular
        bold = regular

    title = "Ringkasan hasil evaluasi sistem"
    title_box = draw.textbbox((0, 0), title, font=bold)
    draw.text(
        ((canvas.width - (title_box[2] - title_box[0])) / 2, 30),
        title,
        fill=0,
        font=bold,
    )

    left, top, right, bottom = 155, 115, 1940, 745
    draw.line((left, top, left, bottom), fill=0, width=3)
    draw.line((left, bottom, right, bottom), fill=0, width=3)
    for tick in range(0, 101, 20):
        y = bottom - int((tick / 100) * (bottom - top))
        draw.line((left, y, right, y), fill=205, width=2)
        label = str(tick)
        bbox = draw.textbbox((0, 0), label, font=small)
        draw.text(
            (left - 25 - (bbox[2] - bbox[0]), y - (bbox[3] - bbox[1]) / 2),
            label,
            fill=0,
            font=small,
        )
    draw.text((18, 78), "Nilai (%)", fill=0, font=regular)

    centers = [360, 800, 1240, 1680]
    fills = [190, 145, 170, 115]
    bar_width = 240
    for idx, (center, label, value, fill) in enumerate(zip(centers, labels, values, fills)):
        bar_top = bottom - int((value / 100) * (bottom - top))
        x0, x1 = center - bar_width // 2, center + bar_width // 2
        draw.rectangle((x0, bar_top, x1, bottom), fill=fill, outline=0, width=3)
        if idx == 2:
            for x in range(x0 + 20, x1, 50):
                for y in range(bar_top + 20, bottom, 50):
                    draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill=70)

        value_text = f"{value:g}".replace(".", ",")
        bbox = draw.textbbox((0, 0), value_text, font=bold)
        draw.text(
            (center - (bbox[2] - bbox[0]) / 2, bar_top - 50),
            value_text,
            fill=0,
            font=bold,
        )
        bbox = draw.textbbox((0, 0), label, font=small)
        draw.text(
            (center - (bbox[2] - bbox[0]) / 2, bottom + 25),
            label,
            fill=0,
            font=small,
        )
    canvas.save(destination, "PNG", dpi=(300, 300), optimize=True)


def prepare_media():
    outputs = {
        "prototype": PROCESSED / "prototype_grayscale.png",
        "usecase": PROCESSED / "usecase_grayscale.png",
        "request": PROCESSED / "request_grayscale.png",
        "evaluation": PROCESSED / "evaluation_grayscale.png",
    }
    grayscale_image(MEDIA / "image3.jpg", outputs["prototype"])
    grayscale_image(MEDIA / "image16.jpeg", outputs["usecase"])
    grayscale_image(MEDIA / "image108.png", outputs["request"])
    build_evaluation_chart(outputs["evaluation"])
    return outputs


def add_article_content(doc, figures):
    add_title_block(doc)

    abstract_en = (
        "Office stationery inventory at PT Catur Pilar Sejahtera was previously "
        "managed manually, creating risks of delayed recording, stock discrepancies, "
        "and difficulty tracing requests and distribution. This study designs and "
        "implements a web-based stock-monitoring application that digitizes goods "
        "receipts, requests, issues, stock variances, reporting, and user management. "
        "The system was developed with the prototype model through requirements "
        "collection, rapid design, prototype construction, user evaluation, refinement, "
        "implementation, testing, and maintenance. The application uses PHP 8.1, Laravel "
        "10, Blade, Bootstrap, and MySQL. Employees can view the recorded available "
        "quantity before submitting a request, while the HR Admin can immediately view "
        "the requester, item, and quantity after the request is stored. Black-box testing "
        "of 23 core scenarios showed that all expected functions operated correctly. "
        "An evaluation involving eight respondents produced an average System Usability "
        "Scale score of 87.5, categorized as grade A or excellent. ISO/IEC 9126-3 "
        "evaluation yielded 91% for functionality, 90% for usability, and 90.5% for "
        "efficiency. The results indicate that the application is feasible for use and "
        "improves the traceability, accuracy, and efficiency of stationery-stock and "
        "request recording."
    )
    add_labeled_abstract(
        doc,
        "Abstract",
        abstract_en,
        "Keywords",
        "stock monitoring, office stationery, prototype model, Laravel, usability",
        english=True,
    )

    abstract_id = (
        "Pengelolaan persediaan alat tulis kantor (ATK) pada PT Catur Pilar Sejahtera "
        "sebelumnya masih dilakukan secara manual sehingga berisiko menimbulkan "
        "keterlambatan pencatatan, ketidaksesuaian stok, dan kesulitan menelusuri "
        "permintaan serta distribusi barang. Penelitian ini merancang dan membangun "
        "aplikasi monitoring stok ATK berbasis web yang mendigitalisasi proses barang "
        "masuk, permintaan, pengeluaran, selisih stok, pelaporan, dan pengelolaan "
        "pengguna. Sistem dikembangkan menggunakan model prototype melalui pengumpulan "
        "kebutuhan, perancangan cepat, pembuatan prototype, evaluasi pengguna, "
        "penyempurnaan, implementasi, pengujian, dan pemeliharaan. Aplikasi menggunakan "
        "PHP 8.1, Laravel 10, Blade, Bootstrap, serta MySQL. Karyawan dapat melihat jumlah "
        "stok yang tercatat sebelum mengajukan permintaan, sedangkan HR Admin dapat "
        "mengetahui identitas pemohon, jenis barang, dan jumlah yang diminta segera "
        "setelah transaksi tersimpan. Pengujian black box terhadap 23 skenario inti "
        "menunjukkan seluruh fungsi berjalan sesuai hasil yang diharapkan. Evaluasi "
        "terhadap delapan responden menghasilkan nilai rata-rata System Usability Scale "
        "(SUS) sebesar 87,5 dengan kategori A atau sangat bagus. Pengujian ISO/IEC "
        "9126-3 memperoleh nilai functionality 91%, usability 90%, dan efficiency 90,5%. "
        "Hasil penelitian menunjukkan bahwa aplikasi layak digunakan serta mampu "
        "meningkatkan ketertelusuran, akurasi, dan efisiensi pencatatan stok dan "
        "permintaan ATK."
    )
    add_labeled_abstract(
        doc,
        "Abstrak",
        abstract_id,
        "Kata kunci",
        "monitoring stok, alat tulis kantor, model prototype, Laravel, usabilitas",
        english=False,
    )

    add_heading(doc, "1. PENDAHULUAN")
    add_body(
        doc,
        "Persediaan alat tulis kantor mendukung kegiatan administrasi, dokumentasi, dan "
        "operasional harian perusahaan. Ketika pencatatan barang masuk, permintaan, dan "
        "pengeluaran dilakukan pada media yang terpisah, data stok mudah terlambat "
        "diperbarui dan riwayat transaksi sulit ditelusuri. Penelitian sistem persediaan "
        "berbasis web menunjukkan bahwa integrasi transaksi dalam satu basis data dapat "
        "membantu petugas memantau ketersediaan dan menyusun laporan secara lebih "
        "terstruktur [1]. Penerapan sistem inventory berbasis web juga mengurangi "
        "ketergantungan pada arsip manual dan menyediakan data yang dapat diakses oleh "
        "pihak berwenang sesuai kebutuhan operasional [2]."
    )
    add_body(
        doc,
        "PT Catur Pilar Sejahtera sebelumnya mencatat persediaan ATK secara manual. "
        "Kondisi tersebut menimbulkan tiga persoalan utama, yaitu keterlambatan "
        "rekapitulasi, perbedaan antara catatan dan transaksi yang terjadi, serta "
        "kesulitan mengetahui siapa yang meminta dan menerima barang. Alur persetujuan "
        "juga belum terdokumentasi dalam satu aplikasi sehingga HR Admin harus "
        "menggabungkan informasi dari beberapa sumber sebelum menilai kebutuhan "
        "pengadaan. Masalah ini tidak hanya berkaitan dengan jumlah stok, tetapi juga "
        "dengan akuntabilitas penggunaan barang pada setiap plant dan unit kerja."
    )
    add_body(
        doc,
        "Model prototype dipilih karena kebutuhan antarmuka dan alur persetujuan perlu "
        "ditunjukkan kepada calon pengguna sejak awal. Model ini memungkinkan rancangan "
        "awal dievaluasi, dikoreksi, dan disempurnakan sebelum seluruh fungsi "
        "diimplementasikan. Penggunaan prototype pada pengembangan sistem informasi "
        "membantu menjembatani kebutuhan pengguna dengan rancangan teknis [3]. Untuk "
        "implementasi, framework Laravel digunakan karena menyediakan pengelolaan rute, "
        "autentikasi, validasi, dan struktur model-view-controller yang mendukung "
        "pengembangan aplikasi web secara terorganisasi [4]."
    )
    add_body(
        doc,
        "Istilah real time pada penelitian ini dibatasi pada keterlihatan data transaksi "
        "yang telah tersimpan di basis data aplikasi. Karyawan dapat melihat jumlah stok "
        "tercatat sebelum menentukan kuantitas permintaan. Setelah permintaan dikirim, HR "
        "Admin dapat langsung melihat identitas pemohon, barang, dan jumlah yang diminta "
        "tanpa menunggu rekapitulasi manual. Real time tidak berarti aplikasi membaca "
        "stok fisik menggunakan sensor atau mengizinkan karyawan mengubah stok. Nilai "
        "stok hanya berubah melalui transaksi barang masuk, pengeluaran, atau penyesuaian "
        "selisih yang dilakukan oleh pengguna berwenang."
    )
    add_body(
        doc,
        "Penelitian ini bertujuan membangun aplikasi monitoring stok ATK berbasis web, "
        "menerapkan model prototype secara iteratif, serta menguji kualitas fungsi dan "
        "kemudahan penggunaan sistem. Kontribusi penelitian terletak pada integrasi "
        "master data, transaksi inventori, permintaan, persetujuan, pelaporan PDF dan "
        "Excel, serta pembatasan hak akses dalam satu aplikasi. Keberhasilan sistem "
        "diukur melalui pengujian black box, System Usability Scale, dan karakteristik "
        "functionality, usability, serta efficiency menurut ISO/IEC 9126-3."
    )

    add_heading(doc, "2. TINJAUAN PUSTAKA")
    add_heading(doc, "2.1 Monitoring Persediaan", level=2)
    add_body(
        doc,
        "Monitoring persediaan merupakan kegiatan mengamati perubahan jumlah barang "
        "berdasarkan transaksi penerimaan, penggunaan, dan koreksi. Informasi yang "
        "dibutuhkan tidak berhenti pada saldo akhir, tetapi mencakup sumber perubahan, "
        "waktu transaksi, petugas, pemohon, dan dokumen pendukung. Pengendalian "
        "persediaan yang baik membantu organisasi menentukan kapan kebutuhan pengadaan "
        "harus dipenuhi dan mengurangi risiko kelebihan atau kekurangan persediaan [5]. "
        "Pada aplikasi ATK, saldo setiap item menjadi acuan saat karyawan membuat "
        "permintaan dan saat HR Admin menyiapkan distribusi."
    )
    add_body(
        doc,
        "Pendekatan peramalan dapat digunakan untuk memprediksi kebutuhan berdasarkan "
        "riwayat pemakaian [6], tetapi penelitian ini memusatkan perhatian pada "
        "digitalisasi transaksi aktual terlebih dahulu. Aplikasi menyimpan data barang "
        "masuk, permintaan, pengeluaran, dan selisih sebagai dasar histori yang konsisten. "
        "Riwayat tersebut juga digunakan untuk menghitung moving average nilai persediaan "
        "dan menyajikan laporan yang dapat disaring menurut tanggal, pemohon, plant, atau "
        "kategori barang."
    )

    add_heading(doc, "2.2 Aplikasi Web dan Laravel", level=2)
    add_body(
        doc,
        "Aplikasi web dipilih agar fitur dapat digunakan melalui peramban pada perangkat "
        "yang terhubung ke jaringan perusahaan tanpa pemasangan aplikasi khusus di setiap "
        "komputer. Perancangan aplikasi web perlu memperhatikan navigasi, kejelasan "
        "informasi, konsistensi formulir, dan umpan balik setelah pengguna menjalankan "
        "suatu proses [7]. Laravel menyediakan komponen autentikasi, middleware, "
        "validasi, object-relational mapping, dan template Blade. Kombinasi tersebut "
        "memudahkan pemisahan logika transaksi, penyajian antarmuka, dan akses data."
    )
    add_body(
        doc,
        "Aplikasi dibangun dengan PHP 8.1 dan Laravel 10, sedangkan antarmuka menggunakan "
        "Blade serta Bootstrap 4.6. MySQL digunakan sebagai basis data relasional. "
        "Pembuatan laporan PDF didukung DomPDF dan ekspor lembar kerja menggunakan "
        "Maatwebsite Excel. Pemilihan komponen ini disesuaikan dengan lingkungan "
        "pengembangan yang tersedia dan kebutuhan perusahaan untuk memperoleh keluaran "
        "laporan yang mudah dicetak maupun diolah kembali."
    )

    add_heading(doc, "2.3 Model Prototype dan Evaluasi Kualitas", level=2)
    add_body(
        doc,
        "Model prototype mengutamakan representasi awal sistem untuk memperoleh umpan "
        "balik pengguna. Tahapan penelitian meliputi komunikasi kebutuhan, perancangan "
        "cepat, pembuatan prototype, evaluasi, penyempurnaan, implementasi, pengujian, dan "
        "pemeliharaan. Siklus evaluasi dapat diulang ketika terdapat perbedaan antara "
        "rancangan dan alur kerja perusahaan. Dibandingkan pengembangan cepat yang "
        "menekankan penyelesaian modul dalam waktu singkat [8], prototype pada penelitian "
        "ini digunakan terutama untuk memvalidasi bentuk formulir, peran pengguna, dan "
        "urutan persetujuan."
    )
    add_body(
        doc,
        "System Usability Scale merupakan instrumen sepuluh pernyataan dengan pilihan "
        "jawaban skala Likert satu sampai lima. Untuk pernyataan ganjil, kontribusi skor "
        "diperoleh dari jawaban dikurangi satu; untuk pernyataan genap, kontribusi skor "
        "diperoleh dari lima dikurangi jawaban. Jumlah kontribusi dikalikan 2,5 sehingga "
        "menghasilkan rentang 0–100 [9]. Nilai SUS digunakan untuk menilai persepsi "
        "kemudahan penggunaan, konsistensi, kepercayaan diri, dan kebutuhan bantuan saat "
        "mengoperasikan aplikasi."
    )
    add_body(
        doc,
        "ISO/IEC 9126-3 menyediakan metrik internal untuk menilai kualitas produk "
        "perangkat lunak [10]. Penelitian ini menggunakan karakteristik functionality, "
        "usability, dan efficiency. Functionality menilai kesesuaian, ketepatan, "
        "interoperabilitas, keamanan, dan kepatuhan fungsi. Usability menilai kemudahan "
        "dipahami, dipelajari, dioperasikan, daya tarik, dan kepatuhan. Efficiency "
        "menilai perilaku waktu, pemanfaatan sumber daya, serta kepatuhan efisiensi."
    )

    add_heading(doc, "3. METODE PENELITIAN")
    add_heading(doc, "3.1 Pengumpulan Kebutuhan", level=2)
    add_body(
        doc,
        "Kebutuhan sistem diperoleh melalui observasi proses pengelolaan ATK, wawancara "
        "dengan pihak yang terlibat, dan penelaahan dokumen pencatatan yang digunakan. "
        "Observasi diarahkan pada urutan penerimaan barang, cara karyawan mengajukan "
        "permintaan, mekanisme persetujuan, proses distribusi, pencatatan selisih, serta "
        "pembuatan laporan. Hasilnya diterjemahkan menjadi kebutuhan fungsional dan batas "
        "akses untuk Administrator, Manager, HR Admin, dan Staff."
    )
    add_body(
        doc,
        "Kebutuhan nonfungsional mencakup akses melalui peramban, penyimpanan terpusat, "
        "validasi masukan, otentikasi pengguna, pembatasan menu berdasarkan peran, dan "
        "kemampuan menghasilkan laporan. Data uji diisikan pada master item, item group, "
        "plant, pengguna, serta transaksi agar setiap layar tidak hanya diuji dalam "
        "kondisi kosong. Kasus kesalahan, seperti kredensial tidak sesuai, kolom wajib "
        "belum diisi, kuantitas tidak valid, dan data duplikat, turut disiapkan untuk "
        "memeriksa pesan validasi."
    )

    add_heading(doc, "3.2 Tahapan Pengembangan Prototype", level=2)
    add_body(
        doc,
        "Tahap komunikasi menghasilkan daftar masalah, kebutuhan data, serta aktor yang "
        "berinteraksi dengan sistem. Perancangan cepat kemudian membentuk navigasi, "
        "formulir, model data, use case, activity diagram, sequence diagram, dan class "
        "diagram. Prototype awal diperlihatkan kepada calon pengguna untuk menilai "
        "kejelasan istilah, urutan input, kelengkapan kolom, serta kecocokan keluaran. "
        "Umpan balik digunakan untuk mengubah rancangan sebelum fungsi diprogram secara "
        "lengkap."
    )
    add_figure(
        doc,
        figures["prototype"],
        10.8,
        "Gambar 1. Tahapan pengembangan dengan model prototype",
    )
    add_body(
        doc,
        "Setelah prototype disetujui, pengembangan dilakukan per modul dengan keterkaitan "
        "basis data yang sama. Setiap modul diperiksa terhadap skenario normal dan "
        "kesalahan. Temuan pengujian dikembalikan ke tahap perbaikan sehingga antarmuka, "
        "validasi, dan logika transaksi dapat disesuaikan. Tahap pemeliharaan mencakup "
        "pencadangan basis data, peninjauan akun pengguna, serta penyesuaian aturan bisnis "
        "apabila struktur organisasi atau kebutuhan laporan berubah."
    )

    add_heading(doc, "3.3 Perancangan Aktor dan Alur Sistem", level=2)
    add_body(
        doc,
        "Use case membagi fungsi berdasarkan tanggung jawab operasional. Administrator "
        "mengelola konfigurasi dan data dasar; Manager memantau transaksi dan memberi "
        "persetujuan; HR Admin menjalankan proses inventori dan laporan; Staff melihat "
        "stok, mengajukan permintaan, serta memantau transaksi miliknya. Pembatasan ini "
        "mencegah perubahan stok dilakukan oleh pihak yang hanya memiliki kepentingan "
        "untuk melihat atau meminta barang."
    )
    add_figure(
        doc,
        figures["usecase"],
        14.2,
        "Gambar 2. Use case aplikasi monitoring stok ATK",
    )
    add_table(
        doc,
        "Tabel 1. Peran dan batas akses pengguna",
        ["Aktor", "Fungsi utama", "Batas akses"],
        [
            (
                "Administrator",
                "Mengelola pengguna, plant, master item, item group, transaksi, dan laporan.",
                "Memiliki akses konfigurasi dan operasional penuh.",
            ),
            (
                "Manager",
                "Memantau dashboard, transaksi, persetujuan selisih, plant, dan laporan.",
                "Berfokus pada pemantauan dan keputusan manajerial.",
            ),
            (
                "HR Admin",
                "Mengelola item, barang masuk, pengeluaran, batch, selisih, plant, dan laporan.",
                "Menjalankan administrasi inventori tanpa mengubah konfigurasi akun utama.",
            ),
            (
                "Staff",
                "Melihat stok, mengajukan permintaan, melihat pengeluaran sendiri, dan memberi umpan balik.",
                "Tidak dapat mengubah saldo atau transaksi inventori secara langsung.",
            ),
        ],
        [2.5, 7.1, 5.9],
    )

    add_heading(doc, "3.4 Teknik Pengujian", level=2)
    add_body(
        doc,
        "Pengujian black box dilakukan dengan memberikan input dan membandingkan keluaran "
        "aktual terhadap hasil yang diharapkan tanpa menilai struktur kode internal. "
        "Skenario meliputi login, barang masuk, barang keluar, permintaan, dan pengelolaan "
        "pengguna. Setiap kelompok mencakup kondisi data benar dan salah. Skenario "
        "dinyatakan berhasil apabila sistem menampilkan halaman, menyimpan atau menolak "
        "data, memperbarui status, dan memberikan pesan validasi sesuai rancangan."
    )
    add_body(
        doc,
        "Evaluasi SUS melibatkan delapan responden yang mewakili Administrator, pegawai "
        "operasional, pegawai keuangan, pegawai HR, pegawai IT, serta Manager. Responden "
        "menggunakan fungsi sesuai peran, kemudian mengisi sepuluh pernyataan SUS. "
        "Pengujian ISO/IEC 9126-3 menggunakan kuesioner skala persentase pada subaspek "
        "functionality, usability, dan efficiency. Nilai akhir setiap karakteristik "
        "diperoleh dari rata-rata subaspek yang bersangkutan."
    )

    add_heading(doc, "4. HASIL DAN PEMBAHASAN")
    add_heading(doc, "4.1 Implementasi Sistem", level=2)
    add_body(
        doc,
        "Hasil implementasi berupa aplikasi web ATK CPS dengan menu yang berubah sesuai "
        "peran pengguna. Login memeriksa alamat surel dan kata sandi, kemudian middleware "
        "membatasi akses halaman. Master data meliputi pengguna, plant, item group, dan "
        "item. Modul transaksi meliputi barang masuk, batch persediaan, permintaan, "
        "pengeluaran, selisih stok, feedback, dan chat. Modul pelaporan menyediakan "
        "rekap pengguna, item, barang masuk, permintaan, pengeluaran, selisih, minimum "
        "stok, dan moving average."
    )
    add_table(
        doc,
        "Tabel 2. Modul yang diimplementasikan",
        ["Modul", "Input atau proses", "Keluaran utama"],
        [
            ("Autentikasi", "Email, kata sandi, dan peran pengguna.", "Sesi login dan menu sesuai hak akses."),
            ("Master pengguna", "Identitas, lisensi, departemen, plant, email, dan peran.", "Daftar akun aktif dan profil pengguna."),
            ("Master item", "Item group, nama, satuan, harga, minimum stok, dan status.", "Daftar item serta stok tersedia."),
            ("Barang masuk", "Nomor dokumen, tanggal, pemasok, item, kuantitas, dan harga.", "Penambahan batch dan saldo item."),
            ("Permintaan", "Pemohon, tanggal kebutuhan, item, kuantitas, dan keterangan.", "Dokumen permintaan dan status proses."),
            ("Pengeluaran", "Referensi permintaan, item, kuantitas, tanggal, dan petugas.", "Pengurangan saldo dan riwayat distribusi."),
            ("Selisih stok", "Item, kuantitas hasil pemeriksaan, dokumen, dan keterangan.", "Catatan penyesuaian setelah persetujuan."),
            ("Feedback dan chat", "Topik, pesan teks atau gambar, pengirim, dan penerima.", "Riwayat komunikasi terkait layanan."),
            ("Laporan", "Jenis laporan, tanggal, pemohon, plant, dan filter lain.", "Tampilan, dokumen PDF, atau berkas Excel."),
        ],
        [3.0, 6.4, 6.1],
    )
    add_body(
        doc,
        "Validasi diterapkan pada sisi server sehingga permintaan tanpa data wajib, "
        "kuantitas yang tidak sesuai, atau referensi transaksi yang tidak tersedia tidak "
        "langsung mengubah basis data. Pesan kesalahan ditempatkan dekat kolom yang "
        "bermasalah agar pengguna mengetahui tindakan koreksi. Operasi yang memengaruhi "
        "lebih dari satu tabel dilakukan sebagai satu rangkaian transaksi untuk menjaga "
        "konsistensi saldo, dokumen, dan detail item."
    )

    add_heading(doc, "4.2 Visibilitas Stok dan Permintaan", level=2)
    add_body(
        doc,
        "Halaman tambah permintaan menampilkan item group, nama item, jumlah tersedia, "
        "satuan, harga, jumlah yang diminta, tanggal kebutuhan, dan keterangan. Pada "
        "contoh Gambar 3, sistem menampilkan stok tercatat sebanyak 56 unit sebelum "
        "pengguna memasukkan permintaan 10 unit. Informasi tersebut membantu pengguna "
        "menyesuaikan kebutuhan dengan ketersediaan dan mengurangi permintaan yang tidak "
        "realistis. Sistem tetap melakukan validasi ketika data dikirim agar perubahan "
        "stok yang terjadi bersamaan tidak menimbulkan transaksi yang melampaui saldo."
    )
    add_figure(
        doc,
        figures["request"],
        15.0,
        "Gambar 3. Tampilan jumlah stok sebelum pengguna mengajukan permintaan",
    )
    add_body(
        doc,
        "Setelah tombol submit diproses, dokumen permintaan dan detail item tersimpan "
        "dengan identitas pemohon. HR Admin dapat membuka daftar permintaan dan langsung "
        "mengetahui barang serta kuantitas yang diminta. Apabila permintaan disetujui dan "
        "barang diserahkan, transaksi pengeluaran mengurangi stok serta menautkan riwayat "
        "distribusi ke dokumen permintaan. Dengan demikian, istilah real time merujuk pada "
        "ketersediaan informasi transaksi yang telah dicatat, bukan pemantauan fisik "
        "otomatis."
    )
    add_body(
        doc,
        "Laporan menggunakan data transaksi yang sama sehingga rekap tidak perlu diketik "
        "ulang. Pengguna berwenang dapat memilih laporan berdasarkan tanggal atau "
        "pemohon, menampilkan item di bawah minimum stok, dan meninjau moving average. "
        "Keluaran PDF disediakan untuk kebutuhan cetak dan pengarsipan, sedangkan ekspor "
        "Excel mendukung penyaringan atau analisis lanjutan. Hubungan langsung antara "
        "transaksi dan laporan mengurangi kemungkinan perbedaan angka akibat pemindahan "
        "data secara manual."
    )

    add_heading(doc, "4.3 Hasil Pengujian Black Box", level=2)
    add_body(
        doc,
        "Pengujian mencakup 23 skenario pada lima kelompok fungsi. Login diuji dengan "
        "kredensial benar, kata sandi salah, dan akun yang tidak memiliki akses. Barang "
        "masuk diuji pada pembuatan dokumen, penambahan item, validasi data, pembatalan, "
        "persetujuan, dan pembaruan stok. Barang keluar serta permintaan diuji terhadap "
        "pembuatan, perubahan status, pembatalan, dan keterkaitan item. Pengelolaan "
        "pengguna diuji pada penambahan, perubahan, pengaturan plant, dan validasi data."
    )
    add_table(
        doc,
        "Tabel 3. Ringkasan hasil pengujian black box",
        ["Kelompok fungsi", "Jumlah skenario", "Sesuai", "Keberhasilan"],
        [
            ("Login", "3", "3", "100%"),
            ("Barang masuk", "6", "6", "100%"),
            ("Barang keluar", "5", "5", "100%"),
            ("Permintaan", "5", "5", "100%"),
            ("Pengelolaan pengguna", "4", "4", "100%"),
            ("Total", "23", "23", "100%"),
        ],
        [6.4, 3.1, 2.5, 3.5],
        [
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
        ],
    )
    add_body(
        doc,
        "Seluruh skenario menghasilkan keluaran sesuai harapan. Hasil ini menunjukkan "
        "bahwa fungsi inti dapat menerima data yang benar, menolak data yang tidak "
        "memenuhi aturan, dan mempertahankan hubungan antartransaksi. Nilai keberhasilan "
        "100% pada skenario yang diuji tidak berarti sistem bebas dari seluruh kemungkinan "
        "kesalahan. Pengujian lanjutan tetap diperlukan ketika volume data, jumlah "
        "pengguna serentak, lingkungan server, atau aturan bisnis berubah."
    )

    add_heading(doc, "4.4 Hasil System Usability Scale", level=2)
    add_body(
        doc,
        "Perhitungan SUS dilakukan untuk setiap responden. Sebagai contoh, jawaban pada "
        "pernyataan ganjil dikurangi satu dan jawaban pada pernyataan genap dikurangkan "
        "dari lima. Total kontribusi kemudian dikalikan 2,5. Prosedur ini menghasilkan "
        "nilai yang dapat dibandingkan pada rentang 0–100, tetapi nilai tersebut bukan "
        "persentase jumlah tugas yang berhasil. SUS merepresentasikan persepsi pengguna "
        "terhadap kemudahan dan konsistensi penggunaan sistem."
    )
    add_table(
        doc,
        "Tabel 4. Hasil perhitungan System Usability Scale",
        ["Responden", "Peran", "Nilai SUS", "Kategori"],
        [
            ("R1", "Administrator", "92,5", "A / Sangat bagus"),
            ("R2", "Administrator", "80,0", "A / Sangat bagus"),
            ("R3", "Pegawai operasional", "90,0", "A / Sangat bagus"),
            ("R4", "Pegawai keuangan", "82,5", "A / Sangat bagus"),
            ("R5", "Pegawai HR", "90,0", "A / Sangat bagus"),
            ("R6", "Pegawai IT", "90,0", "A / Sangat bagus"),
            ("R7", "Manager operasional", "82,5", "A / Sangat bagus"),
            ("R8", "Manager HR", "92,5", "A / Sangat bagus"),
            ("Rata-rata", "Delapan responden", "87,5", "A / Sangat bagus"),
        ],
        [2.4, 5.1, 3.0, 5.0],
        [
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
        ],
    )
    add_body(
        doc,
        "Rata-rata 87,5 menunjukkan penerimaan yang sangat baik pada kelompok responden "
        "penelitian. Nilai terendah adalah 80,0 dan nilai tertinggi 92,5, sehingga tidak "
        "terdapat responden dengan nilai yang menunjukkan penolakan terhadap sistem. "
        "Perbedaan nilai terutama menggambarkan variasi pengalaman dan intensitas "
        "penggunaan antarmuka. Walaupun jumlah responden terbatas, keterlibatan beberapa "
        "peran memberikan gambaran awal mengenai kemudahan penggunaan pada fungsi "
        "administratif maupun operasional."
    )

    add_heading(doc, "4.5 Hasil Evaluasi ISO/IEC 9126-3", level=2)
    add_body(
        doc,
        "Evaluasi kualitas menghasilkan nilai rata-rata functionality 91%, usability "
        "90%, dan efficiency 90,5%. Pada functionality, suitability memperoleh 95%, "
        "accuracy 87,5%, interoperability 90%, security 92,5%, dan compliance 90%. Pada "
        "usability, understandability memperoleh 90%, learnability 92,5%, operability "
        "87,5%, attractiveness 85%, dan compliance 95%. Pada efficiency, time behavior "
        "memperoleh 89%, resource utilization 90%, dan compliance 92,5%."
    )
    add_table(
        doc,
        "Tabel 5. Ringkasan evaluasi ISO/IEC 9126-3",
        ["Karakteristik", "Subaspek yang dinilai", "Rata-rata", "Kategori"],
        [
            (
                "Functionality",
                "Suitability, accuracy, interoperability, security, dan compliance.",
                "91,0%",
                "A",
            ),
            (
                "Usability",
                "Understandability, learnability, operability, attractiveness, dan compliance.",
                "90,0%",
                "A",
            ),
            (
                "Efficiency",
                "Time behavior, resource utilization, dan compliance.",
                "90,5%",
                "A",
            ),
        ],
        [3.2, 7.5, 2.4, 2.4],
        [
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
        ],
    )
    add_figure(
        doc,
        figures["evaluation"],
        14.2,
        "Gambar 4. Ringkasan nilai SUS dan ISO/IEC 9126-3",
    )
    add_body(
        doc,
        "Ketiga karakteristik berada pada kategori A. Nilai functionality yang tinggi "
        "konsisten dengan keberhasilan skenario black box. Nilai usability sejalan dengan "
        "hasil SUS dan menunjukkan antarmuka dapat dipahami serta dipelajari oleh peran "
        "yang berbeda. Nilai efficiency menunjukkan waktu respons dan penggunaan sumber "
        "daya dinilai memadai pada lingkungan pengujian. Aspek attractiveness memiliki "
        "nilai paling rendah, yaitu 85%, sehingga penyempurnaan tampilan visual dan "
        "konsistensi istilah masih menjadi ruang pengembangan."
    )
    add_body(
        doc,
        "Secara keseluruhan, integrasi transaksi mengubah proses yang sebelumnya bergantung "
        "pada rekap manual menjadi alur terdigitalisasi. Pengguna dapat memeriksa saldo "
        "sebelum meminta barang, HR Admin dapat menindaklanjuti permintaan berdasarkan "
        "data yang sama, dan Manager dapat menggunakan laporan untuk pengawasan. Manfaat "
        "tersebut bergantung pada kedisiplinan petugas dalam mencatat barang masuk, "
        "pengeluaran, dan penyesuaian. Jika transaksi fisik tidak dicatat, saldo aplikasi "
        "tetap dapat berbeda dari kondisi aktual."
    )
    add_body(
        doc,
        "Keterbatasan penelitian mencakup jumlah responden yang masih delapan orang, "
        "pengujian pada lingkungan perusahaan yang terbatas, dan belum adanya integrasi "
        "dengan pemindaian barcode atau sistem pengadaan eksternal. Sistem juga belum "
        "melakukan sinkronisasi dengan sensor stok fisik. Penelitian lanjutan dapat "
        "menambah pengujian beban, audit keamanan, notifikasi otomatis ketika stok "
        "mencapai batas minimum, dan analisis pola konsumsi per plant."
    )

    add_heading(doc, "5. KESIMPULAN")
    add_body(
        doc,
        "Aplikasi monitoring stok ATK berbasis web berhasil mengintegrasikan data "
        "pengguna, plant, item, barang masuk, permintaan, pengeluaran, selisih, feedback, "
        "dan laporan. Seluruh 23 skenario black box berjalan sesuai hasil yang diharapkan. "
        "Aplikasi memberikan keterlihatan stok sebelum permintaan dibuat dan membuat "
        "informasi pemohon, item, serta kuantitas segera tersedia bagi HR Admin setelah "
        "transaksi tersimpan. Mekanisme tersebut meningkatkan ketertelusuran tanpa "
        "memberikan kewenangan perubahan stok kepada karyawan biasa."
    )
    add_body(
        doc,
        "Penerapan model prototype mendukung penyempurnaan kebutuhan dan antarmuka secara "
        "iteratif. Hasil SUS sebesar 87,5 menunjukkan kategori A atau sangat bagus. "
        "Evaluasi ISO/IEC 9126-3 menghasilkan nilai functionality 91%, usability 90%, dan "
        "efficiency 90,5%, yang seluruhnya berada pada kategori A. Dengan hasil tersebut, "
        "sistem layak digunakan sebagai sarana pencatatan dan monitoring persediaan ATK "
        "di PT Catur Pilar Sejahtera."
    )
    add_body(
        doc,
        "Pengembangan selanjutnya disarankan mencakup integrasi barcode, notifikasi stok "
        "minimum, pengujian keamanan dan beban dengan jumlah pengguna lebih besar, serta "
        "integrasi dengan proses pengadaan. Rekonsiliasi fisik berkala tetap diperlukan "
        "untuk memastikan saldo digital sesuai dengan barang yang tersedia di lokasi."
    )

    add_heading(doc, "DAFTAR PUSTAKA")
    references = [
        "[1] M. K. Hidayat, “Rancang bangun sistem informasi persediaan obat pada "
        "Puskesmas Babelan I Kabupaten Bekasi,” J I M P - Jurnal Informatika Merdeka "
        "Pasuruan, vol. 4, no. 1, pp. 8–17, Mar. 2019, doi: 10.37438/jimp.v4i1.193.",
        "[2] S. Monalisa, E. D. P. Putra, and F. Kurnia, “Rancang bangun sistem "
        "informasi inventory obat pada Rumah Sakit Jiwa Tampan berbasis web,” Query: "
        "Journal of Information Systems, vol. 2, no. 2, pp. 58–65, Oct. 2018, "
        "doi: 10.58836/query.v2i2.2610.",
        "[3] Fitriyana and A. Sucipto, “Sistem informasi penjualan oleh sales marketing "
        "pada PT Erlangga Mahameru,” Jurnal Teknologi dan Sistem Informasi, vol. 1, "
        "no. 1, pp. 105–110, Jun. 2020, doi: 10.33365/jtsi.v1i1.239.",
        "[4] G. R. U. Sinaga and Samsudin, “Implementasi framework Laravel dalam sistem "
        "reservasi pada Restoran Cindelaras Kota Medan,” Jurnal Janitra Informatika dan "
        "Sistem Informasi, vol. 1, no. 2, pp. 73–84, Oct. 2021, "
        "doi: 10.25008/janitra.v1i2.131.",
        "[5] A. F. Amrillah, Z. A. Zahroh, and M. G. W. E. N. Pamungkas, “Analisis "
        "metode economic order quantity (EOQ) sebagai dasar pengendalian persediaan "
        "bahan baku pembantu (studi pada PG. Ngadirejo Kediri–PT. Perkebunan Nusantara "
        "X),” Jurnal Administrasi Bisnis, vol. 33, no. 1, pp. 35–42, Apr. 2016.",
        "[6] A. A. Azzahra, “Sistem prediksi pengadaan stok barang dengan metode single "
        "exponential smoothing (studi kasus Toko Rama Collection),” undergraduate "
        "thesis, Universitas Muhammadiyah Magelang, Magelang, Indonesia, 2022.",
        "[7] F. L. D. Cahyanti, F. Sarasati, W. Widiastuti, and E. Firasari, "
        "“Perancangan e-commerce sebagai media pemasaran kerajinan bambu,” Edumatic: "
        "Jurnal Pendidikan Informatika, vol. 5, no. 1, pp. 70–79, Jun. 2021, "
        "doi: 10.29408/edumatic.v5i1.3275.",
        "[8] J. R. Sagala, “Model rapid application development (RAD) dalam "
        "pengembangan sistem informasi penjadwalan belajar mengajar,” Jurnal Mantik "
        "Penusa, vol. 2, no. 1, pp. 87–90, Jun. 2018.",
        "[9] J. Brooke, “SUS: A ‘quick and dirty’ usability scale,” in Usability "
        "Evaluation in Industry, P. W. Jordan, B. Thomas, B. A. Weerdmeester, and "
        "A. L. McClelland, Eds. London, U.K.: Taylor & Francis, 1996, pp. 189–194.",
        "[10] ISO/IEC, Software Engineering—Product Quality—Part 3: Internal Metrics, "
        "ISO/IEC TR 9126-3:2003, 2003.",
    ]
    for ref_text in references:
        p = doc.add_paragraph(ref_text, style="Journal Reference")
        set_paragraph_font(p, 10)


def build():
    shutil.copy2(TEMPLATE, WORKING)
    doc = Document(WORKING)
    configure_styles(doc)
    configure_document(doc)
    figures = prepare_media()
    add_article_content(doc, figures)

    # Reaffirm page geometry in case the template contains local overrides.
    for section in doc.sections:
        section.page_width = Cm(21)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(3)
        section.left_margin = Cm(3)
        section.bottom_margin = Cm(2.5)
        section.right_margin = Cm(2.5)
        section.header_distance = Cm(1.75)
        section.footer_distance = Cm(0.75)

    doc.save(WORKING)
    shutil.copy2(WORKING, OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build()
