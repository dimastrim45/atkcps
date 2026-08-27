from copy import deepcopy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI CLASS DIAGRAM FINAL.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI DIAGRAM DAN KETERANGAN FINAL.docx"
)
DIAGRAM_DIR = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi/"
    "class_diagram_revised"
)

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
}
W = f"{{{NS['w']}}}"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


REPLACEMENTS = {
    (
        "Tata kelola impor data barang yang melibatkan pemangku akses seperti "
        "administrator, manager, dan HR Admin digambarkan secara terstruktur "
        "dalam activity diagram. Rincian alur tersebut dapat ditinjau pada "
        "Gambar 3.7."
    ): [
        (
            "Tata kelola impor data barang yang melibatkan Administrator, ",
            False,
        ),
        ("Manager", True),
        (", dan ", False),
        ("HR Admin", True),
        (" digambarkan secara terstruktur dalam ", False),
        ("activity diagram", True),
        (
            ". Proses dimulai ketika pengguna membuka menu item master dan "
            "memilih fungsi ",
            False,
        ),
        ("import", True),
        (
            ". Sistem menampilkan form pemilihan berkas, kemudian pengguna "
            "menentukan dokumen sumber yang akan diproses. Sistem memeriksa "
            "keberadaan serta kesesuaian data pada berkas. Apabila validasi "
            "berhasil, data item disimpan dan daftar item master ditampilkan "
            "kembali. Data yang tidak sesuai menghasilkan pesan kesalahan agar "
            "dapat diperbaiki sebelum proses impor diulang. Rincian alur "
            "tersebut dapat ditinjau pada Gambar 3.7.",
            False,
        ),
    ],
    (
        "Tata kelola pengelompokan item barang yang melibatkan pemangku akses "
        "seperti administrator dan Manager digambarkan secara terstruktur "
        "dalam activity diagram. Rincian alur tersebut dapat ditinjau pada "
        "Gambar 3.8."
    ): [
        (
            "Tata kelola pengelompokan item barang yang melibatkan "
            "Administrator dan ",
            False,
        ),
        ("Manager", True),
        (" digambarkan secara terstruktur dalam ", False),
        ("activity diagram", True),
        (
            ". Pengguna membuka item master, memilih penambahan atau perubahan "
            "item group, kemudian sistem menampilkan form yang sesuai. Data yang "
            "dimasukkan diperiksa sebelum disimpan. Apabila data valid, sistem "
            "menampilkan pesan berhasil dan memperbarui daftar kelompok item. "
            "Jika data belum lengkap atau tidak sesuai, sistem menampilkan pesan "
            "gagal sehingga pengguna dapat melakukan koreksi. Pada proses "
            "penghapusan, sistem memeriksa keterkaitan item dengan kelompok "
            "tersebut sebelum daftar data group ditampilkan kembali. Rincian "
            "alur tersebut dapat ditinjau pada Gambar 3.8.",
            False,
        ),
    ],
    (
        "Diagram aktivitas ini memfasilitasi alur pemrosesan data barang keluar "
        "yang dijalankan oleh administrator sistem. Gambaran alur operasional "
        "tersebut termuat dalam Gambar 3.11."
    ): [
        (
            "Diagram aktivitas ini memfasilitasi alur pemrosesan data barang "
            "keluar yang dijalankan oleh Administrator. Proses dimulai dengan "
            "membuka halaman barang keluar dan memilih penambahan transaksi. "
            "Sistem meminta nomor permintaan sebagai referensi, memvalidasi "
            "dokumen, serta memastikan kuantitas tidak bernilai negatif dan "
            "tidak melebihi jumlah yang disetujui. Setelah data valid, pengguna "
            "melengkapi rincian barang keluar dan sistem memperbarui catatan "
            "transaksi beserta stok item. Apabila proses dibatalkan atau data "
            "tidak memenuhi ketentuan, sistem mengembalikan pengguna ke daftar "
            "tanpa membentuk transaksi baru. Gambaran alur operasional tersebut "
            "termuat dalam Gambar 3.11.",
            False,
        ),
    ],
    (
        "Tata kelola pendataan stock opname dan penyelarasan perbedaan jumlah "
        "barang oleh pihak administrator digambarkan secara terstruktur dalam "
        "activity diagram. Rincian alur tersebut dapat ditinjau pada Gambar 3.12."
    ): [
        ("Tata kelola pendataan ", False),
        ("stock opname", True),
        (
            " dan penyelarasan perbedaan jumlah barang oleh Administrator "
            "digambarkan secara terstruktur dalam ",
            False,
        ),
        ("activity diagram", True),
        (
            ". Pengguna membuka halaman selisih stok, memilih penambahan "
            "dokumen, lalu sistem menampilkan form pencatatan. Data jumlah fisik "
            "dan jumlah sistem dibandingkan untuk memperoleh nilai selisih "
            "beserta keterangannya. Sistem memvalidasi kelengkapan data sebelum "
            "penyimpanan. Apabila data valid, pesan berhasil ditampilkan dan "
            "daftar selisih stok diperbarui. Kegagalan validasi menghasilkan "
            "pesan kesalahan agar pengguna dapat memperbaiki isian. Pilihan "
            "cancel mengembalikan pengguna ke daftar tanpa mengubah data "
            "persediaan. Rincian alur tersebut dapat ditinjau pada Gambar 3.12.",
            False,
        ),
    ],
    (
        "Rangkaian alur kerja operasional bagi administrator, Manager, HR Admin, "
        "serta Staff dalam mengolah masukan (feedback) dipetakan melalui "
        "activity diagram kelola data feedback. Visualisasi tahapan proses ini "
        "disajikan pada Gambar 3.13."
    ): [
        ("Rangkaian alur kerja bagi Administrator, ", False),
        ("Manager", True),
        (", ", False),
        ("HR Admin", True),
        (", dan ", False),
        ("Staff", True),
        (" dalam mengolah masukan dipetakan melalui ", False),
        ("activity diagram", True),
        (" kelola data ", False),
        ("feedback", True),
        (
            ". Staff membuat topik feedback dan menyampaikan pesan awal kepada "
            "pengelola sistem. Sistem menyimpan data, menampilkan status "
            "percakapan, serta mengarahkan pesan kepada pihak yang berwenang "
            "untuk menanggapi. Setiap balasan dicatat sebagai bagian dari "
            "riwayat chat sehingga komunikasi dapat ditelusuri. Pengguna dapat "
            "membaca tanggapan dan mengetahui status pesan secara digital. "
            "Apabila proses selesai, daftar feedback ditampilkan kembali "
            "beserta perubahan status baca. Visualisasi tahapan proses ini "
            "disajikan pada Gambar 3.13.",
            False,
        ),
    ],
    (
        "Rangkaian alur kerja operasional bagi administrator, Manager, HR Admin, "
        "serta Staff dalam mengolah dokumen pelaporan (reports) dipetakan melalui "
        "activity diagram kelola data reports. Visualisasi tahapan proses ini "
        "disajikan pada Gambar 3.14."
    ): [
        ("Rangkaian alur kerja bagi Administrator, ", False),
        ("Manager", True),
        (", ", False),
        ("HR Admin", True),
        (", dan ", False),
        ("Staff", True),
        (" dalam mengakses dokumen pelaporan dipetakan melalui ", False),
        ("activity diagram", True),
        (" kelola data ", False),
        ("reports", True),
        (
            ". Pengguna membuka menu reports, menentukan jenis data dan periode "
            "yang diperlukan, kemudian sistem mengambil transaksi yang sesuai "
            "dari basis data. Hasil pengolahan ditampilkan dalam bentuk rekap "
            "agar barang masuk, permintaan, pengeluaran, selisih stok, dan "
            "posisi persediaan dapat ditinjau secara terstruktur. Pengguna dapat "
            "mencetak laporan ke PDF atau mengekspor data ke Excel. Apabila "
            "kriteria diubah, sistem memuat ulang laporan menggunakan parameter "
            "terbaru. Visualisasi tahapan proses ini disajikan pada Gambar 3.14.",
            False,
        ),
    ],
    (
        "Akses menuju sistem dikendalikan melalui halaman ini dengan memasukkan "
        "alamat email dan password yang valid. Desain rancangan tampilan login "
        "tersebut dapat ditinjau pada Gambar 3.20."
    ): [
        (
            "Halaman login mengendalikan akses pengguna dengan meminta email "
            "dan password sebagai kredensial. Sistem terlebih dahulu memeriksa "
            "kelengkapan dan format input, lalu mencocokkannya dengan data akun "
            "sebelum membentuk sesi sesuai hak akses. Kredensial yang benar "
            "mengarahkan pengguna ke halaman utama berdasarkan perannya. Jika "
            "data tidak sesuai, sistem tetap berada pada form login dan "
            "menampilkan pesan kesalahan agar pengguna dapat memperbaiki isian. "
            "Rancangan ini menempatkan autentikasi sebagai lapisan awal keamanan "
            "sebelum menu aplikasi digunakan. Desain rancangan tampilan tersebut "
            "dapat ditinjau pada Gambar 3.20.",
            True,
        ),
    ],
}


def paragraph_text(paragraph):
    return "".join(paragraph.xpath(".//w:t/text()", namespaces=NS))


def first_run_properties(paragraph, italic):
    runs = paragraph.xpath("./w:r", namespaces=NS)
    selected = None
    for run in runs:
        has_italic = bool(run.xpath("./w:rPr/w:i | ./w:rPr/w:iCs", namespaces=NS))
        if has_italic == italic:
            selected = run
            break
    if selected is None and runs:
        selected = runs[0]

    rpr = selected.find(f"{W}rPr") if selected is not None else None
    copied = deepcopy(rpr) if rpr is not None else etree.Element(f"{W}rPr")

    for tag in (f"{W}i", f"{W}iCs"):
        for node in copied.findall(tag):
            copied.remove(node)
    if italic:
        copied.append(etree.Element(f"{W}i"))
        copied.append(etree.Element(f"{W}iCs"))
    return copied


def replace_paragraph(paragraph, fragments):
    plain_rpr = first_run_properties(paragraph, italic=False)
    italic_rpr = first_run_properties(paragraph, italic=True)
    ppr = paragraph.find(f"{W}pPr")
    for child in list(paragraph):
        if child is not ppr:
            paragraph.remove(child)

    for text, italic in fragments:
        run = etree.SubElement(paragraph, f"{W}r")
        run.append(deepcopy(italic_rpr if italic else plain_rpr))
        text_node = etree.SubElement(run, f"{W}t")
        if text.startswith(" ") or text.endswith(" "):
            text_node.set(XML_SPACE, "preserve")
        text_node.text = text


def main():
    with ZipFile(SOURCE, "r") as source_zip:
        document_xml = source_zip.read("word/document.xml")
        root = etree.fromstring(document_xml)

        counts = {old: 0 for old in REPLACEMENTS}
        for paragraph in root.xpath(".//w:p", namespaces=NS):
            current = paragraph_text(paragraph)
            if current in REPLACEMENTS:
                replace_paragraph(paragraph, REPLACEMENTS[current])
                counts[current] += 1

        unmatched = [old for old, count in counts.items() if count != 1]
        if unmatched:
            raise RuntimeError(
                "Setiap paragraf harus ditemukan tepat satu kali; bermasalah: "
                + " | ".join(unmatched)
            )

        updated_document_xml = etree.tostring(
            root, xml_declaration=True, encoding="UTF-8", standalone=True
        )

        image_replacements = {
            "word/media/image30.png": (
                DIAGRAM_DIR / "class_diagram_1_revised.png"
            ).read_bytes(),
            "word/media/image31.png": (
                DIAGRAM_DIR / "class_diagram_2_revised.png"
            ).read_bytes(),
        }

        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(OUTPUT, "w", compression=ZIP_DEFLATED) as output_zip:
            for entry in source_zip.infolist():
                if entry.filename == "word/document.xml":
                    data = updated_document_xml
                elif entry.filename in image_replacements:
                    data = image_replacements[entry.filename]
                else:
                    data = source_zip.read(entry.filename)
                output_zip.writestr(entry, data)

    with ZipFile(OUTPUT, "r") as verify_zip:
        bad = verify_zip.testzip()
        if bad:
            raise RuntimeError(f"ZIP rusak pada entri: {bad}")

    print(OUTPUT)
    for old, fragments in REPLACEMENTS.items():
        print("UPDATED:", "".join(text for text, _ in fragments))


if __name__ == "__main__":
    main()
