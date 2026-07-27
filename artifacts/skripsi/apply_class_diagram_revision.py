#!/usr/bin/env python3
"""Replace the small Class Diagram with three detailed diagram figures."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches

from apply_revision3 import (
    add_before,
    clone_paragraph_format,
    insert_figure_before,
    keep_all_figures_with_captions,
    normalized,
    replace_text_nodes,
    set_on_off,
    set_picture_alt_text,
)


def clear_paragraph_content(paragraph) -> None:
    """Remove all paragraph content while preserving its paragraph properties."""
    for child in list(paragraph._p):
        if child.tag != qn("w:pPr"):
            paragraph._p.remove(child)


def main() -> None:
    if len(sys.argv) != 6:
        raise SystemExit(
            "Usage: apply_class_diagram_revision.py "
            "INPUT.docx DIAGRAM1.png DIAGRAM2.png DIAGRAM3.png OUTPUT.docx"
        )

    input_path, diagram1, diagram2, diagram3, output_path = map(
        Path, sys.argv[1:]
    )
    for path in (input_path, diagram1, diagram2, diagram3):
        if not path.exists():
            raise FileNotFoundError(path)

    doc = Document(input_path)
    paragraphs = doc.paragraphs

    class_heading = next(
        paragraph
        for paragraph in paragraphs
        if paragraph.style.name == "Heading 4"
        and normalized(paragraph.text) == "Class Diagram"
    )
    class_intro = next(
        paragraph
        for paragraph in paragraphs
        if normalized(paragraph.text).startswith(
            "Gambaran mengenai entitas serta struktur kelas"
        )
    )
    old_caption = next(
        paragraph
        for paragraph in paragraphs
        if normalized(paragraph.text) == "Gambar 3.17 Class Diagram"
        and paragraph.style.name == "Caption Gambar"
    )
    old_image = next(
        paragraph
        for paragraph in paragraphs
        if paragraph._p.getnext() is old_caption._p
        and paragraph._p.xpath(".//w:drawing")
    )
    chapter4 = next(
        paragraph
        for paragraph in paragraphs
        if normalized(paragraph.text) == "BAB IV DEPLOYMENT, DELIVERY & FEEDBACK"
    )

    old_caption_index = paragraphs.index(old_caption)
    chapter4_index = paragraphs.index(chapter4)

    # Three Class Diagram figures occupy 3.17–3.19. Shift every existing
    # Chapter III figure at 3.18 or later by two, including body references.
    shift_pattern = re.compile(r"\bGambar 3\.(\d+)\b")
    shifted = 0
    for paragraph in paragraphs[old_caption_index + 1 : chapter4_index]:
        if not shift_pattern.search(paragraph.text):
            continue

        def replacement(match: re.Match[str]) -> str:
            number = int(match.group(1))
            return (
                f"Gambar 3.{number + 2}"
                if number >= 18
                else match.group(0)
            )

        shifted += replace_text_nodes(paragraph, shift_pattern, replacement)

    new_intro = (
        "Class diagram sistem dibagi menjadi tiga bagian agar atribut, operasi, "
        "dan relasi antarkelas dapat dibaca dengan jelas. Bagian pertama memuat "
        "master data dan hak akses pengguna, bagian kedua memuat transaksi "
        "inventori, sedangkan bagian ketiga memuat fitur feedback dan chat. "
        "Rincian ketiga bagian tersebut disajikan pada Gambar 3.17 sampai dengan "
        "Gambar 3.19."
    )
    replace_text_nodes(class_intro, re.compile(r"[\s\S]+"), new_intro)
    class_intro.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    caption1 = (
        "Gambar 3.17 Class Diagram Bagian 1: Master Data dan Hak Akses"
    )
    replace_text_nodes(
        old_caption,
        re.compile(r"^Gambar 3\.17 Class Diagram$"),
        caption1,
    )
    old_caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_on_off(old_caption, "keepLines")

    clear_paragraph_content(old_image)
    old_image.alignment = WD_ALIGN_PARAGRAPH.CENTER
    shape = old_image.add_run().add_picture(str(diagram1), width=Inches(5.45))
    set_picture_alt_text(shape, caption1)
    set_on_off(old_image, "keepNext")
    set_on_off(old_image, "keepLines")

    # Use the paragraph immediately after the old caption as the insertion
    # anchor, preserving the document's existing flow.
    anchor_element = old_caption._p.getnext()
    if anchor_element is None or anchor_element.tag != qn("w:p"):
        raise RuntimeError("Insertion anchor after Class Diagram was not found")
    anchor = next(
        paragraph for paragraph in doc.paragraphs
        if paragraph._p is anchor_element
    )

    explanation1 = add_before(
        doc,
        anchor,
        (
            "Gambar 3.17 menunjukkan struktur kelas master dan pembagian hak "
            "akses pengguna. ItemGroup berelasi dengan Item sebagai referensi "
            "pengelompokan barang, sedangkan MovingAverage menyimpan pergerakan "
            "kuantitas serta saldo item. Plant berelasi dengan User, kemudian "
            "Administrator, Manager, HR Admin, dan Staff menjadi turunan User "
            "dengan operasi yang disesuaikan terhadap kewenangan masing-masing."
        ),
        style="Normal",
        source=class_intro,
    )
    explanation1.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    insert_figure_before(
        doc,
        anchor,
        diagram2,
        "Gambar 3.18 Class Diagram Bagian 2: Transaksi Inventori",
        (
            "Gambar 3.18 menggambarkan hubungan kelas pada transaksi inventori. "
            "BarangMasuk, Permintaan, Pengeluaran, dan Selisih terhubung dengan "
            "Item serta User. Permintaan menjadi dasar pembentukan Pengeluaran, "
            "sementara atribut nomor dokumen, tanggal, kuantitas, harga, status, "
            "dan keterangan mendukung pencatatan serta penelusuran perubahan stok."
        ),
        Inches(5.20),
        old_image,
        old_caption,
        class_intro,
    )

    insert_figure_before(
        doc,
        anchor,
        diagram3,
        "Gambar 3.19 Class Diagram Bagian 3: Feedback dan Chat",
        (
            "Gambar 3.19 memperlihatkan struktur kelas untuk komunikasi pengguna. "
            "Feedback terhubung dengan User sebagai pembuat atau pengelola "
            "masukan, sedangkan Chat menyimpan rangkaian pesan dalam satu "
            "feedback. Kelas Chat juga merekam pengirim, jenis pesan teks atau "
            "gambar, lokasi berkas gambar, dan status pesan telah dibaca."
        ),
        Inches(3.35),
        old_image,
        old_caption,
        class_intro,
    )

    paired = keep_all_figures_with_captions(doc)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output_path)

    print(f"Saved: {output_path}")
    print(f"Chapter III figure references shifted: {shifted}")
    print(f"Figure/caption pairs protected: {paired}")
    print(f"Class heading retained: {normalized(class_heading.text)}")


if __name__ == "__main__":
    main()
