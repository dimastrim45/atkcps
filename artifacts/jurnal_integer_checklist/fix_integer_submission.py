from pathlib import Path
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Jurnal Integer/1/"
    "JURNAL INTEGER DIMAS TRI MARTONO.docx"
)
NAMED_OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Jurnal Integer/1/"
    "JURNAL INTEGER DIMAS TRI MARTONO - REVISI SESUAI PEDOMAN.docx"
)
BLIND_TEMP = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/"
    "jurnal_integer_checklist/JURNAL INTEGER - BLIND REVIEW PRE SCRUB.docx"
)


def force_tnr(run, size_pt: float, *, italic=None, bold=None, underline=None):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size_pt)
    if italic is not None:
        run.italic = italic
    if bold is not None:
        run.bold = bold
    if underline is not None:
        run.underline = underline
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        rfonts.set(qn(f"w:{attr}"), "Times New Roman")


def add_text(paragraph, text, *, italic=False):
    run = paragraph.add_run(text)
    force_tnr(run, 11, italic=italic)
    return run


def add_hyperlink(paragraph, display_text: str, url: str):
    rel_id = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)

    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), rel_id)

    run = OxmlElement("w:r")
    run_properties = OxmlElement("w:rPr")

    fonts = OxmlElement("w:rFonts")
    for attr in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(qn(f"w:{attr}"), "Times New Roman")
    run_properties.append(fonts)

    size = OxmlElement("w:sz")
    size.set(qn("w:val"), "22")
    run_properties.append(size)
    size_cs = OxmlElement("w:szCs")
    size_cs.set(qn("w:val"), "22")
    run_properties.append(size_cs)

    color = OxmlElement("w:color")
    color.set(qn("w:val"), "000000")
    run_properties.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    run_properties.append(underline)
    run.append(run_properties)

    text = OxmlElement("w:t")
    text.text = display_text
    run.append(text)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def rewrite_reference(paragraph, segments, url_display, url_target):
    paragraph.clear()
    paragraph.style = "Journal Reference"
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.line_spacing = 1.0
    for text, italic in segments:
        add_text(paragraph, text, italic=italic)
    add_text(paragraph, " Tersedia pada: ")
    add_hyperlink(paragraph, url_display, url_target)


REFERENCES = [
    (
        [
            ("[1]. Hidayat, M. K., 2019. Rancang bangun sistem informasi persediaan obat pada Puskesmas Babelan I Kabupaten Bekasi. ", False),
            ("J I M P - Jurnal Informatika Merdeka Pasuruan", True),
            (", 4(1): 8-17.", False),
        ],
        "https://doi.org/10.37438/jimp.v4i1.193",
        "https://doi.org/10.37438/jimp.v4i1.193",
    ),
    (
        [
            ("[2]. Monalisa, S., Putra, E. D. P., dan Kurnia, F., 2018. Rancang bangun sistem informasi inventory obat pada Rumah Sakit Jiwa Tampan berbasis web. ", False),
            ("Query: Journal of Information Systems", True),
            (", 2(2): 58-65.", False),
        ],
        "https://doi.org/10.58836/query.v2i2.2610",
        "https://doi.org/10.58836/query.v2i2.2610",
    ),
    (
        [
            ("[3]. Fitriyana dan Sucipto, A., 2020. Sistem informasi penjualan oleh sales marketing pada PT Erlangga Mahameru. ", False),
            ("Jurnal Teknologi dan Sistem Informasi", True),
            (", 1(1): 105-110.", False),
        ],
        "https://doi.org/10.33365/jtsi.v1i1.239",
        "https://doi.org/10.33365/jtsi.v1i1.239",
    ),
    (
        [
            ("[4]. Sinaga, G. R. U. dan Samsudin, 2021. Implementasi framework Laravel dalam sistem reservasi pada Restoran Cindelaras Kota Medan. ", False),
            ("Jurnal Janitra Informatika dan Sistem Informasi", True),
            (", 1(2): 73-84.", False),
        ],
        "https://doi.org/10.25008/janitra.v1i2.131",
        "https://doi.org/10.25008/janitra.v1i2.131",
    ),
    (
        [
            ("[5]. Amrillah, A. F., Zahroh, Z. A., dan Pamungkas, M. G. W. E. N., 2016. Analisis metode economic order quantity (EOQ) sebagai dasar pengendalian persediaan bahan baku pembantu (studi pada PG. Ngadirejo Kediri - PT. Perkebunan Nusantara X). ", False),
            ("Jurnal Administrasi Bisnis", True),
            (", 33(1): 35-42.", False),
        ],
        "https://download.garuda.kemdikbud.go.id/article.php?article=405232",
        "https://download.garuda.kemdikbud.go.id/article.php?article=405232&title=ANALISIS+METODE+ECONOMIC+ORDER+QUANTITY+EOQ+SEBAGAI+DASAR+PENGENDALIAN+PERSEDIAAN+BAHAN+BAKU+PEMBANTU+Studi+Pada+PG+Ngadirejo+Kediri+-+PT+Perkebunan+Nusantara+X&val=6468",
    ),
    (
        [
            ("[6]. Azzahra, A. A., 2022. ", False),
            ("Sistem prediksi pengadaan stok barang dengan metode single exponential smoothing (studi kasus Toko Rama Collection)", True),
            (". Skripsi. Magelang: Universitas Muhammadiyah Magelang.", False),
        ],
        "https://repositori.unimma.ac.id/3742/",
        "https://repositori.unimma.ac.id/3742/",
    ),
    (
        [
            ("[7]. Cahyanti, F. L. D., Sarasati, F., Widiastuti, W., dan Firasari, E., 2021. Perancangan e-commerce sebagai media pemasaran kerajinan bambu. ", False),
            ("Edumatic: Jurnal Pendidikan Informatika", True),
            (", 5(1): 70-79.", False),
        ],
        "https://doi.org/10.29408/edumatic.v5i1.3275",
        "https://doi.org/10.29408/edumatic.v5i1.3275",
    ),
    (
        [
            ("[8]. Sagala, J. R., 2018. Model rapid application development (RAD) dalam pengembangan sistem informasi penjadwalan belajar mengajar. ", False),
            ("Jurnal Mantik Penusa", True),
            (", 2(1): 87-90.", False),
        ],
        "https://e-jurnal.pelitanusantara.ac.id/index.php/mantik/article/view/454",
        "https://e-jurnal.pelitanusantara.ac.id/index.php/mantik/article/view/454",
    ),
    (
        [
            ("[9]. Brooke, J., 1996. SUS: A 'quick and dirty' usability scale. Dalam P. W. Jordan, B. Thomas, B. A. Weerdmeester, dan A. L. McClelland (Ed.), ", False),
            ("Usability Evaluation in Industry", True),
            (" (hlm. 189-194). London: Taylor & Francis.", False),
        ],
        "https://doi.org/10.1201/9781498710411-35",
        "https://doi.org/10.1201/9781498710411-35",
    ),
    (
        [
            ("[10]. ISO/IEC, 2003. ", False),
            ("Software Engineering - Product Quality - Part 3: Internal Metrics", True),
            (". ISO/IEC TR 9126-3:2003.", False),
        ],
        "https://www.iso.org/standard/22891.html",
        "https://www.iso.org/standard/22891.html",
    ),
]


def remove_paragraph(paragraph):
    element = paragraph._element
    element.getparent().remove(element)


doc = Document(SOURCE)

# INTEGER author guidelines: English and Indonesian abstracts/keywords are 10 pt.
for style_name in ("Abstract EN", "Abstract ID"):
    doc.styles[style_name].font.name = "Times New Roman"
    doc.styles[style_name].font.size = Pt(10)
for paragraph in doc.paragraphs:
    if paragraph.style.name in ("Abstract EN", "Abstract ID"):
        paragraph.paragraph_format.line_spacing = 1.0
        for run in paragraph.runs:
            force_tnr(run, 10)

# Convert the bibliography to the journal's numbered/Vancouver presentation and
# provide active URLs for every reference where a stable URL is available.
reference_paragraphs = [
    paragraph
    for paragraph in doc.paragraphs
    if re.match(r"^\[\d+\]", paragraph.text.strip())
]
if len(reference_paragraphs) != len(REFERENCES):
    raise RuntimeError(
        f"Expected {len(REFERENCES)} references, found {len(reference_paragraphs)}."
    )
for paragraph, (segments, display, target) in zip(reference_paragraphs, REFERENCES):
    rewrite_reference(paragraph, segments, display, target)

# A modest reduction of Figure 1 allows it and its caption to remain with the
# preceding method discussion instead of leaving a large blank lower half-page.
figure_1 = doc.inline_shapes[0]
figure_1_ratio = figure_1.height / figure_1.width
figure_1.width = Inches(3.75)
figure_1.height = int(figure_1.width * figure_1_ratio)

# Figure 3 source is 1280 px wide. At 4.25 inches it exceeds 300 effective dpi
# while retaining the original aspect ratio and remaining centered/inline.
if len(doc.inline_shapes) < 3:
    raise RuntimeError("Figure 3 was not found.")
figure_3 = doc.inline_shapes[2]
aspect_ratio = figure_3.height / figure_3.width
figure_3.width = Inches(4.25)
figure_3.height = int(figure_3.width * aspect_ratio)

# Keep named-submission metadata consistent with the visible author block.
doc.core_properties.author = (
    "Dimas Tri Martono; Eko Setyo Murdoyo; Rahmi Rizkiana Putri"
)
doc.core_properties.last_modified_by = "Dimas Tri Martono"
doc.save(NAMED_OUTPUT)

# Produce a separate manuscript for double/blind review. Author identity is
# removed from page 1 and from the running header while the page-number field is
# preserved.
blind = Document(NAMED_OUTPUT)
identity_markers = (
    "Dimas Tri Martono",
    "Program Studi Teknik Informatika",
    "Institut Teknologi Adhi Tama Surabaya",
    "Jl. Arief Rachman Hakim",
    "Email:",
)
for paragraph in list(blind.paragraphs):
    paragraph_text = paragraph.text.strip()
    if any(marker in paragraph_text for marker in identity_markers):
        remove_paragraph(paragraph)

for section in blind.sections:
    for paragraph in section.header.paragraphs:
        for run in paragraph.runs:
            if "Martono, " in run.text:
                run.text = run.text.replace("Martono, ", "", 1)

blind.core_properties.author = ""
blind.core_properties.last_modified_by = ""
blind.core_properties.comments = ""
blind.save(BLIND_TEMP)

print(NAMED_OUTPUT)
print(BLIND_TEMP)
