from __future__ import annotations

from argparse import ArgumentParser
from copy import deepcopy
from pathlib import Path
import re

from docx import Document
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph


parser = ArgumentParser()
parser.add_argument("input_docx", type=Path)
parser.add_argument("output_docx", type=Path)
args = parser.parse_args()


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def find_paragraph(document: Document, text: str) -> Paragraph:
    target = normalize(text)
    for paragraph in document.paragraphs:
        if normalize(paragraph.text) == target:
            return paragraph
    raise ValueError(f"Paragraph not found: {text}")


def replace_text(paragraph: Paragraph, text: str) -> None:
    if paragraph.runs:
        paragraph.runs[0].text = text
        for run in paragraph.runs[1:]:
            run.text = ""
    else:
        paragraph.add_run(text)


def insert_before_with_properties(
    reference: Paragraph,
    text: str,
    properties_source: Paragraph,
) -> Paragraph:
    new_p = OxmlElement("w:p")
    if properties_source._p.pPr is not None:
        new_p.append(deepcopy(properties_source._p.pPr))
    reference._p.addprevious(new_p)
    paragraph = Paragraph(new_p, reference._parent)
    paragraph.add_run(text)
    return paragraph


def insert_after_with_properties(
    reference: Paragraph,
    text: str,
    properties_source: Paragraph,
) -> Paragraph:
    new_p = OxmlElement("w:p")
    if properties_source._p.pPr is not None:
        new_p.append(deepcopy(properties_source._p.pPr))
    reference._p.addnext(new_p)
    paragraph = Paragraph(new_p, reference._parent)
    paragraph.add_run(text)
    return paragraph


document = Document(args.input_docx)

replacements = {
    (
        "Tata kelola operasional perusahaan secara komprehensif terbukti telah "
        "direstrukturisasi oleh adanya gelombang digitalisasi. Digitalisasi kini "
        "bukan lagi sekadar opsi, melainkan kebutuhan utama untuk mempertahankan "
        "daya saing di tengah dinamika bisnis yang terus berkembang. Perusahaan "
        "dituntut untuk mampu mengoptimalkan setiap proses kerja agar lebih efektif, "
        "efisien, dan terukur. Komponen yang sering luput dari sorotan namun memiliki "
        "dampak nyata adalah pengelolaan alat tulis kantor (ATK) atau alat operasional "
        "pendukung. Meskipun tidak berkontribusi langsung terhadap proses produksi, "
        "penggunaan ATK yang tidak terkontrol dapat menimbulkan inefisiensi biaya, "
        "ketidaktepatan distribusi, hingga kesulitan dalam pelacakan penggunaan "
        "barang. Kondisi ini menjadi semakin kompleks pada perusahaan dengan jumlah "
        "karyawan yang besar serta alur distribusi barang yang merangkul kolaborasi "
        "lintas sektor. Dengan demikian, implementasi sistem yang terstruktur "
        "dibutuhkan guna mengendalikan alokasi serta penyaluran ATK, transparan, dan "
        "terintegrasi. Melalui penerapan sistem terkomputerisasi, ketersediaan "
        "persediaan tidak hanya dapat dipantau secara real-time, tetapi kecenderungan "
        "pemakaian barang pun dapat dianalisis untuk menunjang penetapan kebijakan "
        "yang lebih akurat."
    ): (
        "Tata kelola operasional perusahaan secara komprehensif terbukti telah "
        "direstrukturisasi oleh adanya gelombang digitalisasi. Digitalisasi kini "
        "bukan lagi sekadar opsi, melainkan kebutuhan utama untuk mempertahankan "
        "daya saing di tengah dinamika bisnis yang terus berkembang. Perusahaan "
        "dituntut untuk mampu mengoptimalkan setiap proses kerja agar lebih efektif, "
        "efisien, dan terukur. Komponen yang sering luput dari sorotan namun memiliki "
        "dampak nyata adalah pengelolaan alat tulis kantor (ATK) atau alat operasional "
        "pendukung. Meskipun tidak berkontribusi langsung terhadap proses produksi, "
        "penggunaan ATK yang tidak terkontrol dapat menimbulkan inefisiensi biaya, "
        "ketidaktepatan distribusi, hingga kesulitan dalam pelacakan penggunaan "
        "barang. Kondisi ini menjadi semakin kompleks pada perusahaan dengan jumlah "
        "karyawan yang besar serta alur distribusi barang yang merangkul kolaborasi "
        "lintas sektor. Dengan demikian, implementasi sistem yang terstruktur "
        "dibutuhkan guna mengendalikan alokasi serta penyaluran ATK secara transparan "
        "dan terintegrasi. Dalam penelitian ini, penyajian informasi secara real-time "
        "berarti bahwa karyawan dapat melihat jumlah stok yang tersedia ketika "
        "mengisi permintaan ATK sebelum permintaan dikirim. Setelah permintaan "
        "tersimpan, item dan jumlah yang diminta tercatat secara digital sehingga "
        "dapat segera diketahui oleh HR Admin. Informasi tersebut juga dapat "
        "digunakan untuk menganalisis kecenderungan pemakaian barang dan menunjang "
        "penetapan kebijakan yang lebih akurat."
    ),
    (
        "Aksesibilitas secara fleksibel lintas perangkat dan lokasi diakomodasi "
        "melalui perancangan sistem yang berbasis web. Pemilihan teknologi web juga "
        "memungkinkan integrasi data secara real-time dan efisiensi dalam proses "
        "deployment. Proses perancangan aplikasi ini memanfaatkan sejumlah instrumen "
        "dan teknologi pendukung yaitu  HTML5, PHP 8, Laravel 8 sebagai framework "
        "back-end, Bootstrap 5.3 untuk tampilan antarmuka yang responsif, serta React "
        "JS sebagai framework front-end untuk menciptakan antarmuka yang interaktif "
        "dan dinamis. Basis data yang digunakan adalah SQL Server yang memiliki "
        "kemampuan penyimpanan data besar dan performa tinggi dalam query data "
        "kompleks. Sistem ini akan menyediakan fitur utama seperti permintaan ATK "
        "secara digital, proses persetujuan oleh bagian HRGA, pencatatan distribusi "
        "barang, pelacakan penggunaan berdasarkan pengguna, serta pelaporan berkala "
        "yang dapat diakses oleh manajemen."
    ): (
        "Aksesibilitas secara fleksibel lintas perangkat dan lokasi diakomodasi "
        "melalui perancangan sistem yang berbasis web. Pemilihan teknologi web "
        "memungkinkan data transaksi terkini disajikan sesuai hak akses pengguna: "
        "karyawan melihat jumlah stok yang tersedia sebelum mengajukan permintaan, "
        "sedangkan HR Admin melihat item dan jumlah yang diminta segera setelah "
        "pengajuan tersimpan. Proses perancangan aplikasi ini memanfaatkan sejumlah "
        "instrumen dan teknologi pendukung yaitu HTML5, PHP 8, Laravel 8 sebagai "
        "framework back-end, Bootstrap 5.3 untuk tampilan antarmuka yang responsif, "
        "serta React JS sebagai framework front-end untuk menciptakan antarmuka yang "
        "interaktif dan dinamis. Basis data yang digunakan adalah SQL Server yang "
        "memiliki kemampuan penyimpanan data besar dan performa tinggi dalam query "
        "data kompleks. Sistem ini menyediakan fitur utama seperti permintaan ATK "
        "secara digital, proses persetujuan oleh bagian HRGA, pencatatan distribusi "
        "barang, pelacakan penggunaan berdasarkan pengguna, serta pelaporan berkala "
        "yang dapat diakses oleh manajemen."
    ),
    "Bagaimana sistem dapat menyajikan informasi stok secara real-time?": (
        "Bagaimana sistem dapat menampilkan jumlah stok yang tersedia kepada "
        "karyawan sebelum permintaan diajukan serta menyajikan item dan jumlah "
        "permintaan kepada HR Admin secara langsung dan terdigitalisasi?"
    ),
    (
        "Memberikan solusi pencatatan dan pelacakan stok atk secara real-time antara "
        "HR Admin dan pengguna (karyawan)."
    ): (
        "Memberikan transparansi informasi stok dan permintaan secara digital, yaitu "
        "karyawan dapat melihat jumlah stok yang tersedia sebelum mengajukan "
        "permintaan, sedangkan HR Admin dapat segera mengetahui item dan jumlah "
        "barang yang diminta setelah pengajuan tersimpan."
    ),
    (
        "Monitoring stok secara terkomputerisasi adalah proses pengawasan persediaan "
        "barang dengan memanfaatkan sistem digital yang mampu mencatat, menyimpan, "
        "memproses, dan menampilkan data stok secara otomatis. Dalam sistem "
        "terkomputerisasi, setiap transaksi barang masuk, permintaan, distribusi, dan "
        "penyesuaian stok akan langsung memperbarui data persediaan sehingga kondisi "
        "stok dapat dipantau secara real-time."
    ): (
        "Monitoring stok secara terkomputerisasi adalah proses pengawasan persediaan "
        "barang dengan memanfaatkan sistem digital yang mampu mencatat, menyimpan, "
        "memproses, dan menampilkan data stok berdasarkan transaksi yang tersimpan. "
        "Transaksi barang masuk, barang keluar, dan penyesuaian yang dicatat oleh "
        "pengguna berwenang akan memperbarui stok administratif pada aplikasi."
    ),
    (
        "Sequence diagram approval permintaan menggambarkan proses persetujuan "
        "permintaan ATK oleh HR Admin. Tahapan diawali ketika HR Admin menampilkan "
        "halaman approval, kemudian sistem mengambil dan menayangkan daftar "
        "permintaan dari database. Selanjutnya HR Admin memilih tindakan berupa "
        "approve atau reject terhadap permintaan yang diajukan. Sistem kemudian "
        "memperbarui status permintaan pada database. Jika permintaan disetujui, maka "
        "stok barang akan disesuaikan, dan hasil keputusan akan dikirimkan kepada "
        "staff melalui sistem."
    ): (
        "Sequence diagram approval permintaan menggambarkan proses persetujuan "
        "permintaan ATK oleh HR Admin. Ketika pengajuan tersimpan, sistem mengambil "
        "dan menayangkan data pemohon, item, serta jumlah yang diminta pada halaman "
        "approval sehingga dapat segera diketahui oleh HR Admin secara digital. "
        "Selanjutnya HR Admin memilih tindakan berupa approve atau reject terhadap "
        "permintaan yang diajukan. Sistem kemudian memperbarui status permintaan pada "
        "database. Jika permintaan disetujui dan barang dikeluarkan, stok "
        "administratif disesuaikan dan hasil keputusan dikirimkan kepada staff "
        "melalui sistem."
    ),
    "Tujuan: Memastikan stok real-time": (
        "Tujuan:\n Memastikan karyawan dapat melihat stok tersedia sebelum "
        "mengajukan permintaan dan HR Admin dapat segera melihat jumlah yang diminta"
    ),
    "Barang masuk → stok bertambah": (
        "Karyawan membuka form permintaan → jumlah stok tersedia ditampilkan sebelum "
        "pengajuan"
    ),
    "Barang keluar → stok berkurang": (
        "Karyawan menyimpan permintaan → item dan jumlah yang diminta tercatat secara "
        "digital dan dapat segera dilihat HR Admin"
    ),
    (
        "Sistem harus secara otomatis memperbarui stok barang setelah permintaan "
        "disetujui dan barang dikeluarkan."
    ): (
        "Sistem harus memperbarui stok administratif setelah barang dikeluarkan "
        "melalui transaksi pengguna berwenang; staff pemohon tidak dapat mengubah "
        "stok secara langsung."
    ),
    (
        "Menu Permintaan digunakan untuk mengajukan kebutuhan ATK berdasarkan stok "
        "yang tersedia. Daftar transaksi, form terisi, dan validasi tanggal jatuh "
        "tempo ditunjukkan pada Gambar 4.17 sampai dengan Gambar 4.19."
    ): (
        "Menu Permintaan digunakan untuk mengajukan kebutuhan ATK berdasarkan stok "
        "yang tersedia. Pada saat form dibuka, karyawan dapat melihat jumlah stok "
        "sebelum menentukan kuantitas dan mengirim permintaan. Setelah data disimpan, "
        "item serta jumlah yang diminta tercatat secara digital dan dapat segera "
        "dipantau oleh HR Admin. Daftar transaksi, form terisi, dan validasi tanggal "
        "jatuh tempo ditunjukkan pada Gambar 4.17 sampai dengan Gambar 4.19."
    ),
    (
        "Gambar 4.18 menunjukkan tanggal jatuh tempo, kelompok ATK, item Kertas HVS "
        "A4, stok tersedia, satuan, harga, kuantitas, dan keterangan telah terisi. "
        "Informasi stok membantu pemohon menentukan jumlah yang wajar."
    ): (
        "Gambar 4.18 menunjukkan tanggal jatuh tempo, kelompok ATK, item Kertas HVS "
        "A4, stok tersedia, satuan, harga, kuantitas, dan keterangan telah terisi. "
        "Jumlah stok ditampilkan sebelum permintaan dikirim agar pemohon dapat "
        "menentukan kuantitas yang wajar. Setelah form disimpan, kuantitas tersebut "
        "menjadi data permintaan digital yang dapat segera dilihat oleh HR Admin."
    ),
}

replacement_count = 0
for old_text, new_text in replacements.items():
    paragraph = find_paragraph(document, old_text)
    replace_text(paragraph, new_text)
    replacement_count += 1

# Add a numbered scope limitation before the existing third limitation.
scope_reference = find_paragraph(
    document,
    "Aplikasi tidak mencakup fitur pengadaan barang dari vendor eksternal maupun "
    "integrasi dengan sistem keuangan perusahaan.",
)
scope_text = (
    "Istilah real-time pada penelitian ini dibatasi pada penyajian data transaksi "
    "terkini yang telah tersimpan dalam aplikasi. Karyawan dapat melihat jumlah stok "
    "yang tersedia sebelum mengajukan permintaan, tetapi tidak dapat mengubah stok. "
    "Setelah permintaan disimpan, HR Admin dapat segera melihat pemohon, item, dan "
    "jumlah yang diminta secara digital. Perubahan stok administratif dilakukan "
    "melalui transaksi barang masuk, barang keluar, atau penyesuaian oleh pengguna "
    "berwenang; sistem tidak membaca stok fisik secara otomatis."
)
insert_before_with_properties(scope_reference, scope_text, scope_reference)

# Add the formal operational definition to the theory section.
theory_reference = find_paragraph(
    document,
    "Monitoring stok secara terkomputerisasi adalah proses pengawasan persediaan "
    "barang dengan memanfaatkan sistem digital yang mampu mencatat, menyimpan, "
    "memproses, dan menampilkan data stok berdasarkan transaksi yang tersimpan. "
    "Transaksi barang masuk, barang keluar, dan penyesuaian yang dicatat oleh "
    "pengguna berwenang akan memperbarui stok administratif pada aplikasi.",
)
theory_text = (
    "Dalam konteks penelitian ini, istilah real-time didefinisikan sebagai penyajian "
    "data transaksi terkini yang telah tersimpan dalam aplikasi, bukan pembacaan "
    "stok fisik secara otomatis. Karyawan dapat melihat jumlah stok yang tersedia "
    "pada form permintaan sebelum menentukan dan mengirim kuantitas permintaan. "
    "Setelah permintaan disimpan, HR Admin dapat segera melihat pemohon, item, dan "
    "jumlah yang diminta dalam bentuk data digital. Karyawan tidak memiliki "
    "kewenangan untuk mengubah stok."
)
insert_after_with_properties(theory_reference, theory_text, theory_reference)

# Add a specific functional requirement before the next existing requirement.
requirement_reference = find_paragraph(
    document,
    "Sistem harus mampu memperlihatkan data barang keluar berdasarkan permintaan "
    "yang telah disetujui.",
)
requirement_text = (
    "Sistem harus menampilkan jumlah stok yang tersedia kepada staff sebelum "
    "permohonan barang dikirim dan merekam item serta jumlah yang diminta agar "
    "dapat segera dilihat oleh HR Admin setelah data tersimpan."
)
insert_before_with_properties(
    requirement_reference,
    requirement_text,
    requirement_reference,
)

# Preserve the transaction-update tests after the clarified visibility tests.
request_visibility = find_paragraph(
    document,
    "Karyawan menyimpan permintaan → item dan jumlah yang diminta tercatat secara "
    "digital dan dapat segera dilihat HR Admin",
)
stock_in = insert_after_with_properties(
    request_visibility,
    "HR Admin mencatat barang masuk → stok administratif bertambah",
    request_visibility,
)
insert_after_with_properties(
    stock_in,
    "Pengguna berwenang mencatat barang keluar → stok administratif berkurang",
    request_visibility,
)

# Clarify the functional-requirements table.
functional_table = next(
    table
    for table in document.tables
    if [normalize(cell.text) for cell in table.rows[0].cells]
    == ["No", "Fitur", "Subfitur", "Deskripsi"]
)
target_cell = None
for row in functional_table.rows:
    if normalize(row.cells[2].text) == "Lihat Stok":
        target_cell = row.cells[3]
        break
if target_cell is None:
    raise ValueError("Functional table row 'Lihat Stok' not found")
replace_text(
    target_cell.paragraphs[0],
    "Menampilkan jumlah stok yang tersedia kepada pengguna sebelum permintaan ATK "
    "dikirim",
)

args.output_docx.parent.mkdir(parents=True, exist_ok=True)
document.save(args.output_docx)
print(f"paragraphs_replaced={replacement_count}")
print("paragraphs_inserted=6")
print("table_cells_updated=1")
print(args.output_docx)
