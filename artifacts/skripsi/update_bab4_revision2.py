from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


BASE_DIR = Path("/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi")
INPUT_PATH = BASE_DIR / "SKRIPSI DIMAS TRI M FIXX - UPDATED BAB IV.docx"
OUTPUT_PATH = BASE_DIR / "SKRIPSI DIMAS TRI M FIXX - REVISI BAB IV DRAFT.docx"
SCREENSHOT_DIR = BASE_DIR / "screenshots-revisi"


SECTIONS = [
    {
        "heading": "4.1.1 Halaman Login",
        "body": (
            "Halaman login menjadi gerbang autentikasi sebelum pengguna mengakses aplikasi. "
            "Implementasi normal dan penanganan kesalahan kredensial ditunjukkan pada Gambar "
            "4.1 dan Gambar 4.2."
        ),
        "figures": [
            (
                "01-login-data.png",
                "Gambar 4.1 Tampilan Halaman Login dengan Data Kredensial",
                (
                    "Gambar 4.1 menunjukkan alamat surel pengguna telah diisikan pada form "
                    "login. Setelah tombol Login dipilih, sistem memeriksa kecocokan alamat "
                    "surel dan kata sandi sebelum membentuk sesi pengguna."
                ),
            ),
            (
                "E01-login-invalid.png",
                "Gambar 4.2 Validasi Kesalahan Kredensial pada Halaman Login",
                (
                    "Gambar 4.2 menunjukkan kasus alamat surel atau kata sandi tidak sesuai. "
                    "Sistem menolak autentikasi dan menampilkan pesan bahwa kredensial tidak "
                    "cocok dengan data yang tersimpan."
                ),
            ),
        ],
    },
    {
        "heading": "4.1.2 Halaman Dashboard",
        "body": (
            "Dashboard menyajikan ringkasan kondisi operasional yang diperbarui berdasarkan "
            "data transaksi dan persediaan. Implementasi dashboard ditunjukkan pada Gambar 4.3."
        ),
        "figures": [
            (
                "02-dashboard-data.png",
                "Gambar 4.3 Tampilan Dashboard dengan Data Operasional",
                (
                    "Gambar 4.3 memperlihatkan kartu ringkasan yang telah berisi jumlah "
                    "permintaan, pengguna, pengeluaran terbuka, feedback, dan status dokumen "
                    "lainnya. Tabel pemantauan di bagian bawah menampilkan batch yang mendekati "
                    "kedaluwarsa serta item di bawah batas minimum."
                ),
            ),
        ],
    },
    {
        "heading": "4.1.3 Halaman Users",
        "body": (
            "Menu Users digunakan administrator untuk melihat dan memelihara akun beserta "
            "plant, departemen, dan lisensinya. Daftar, form perubahan, dan validasi alamat "
            "surel ganda ditunjukkan pada Gambar 4.4 sampai dengan Gambar 4.6."
        ),
        "figures": [
            (
                "03-users-data.png",
                "Gambar 4.4 Tampilan Daftar Users dengan Data Pengguna",
                (
                    "Gambar 4.4 menunjukkan akun pengguna yang telah tersimpan beserta nama, "
                    "alamat surel, cabang, departemen, dan lisensi. Tombol Edit dan Remove "
                    "disediakan pada setiap baris untuk tindakan administratif."
                ),
            ),
            (
                "28-user-edit-data.png",
                "Gambar 4.5 Tampilan Form Edit User dengan Data Pengguna",
                (
                    "Gambar 4.5 memperlihatkan form perubahan akun Citra Lestari yang telah "
                    "memuat data nama, alamat surel, cabang, departemen, dan lisensi. Kata sandi "
                    "dapat dibiarkan kosong apabila administrator hanya memperbarui profil."
                ),
            ),
            (
                "E11-user-duplicate-email.png",
                "Gambar 4.6 Validasi Alamat Surel Ganda pada Form User",
                (
                    "Gambar 4.6 menunjukkan percobaan menyimpan alamat surel yang telah dipakai "
                    "akun lain. Sistem membatalkan penyimpanan dan menandai kolom Email dengan "
                    "pesan bahwa alamat surel tersebut sudah digunakan."
                ),
            ),
        ],
    },
    {
        "heading": "4.1.4 Halaman Item Master Data",
        "body": (
            "Menu Item Master Data digunakan untuk mengelola referensi ATK, harga, satuan, "
            "batas minimum, kelompok, dan status item. Implementasi daftar, form item, kelompok "
            "item, serta validasi duplikasi ditunjukkan pada Gambar 4.7 sampai dengan Gambar "
            "4.11."
        ),
        "figures": [
            (
                "04-items-data.png",
                "Gambar 4.7 Tampilan Item Master Data dengan Data Barang",
                (
                    "Gambar 4.7 menampilkan data barang yang mencakup nama, kelompok, satuan, "
                    "harga, tanggal kedaluwarsa terdekat, total stok, jumlah batch aktif, batas "
                    "minimum, dan status. Pengguna dapat mencari, menambah, mengimpor, mengubah, "
                    "atau menonaktifkan item."
                ),
            ),
            (
                "14-item-form-data.png",
                "Gambar 4.8 Tampilan Form Item dengan Data Lengkap",
                (
                    "Gambar 4.8 menunjukkan form item yang telah berisi nama Map Dokumen A4, "
                    "minimum quantity, satuan, harga, kelompok ATK, dan status aktif. Data ini "
                    "menjadi referensi pada transaksi penerimaan, permintaan, dan pengeluaran."
                ),
            ),
            (
                "E02-item-duplicate.png",
                "Gambar 4.9 Validasi Nama Item Ganda",
                (
                    "Gambar 4.9 memperlihatkan penolakan ketika nama item yang dimasukkan telah "
                    "tersedia pada master data. Sistem mempertahankan nilai input dan menampilkan "
                    "pesan validasi pada kolom Item Name agar pengguna dapat memperbaikinya."
                ),
            ),
            (
                "15-item-groups-data.png",
                "Gambar 4.10 Tampilan Item Groups dengan Data Kelompok",
                (
                    "Gambar 4.10 menunjukkan kelompok barang ATK yang telah tersimpan, antara "
                    "lain ATK, obat-obatan, rumah tangga umum, dan rumah tangga khusus. Setiap "
                    "kelompok dapat diubah melalui tombol Edit."
                ),
            ),
            (
                "E03-item-group-duplicate.png",
                "Gambar 4.11 Validasi Kode dan Nama Item Group Ganda",
                (
                    "Gambar 4.11 menunjukkan kasus kode serta nama kelompok sama dengan data "
                    "yang sudah ada. Sistem menolak penyimpanan dan menampilkan pesan kesalahan "
                    "pada kedua kolom sehingga integritas referensi kelompok tetap terjaga."
                ),
            ),
        ],
    },
    {
        "heading": "4.1.5 Halaman Inventory Batches",
        "body": (
            "Menu Inventory Batches menyediakan ketertelusuran stok sampai tingkat batch dan "
            "digunakan sebagai dasar alokasi First Expired First Out (FEFO). Implementasinya "
            "ditunjukkan pada Gambar 4.12."
        ),
        "figures": [
            (
                "05-inventory-batches-data.png",
                "Gambar 4.12 Tampilan Inventory Batches dengan Data Stok",
                (
                    "Gambar 4.12 menampilkan item, nomor batch, dokumen sumber barang masuk, "
                    "tanggal penerimaan, tanggal kedaluwarsa, kuantitas awal, sisa kuantitas, "
                    "dan status. Data tersebut memungkinkan pengguna menelusuri umur dan saldo "
                    "setiap batch secara rinci."
                ),
            ),
        ],
    },
    {
        "heading": "4.1.6 Halaman Barang Masuk",
        "body": (
            "Menu Barang Masuk digunakan untuk mencatat penerimaan ATK dan membentuk batch "
            "persediaan setelah dokumen disetujui. Daftar dokumen, form terisi, dan validasi "
            "tanggal kedaluwarsa ditunjukkan pada Gambar 4.13 sampai dengan Gambar 4.15."
        ),
        "figures": [
            (
                "06-barang-masuk-data.png",
                "Gambar 4.13 Tampilan Barang Masuk dengan Data Penerimaan",
                (
                    "Gambar 4.13 menunjukkan beberapa dokumen penerimaan yang telah disetujui "
                    "beserta nomor, admin, nomor purchase order, tanggal, status, dan keterangan. "
                    "Nomor dokumen dapat dipilih untuk membuka rincian penerimaan."
                ),
            ),
            (
                "16-barang-masuk-form-data.png",
                "Gambar 4.14 Tampilan Form Barang Masuk dengan Data Lengkap",
                (
                    "Gambar 4.14 memperlihatkan form penerimaan yang telah berisi nomor PO, item "
                    "Kertas HVS A4, tanggal kedaluwarsa, kuantitas 50, harga, subtotal, total, "
                    "dan keterangan. Nilai subtotal dihitung otomatis dari harga dan kuantitas."
                ),
            ),
            (
                "E04-barang-masuk-expired-date.png",
                "Gambar 4.15 Validasi Tanggal Kedaluwarsa Barang Masuk",
                (
                    "Gambar 4.15 menunjukkan tanggal kedaluwarsa yang dipilih lebih awal daripada "
                    "batas tanggal yang diizinkan. Peramban dan sistem mencegah form dikirim serta "
                    "menampilkan informasi nilai tanggal minimum yang harus digunakan."
                ),
            ),
        ],
    },
    {
        "heading": "4.1.7 Halaman Permintaan",
        "body": (
            "Menu Permintaan digunakan untuk mengajukan kebutuhan ATK berdasarkan stok yang "
            "tersedia. Daftar transaksi, form terisi, dan validasi tanggal jatuh tempo "
            "ditunjukkan pada Gambar 4.16 sampai dengan Gambar 4.18."
        ),
        "figures": [
            (
                "07-permintaan-data.png",
                "Gambar 4.16 Tampilan Permintaan dengan Data Transaksi",
                (
                    "Gambar 4.16 menampilkan permintaan bernomor 202607001 beserta pemohon, "
                    "tanggal dokumen, jatuh tempo, plant, dan status Open. Pengguna berwenang "
                    "dapat menolak, menutup, atau meneruskan permintaan menjadi pengeluaran."
                ),
            ),
            (
                "17-permintaan-form-data.png",
                "Gambar 4.17 Tampilan Form Permintaan dengan Data Lengkap",
                (
                    "Gambar 4.17 menunjukkan tanggal jatuh tempo, kelompok ATK, item Kertas HVS "
                    "A4, stok tersedia, satuan, harga, kuantitas, dan keterangan telah terisi. "
                    "Informasi stok membantu pemohon menentukan jumlah yang wajar."
                ),
            ),
            (
                "E05-permintaan-due-date.png",
                "Gambar 4.18 Validasi Tanggal Jatuh Tempo Permintaan",
                (
                    "Gambar 4.18 memperlihatkan tanggal jatuh tempo yang berada sebelum tanggal "
                    "minimum. Sistem menghentikan pengiriman form dan menampilkan pesan agar "
                    "pengguna memilih tanggal yang masih berlaku."
                ),
            ),
        ],
    },
    {
        "heading": "4.1.8 Halaman Pengeluaran Barang",
        "body": (
            "Menu Pengeluaran Barang mencatat distribusi ATK berdasarkan permintaan terbuka "
            "dan mengurangi stok batch menurut urutan FEFO. Daftar, form terisi, dan kasus "
            "jumlah melebihi permintaan ditunjukkan pada Gambar 4.19 sampai dengan Gambar 4.21."
        ),
        "figures": [
            (
                "08-pengeluaran-data.png",
                "Gambar 4.19 Tampilan Pengeluaran Barang dengan Data Transaksi",
                (
                    "Gambar 4.19 menunjukkan dokumen pengeluaran yang telah dibuat dari nomor "
                    "permintaan 202607001. Baris data memuat admin, pemohon, tanggal dokumen, "
                    "plant, dan status Open, serta menyediakan tindakan Cancel dan Release."
                ),
            ),
            (
                "18-pengeluaran-form-data.png",
                "Gambar 4.20 Tampilan Form Pengeluaran Barang dengan Data Lengkap",
                (
                    "Gambar 4.20 memperlihatkan item Penggaris 30 cm, satuan, harga, stok "
                    "tersedia, jumlah permintaan yang masih terbuka, kuantitas pengeluaran 3, "
                    "dan keterangan distribusi. Sistem memakai informasi tersebut untuk "
                    "memvalidasi transaksi sebelum stok dialokasikan."
                ),
            ),
            (
                "E06-pengeluaran-over-quantity.png",
                "Gambar 4.21 Validasi Kuantitas Pengeluaran Melebihi Permintaan",
                (
                    "Gambar 4.21 menunjukkan kuantitas pengeluaran yang lebih besar daripada "
                    "Open Qty sebesar 7. Sistem menolak penyimpanan dan menampilkan peringatan "
                    "bahwa kuantitas melebihi sisa jumlah permintaan."
                ),
            ),
        ],
    },
    {
        "heading": "4.1.9 Halaman Selisih Stock",
        "body": (
            "Menu Selisih Stock mendukung pencatatan penyesuaian hasil stock opname dengan "
            "riwayat yang dapat diaudit. Daftar, form terisi, dan validasi keterangan wajib "
            "ditunjukkan pada Gambar 4.22 sampai dengan Gambar 4.24."
        ),
        "figures": [
            (
                "09-selisih-data.png",
                "Gambar 4.22 Tampilan Selisih Stock dengan Data Penyesuaian",
                (
                    "Gambar 4.22 menampilkan dokumen penyesuaian item Pulpen Hitam dengan "
                    "keterangan hasil stock opname dan status Open. Dokumen dapat diubah, "
                    "ditolak, atau disetujui oleh pengguna yang memiliki kewenangan."
                ),
            ),
            (
                "19-selisih-form-data.png",
                "Gambar 4.23 Tampilan Form Selisih Stock dengan Data Lengkap",
                (
                    "Gambar 4.23 menunjukkan item Pulpen Hitam, satuan, kuantitas koreksi, "
                    "tanggal kedaluwarsa, dan keterangan koreksi telah diisikan. Pengguna dapat "
                    "menambahkan baris lain apabila penyesuaian mencakup lebih dari satu item."
                ),
            ),
            (
                "E07-selisih-required-remarks.png",
                "Gambar 4.24 Validasi Keterangan Wajib pada Selisih Stock",
                (
                    "Gambar 4.24 memperlihatkan item dan kuantitas telah terisi, tetapi kolom "
                    "Remarks dikosongkan. Sistem mencegah pengiriman form dan meminta pengguna "
                    "mengisi keterangan sebagai alasan penyesuaian."
                ),
            ),
        ],
    },
    {
        "heading": "4.1.10 Halaman Feedback",
        "body": (
            "Menu Feedback menjadi sarana pencatatan topik dan percakapan antara pengguna "
            "dengan pengelola aplikasi. Daftar feedback, form pembuatan, dan detail percakapan "
            "ditunjukkan pada Gambar 4.25 sampai dengan Gambar 4.27."
        ),
        "figures": [
            (
                "10-feedback-data.png",
                "Gambar 4.25 Tampilan Feedback dengan Data Pengguna",
                (
                    "Gambar 4.25 menunjukkan feedback bernomor 202607001 beserta pengguna, "
                    "tanggal, cabang, dan status Open. Nomor feedback dapat dipilih untuk "
                    "membuka percakapan dan menindaklanjuti masukan."
                ),
            ),
            (
                "21-feedback-form-data.png",
                "Gambar 4.26 Tampilan Form Tambah Feedback dengan Topik",
                (
                    "Gambar 4.26 memperlihatkan dialog Tambah Feedback yang telah berisi topik "
                    "mengenai peningkatan notifikasi stok minimum. Tombol Submit membuat ruang "
                    "percakapan baru untuk topik tersebut."
                ),
            ),
            (
                "22-feedback-detail-data.png",
                "Gambar 4.27 Tampilan Detail Percakapan Feedback",
                (
                    "Gambar 4.27 menunjukkan nomor dan topik feedback, status Open, serta pesan "
                    "yang telah dikirim mengenai peringatan stok minimum pada dashboard. Area "
                    "pesan menyediakan pengiriman teks atau lampiran gambar."
                ),
            ),
        ],
    },
    {
        "heading": "4.1.11 Halaman Plant Management",
        "body": (
            "Menu Plant Management mengelola referensi lokasi yang digunakan pada akun dan "
            "transaksi. Daftar, form terisi, serta validasi kode dan nama plant ditunjukkan "
            "pada Gambar 4.28 sampai dengan Gambar 4.30."
        ),
        "figures": [
            (
                "11-plants-data.png",
                "Gambar 4.28 Tampilan Plant Management dengan Data Lokasi",
                (
                    "Gambar 4.28 menampilkan kode, nama plant, kota, provinsi, dan alamat dari "
                    "beberapa lokasi organisasi. Tombol Edit dan Remove disediakan untuk "
                    "pemeliharaan referensi lokasi."
                ),
            ),
            (
                "20-plant-form-data.png",
                "Gambar 4.29 Tampilan Form Plant dengan Data Lengkap",
                (
                    "Gambar 4.29 menunjukkan data plant Pusat Distribusi Malang dengan kode "
                    "PDM, kota Malang, provinsi Jawa Timur, dan alamat lengkap. Data plant "
                    "selanjutnya dapat dipilih pada profil pengguna dan dokumen transaksi."
                ),
            ),
            (
                "E08-plant-validation.png",
                "Gambar 4.30 Validasi Kesalahan Data Plant",
                (
                    "Gambar 4.30 memperlihatkan nama plant yang telah digunakan serta kode yang "
                    "mengandung karakter tidak diizinkan. Sistem menampilkan peringatan umum "
                    "dan pesan khusus pada kolom Plant Name serta Plant Code."
                ),
            ),
        ],
    },
    {
        "heading": "4.1.12 Halaman Reports",
        "body": (
            "Menu Reports menyediakan laporan master dan transaksi dengan filter sesuai jenis "
            "laporan. Hasil laporan dapat ditampilkan, dicetak ke PDF, atau diekspor ke Excel. "
            "Alur lengkap pelaporan ditunjukkan pada Gambar 4.31 sampai dengan Gambar 4.36."
        ),
        "figures": [
            (
                "12-reports-menu.png",
                "Gambar 4.31 Tampilan Menu Reports",
                (
                    "Gambar 4.31 menunjukkan pilihan laporan pengguna, item, barang masuk, "
                    "permintaan, pengeluaran, selisih stok, stok minimum, moving average, "
                    "persediaan gudang, dan inventory batch. Setiap kartu mengarahkan pengguna "
                    "ke filter atau hasil laporan yang sesuai."
                ),
            ),
            (
                "27-report-date-filter-data.png",
                "Gambar 4.32 Tampilan Filter Rentang Tanggal Laporan",
                (
                    "Gambar 4.32 memperlihatkan From Date 1 Juli 2026 dan To Date 25 Juli 2026 "
                    "telah terisi pada dialog Input Date Range. Rentang ini membatasi transaksi "
                    "yang dimuat pada hasil laporan."
                ),
            ),
            (
                "25-report-filtered-data.png",
                "Gambar 4.33 Tampilan Hasil Laporan Barang Masuk Berdasarkan Tanggal",
                (
                    "Gambar 4.33 menunjukkan hasil filter berupa baris penerimaan barang yang "
                    "berisi nomor dokumen, tanggal, item, kuantitas, tanggal kedaluwarsa, harga, "
                    "admin, nomor PO, dan keterangan. Tombol Print dan Export tersedia di bagian "
                    "atas hasil laporan."
                ),
            ),
            (
                "23-report-item-list-data.png",
                "Gambar 4.34 Tampilan Laporan Item Master Data",
                (
                    "Gambar 4.34 memperlihatkan laporan item yang telah berisi nama, kelompok, "
                    "satuan, harga, tanggal kedaluwarsa aktif terdekat, total stok, jumlah batch, "
                    "status, serta tanggal pembuatan dan pembaruan. Tombol Print dan Export "
                    "digunakan untuk menghasilkan berkas laporan."
                ),
            ),
            (
                "24-report-print-pdf.png",
                "Gambar 4.35 Tampilan Print Report dalam Format PDF",
                (
                    "Gambar 4.35 menunjukkan pratinjau PDF laporan Item Master Data pada "
                    "penampil peramban, termasuk dua halaman laporan dan kontrol cetak serta "
                    "unduh. Susunan kolom pada PDF mempertahankan data laporan agar siap "
                    "dicetak atau disimpan."
                ),
            ),
            (
                "26-report-export-excel.png",
                "Gambar 4.36 Tampilan Hasil Export Report ke Excel",
                (
                    "Gambar 4.36 memperlihatkan berkas Excel hasil ekspor yang berisi seluruh "
                    "baris Item Master Data dan kolom laporan yang sama dengan tampilan aplikasi. "
                    "Format lembar kerja memungkinkan pengguna melakukan penyaringan, pengolahan, "
                    "atau pengarsipan data lebih lanjut."
                ),
            ),
        ],
    },
    {
        "heading": "4.1.13 Halaman Profile",
        "body": (
            "Halaman Profile digunakan untuk melihat dan memperbarui data akun sendiri. "
            "Tampilan data profil serta validasi konfirmasi kata sandi ditunjukkan pada "
            "Gambar 4.37 dan Gambar 4.38."
        ),
        "figures": [
            (
                "13-profile-data.png",
                "Gambar 4.37 Tampilan Profile dengan Data Pengguna",
                (
                    "Gambar 4.37 menunjukkan profil Sam Martin yang telah memuat nama, alamat "
                    "surel, cabang, departemen, dan lisensi. Pengguna dapat memperbarui informasi "
                    "tersebut serta mengganti kata sandi melalui halaman yang sama."
                ),
            ),
            (
                "E10-profile-password-mismatch.png",
                "Gambar 4.38 Validasi Konfirmasi Kata Sandi pada Profile",
                (
                    "Gambar 4.38 memperlihatkan nilai New Password dan Confirm Password tidak "
                    "sama. Sistem membatalkan perubahan dan menampilkan pesan bahwa konfirmasi "
                    "kata sandi tidak cocok sehingga kata sandi lama tetap dipertahankan."
                ),
            ),
        ],
    },
]


def normalize(text):
    return " ".join((text or "").split())


def find_paragraph(document, text):
    wanted = normalize(text)
    for paragraph in document.paragraphs:
        if normalize(paragraph.text) == wanted:
            return paragraph
    raise ValueError(f"Paragraph not found: {text}")


def copy_paragraph_properties(source, target):
    source_properties = source._p.pPr
    if source_properties is None:
        return
    target_properties = target._p.pPr
    if target_properties is not None:
        target._p.remove(target_properties)
    target._p.insert(0, deepcopy(source_properties))


def set_keep_with_next(paragraph, enabled=True):
    properties = paragraph._p.get_or_add_pPr()
    existing = properties.find(qn("w:keepNext"))
    if enabled and existing is None:
        properties.append(OxmlElement("w:keepNext"))
    elif not enabled and existing is not None:
        properties.remove(existing)


def insert_text_before(target, text, template, style=None):
    paragraph = target.insert_paragraph_before(text, style=style or template.style)
    copy_paragraph_properties(template, paragraph)
    return paragraph


def insert_figure_before(
    target,
    image_path,
    caption,
    explanation,
    image_template,
    caption_template,
    body_template,
):
    image_paragraph = target.insert_paragraph_before()
    copy_paragraph_properties(image_template, image_paragraph)
    image_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    image_paragraph.paragraph_format.keep_with_next = True
    image_paragraph.paragraph_format.page_break_before = False
    image_run = image_paragraph.add_run()
    shape = image_run.add_picture(str(image_path), width=Inches(5.45))
    shape._inline.docPr.set("descr", caption)

    caption_paragraph = target.insert_paragraph_before(
        caption, style=caption_template.style
    )
    copy_paragraph_properties(caption_template, caption_paragraph)
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_paragraph.paragraph_format.keep_together = True
    caption_paragraph.paragraph_format.keep_with_next = True
    caption_paragraph.paragraph_format.page_break_before = False

    explanation_paragraph = target.insert_paragraph_before(
        explanation, style=body_template.style
    )
    copy_paragraph_properties(body_template, explanation_paragraph)
    explanation_paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    explanation_paragraph.paragraph_format.keep_together = True
    explanation_paragraph.paragraph_format.space_after = Pt(6)


document = Document(INPUT_PATH)

chapter_intro = find_paragraph(
    document,
    (
        "Implementasi merupakan tahap penerapan rancangan menjadi sistem yang dapat digunakan "
        "dalam proses operasional. Bab ini menjelaskan implementasi antarmuka dan fungsi pada "
        "setiap menu ATKCPS berdasarkan aplikasi yang telah dikembangkan, kemudian dilanjutkan "
        "dengan pengujian black box serta evaluasi menggunakan System Usability Scale (SUS) "
        "dan ISO/IEC 9126-3."
    ),
)
chapter_intro.text = (
    "Implementasi merupakan tahap penerapan rancangan menjadi sistem yang dapat digunakan "
    "dalam proses operasional. Bab ini menjelaskan implementasi antarmuka dan fungsi pada "
    "setiap menu ATKCPS berdasarkan aplikasi yang telah dikembangkan, termasuk tampilan data, "
    "penanganan kesalahan input, pencetakan laporan PDF, dan ekspor laporan Excel. Pembahasan "
    "kemudian dilanjutkan dengan pengujian black box serta evaluasi menggunakan System "
    "Usability Scale (SUS) dan ISO/IEC 9126-3."
)

implementation_heading = find_paragraph(document, "4.1 Implementasi Sistem")
evaluation_heading = find_paragraph(document, "4.2 Pengujian Dan Evaluasi Sistem")
heading_three_template = find_paragraph(document, "4.1.1 Halaman Login")
body_template = find_paragraph(
    document,
    (
        "Halaman login menjadi gerbang autentikasi sebelum pengguna mengakses sistem. "
        "Pengguna memasukkan alamat surel dan kata sandi, dapat memilih opsi Remember Me, "
        "serta menggunakan tautan pemulihan kata sandi apabila kredensial tidak dapat "
        "diingat. Sistem memvalidasi kredensial dan membentuk sesi sesuai akun serta hak "
        "akses pengguna. Tampilan halaman login ditunjukkan pada Gambar 4.1."
    ),
)
caption_template = find_paragraph(document, "Gambar 4.1 Tampilan Halaman Login")
image_element = caption_template._p.getprevious()
image_template = document.paragraphs[0]
for paragraph in document.paragraphs:
    if paragraph._p is image_element:
        image_template = paragraph
        break

cursor = implementation_heading._p.getnext()
while cursor is not None and cursor is not evaluation_heading._p:
    next_cursor = cursor.getnext()
    cursor.getparent().remove(cursor)
    cursor = next_cursor

set_keep_with_next(implementation_heading)
intro = insert_text_before(
    evaluation_heading,
    (
        "Aplikasi ATKCPS dibangun menggunakan PHP dengan framework Laravel, Blade sebagai "
        "template antarmuka, Bootstrap dan AdminLTE untuk komponen tampilan, serta MySQL "
        "sebagai basis data. Sistem menerapkan autentikasi dan pembatasan menu sesuai lisensi "
        "pengguna. Dokumentasi berikut menggunakan data operasional contoh pada setiap daftar "
        "dan form agar alur normal maupun respons validasi dapat diamati secara jelas."
    ),
    body_template,
)
intro.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

figure_count = 0
for section in SECTIONS:
    heading = insert_text_before(
        evaluation_heading,
        section["heading"],
        heading_three_template,
        style=heading_three_template.style,
    )
    set_keep_with_next(heading)
    body = insert_text_before(
        evaluation_heading,
        section["body"],
        body_template,
        style=body_template.style,
    )
    body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for filename, caption, explanation in section["figures"]:
        image_path = SCREENSHOT_DIR / filename
        if not image_path.exists():
            raise FileNotFoundError(image_path)
        insert_figure_before(
            evaluation_heading,
            image_path,
            caption,
            explanation,
            image_template,
            caption_template,
            body_template,
        )
        figure_count += 1

document.save(OUTPUT_PATH)
print(f"sections={len(SECTIONS)}")
print(f"figures={figure_count}")
print(OUTPUT_PATH)
