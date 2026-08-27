from copy import deepcopy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from lxml import etree


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI PENJELASAN CLASS DIAGRAM DAN SUS.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI PENGKODEAN SISTEM.docx"
)

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_NS = "http://www.w3.org/XML/1998/namespace"
NS = {"w": W_NS}
W = f"{{{W_NS}}}"

TARGET_PREFIX = (
    "Pengkodean sistem merupakan tahap menerjemahkan rancangan proses dan antarmuka"
)

ADDITIONAL_PARAGRAPHS = [
    (
        "Struktur pengkodean aplikasi mengikuti pola Model-View-Controller (MVC) "
        "yang digunakan oleh Laravel. Model menangani representasi data dan "
        "interaksi dengan basis data melalui Eloquent ORM, Controller menerima "
        "permintaan, menjalankan validasi, serta mengatur logika proses, sedangkan "
        "View berbasis Blade menyajikan antarmuka kepada pengguna. Pemisahan "
        "tanggung jawab tersebut membuat kode lebih terstruktur karena perubahan "
        "tampilan dapat dilakukan tanpa mengubah pengolahan data, sementara "
        "pengembangan fungsi baru dapat ditempatkan pada komponen yang sesuai."
    ),
    (
        "Pada proses autentikasi, form login mengirimkan alamat surel dan kata "
        "sandi melalui metode POST menuju route login. Direktif @csrf menambahkan "
        "token keamanan untuk mencegah permintaan lintas situs, sedangkan atribut "
        "required dan blok @error membantu memastikan data wajib diisi serta "
        "menampilkan pesan kesalahan. Setelah kredensial diverifikasi, Laravel "
        "membentuk sesi pengguna dan mengarahkan pengguna ke halaman yang sesuai "
        "dengan hak aksesnya."
    ),
]


def paragraph_text(paragraph):
    return "".join(paragraph.xpath(".//w:t/text()", namespaces=NS)).strip()


def make_paragraph(text, source_paragraph):
    paragraph = etree.Element(W + "p", nsmap=source_paragraph.nsmap)
    paragraph_properties = source_paragraph.find(W + "pPr")
    if paragraph_properties is not None:
        paragraph.append(deepcopy(paragraph_properties))

    run = etree.SubElement(paragraph, W + "r")
    run_properties = source_paragraph.xpath("./w:r[w:t][1]/w:rPr", namespaces=NS)
    if run_properties:
        run.append(deepcopy(run_properties[0]))

    text_element = etree.SubElement(run, W + "t")
    text_element.set(f"{{{XML_NS}}}space", "preserve")
    text_element.text = text
    return paragraph


def clone_zip_info(info):
    cloned = ZipInfo(info.filename, info.date_time)
    cloned.compress_type = info.compress_type
    cloned.comment = info.comment
    cloned.extra = info.extra
    cloned.internal_attr = info.internal_attr
    cloned.external_attr = info.external_attr
    cloned.create_system = info.create_system
    cloned.flag_bits = info.flag_bits
    return cloned


with ZipFile(SOURCE, "r") as source_zip:
    document_xml = source_zip.read("word/document.xml")
    root = etree.fromstring(document_xml)
    paragraphs = root.xpath(".//w:body/w:p", namespaces=NS)
    targets = [
        paragraph
        for paragraph in paragraphs
        if paragraph_text(paragraph).startswith(TARGET_PREFIX)
    ]
    if len(targets) != 1:
        raise RuntimeError(f"Expected one target paragraph, found {len(targets)}")

    target = targets[0]
    parent = target.getparent()
    insert_at = parent.index(target) + 1
    for offset, text in enumerate(ADDITIONAL_PARAGRAPHS):
        parent.insert(insert_at + offset, make_paragraph(text, target))

    revised_xml = etree.tostring(
        root,
        encoding="UTF-8",
        xml_declaration=True,
        standalone=True,
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUTPUT, "w", compression=ZIP_DEFLATED) as output_zip:
        for info in source_zip.infolist():
            data = (
                revised_xml
                if info.filename == "word/document.xml"
                else source_zip.read(info.filename)
            )
            output_zip.writestr(clone_zip_info(info), data)

OUTPUT.chmod(0o644)
print(OUTPUT)
