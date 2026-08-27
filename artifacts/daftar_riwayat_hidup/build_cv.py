from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


ARTIFACT_ROOT = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/daftar_riwayat_hidup"
)
PHOTO = Path(
    "/var/folders/t4/bhb1fjzd3130cm1c1yt6vk380000gn/T/"
    "codex-clipboard-2deedcc6-3be9-433d-a544-8742f9d58c73.png"
)
OUTPUT_DIR = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Daftar Riwayat Hidup"
)
OUTPUT = OUTPUT_DIR / "DAFTAR RIWAYAT HIDUP DIMAS TRI MARTONO.docx"

FONT = "Times New Roman"


def set_font(run, size=12, bold=None, italic=None, underline=None):
    run.font.name = FONT
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), FONT)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), FONT)
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), FONT)
    run._element.get_or_add_rPr().rFonts.set(qn("w:cs"), FONT)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if underline is not None:
        run.underline = underline


def set_paragraph(paragraph, alignment=WD_ALIGN_PARAGRAPH.LEFT, before=0, after=0):
    paragraph.alignment = alignment
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_before = Pt(before)
    paragraph.paragraph_format.space_after = Pt(after)
    paragraph.paragraph_format.widow_control = True


def set_cell_margins(cell, top=40, start=70, bottom=40, end=70):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for edge, value in (
        ("top", top),
        ("start", start),
        ("bottom", bottom),
        ("end", end),
    ):
        node = tc_mar.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_width(cell, width_cm):
    cell.width = Cm(width_cm)
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(round(width_cm / 2.54 * 1440)))
    tc_w.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths_cm, indent_dxa=0):
    total_dxa = sum(round(w / 2.54 * 1440) for w in widths_cm)
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.LEFT

    tbl_pr = table._tbl.tblPr
    layout = tbl_pr.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        tbl_pr.append(layout)
    layout.set(qn("w:type"), "fixed")

    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(total_dxa))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), str(indent_dxa))
    tbl_ind.set(qn("w:type"), "dxa")

    grid = table._tbl.tblGrid
    for node in list(grid):
        grid.remove(node)
    for width_cm in widths_cm:
        grid_col = OxmlElement("w:gridCol")
        grid_col.set(qn("w:w"), str(round(width_cm / 2.54 * 1440)))
        grid.append(grid_col)

    for row in table.rows:
        for index, cell in enumerate(row.cells):
            set_cell_width(cell, widths_cm[index])


def set_borderless(table):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.find(qn("w:tblBorders"))
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = borders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            borders.append(node)
        node.set(qn("w:val"), "nil")


def prevent_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = tr_pr.find(qn("w:cantSplit"))
    if cant_split is None:
        cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(cant_split)


def add_hyperlink(paragraph, text, url):
    part = paragraph.part
    relationship_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), relationship_id)
    run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    r_fonts = OxmlElement("w:rFonts")
    for key in ("ascii", "hAnsi", "eastAsia", "cs"):
        r_fonts.set(qn(f"w:{key}"), FONT)
    r_pr.append(r_fonts)
    size = OxmlElement("w:sz")
    size.set(qn("w:val"), "24")
    r_pr.append(size)
    size_cs = OxmlElement("w:szCs")
    size_cs.set(qn("w:val"), "24")
    r_pr.append(size_cs)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    r_pr.append(underline)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "000000")
    r_pr.append(color)
    run.append(r_pr)
    text_node = OxmlElement("w:t")
    text_node.text = text
    run.append(text_node)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def configure_document(doc):
    section = doc.sections[0]
    section.orientation = WD_ORIENT.PORTRAIT
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(4)
    section.top_margin = Cm(3)
    section.right_margin = Cm(3)
    section.bottom_margin = Cm(3)
    section.header_distance = Cm(1)
    section.footer_distance = Cm(1)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal._element.rPr.rFonts.set(qn("w:ascii"), FONT)
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal._element.rPr.rFonts.set(qn("w:cs"), FONT)
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.0
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.widow_control = True

    heading = doc.styles["Heading 1"]
    heading.font.name = FONT
    heading._element.rPr.rFonts.set(qn("w:ascii"), FONT)
    heading._element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
    heading._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    heading.font.size = Pt(12)
    heading.font.bold = True
    heading.font.color.rgb = None
    heading.paragraph_format.line_spacing = 1.0
    heading.paragraph_format.space_before = Pt(8)
    heading.paragraph_format.space_after = Pt(3)
    heading.paragraph_format.keep_with_next = True

    doc.core_properties.title = "Daftar Riwayat Hidup Dimas Tri Martono"
    doc.core_properties.subject = "Daftar Riwayat Hidup"
    doc.core_properties.author = "Dimas Tri Martono"
    doc.core_properties.keywords = (
        "daftar riwayat hidup; Dimas Tri Martono; IT Specialist; LinkedIn"
    )


def add_title(doc):
    paragraph = doc.add_paragraph()
    set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.CENTER, before=0, after=10)
    paragraph.paragraph_format.keep_with_next = True
    run = paragraph.add_run("DAFTAR RIWAYAT HIDUP")
    set_font(run, size=14, bold=True)


def add_profile_block(doc):
    entries = [
        ("Nama", "Dimas Tri Martono"),
        ("NPM", "06.2019.1.07146"),
        ("Program Studi", "S1 Teknik Informatika"),
        ("Profesi", "IT Specialist"),
        ("Lokasi", "Surabaya, Jawa Timur, Indonesia"),
        ("Email", "dimastm45@gmail.com"),
        ("LinkedIn", "linkedin.com/in/dimas-tri-martono-58a348211"),
        ("Jenis Kelamin", "Laki-laki"),
    ]
    table = doc.add_table(rows=len(entries), cols=3)
    set_table_geometry(table, [4.1, 3.2, 6.575], indent_dxa=70)
    set_borderless(table)

    photo_cell = table.cell(0, 0).merge(table.cell(len(entries) - 1, 0))
    photo_cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
    set_cell_margins(photo_cell, top=0, start=70, bottom=0, end=150)
    photo_paragraph = photo_cell.paragraphs[0]
    set_paragraph(photo_paragraph, WD_ALIGN_PARAGRAPH.LEFT)
    shape = photo_paragraph.add_run().add_picture(str(PHOTO), width=Cm(3.8))
    shape._inline.docPr.set("descr", "Foto Dimas Tri Martono")
    shape._inline.docPr.set("title", "Foto Dimas Tri Martono")

    for index, (label, value) in enumerate(entries):
        row = table.rows[index]
        prevent_row_split(row)
        label_cell = row.cells[1]
        value_cell = row.cells[2]
        for cell in (label_cell, value_cell):
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            set_cell_margins(cell)

        label_paragraph = label_cell.paragraphs[0]
        set_paragraph(label_paragraph)
        run = label_paragraph.add_run(f"{label} :")
        set_font(run, 12)

        value_paragraph = value_cell.paragraphs[0]
        set_paragraph(value_paragraph)
        if label == "Email":
            add_hyperlink(value_paragraph, value, f"mailto:{value}")
        elif label == "LinkedIn":
            add_hyperlink(value_paragraph, value, f"https://www.{value}/")
        else:
            run = value_paragraph.add_run(value)
            set_font(run, 12)


def add_section_heading(doc, text):
    paragraph = doc.add_paragraph(style="Heading 1")
    set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.LEFT, before=8, after=3)
    paragraph.paragraph_format.keep_with_next = True
    run = paragraph.add_run(text)
    set_font(run, 12, bold=True)
    return paragraph


def add_education(doc):
    add_section_heading(doc, "Jenjang Pendidikan :")
    rows = [
        (
            "S1 Teknik Informatika",
            "Institut Teknologi Adhi Tama Surabaya",
            "2019–Sekarang",
        ),
        (
            "Teknik Komputer dan Jaringan",
            "SMK Negeri 1 Surabaya",
            "",
        ),
    ]
    table = doc.add_table(rows=len(rows), cols=3)
    set_table_geometry(table, [4.9, 6.0, 2.975], indent_dxa=70)
    set_borderless(table)
    for row, values in zip(table.rows, rows):
        prevent_row_split(row)
        for index, (cell, value) in enumerate(zip(row.cells, values)):
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            set_cell_margins(cell, top=45, start=70, bottom=45, end=70)
            paragraph = cell.paragraphs[0]
            alignment = (
                WD_ALIGN_PARAGRAPH.CENTER if index == 2 else WD_ALIGN_PARAGRAPH.LEFT
            )
            set_paragraph(paragraph, alignment)
            run = paragraph.add_run(value)
            set_font(run, 12, bold=(index == 0))


def add_experience(doc):
    add_section_heading(doc, "Pengalaman :")
    rows = [
        (
            "IT Specialist",
            "PT. Catur Pilar Sejahtera",
            "Pemeliharaan hardware dan software; implementasi SAP Business One ERP; "
            "backup database; jaringan; serta sistem absensi BIOCloud.",
            "Juli 2018–Sekarang",
        ),
        (
            "IT Specialist",
            "DPD PDI Perjuangan Jawa Timur",
            "Manajemen jaringan dan perangkat keras.",
            "Mei–Juni 2018",
        ),
        (
            "Information Technology Intern",
            "Universitas Surabaya (UBAYA)",
            "Pemeliharaan TI, helpdesk akun mahasiswa, dukungan unit kerja, serta "
            "layanan cetak dan pindai perpustakaan.",
            "Juni–Juli 2017",
        ),
        (
            "IT Staff Assistant (Intern)",
            "SMK Negeri 1 Surabaya",
            "Troubleshooting jaringan, pemeliharaan perangkat, absensi fingerprint, "
            "dan pencatatan aset TI.",
            "April–Mei 2017",
        ),
    ]
    table = doc.add_table(rows=len(rows), cols=3)
    set_table_geometry(table, [3.75, 7.15, 2.975], indent_dxa=70)
    set_borderless(table)
    for row, (role, organization, description, period) in zip(table.rows, rows):
        prevent_row_split(row)
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            set_cell_margins(cell, top=55, start=70, bottom=55, end=70)

        role_paragraph = row.cells[0].paragraphs[0]
        set_paragraph(role_paragraph)
        role_run = role_paragraph.add_run(role)
        set_font(role_run, 12, bold=True)

        detail_paragraph = row.cells[1].paragraphs[0]
        set_paragraph(detail_paragraph)
        organization_run = detail_paragraph.add_run(organization)
        set_font(organization_run, 12, bold=True)
        detail_paragraph.add_run("\n")
        description_run = detail_paragraph.add_run(description)
        set_font(description_run, 12)

        period_paragraph = row.cells[2].paragraphs[0]
        set_paragraph(period_paragraph, WD_ALIGN_PARAGRAPH.CENTER)
        period_run = period_paragraph.add_run(period)
        set_font(period_run, 12)


def add_skills(doc):
    add_section_heading(doc, "Keterampilan Teknis :")
    paragraph = doc.add_paragraph()
    set_paragraph(paragraph, WD_ALIGN_PARAGRAPH.LEFT)
    paragraph.paragraph_format.keep_together = True
    run = paragraph.add_run(
        "Laravel, HTML5, PHP, MySQL, JavaScript, dan Cascading Style Sheets (CSS)."
    )
    set_font(run, 12)


def build():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ARTIFACT_ROOT.mkdir(parents=True, exist_ok=True)

    doc = Document()
    configure_document(doc)
    add_title(doc)
    add_profile_block(doc)
    add_education(doc)
    add_experience(doc)
    add_skills(doc)

    # Empty headers and footers for the requested one-page form.
    for section in doc.sections:
        for paragraph in section.header.paragraphs:
            paragraph.text = ""
        for paragraph in section.footer.paragraphs:
            paragraph.text = ""

    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build()
