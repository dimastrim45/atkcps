from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/2/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/2/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI KETERANGAN ACTIVITY DIAGRAM DAN KESIMPULAN FINAL.docx"
)

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
W = f"{{{NS['w']}}}"


USER_DESCRIPTION = [
    ("Tahapan pemrosesan data ", False),
    ("user", True),
    (
        " yang dijalankan oleh administrator digambarkan secara rinci dalam ",
        False,
    ),
    ("activity diagram", True),
    (
        ". Proses dimulai ketika administrator membuka menu pengguna dan "
        "sistem menampilkan daftar user yang tersimpan. Administrator dapat "
        "memilih penambahan, perubahan, atau penghapusan data. Pada proses "
        "tambah dan ubah, sistem menampilkan formulir, memvalidasi kelengkapan "
        "data, lalu menyimpan perubahan apabila isian valid; jika tidak, pesan "
        "kegagalan ditampilkan untuk diperbaiki. Pada proses hapus, sistem "
        "memeriksa keterkaitan user dengan transaksi agar integritas data tetap "
        "terjaga. Setelah proses selesai, sistem menampilkan kembali data user "
        "terbaru sebagaimana ditunjukkan pada Gambar 3.4.",
        False,
    ),
]

PLANT_DESCRIPTION = [
    ("Activity diagram", True),
    (
        " Kelola Data Plant menggambarkan alur administrator dalam mengelola "
        "data lokasi operasional. Proses dimulai ketika menu ",
        False,
    ),
    ("plant", True),
    (
        " dibuka dan sistem menampilkan daftar plant. Administrator dapat "
        "menambah, mengubah, atau menghapus data melalui formulir yang "
        "disediakan. Sistem memvalidasi isian sebelum menyimpan; data valid "
        "menghasilkan notifikasi berhasil, sedangkan data tidak valid "
        "menampilkan pesan gagal agar dapat diperbaiki. Pada penghapusan, "
        "sistem memeriksa keterkaitan plant dengan data lain untuk mencegah "
        "hilangnya referensi transaksi. Setelah setiap proses, daftar plant "
        "ditampilkan kembali sebagaimana ditunjukkan pada Gambar 3.5.",
        False,
    ),
]

CONCLUSIONS = [
    [
        (
            "1. Aplikasi monitoring ATK berbasis web pada PT Catur Pilar "
            "Sejahtera berhasil dirancang dan dibangun untuk mencatat "
            "permintaan, persetujuan, barang masuk, distribusi atau barang "
            "keluar, serta ketersediaan stok secara efektif dan terstruktur. "
            "Pengujian ",
            False,
        ),
        ("black box", True),
        (
            " menunjukkan bahwa seluruh fungsi inti, meliputi autentikasi, "
            "pengelolaan akun dan master data, serta transaksi persediaan, "
            "berjalan sesuai hasil yang diharapkan.",
            False,
        ),
    ],
    [
        (
            "2. Model ",
            False,
        ),
        ("prototype", True),
        (
            " berhasil diterapkan melalui tahapan identifikasi kebutuhan, "
            "perancangan, pembuatan purwarupa, evaluasi pengguna, perbaikan, "
            "implementasi, dan pengujian. Pelibatan pengguna dalam proses "
            "evaluasi menghasilkan sistem yang relevan dengan kebutuhan, "
            "ditunjukkan oleh skor ",
            False,
        ),
        ("System Usability Scale", True),
        (
            " (SUS) rata-rata sebesar 87,5 yang termasuk kategori A atau "
            "Sangat Bagus.",
            False,
        ),
    ],
    [
        (
            "3. Sistem dapat digunakan oleh HR Admin dan karyawan untuk "
            "menunjang proses operasional yang efisien, akurat, serta "
            "terarsip. Karyawan dapat melihat jumlah stok sebelum mengajukan "
            "permintaan, sedangkan HR Admin dapat segera mengetahui item dan "
            "jumlah yang diminta secara digital setelah pengajuan tersimpan. "
            "Riwayat transaksi dan laporan tersedia sebagai dokumentasi, "
            "sementara pengujian ISO 9126-3 menghasilkan nilai rata-rata 91% "
            "untuk ",
            False,
        ),
        ("functionality", True),
        (", 90% untuk ", False),
        ("usability", True),
        (", dan 90,5% untuk ", False),
        ("efficiency", True),
        (".", False),
    ],
]


def paragraph_text(paragraph):
    return "".join(paragraph.xpath(".//w:t/text()", namespaces=NS)).strip()


def replace_paragraph(paragraph, segments):
    for child in list(paragraph):
        if child.tag != f"{W}pPr":
            paragraph.remove(child)

    for text, italic in segments:
        run = etree.SubElement(paragraph, f"{W}r")
        if italic:
            rpr = etree.SubElement(run, f"{W}rPr")
            etree.SubElement(rpr, f"{W}i")
            etree.SubElement(rpr, f"{W}iCs")
        text_element = etree.SubElement(run, f"{W}t")
        if text.startswith(" ") or text.endswith(" "):
            text_element.set(
                "{http://www.w3.org/XML/1998/namespace}space",
                "preserve",
            )
        text_element.text = text


def find_unique_body_paragraph(root, exact_text):
    matches = [
        paragraph
        for paragraph in root.xpath(".//w:body/w:p", namespaces=NS)
        if paragraph_text(paragraph) == exact_text
    ]
    if len(matches) != 1:
        raise RuntimeError(
            f"Paragraf '{exact_text}' harus ditemukan tepat satu kali."
        )
    return matches[0]


def update_activity_descriptions(root):
    user_paragraph = find_unique_body_paragraph(
        root,
        "Tahapan pemrosesan data user yang dieksekusi oleh pihak administrator "
        "digambarkan secara mendalam dalam activity diagram. Visualisasi proses "
        "ini dapat ditinjau pada Gambar 3.4.",
    )
    plant_paragraph = find_unique_body_paragraph(
        root,
        "Tahapan pemrosesan data plant yang dieksekusi oleh pihak administrator "
        "digambarkan secara rinci dalam activity diagram. Visualisasi proses ini "
        "dapat ditinjau pada Gambar 3.5.",
    )
    replace_paragraph(user_paragraph, USER_DESCRIPTION)
    replace_paragraph(plant_paragraph, PLANT_DESCRIPTION)
    return 2


def update_conclusions(root):
    heading = find_unique_body_paragraph(root, "5.1 Kesimpulan")
    next_heading = find_unique_body_paragraph(root, "5.2 Saran")
    parent = heading.getparent()
    heading_index = parent.index(heading)
    next_heading_index = parent.index(next_heading)

    numbered = []
    for paragraph in list(parent)[heading_index + 1 : next_heading_index]:
        text = paragraph_text(paragraph)
        if text[:3] in {"1. ", "2. ", "3. ", "4. ", "5. "}:
            numbered.append(paragraph)

    if len(numbered) != 5:
        raise RuntimeError(
            "Bagian kesimpulan sumber harus memiliki lima poin sebelum revisi."
        )

    for paragraph, segments in zip(numbered[:3], CONCLUSIONS):
        replace_paragraph(paragraph, segments)

    for paragraph in numbered[3:]:
        parent.remove(paragraph)

    return len(CONCLUSIONS)


def main():
    with ZipFile(SOURCE, "r") as source_zip:
        root = etree.fromstring(source_zip.read("word/document.xml"))
        activity_updated = update_activity_descriptions(root)
        conclusion_count = update_conclusions(root)

        updated_xml = etree.tostring(
            root,
            xml_declaration=True,
            encoding="UTF-8",
            standalone=True,
        )

        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(OUTPUT, "w", compression=ZIP_DEFLATED) as output_zip:
            for entry in source_zip.infolist():
                data = (
                    updated_xml
                    if entry.filename == "word/document.xml"
                    else source_zip.read(entry.filename)
                )
                output_zip.writestr(entry, data)

    with ZipFile(OUTPUT, "r") as verify_zip:
        if verify_zip.testzip() is not None:
            raise RuntimeError("Paket DOCX hasil revisi tidak valid.")
        check_root = etree.fromstring(verify_zip.read("word/document.xml"))
        conclusion_heading = find_unique_body_paragraph(
            check_root,
            "5.1 Kesimpulan",
        )
        suggestion_heading = find_unique_body_paragraph(check_root, "5.2 Saran")
        parent = conclusion_heading.getparent()
        start = parent.index(conclusion_heading)
        end = parent.index(suggestion_heading)
        points = [
            paragraph_text(paragraph)
            for paragraph in list(parent)[start + 1 : end]
            if paragraph_text(paragraph)[:3] in {"1. ", "2. ", "3. "}
        ]
        if len(points) != 3:
            raise RuntimeError(
                "Jumlah poin kesimpulan hasil revisi tidak sama dengan tiga tujuan."
            )

    print(OUTPUT)
    print(f"Keterangan activity diagram diperbarui: {activity_updated}")
    print(f"Jumlah poin kesimpulan: {conclusion_count}")


if __name__ == "__main__":
    main()
