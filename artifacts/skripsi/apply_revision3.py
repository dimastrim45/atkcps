#!/usr/bin/env python3
"""Apply the coding-system and use-case revisions to the thesis document."""

from __future__ import annotations

import copy
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches


def normalized(text: str) -> str:
    return " ".join(text.split())


def replace_text_nodes(paragraph, pattern: re.Pattern[str], replacement) -> int:
    """Regex-replace text while retaining the formatting of the first text node."""
    current = paragraph.text
    updated, count = pattern.subn(replacement, current)
    if not count:
        return 0

    text_nodes = paragraph._p.xpath(".//w:t")
    if not text_nodes:
        return 0

    # Most document paragraphs use one text node. Replacing the concatenated text
    # also handles references that Word happened to split across runs.
    text_nodes[0].text = updated
    for node in text_nodes[1:]:
        node.text = ""
    return count


def clone_paragraph_format(source, target) -> None:
    source_ppr = source._p.pPr
    if source_ppr is None:
        return
    target_ppr = target._p.get_or_add_pPr()
    target._p.remove(target_ppr)
    target._p.insert(0, copy.deepcopy(source_ppr))


def add_before(doc, target, text: str = "", style: str | None = None, source=None):
    paragraph = doc.add_paragraph()
    target._p.addprevious(paragraph._p)
    if style:
        paragraph.style = style
    if source is not None:
        clone_paragraph_format(source, paragraph)
    if text:
        paragraph.add_run(text)
    return paragraph


def set_on_off(paragraph, tag: str, enabled: bool = True) -> None:
    ppr = paragraph._p.get_or_add_pPr()
    element = ppr.find(qn(f"w:{tag}"))
    if enabled and element is None:
        element = OxmlElement(f"w:{tag}")
        ppr.append(element)
    elif not enabled and element is not None:
        ppr.remove(element)


def set_picture_alt_text(shape, description: str) -> None:
    shape._inline.docPr.set("descr", description)
    shape._inline.docPr.set("title", description)


def insert_figure_before(
    doc,
    target,
    image_path: Path,
    caption_text: str,
    explanation_text: str,
    width,
    image_template,
    caption_template,
    body_template,
) -> None:
    image_paragraph = add_before(doc, target, source=image_template)
    image_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = image_paragraph.add_run()
    shape = run.add_picture(str(image_path), width=width)
    set_picture_alt_text(shape, caption_text)
    set_on_off(image_paragraph, "keepNext")
    set_on_off(image_paragraph, "keepLines")

    caption = add_before(
        doc,
        target,
        caption_text,
        style="Caption Gambar",
        source=caption_template,
    )
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_on_off(caption, "keepLines")

    explanation = add_before(
        doc,
        target,
        explanation_text,
        style="Normal",
        source=body_template,
    )
    explanation.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def next_nonempty_body_paragraph(paragraph):
    element = paragraph._p.getnext()
    while element is not None:
        if element.tag == qn("w:p"):
            text = normalized("".join(element.itertext()))
            if text:
                return element
        elif element.tag == qn("w:tbl"):
            return None
        element = element.getnext()
    return None


def keep_all_figures_with_captions(doc) -> int:
    paired = 0
    for paragraph in doc.paragraphs:
        if not (paragraph._p.xpath(".//w:drawing") or paragraph._p.xpath(".//w:pict")):
            continue
        next_p = next_nonempty_body_paragraph(paragraph)
        if next_p is None:
            continue
        style_id = next_p.get(qn("w:rsidR"))  # harmless access; style read below
        del style_id
        next_text = normalized("".join(next_p.itertext()))
        pstyle = next_p.find("./" + qn("w:pPr") + "/" + qn("w:pStyle"))
        style_val = pstyle.get(qn("w:val")) if pstyle is not None else ""
        if next_text.startswith("Gambar ") or "CaptionGambar" in style_val.replace(" ", ""):
            set_on_off(paragraph, "keepNext")
            set_on_off(paragraph, "keepLines")
            ppr = next_p.find(qn("w:pPr"))
            if ppr is None:
                ppr = OxmlElement("w:pPr")
                next_p.insert(0, ppr)
            if ppr.find(qn("w:keepLines")) is None:
                ppr.append(OxmlElement("w:keepLines"))
            paired += 1
    return paired


def main() -> None:
    if len(sys.argv) != 5:
        raise SystemExit(
            "Usage: apply_revision3.py INPUT.docx VSCODE.png USE_CASE.jpeg OUTPUT.docx"
        )

    input_path, vscode_path, use_case_path, output_path = map(Path, sys.argv[1:])
    for path in (input_path, vscode_path, use_case_path):
        if not path.exists():
            raise FileNotFoundError(path)

    doc = Document(input_path)

    body_paragraphs = doc.paragraphs
    start = next(
        index for index, paragraph in enumerate(body_paragraphs)
        if normalized(paragraph.text) == "BAB IV DEPLOYMENT, DELIVERY & FEEDBACK"
    )
    end = next(
        index for index, paragraph in enumerate(body_paragraphs)
        if normalized(paragraph.text) == "BAB V KESIMPULAN DAN SARAN"
    )

    # Move existing BAB IV figures up by one number to make room for the new
    # coding screenshot as Gambar 4.1.
    figure_replacements = 0
    figure_pattern = re.compile(r"\bGambar 4\.(\d+)\b")
    for paragraph in body_paragraphs[start:end]:
        figure_replacements += replace_text_nodes(
            paragraph,
            figure_pattern,
            lambda match: f"Gambar 4.{int(match.group(1)) + 1}",
        )

    # Restructure BAB IV numbering.
    heading_changes = {
        "4.1 Implementasi Sistem": "4.2 Implementasi Sistem",
        "4.2 Pengujian Dan Evaluasi Sistem": "4.3 Pengujian Dan Evaluasi Sistem",
    }
    subheading_patterns = (
        (re.compile(r"^4\.1\.(\d+)\b"), r"4.2.\1"),
        (re.compile(r"^4\.2\.(\d+)\b"), r"4.3.\1"),
    )
    for paragraph in body_paragraphs[start:end]:
        text = normalized(paragraph.text)
        if text in heading_changes:
            replace_text_nodes(
                paragraph,
                re.compile(r"^" + re.escape(text) + r"$"),
                heading_changes[text],
            )
            continue
        for pattern, replacement in subheading_patterns:
            if pattern.search(text):
                replace_text_nodes(paragraph, pattern, replacement)
                break

    # Make the BAB IV introduction explicitly match the new order.
    intro = next(
        p for p in doc.paragraphs[start:end]
        if normalized(p.text).startswith("Implementasi merupakan tahap penerapan")
    )
    new_intro = (
        "Bab ini diawali dengan pengkodean sistem sebagai tahap menerjemahkan "
        "rancangan menjadi instruksi program. Pembahasan kemudian menjelaskan "
        "implementasi antarmuka dan fungsi pada setiap menu ATKCPS berdasarkan "
        "aplikasi yang telah dikembangkan, termasuk tampilan data, penanganan "
        "kesalahan input, pencetakan laporan PDF, dan ekspor laporan Excel. "
        "Tahap berikutnya memuat pengujian black box serta evaluasi menggunakan "
        "System Usability Scale (SUS) dan ISO/IEC 9126-3."
    )
    replace_text_nodes(intro, re.compile(r"[\s\S]+"), new_intro)

    implementation = next(
        p for p in doc.paragraphs
        if normalized(p.text) == "4.2 Implementasi Sistem"
    )
    image_template = next(
        p for p in doc.paragraphs
        if p._p.xpath(".//w:drawing")
    )
    caption_template = next(
        p for p in doc.paragraphs
        if p.style.name == "Caption Gambar"
    )
    body_template = next(
        p for p in doc.paragraphs
        if p.style.name == "Normal" and len(normalized(p.text)) > 80
    )

    # Correct an existing figure name that was formatted as body text, so it is
    # included in Daftar Gambar together with every other numbered figure.
    legacy_caption = next(
        p for p in doc.paragraphs
        if normalized(p.text) == "Gambar 3.43 Rancangan User Interface Pop up berhasil"
    )
    legacy_caption.style = "Caption Gambar"
    clone_paragraph_format(caption_template, legacy_caption)
    legacy_caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_on_off(legacy_caption, "keepLines")

    coding_heading = add_before(
        doc,
        implementation,
        "4.1 Pengkodean Sistem",
        style="Heading 2",
        source=implementation,
    )
    set_on_off(coding_heading, "keepNext")
    coding_intro = (
        "Pengkodean sistem merupakan tahap menerjemahkan rancangan proses dan "
        "antarmuka menjadi instruksi yang dapat dijalankan oleh aplikasi. ATKCPS "
        "dikembangkan menggunakan PHP dengan framework Laravel dan Blade sebagai "
        "template antarmuka. Salah satu implementasinya terdapat pada berkas "
        "login.blade.php yang membentuk form autentikasi, validasi input, opsi "
        "Remember Me, dan tautan pemulihan kata sandi."
    )
    coding_intro_p = add_before(
        doc,
        implementation,
        coding_intro,
        style="Normal",
        source=body_template,
    )
    coding_intro_p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    insert_figure_before(
        doc,
        implementation,
        vscode_path,
        "Gambar 4.1 Pengkodean Halaman Login pada Visual Studio Code",
        (
            "Gambar 4.1 menunjukkan pengkodean halaman login pada berkas "
            "login.blade.php melalui Visual Studio Code. Kode tersebut membentuk "
            "field alamat surel dan kata sandi, menampilkan pesan validasi, "
            "menyediakan opsi Remember Me, serta mengarahkan pengguna ke proses "
            "login dan pemulihan kata sandi."
        ),
        Inches(4.30),
        image_template,
        caption_template,
        body_template,
    )

    # Add the supplied Use Case Diagram in section 3.4.1, before the actor table.
    use_case_intro = next(
        p for p in doc.paragraphs
        if normalized(p.text).startswith(
            "Gambaran mengenai kapabilitas fungsional dari aplikasi"
        )
    )
    actor_caption = next(
        p for p in doc.paragraphs
        if normalized(p.text) == "Tabel 3.2 Aktor Use Case"
    )
    insert_figure_before(
        doc,
        actor_caption,
        use_case_path,
        "Gambar 3.2 Use Case Diagram Sistem ATKCPS",
        (
            "Gambar 3.2 menunjukkan hubungan antara empat aktor dengan fungsi "
            "yang dapat diakses pada ATKCPS. Administrator memiliki kewenangan "
            "paling luas untuk mengelola pengguna, master data, transaksi, "
            "persediaan, dan laporan; HR Admin menjalankan fungsi operasional "
            "persediaan; Manager melakukan pemantauan, persetujuan, dan akses "
            "laporan; sedangkan Staff mengajukan permintaan, memantau transaksi "
            "sendiri, mengelola profil, serta mengirim feedback."
        ),
        Inches(5.45),
        image_template,
        caption_template,
        use_case_intro,
    )

    paired = keep_all_figures_with_captions(doc)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output_path)

    print(f"Saved: {output_path}")
    print(f"BAB IV figure references shifted: {figure_replacements}")
    print(f"Figure/caption pairs protected: {paired}")


if __name__ == "__main__":
    main()
