from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches


BASE_DIR = Path("/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi")
INPUT_PATH = BASE_DIR / "SKRIPSI DIMAS TRI M - WORKING.docx"
OUTPUT_PATH = BASE_DIR / "SKRIPSI DIMAS TRI M - UPDATED BAB IV.docx"
SCREENSHOT_DIR = BASE_DIR / "screenshots"


SECTIONS = [
    {
        "heading": "4.1.1 Halaman Login",
        "body": (
            "Halaman login menjadi gerbang autentikasi sebelum pengguna mengakses sistem. "
            "Pengguna memasukkan alamat surel dan kata sandi, dapat memilih opsi Remember Me, "
            "serta menggunakan tautan pemulihan kata sandi apabila kredensial tidak dapat "
            "diingat. Sistem memvalidasi kredensial dan membentuk sesi sesuai akun serta hak "
            "akses pengguna. Tampilan halaman login ditunjukkan pada Gambar 4.1."
        ),
        "figures": [
            ("01-login.png", "Gambar 4.1 Tampilan Halaman Login"),
        ],
    },
    {
        "heading": "4.1.2 Halaman Dashboard",
        "body": (
            "Dashboard menyajikan ringkasan kondisi operasional dalam bentuk kartu informasi "
            "dan tabel pemantauan. Informasi yang ditampilkan meliputi permintaan baru, terbuka, "
            "terlambat, selesai, dan ditolak; jumlah pengguna; pengeluaran yang masih terbuka; "
            "barang masuk yang dibatalkan; feedback baru; batch kedaluwarsa atau mendekati "
            "kedaluwarsa; serta barang yang berada di bawah batas minimum. Tautan More info "
            "mengarahkan pengguna ke data rinci sesuai indikator. Tampilan dashboard "
            "ditunjukkan pada Gambar 4.2."
        ),
        "figures": [
            ("02-dashboard.png", "Gambar 4.2 Tampilan Halaman Dashboard"),
        ],
    },
    {
        "heading": "4.1.3 Halaman Users",
        "body": (
            "Menu Users hanya tersedia bagi administrator untuk mengelola akun pengguna. "
            "Halaman ini menampilkan nama, alamat surel, plant atau cabang, departemen, dan "
            "jenis lisensi pengguna. Administrator dapat melakukan pencarian, mengubah data "
            "akun dan hak akses, serta menghapus akun dengan tetap memperhatikan keterkaitan "
            "data transaksi. Tampilan menu Users ditunjukkan pada Gambar 4.3."
        ),
        "figures": [
            ("03-users.png", "Gambar 4.3 Tampilan Halaman Users"),
        ],
    },
    {
        "heading": "4.1.4 Halaman Item Master Data",
        "body": (
            "Menu Item Master Data digunakan untuk mengelola referensi barang ATK. Data yang "
            "ditampilkan mencakup nama barang, kelompok barang, satuan, harga, tanggal "
            "kedaluwarsa aktif terdekat, total stok yang tersedia, jumlah batch aktif, batas "
            "minimum, dan status barang. Fitur yang tersedia meliputi pencarian, pengurutan "
            "kolom, penambahan dan perubahan data, aktivasi atau inaktivasi barang, impor data "
            "melalui berkas Excel, serta pengelolaan kelompok barang. Tampilan daftar item, "
            "form tambah item, dan pengelolaan kelompok item masing-masing ditunjukkan pada "
            "Gambar 4.4 sampai dengan Gambar 4.6."
        ),
        "figures": [
            ("04-item-master-data.png", "Gambar 4.4 Tampilan Halaman Item Master Data"),
            ("14-item-add.png", "Gambar 4.5 Tampilan Form Tambah Item"),
            ("15-item-groups.png", "Gambar 4.6 Tampilan Pengelolaan Item Groups"),
        ],
    },
    {
        "heading": "4.1.5 Halaman Inventory Batches",
        "body": (
            "Menu Inventory Batches menampilkan ketersediaan stok pada tingkat batch untuk "
            "mendukung ketertelusuran persediaan. Setiap baris memuat item, nomor batch, dokumen "
            "barang masuk sebagai sumber, tanggal penerimaan, tanggal kedaluwarsa, kuantitas "
            "awal, sisa kuantitas, dan status batch. Pengguna dapat mengatur jumlah baris per "
            "halaman serta mengurutkan data berdasarkan kolom. Data ini menjadi dasar alokasi "
            "pengeluaran dengan prinsip First Expired First Out (FEFO). Tampilan menu Inventory "
            "Batches ditunjukkan pada Gambar 4.7."
        ),
        "figures": [
            ("05-inventory-batches.png", "Gambar 4.7 Tampilan Halaman Inventory Batches"),
        ],
    },
    {
        "heading": "4.1.6 Halaman Barang Masuk",
        "body": (
            "Menu Barang Masuk digunakan untuk mencatat penerimaan ATK ke gudang. Pengguna "
            "berwenang dapat mencari dokumen, menambahkan penerimaan, membuka rincian, "
            "menyetujui, membatalkan, atau melakukan pembatalan lanjutan sesuai status dokumen. "
            "Pada form tambah, setiap baris memuat item, tanggal kedaluwarsa, kuantitas, dan "
            "subtotal. Dokumen yang disetujui membentuk batch persediaan sehingga sumber, umur, "
            "dan sisa stok dapat ditelusuri. Tampilan daftar dan form tambah Barang Masuk "
            "ditunjukkan pada Gambar 4.8 dan Gambar 4.9."
        ),
        "figures": [
            ("06-barang-masuk.png", "Gambar 4.8 Tampilan Halaman Barang Masuk"),
            ("16-barang-masuk-add.png", "Gambar 4.9 Tampilan Form Tambah Barang Masuk"),
        ],
    },
    {
        "heading": "4.1.7 Halaman Permintaan",
        "body": (
            "Menu Permintaan digunakan oleh pengguna untuk mengajukan kebutuhan ATK. Pengguna "
            "memilih kelompok dan item, memasukkan kuantitas serta tanggal jatuh tempo, kemudian "
            "menambahkan keterangan permintaan. Daftar permintaan menampilkan nomor dokumen, "
            "pemohon, tanggal dokumen, jatuh tempo, plant, status, dan tindakan. Pengguna "
            "berwenang dapat menolak, menutup, membuka kembali, melihat rincian, atau meneruskan "
            "permintaan terbuka menjadi pengeluaran barang. Tampilan daftar dan form tambah "
            "Permintaan ditunjukkan pada Gambar 4.10 dan Gambar 4.11."
        ),
        "figures": [
            ("07-permintaan.png", "Gambar 4.10 Tampilan Halaman Permintaan"),
            ("17-permintaan-add.png", "Gambar 4.11 Tampilan Form Tambah Permintaan"),
        ],
    },
    {
        "heading": "4.1.8 Halaman Pengeluaran Barang",
        "body": (
            "Menu Pengeluaran Barang mencatat distribusi ATK berdasarkan permintaan yang telah "
            "terbuka. Proses tambah diawali dengan memasukkan nomor permintaan agar sistem "
            "mengambil item, pemohon, jumlah terbuka, dan ketersediaan stok yang sesuai. Saat "
            "dokumen disimpan, sistem memvalidasi kuantitas, mengalokasikan stok dari batch "
            "aktif dengan urutan FEFO, mencatat hubungan alokasi batch, dan memperbarui sisa "
            "stok. Daftar pengeluaran dapat dicari, diurutkan, dibuka rinciannya, dirilis, atau "
            "dibatalkan sesuai status. Tampilan daftar dan dialog tambah Pengeluaran Barang "
            "ditunjukkan pada Gambar 4.12 dan Gambar 4.13."
        ),
        "figures": [
            ("08-pengeluaran-barang.png", "Gambar 4.12 Tampilan Halaman Pengeluaran Barang"),
            ("18-pengeluaran-add.png", "Gambar 4.13 Dialog Tambah Pengeluaran Barang"),
        ],
    },
    {
        "heading": "4.1.9 Halaman Selisih Stock",
        "body": (
            "Menu Selisih Stock mendukung pencatatan penyesuaian hasil stock opname. Dokumen "
            "selisih memuat item, kuantitas penyesuaian, batch, tanggal kedaluwarsa, dan "
            "keterangan. Setelah diajukan, dokumen dapat diperiksa, disunting, disetujui, atau "
            "ditolak oleh pengguna berwenang. Persetujuan memperbarui saldo batch dan "
            "menghasilkan riwayat pergerakan stok sehingga koreksi persediaan tetap dapat "
            "diaudit. Tampilan daftar dan form tambah Selisih Stock ditunjukkan pada Gambar "
            "4.14 dan Gambar 4.15."
        ),
        "figures": [
            ("09-selisih-stock.png", "Gambar 4.14 Tampilan Halaman Selisih Stock"),
            ("19-selisih-add.png", "Gambar 4.15 Tampilan Form Tambah Selisih Stock"),
        ],
    },
    {
        "heading": "4.1.10 Halaman Feedback",
        "body": (
            "Menu Feedback menjadi sarana komunikasi pengguna mengenai pertanyaan, kendala, "
            "atau masukan terhadap aplikasi. Pengguna dapat membuat feedback, melakukan "
            "pencarian berdasarkan nomor atau pengguna, membuka percakapan, mengirim pesan "
            "teks maupun gambar, dan menutup feedback setelah ditangani. Pesan yang belum "
            "dibaca juga ditampilkan melalui notifikasi pada bagian atas aplikasi. Tampilan "
            "menu Feedback ditunjukkan pada Gambar 4.16."
        ),
        "figures": [
            ("10-feedback.png", "Gambar 4.16 Tampilan Halaman Feedback"),
        ],
    },
    {
        "heading": "4.1.11 Halaman Plant Management",
        "body": (
            "Menu Plant Management digunakan untuk mengelola lokasi organisasi yang terhubung "
            "dengan akun dan transaksi. Data plant meliputi kode, nama, kota, provinsi, dan "
            "alamat. Pengguna berwenang dapat menambahkan, mengubah, dan menghapus plant, "
            "sedangkan hubungan plant pada akun digunakan untuk menampilkan cabang pemohon "
            "dalam permintaan, pengeluaran, serta laporan. Tampilan daftar dan form tambah Plant "
            "Management ditunjukkan pada Gambar 4.17 dan Gambar 4.18."
        ),
        "figures": [
            ("11-plant-management.png", "Gambar 4.17 Tampilan Halaman Plant Management"),
            ("20-plant-add.png", "Gambar 4.18 Tampilan Form Tambah Plant"),
        ],
    },
    {
        "heading": "4.1.12 Halaman Reports",
        "body": (
            "Menu Reports menyediakan laporan List User, List Item Master Data, Barang Masuk "
            "By Date, Permintaan By Date, Pengeluaran By Date, Permintaan By Requester, "
            "Pengeluaran By Requester, Selisih Stock By Date, Minimum Qty Items, Item Moving "
            "Average, Inventory In Warehouse, Item Moving Average By Item, dan Inventory Batch. "
            "Laporan dapat menggunakan filter rentang tanggal, pengguna, atau item sesuai jenis "
            "laporan. Hasil yang tersedia dapat ditampilkan di layar dan, sesuai jenis laporan, "
            "dicetak ke PDF atau diekspor ke Excel. Tampilan seluruh pilihan laporan dan contoh "
            "dialog filter tanggal ditunjukkan pada Gambar 4.19 dan Gambar 4.20."
        ),
        "figures": [
            ("21-reports-full.png", "Gambar 4.19 Tampilan Seluruh Pilihan Reports"),
            ("22-report-date-filter.png", "Gambar 4.20 Dialog Filter Rentang Tanggal Laporan"),
        ],
    },
    {
        "heading": "4.1.13 Halaman Profile",
        "body": (
            "Halaman Profile dapat diakses melalui nama pengguna pada sidebar maupun navbar. "
            "Halaman ini menampilkan dan memperbarui informasi akun, yaitu nama, alamat surel, "
            "kata sandi, plant atau cabang, departemen, dan lisensi sesuai kewenangan pengguna. "
            "Perubahan kata sandi menggunakan kolom konfirmasi untuk mengurangi kesalahan input. "
            "Tampilan halaman Profile ditunjukkan pada Gambar 4.21."
        ),
        "figures": [
            ("13-profile.png", "Gambar 4.21 Tampilan Halaman Profile"),
        ],
    },
]


def find_paragraph(document, text):
    for paragraph in document.paragraphs:
        if paragraph.text.strip() == text:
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


def insert_figure_before(target, image_path, caption, image_template, caption_template):
    image_paragraph = target.insert_paragraph_before()
    copy_paragraph_properties(image_template, image_paragraph)
    image_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    image_paragraph.paragraph_format.keep_with_next = True
    image_paragraph.paragraph_format.page_break_before = False
    run = image_paragraph.add_run()
    shape = run.add_picture(str(image_path), width=Inches(5.45))
    shape._inline.docPr.set("descr", caption)

    caption_paragraph = target.insert_paragraph_before(
        caption, style=caption_template.style
    )
    copy_paragraph_properties(caption_template, caption_paragraph)
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_paragraph.paragraph_format.keep_together = True
    caption_paragraph.paragraph_format.keep_with_next = False
    caption_paragraph.paragraph_format.page_break_before = False
    return image_paragraph, caption_paragraph


document = Document(INPUT_PATH)

chapter_intro = find_paragraph(
    document,
    (
        "Implementasi pada rancangan sistem adalah fase utama pada siklus perancangan "
        "sistem yang mengubah rencana dan desain menjadi realitas yang berfungsi. Penting "
        "untuk mengikuti langkah-langkah yang baik dalam implementasi dan memastikan "
        "kualitas sistem yang dihasilkan agar sesuai dengan tujuan dan kebutuhan awal. "
        "Pada fase implementasi, sistem akan dibuat mengikuti  rancangan yang telah "
        "ditentukan sebelumnya. Dalam bab ini akan dilanjutkan tahapan dari bab sebelumnya "
        "yaitu pengkodean aplikasi, pengujian, dan evaluasi sistem meberbantuan  Blackbox "
        "Testing, System Usability Scale (SUS), serta ISO 9126-3."
    ),
)
chapter_intro.text = (
    "Implementasi merupakan tahap penerapan rancangan menjadi sistem yang dapat digunakan "
    "dalam proses operasional. Bab ini menjelaskan implementasi antarmuka dan fungsi pada "
    "setiap menu ATKCPS berdasarkan aplikasi yang telah dikembangkan, kemudian dilanjutkan "
    "dengan pengujian black box serta evaluasi menggunakan System Usability Scale (SUS) "
    "dan ISO/IEC 9126-3."
)

implementation_heading = find_paragraph(document, "4.1 Pengkodean Sistem")
evaluation_heading = find_paragraph(document, "4.2 Pengujian Dan Evaluasi Sistem")

body_template = find_paragraph(
    document,
    (
        "Pembangunan sistem informasi pemantauan persediaan ATK ini mengandalkan bahasa "
        "pemrograman PHP dengan framework Laravel versi 9. Perancangan antarmuka pengguna "
        "(user interface) didukung oleh framework Vue.js versi 3 dan library Bootstrap CSS, "
        "sementara pengolahan basis data menggunakan MySQL serta web server Laragon. "
        "Penggunaan framework maupun library ini diharapkan dapat mempercepat proses "
        "pembangunan aplikasi serta mempermudah maintenance kedepannya. Contoh kode program "
        "untuk halaman login disajikan dengan Gambar 4.1 di bawah."
    ),
)
heading_three_template = find_paragraph(document, "4.1.1 Halaman Login")
image_template = document.paragraphs[684]
caption_template = find_paragraph(document, "Gambar 4.2 Tampilan Halaman Login")

cursor = implementation_heading._p.getnext()
while cursor is not None and cursor is not evaluation_heading._p:
    next_cursor = cursor.getnext()
    cursor.getparent().remove(cursor)
    cursor = next_cursor

implementation_heading.text = "4.1 Implementasi Sistem"
set_keep_with_next(implementation_heading)

intro = insert_text_before(
    evaluation_heading,
    (
        "Aplikasi ATKCPS dibangun menggunakan PHP 8 dengan framework Laravel 10, Blade "
        "sebagai template antarmuka, Bootstrap dan AdminLTE untuk komponen tampilan, serta "
        "MySQL sebagai basis data. Sistem menerapkan autentikasi dan pembatasan menu "
        "berdasarkan lisensi administrator, manager, HR administrator, dan staff. "
        "Implementasi berikut mendokumentasikan seluruh menu utama, fungsi pendukung, serta "
        "tampilan aktual aplikasi."
    ),
    body_template,
)
intro.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

for section in SECTIONS:
    heading = insert_text_before(
        evaluation_heading,
        section["heading"],
        heading_three_template,
        style=heading_three_template.style,
    )
    set_keep_with_next(heading)
    paragraph = insert_text_before(
        evaluation_heading,
        section["body"],
        body_template,
        style=body_template.style,
    )
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for filename, caption in section["figures"]:
        image_path = SCREENSHOT_DIR / filename
        if not image_path.exists():
            raise FileNotFoundError(image_path)
        insert_figure_before(
            evaluation_heading,
            image_path,
            caption,
            image_template,
            caption_template,
        )

document.core_properties.modified = document.core_properties.modified
document.save(OUTPUT_PATH)
print(OUTPUT_PATH)
