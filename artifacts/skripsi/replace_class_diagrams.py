from __future__ import annotations

import copy
import os
import stat
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI KONEKTOR ACTIVITY DIAGRAM V3.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI CLASS DIAGRAM.docx"
)
IMAGE_DIR = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi/"
    "class_diagram_revised"
)

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = f"{{{W_NS}}}"
ET.register_namespace("w", W_NS)

REPLACEMENTS = {
    (
        "Gambar 3.17 menunjukkan struktur kelas master dan pembagian hak akses "
        "pengguna. ItemGroup berelasi dengan Item sebagai referensi pengelompokan "
        "barang, sedangkan MovingAverage menyimpan pergerakan kuantitas serta saldo "
        "item. Plant berelasi dengan User, kemudian Administrator, Manager, HR Admin, "
        "dan Staff menjadi turunan User dengan operasi yang disesuaikan terhadap "
        "kewenangan masing-masing."
    ): (
        "Gambar 3.17 menunjukkan struktur kelas master lokasi dan pembagian hak akses "
        "pengguna. Plant berelasi dengan User sebagai lokasi kerja pengguna, sedangkan "
        "Administrator, Manager, HR Admin, dan Staff menjadi turunan User. Setiap kelas "
        "ditampilkan melalui tiga kompartemen UML, yaitu nama kelas, atribut, dan "
        "operasi, termasuk ketika salah satu kompartemen tidak memiliki isi."
    ),
    (
        "Relasi antara ItemGroup dan Item menjaga konsistensi master barang karena "
        "setiap Item mengacu pada kelompok tertentu melalui itemgroup_id. Atribut "
        "name, uom, price, qty, min_qty, dan status menyimpan identitas, satuan, nilai, "
        "jumlah stok, batas minimum, serta kondisi aktif barang. MovingAverage mencatat "
        "kuantitas masuk dan keluar, nomor dokumen, tanggal transaksi, dan saldo akhir "
        "sehingga perubahan stok dapat ditelusuri berdasarkan item dan dokumen sumber. "
        "Pada sisi hak akses, User menjadi kelas induk bagi Administrator, Manager, "
        "HR Admin, dan Staff. Setiap turunan mewarisi identitas pengguna, tetapi hanya "
        "menyediakan operasi sesuai tanggung jawabnya. Hubungan User dengan Plant juga "
        "membatasi konteks data berdasarkan lokasi kerja pengguna."
    ): (
        "Plant menyimpan kode, nama, kota, provinsi, alamat, dan status lokasi. User "
        "menjadi kelas induk yang menyimpan identitas, lisensi, departemen, plant_id, "
        "kredensial, serta operasi login dan logout. Administrator, Manager, HR Admin, "
        "dan Staff mewarisi atribut User, tetapi masing-masing menyediakan operasi "
        "sesuai tanggung jawabnya. Kompartemen atribut pada kelas turunan tetap "
        "ditampilkan dalam keadaan kosong untuk menegaskan bahwa atribut tersebut "
        "diperoleh melalui pewarisan."
    ),
    (
        "Gambar 3.18 menggambarkan hubungan kelas pada transaksi inventori. "
        "BarangMasuk, Permintaan, Pengeluaran, dan Selisih terhubung dengan Item serta "
        "User. Permintaan menjadi dasar pembentukan Pengeluaran, sementara atribut "
        "nomor dokumen, tanggal, kuantitas, harga, status, dan keterangan mendukung "
        "pencatatan serta penelusuran perubahan stok."
    ): (
        "Gambar 3.18 menggambarkan struktur master barang dan transaksi inventori. "
        "ItemGroup berelasi dengan Item sebagai referensi pengelompokan barang, "
        "sedangkan MovingAverage mencatat kuantitas masuk, keluar, dan saldo berdasarkan "
        "Item. BarangMasuk, Permintaan, Pengeluaran, dan Selisih terhubung dengan Item "
        "serta User untuk mendukung pencatatan dan penelusuran perubahan stok."
    ),
    (
        "Alur transaksi dimulai ketika kelas BarangMasuk mencatat penerimaan barang dan "
        "menambah ketersediaan pada Item. Kelas Permintaan merekam barang, jumlah, "
        "pemohon, tanggal kebutuhan, status, dan keterangan pengajuan. Setelah permintaan "
        "disetujui, kelas Pengeluaran menggunakan permintaan_id sebagai referensi agar "
        "barang yang dikeluarkan dapat ditelusuri hingga dokumen permintaan asal dan "
        "stok Item dapat dikurangi secara terkontrol. Kelas Selisih digunakan untuk "
        "mencatat koreksi ketika jumlah stok sistem berbeda dengan hasil pemeriksaan "
        "fisik."
    ): (
        "Relasi ItemGroup dan Item menjaga konsistensi master barang melalui "
        "itemgroup_id. MovingAverage menyimpan nomor dokumen, tanggal transaksi, "
        "kuantitas, serta nilai saldo sehingga riwayat stok dapat ditelusuri. BarangMasuk "
        "menambah ketersediaan Item, Permintaan merekam pengajuan barang, Pengeluaran "
        "menggunakan permintaan_id sebagai referensi pelepasan barang, dan Selisih "
        "mencatat koreksi antara stok sistem dan hasil pemeriksaan fisik. Seluruh kelas "
        "tetap menampilkan kompartemen operasi meskipun kosong agar struktur notasi UML "
        "konsisten."
    ),
}

MEDIA_REPLACEMENTS = {
    "word/media/image31.png": IMAGE_DIR / "class_diagram_1_revised.png",
    "word/media/image32.png": IMAGE_DIR / "class_diagram_2_revised.png",
    "word/media/image33.png": IMAGE_DIR / "class_diagram_3_revised.png",
}


def paragraph_text(paragraph: ET.Element) -> str:
    return "".join(node.text or "" for node in paragraph.iter(f"{W}t"))


def replace_paragraph_text(paragraph: ET.Element, new_text: str) -> None:
    ppr = paragraph.find(f"{W}pPr")
    first_run = paragraph.find(f"{W}r")
    run_properties = None
    if first_run is not None:
        source_properties = first_run.find(f"{W}rPr")
        if source_properties is not None:
            run_properties = copy.deepcopy(source_properties)

    for child in list(paragraph):
        if child is not ppr:
            paragraph.remove(child)

    run = ET.SubElement(paragraph, f"{W}r")
    if run_properties is not None:
        run.append(run_properties)
    text = ET.SubElement(run, f"{W}t")
    text.text = new_text


def build_document_xml(original_xml: bytes) -> bytes:
    root = ET.fromstring(original_xml)
    counts = {old: 0 for old in REPLACEMENTS}

    for paragraph in root.iter(f"{W}p"):
        current_text = paragraph_text(paragraph)
        if current_text in REPLACEMENTS:
            replace_paragraph_text(paragraph, REPLACEMENTS[current_text])
            counts[current_text] += 1

    missing_or_duplicate = {
        old: count for old, count in counts.items() if count != 1
    }
    if missing_or_duplicate:
        details = "\n".join(
            f"{count} occurrence(s): {old[:100]}..."
            for old, count in missing_or_duplicate.items()
        )
        raise RuntimeError(f"Unexpected paragraph match count:\n{details}")

    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def main() -> None:
    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)
    for media_path in MEDIA_REPLACEMENTS.values():
        if not media_path.exists():
            raise FileNotFoundError(media_path)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(
        prefix="revisi_class_diagram_", suffix=".docx", dir=OUTPUT.parent
    )
    os.close(fd)
    temporary_path = Path(temporary_name)

    try:
        with zipfile.ZipFile(SOURCE, "r") as source_zip:
            original_document_xml = source_zip.read("word/document.xml")
            revised_document_xml = build_document_xml(original_document_xml)

            with zipfile.ZipFile(temporary_path, "w") as output_zip:
                for item in source_zip.infolist():
                    if item.filename == "word/document.xml":
                        data = revised_document_xml
                    elif item.filename in MEDIA_REPLACEMENTS:
                        data = MEDIA_REPLACEMENTS[item.filename].read_bytes()
                    else:
                        data = source_zip.read(item.filename)
                    output_zip.writestr(item, data)

        os.replace(temporary_path, OUTPUT)
        OUTPUT.chmod(
            stat.S_IRUSR
            | stat.S_IWUSR
            | stat.S_IRGRP
            | stat.S_IROTH
        )
        print(OUTPUT)
    finally:
        temporary_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
