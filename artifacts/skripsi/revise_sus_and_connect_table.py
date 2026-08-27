from copy import deepcopy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI SPASI TABEL DAN LAYOUT FINAL.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI PENJELASAN SUS DAN TABEL TERHUBUNG FINAL.docx"
)

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
W = f"{{{NS['w']}}}"

SUS_PARAGRAPHS = [
    (
        "Setelah skor kontribusi dari sepuluh butir pertanyaan dijumlahkan, "
        "total skor tersebut dikalikan dengan 2,5. Faktor pengali ini "
        "mengonversi rentang skor kontribusi 0–40 menjadi rentang skor SUS "
        "0–100. Nilai akhir SUS tidak dimaknai sebagai persentase keberhasilan "
        "setiap fitur, melainkan sebagai indeks persepsi kegunaan yang "
        "memungkinkan hasil penilaian antarpengguna dibandingkan pada skala "
        "yang sama."
    ),
    (
        "Sebagai ilustrasi, apabila total skor kontribusi seorang responden "
        "adalah 34, maka skor SUS responden tersebut adalah 34 × 2,5 = 85. "
        "Penghitungan dilakukan terlebih dahulu untuk setiap responden agar "
        "variasi penilaian tetap dapat diamati. Selanjutnya, seluruh skor SUS "
        "individual dijumlahkan dan dibagi dengan jumlah responden untuk "
        "memperoleh skor rata-rata sistem."
    ),
    (
        "Skor rata-rata tersebut kemudian diinterpretasikan menggunakan "
        "kategori penilaian SUS. Semakin tinggi skor yang diperoleh, semakin "
        "baik tingkat kemudahan penggunaan, konsistensi, dan penerimaan sistem "
        "menurut pengguna. Dalam penelitian ini, hasil SUS digunakan sebagai "
        "dasar evaluasi pengalaman pengguna dan dibaca bersama hasil pengujian "
        "black box serta ISO 9126-3 agar kesimpulan kualitas sistem tidak hanya "
        "bertumpu pada satu jenis pengujian."
    ),
    (
        "Untuk menjaga konsistensi pengolahan data, seluruh jawaban responden "
        "diperiksa kelengkapannya sebelum proses konversi dilakukan. Urutan "
        "butir positif dan negatif dipertahankan sesuai instrumen SUS sehingga "
        "tidak terjadi kesalahan dalam menentukan rumus skor kontribusi. "
        "Prosedur yang sama diterapkan kepada setiap responden agar hasil "
        "perhitungan dapat dibandingkan secara objektif."
    ),
]


def paragraph_text(paragraph):
    return "".join(paragraph.xpath(".//w:t/text()", namespaces=NS))


def replace_paragraph_text(paragraph, text):
    for child in list(paragraph):
        if child.tag != f"{W}pPr":
            paragraph.remove(child)

    run = etree.SubElement(paragraph, f"{W}r")
    text_element = etree.SubElement(run, f"{W}t")
    text_element.text = text


def add_sus_explanation(root):
    matches = [
        paragraph
        for paragraph in root.xpath(".//w:body/w:p", namespaces=NS)
        if paragraph_text(paragraph).startswith(
            "Penghitungan skor SUS dilakukan pada setiap responden"
        )
    ]
    if len(matches) != 1:
        raise RuntimeError(
            "Paragraf penghitungan SUS harus ditemukan tepat satu kali."
        )

    anchor = matches[0]
    parent = anchor.getparent()
    position = parent.index(anchor)

    for offset, text in enumerate(SUS_PARAGRAPHS, start=1):
        paragraph = deepcopy(anchor)
        replace_paragraph_text(paragraph, text)
        parent.insert(position + offset, paragraph)

    # Remove the authored empty spacer immediately before the landscape
    # section break. The section-break paragraph itself remains untouched.
    following = parent[position + len(SUS_PARAGRAPHS) + 1]
    if (
        following.tag == f"{W}p"
        and not paragraph_text(following)
        and not following.xpath("./w:pPr/w:sectPr", namespaces=NS)
    ):
        parent.remove(following)

    return len(SUS_PARAGRAPHS)


def connect_testing_table(root):
    tables = root.xpath(".//w:body/w:tbl", namespaces=NS)
    first_matches = []
    continuation_matches = []

    for table in tables:
        text = "".join(table.xpath(".//w:t/text()", namespaces=NS))
        rows = table.xpath("./w:tr", namespaces=NS)
        if (
            "Antarmuka yang Diuji" in text
            and "Edit data plant" in text
            and "Akses laporan dan filter berdasarkan tanggal" not in text
            and len(rows) == 20
        ):
            first_matches.append(table)
        if (
            "Antarmuka yang Diuji" in text
            and "Akses laporan dan filter berdasarkan tanggal" in text
            and len(rows) == 2
        ):
            continuation_matches.append(table)

    if len(first_matches) != 1 or len(continuation_matches) != 1:
        raise RuntimeError(
            "Dua bagian Tabel 3.4 tidak ditemukan dalam struktur yang diharapkan."
        )

    first_table = first_matches[0]
    continuation = continuation_matches[0]
    continuation_rows = continuation.xpath("./w:tr", namespaces=NS)
    final_row = continuation_rows[-1]

    continuation.remove(final_row)
    first_table.append(final_row)

    parent = continuation.getparent()
    continuation_index = parent.index(continuation)
    previous = parent[continuation_index - 1]
    parent.remove(continuation)

    # Remove the dedicated page-break paragraph used by the former split
    # table. The table can now flow naturally as one logical object.
    if (
        previous.tag == f"{W}p"
        and previous.xpath(".//w:br[@w:type='page']", namespaces=NS)
    ):
        parent.remove(previous)

    # Keep rows 19 and 20 together where the renderer permits it. This
    # encourages the repeated header plus both final rows to move as a unit
    # instead of leaving one isolated data row on the next page.
    rows = first_table.xpath("./w:tr", namespaces=NS)
    row_19 = rows[-2]
    for paragraph in row_19.xpath(".//w:p", namespaces=NS):
        ppr = paragraph.find(f"{W}pPr")
        if ppr is None:
            ppr = etree.Element(f"{W}pPr")
            paragraph.insert(0, ppr)
        if ppr.find(f"{W}keepNext") is None:
            keep_next = etree.Element(f"{W}keepNext")
            paragraph_style = ppr.find(f"{W}pStyle")
            if paragraph_style is None:
                ppr.insert(0, keep_next)
            else:
                ppr.insert(ppr.index(paragraph_style) + 1, keep_next)

    return len(rows)


def main():
    with ZipFile(SOURCE, "r") as source_zip:
        root = etree.fromstring(source_zip.read("word/document.xml"))
        sus_added = add_sus_explanation(root)
        testing_rows = connect_testing_table(root)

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
        connected_tables = [
            table
            for table in check_root.xpath(".//w:body/w:tbl", namespaces=NS)
            if "Akses laporan dan filter berdasarkan tanggal"
            in "".join(table.xpath(".//w:t/text()", namespaces=NS))
        ]
        if len(connected_tables) != 1:
            raise RuntimeError("Tabel pengujian belum menjadi satu tabel.")
        if len(connected_tables[0].xpath("./w:tr", namespaces=NS)) != 21:
            raise RuntimeError("Tabel pengujian tidak berisi header dan 20 baris.")

    print(OUTPUT)
    print(f"Paragraf penjelasan SUS ditambahkan: {sus_added}")
    print(f"Jumlah baris Tabel 3.4 setelah disambungkan: {testing_rows}")
    print(f"Jumlah tabel akhir: {len(check_root.xpath('.//w:tbl', namespaces=NS))}")


if __name__ == "__main__":
    main()
