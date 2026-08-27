from copy import deepcopy
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI PENOMORAN DAN BAB FINAL.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI PENJELASAN "
    "CLASS DIAGRAM DAN SUS.docx"
)

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
XML_NS = "http://www.w3.org/XML/1998/namespace"
NS = {"w": W_NS}


def w_tag(local_name: str) -> str:
    return f"{{{W_NS}}}{local_name}"


def paragraph_text(paragraph) -> str:
    return "".join(paragraph.xpath(".//w:t/text()", namespaces=NS)).strip()


def first_text_run_properties(paragraph):
    for run in paragraph.xpath("./w:r[w:t]", namespaces=NS):
        properties = run.find("w:rPr", namespaces=NS)
        if properties is not None:
            return deepcopy(properties)
    return None


def build_paragraph(text: str, paragraph_prototype, run_prototype):
    paragraph = etree.Element(w_tag("p"))
    p_properties = paragraph_prototype.find("w:pPr", namespaces=NS)
    if p_properties is not None:
        paragraph.append(deepcopy(p_properties))

    run = etree.SubElement(paragraph, w_tag("r"))
    if run_prototype is not None:
        run.append(deepcopy(run_prototype))
    text_element = etree.SubElement(run, w_tag("t"))
    if text.startswith(" ") or text.endswith(" "):
        text_element.set(f"{{{XML_NS}}}space", "preserve")
    text_element.text = text
    return paragraph


def find_paragraph(paragraphs, starts_with: str):
    matches = [p for p in paragraphs if paragraph_text(p).startswith(starts_with)]
    if len(matches) != 1:
        raise RuntimeError(
            f"Expected exactly one paragraph starting with {starts_with!r}, "
            f"found {len(matches)}"
        )
    return matches[0]


def insert_after(target, new_paragraphs):
    parent = target.getparent()
    index = parent.index(target) + 1
    for paragraph in new_paragraphs:
        parent.insert(index, paragraph)
        index += 1


with ZipFile(SOURCE, "r") as source_zip:
    document_xml = source_zip.read("word/document.xml")
    root = etree.fromstring(document_xml)
    body_paragraphs = root.xpath(".//w:body/w:p", namespaces=NS)

    class_one = find_paragraph(
        body_paragraphs,
        "Gambar 3.17 menunjukkan struktur kelas master dan pembagian hak akses",
    )
    class_two = find_paragraph(
        body_paragraphs,
        "Gambar 3.18 menggambarkan hubungan kelas pada transaksi inventori",
    )
    sus_intro = find_paragraph(
        body_paragraphs,
        "Perhitungan skor System Usability Scale (SUS) dilakukan berdasarkan",
    )
    sus_last_definition = find_paragraph(body_paragraphs, "= Jumlah responden")

    class_one_ppr = class_one
    class_one_rpr = first_text_run_properties(class_one)
    class_two_ppr = class_two
    class_two_rpr = first_text_run_properties(class_two)
    sus_ppr = sus_intro
    sus_rpr = first_text_run_properties(sus_intro)

    insert_after(
        class_one,
        [
            build_paragraph(
                "Relasi antara ItemGroup dan Item menjaga konsistensi master barang "
                "karena setiap Item mengacu pada kelompok tertentu melalui "
                "itemgroup_id. Atribut name, uom, price, qty, min_qty, dan status "
                "menyimpan identitas, satuan, nilai, jumlah stok, batas minimum, "
                "serta kondisi aktif barang. MovingAverage mencatat kuantitas masuk "
                "dan keluar, nomor dokumen, tanggal transaksi, dan saldo akhir "
                "sehingga perubahan stok dapat ditelusuri berdasarkan item dan "
                "dokumen sumber. Pada sisi hak akses, User menjadi kelas induk bagi "
                "Administrator, Manager, HR Admin, dan Staff. Setiap turunan "
                "mewarisi identitas pengguna, tetapi hanya menyediakan operasi "
                "sesuai tanggung jawabnya. Hubungan User dengan Plant juga "
                "membatasi konteks data berdasarkan lokasi kerja pengguna.",
                class_one_ppr,
                class_one_rpr,
            ),
        ],
    )

    insert_after(
        class_two,
        [
            build_paragraph(
                "Alur transaksi dimulai ketika kelas BarangMasuk mencatat "
                "penerimaan barang dan menambah ketersediaan pada Item. Kelas "
                "Permintaan merekam barang, jumlah, pemohon, tanggal kebutuhan, "
                "status, dan keterangan pengajuan. Setelah permintaan disetujui, "
                "kelas Pengeluaran menggunakan permintaan_id sebagai referensi "
                "agar barang yang dikeluarkan dapat ditelusuri hingga dokumen "
                "permintaan asal dan stok Item dapat dikurangi secara terkontrol. "
                "Kelas Selisih digunakan untuk mencatat koreksi ketika jumlah stok "
                "sistem berbeda dengan hasil pemeriksaan fisik.",
                class_two_ppr,
                class_two_rpr,
            )
        ],
    )

    sus_explanations = [
            build_paragraph(
                "Penghitungan skor SUS dilakukan pada setiap responden melalui "
                "tahap konversi jawaban. Untuk butir bernomor ganjil yang bersifat "
                "positif, skor kontribusi diperoleh dengan mengurangi nilai jawaban "
                "sebesar satu (nilai jawaban - 1). Untuk butir bernomor genap yang "
                "bersifat negatif, skor kontribusi diperoleh dengan mengurangkan "
                "nilai jawaban dari lima (5 - nilai jawaban). Dengan aturan "
                "tersebut, setiap butir memiliki skor kontribusi antara 0 sampai 4.",
                sus_ppr,
                sus_rpr,
            ),
            build_paragraph(
                "Seluruh skor kontribusi dari sepuluh butir kemudian dijumlahkan. "
                "Jumlah tersebut dikalikan 2,5 sehingga diperoleh skor SUS individu "
                "pada rentang 0 sampai 100. Sebagai contoh, apabila total skor "
                "kontribusi seorang responden adalah 36, skor SUS responden tersebut "
                "adalah 36 x 2,5 = 90. Skor ini bukan persentase keberhasilan, "
                "melainkan indeks kebergunaan yang digunakan untuk membandingkan "
                "tingkat penerimaan dan kemudahan penggunaan sistem.",
                sus_ppr,
                sus_rpr,
            ),
            build_paragraph(
                "Setelah skor masing-masing responden diperoleh, skor rata-rata "
                "dihitung menggunakan Persamaan 2.1, yaitu jumlah seluruh skor SUS "
                "(jumlah x) dibagi jumlah responden (n). Nilai rata-rata selanjutnya "
                "dicocokkan dengan kriteria pada Tabel 2.4. Semakin tinggi skor yang "
                "diperoleh, semakin baik persepsi pengguna terhadap kemudahan "
                "mempelajari, mengoperasikan, dan menggunakan kembali sistem. "
                "Prosedur ini memastikan bahwa tanggapan positif dan negatif diolah "
                "secara seimbang sebelum menghasilkan nilai akhir.",
                sus_ppr,
                sus_rpr,
            ),
        ]
    insert_after(sus_last_definition, sus_explanations)

    # The source ends the portrait SUS section on the final definition
    # paragraph. Move that section break to the last new explanation so the
    # inserted prose fills the intended portrait page instead of beginning in
    # the following landscape section.
    definition_ppr = sus_last_definition.find("w:pPr", namespaces=NS)
    section_properties = (
        definition_ppr.find("w:sectPr", namespaces=NS)
        if definition_ppr is not None
        else None
    )
    if section_properties is None:
        raise RuntimeError("Expected a section break after the SUS definitions")
    definition_ppr.remove(section_properties)
    last_sus_ppr = sus_explanations[-1].find("w:pPr", namespaces=NS)
    if last_sus_ppr is None:
        last_sus_ppr = etree.Element(w_tag("pPr"))
        sus_explanations[-1].insert(0, last_sus_ppr)
    last_sus_ppr.append(section_properties)

    updated_document_xml = etree.tostring(
        root, xml_declaration=True, encoding="UTF-8", standalone="yes"
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        prefix="skripsi_class_sus_", suffix=".docx", delete=False, dir=OUTPUT.parent
    ) as temporary_file:
        temporary_path = Path(temporary_file.name)

    try:
        with ZipFile(temporary_path, "w", compression=ZIP_DEFLATED) as output_zip:
            for item in source_zip.infolist():
                data = (
                    updated_document_xml
                    if item.filename == "word/document.xml"
                    else source_zip.read(item.filename)
                )
                output_zip.writestr(item, data)
        temporary_path.replace(OUTPUT)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()

print(f"Created: {OUTPUT}")
