#!/usr/bin/env python3

import argparse

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


MAX_BODY_IMAGE_WIDTH = Cm(13.5)


def normalized_text(paragraph):
    return " ".join(paragraph.text.split())


def ensure_child(parent, tag):
    child = parent.find(qn(tag))
    if child is None:
        child = OxmlElement(tag)
        parent.append(child)
    return child


def set_repeat_header(row, enabled=True):
    tr_pr = row._tr.get_or_add_trPr()
    header = tr_pr.find(qn("w:tblHeader"))
    if enabled:
        if header is None:
            header = OxmlElement("w:tblHeader")
            tr_pr.append(header)
        header.set(qn("w:val"), "true")
    elif header is not None:
        tr_pr.remove(header)


def set_cant_split(row, enabled=True):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = tr_pr.find(qn("w:cantSplit"))
    if enabled:
        if cant_split is None:
            cant_split = OxmlElement("w:cantSplit")
            tr_pr.append(cant_split)
        cant_split.set(qn("w:val"), "true")
    elif cant_split is not None:
        tr_pr.remove(cant_split)


def row_is_header_like(row):
    nonempty_cells = 0
    bold_cells = 0
    for cell in row.cells:
        if not " ".join(cell.text.split()):
            continue
        nonempty_cells += 1
        runs = [
            run
            for paragraph in cell.paragraphs
            for run in paragraph.runs
            if run.text.strip()
        ]
        if runs and all(run.bold is True for run in runs):
            bold_cells += 1
    return nonempty_cells >= 2 and bold_cells == nonempty_cells


def normalize_caption_style(document):
    try:
        style = document.styles["Caption Gambar"]
    except KeyError:
        return
    fmt = style.paragraph_format
    fmt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fmt.keep_with_next = False
    fmt.keep_together = True
    fmt.line_spacing = 1.0
    fmt.left_indent = Cm(0)
    fmt.right_indent = Cm(0)
    fmt.first_line_indent = Cm(0)


def normalize_figure_caption(paragraph):
    fmt = paragraph.paragraph_format
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fmt.keep_with_next = False
    fmt.keep_together = True
    fmt.widow_control = True
    fmt.line_spacing = 1.0
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(10)
    fmt.left_indent = Cm(0)
    fmt.right_indent = Cm(0)
    fmt.first_line_indent = Cm(0)


def resize_inline_picture(inline, max_width):
    extent = inline.find(qn("wp:extent"))
    if extent is None:
        return False
    width = int(extent.get("cx"))
    height = int(extent.get("cy"))
    if width <= max_width:
        return False

    scale = max_width / width
    new_width = int(round(width * scale))
    new_height = int(round(height * scale))
    extent.set("cx", str(new_width))
    extent.set("cy", str(new_height))

    for graphic_extent in inline.xpath(".//a:xfrm/a:ext"):
        graphic_extent.set("cx", str(new_width))
        graphic_extent.set("cy", str(new_height))
    return True


def normalize_image_paragraph(paragraph):
    fmt = paragraph.paragraph_format
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fmt.keep_with_next = True
    fmt.keep_together = True
    fmt.widow_control = True
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    fmt.left_indent = Cm(0)
    fmt.right_indent = Cm(0)
    fmt.first_line_indent = Cm(0)

    resized = 0
    for inline in paragraph._p.xpath(".//wp:inline"):
        if resize_inline_picture(inline, int(MAX_BODY_IMAGE_WIDTH)):
            resized += 1
    return resized


def set_table_column_widths(table, widths):
    if len(widths) != len(table.columns):
        raise ValueError("Jumlah lebar kolom tidak sesuai")
    grid_columns = table._tbl.tblGrid.gridCol_lst
    if len(grid_columns) != len(widths):
        raise ValueError("Jumlah grid kolom tidak sesuai")

    for grid_column, width in zip(grid_columns, widths):
        grid_column.set(qn("w:w"), str(width))

    table_width = ensure_child(table._tbl.tblPr, "w:tblW")
    table_width.set(qn("w:w"), str(sum(widths)))
    table_width.set(qn("w:type"), "dxa")

    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            tc_width = ensure_child(cell._tc.get_or_add_tcPr(), "w:tcW")
            tc_width.set(qn("w:w"), str(width))
            tc_width.set(qn("w:type"), "dxa")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_docx")
    parser.add_argument("output_docx")
    args = parser.parse_args()

    document = Document(args.input_docx)
    body_start = next(
        (
            i
            for i, paragraph in enumerate(document.paragraphs)
            if normalized_text(paragraph) == "BAB I PENDAHULUAN"
        ),
        None,
    )
    if body_start is None:
        raise RuntimeError("Awal BAB I tidak ditemukan")

    normalize_caption_style(document)

    image_paragraphs = 0
    resized_images = 0
    figure_captions = 0
    for paragraph in document.paragraphs[body_start:]:
        if paragraph._p.xpath(".//wp:inline"):
            image_paragraphs += 1
            resized_images += normalize_image_paragraph(paragraph)

        if paragraph.style.style_id == "CaptionGambar":
            normalize_figure_caption(paragraph)
            figure_captions += 1

    table_header_rows = {}
    for table_index, table in enumerate(document.tables):
        header_count = 0
        for row_index, row in enumerate(table.rows):
            is_header = row_index < 3 and row_is_header_like(row)
            if row_index == header_count and is_header:
                set_repeat_header(row, True)
                set_cant_split(row, True)
                header_count += 1
            elif row_index >= header_count:
                set_repeat_header(row, False)
                set_cant_split(row, False)
        table_header_rows[table_index] = header_count

    # Tabel 2.5 berada pada halaman lanskap. Kolom tahun yang semula terlalu
    # lebar dipersempit dan ruangnya dialihkan ke judul/permasalahan supaya
    # baris panjang tidak meninggalkan fragmen satu baris pada halaman terakhir.
    if len(document.tables) > 5 and len(document.tables[5].columns) == 5:
        set_table_column_widths(
            document.tables[5],
            [534, 2300, 1100, 3600, 5331],
        )

    # Judul lampiran ini merupakan isi terakhir dokumen. Hindari rangkaian
    # keep-with-next dengan paragraf kosong setelahnya yang dapat memindahkan
    # judul ke halaman baru dan menyisakan hampir seluruh halaman kosong.
    appendix_heading = None
    appendix_item = None
    for paragraph in reversed(document.paragraphs):
        text = normalized_text(paragraph)
        if appendix_item is None and text == "Lampiran 1 Hasil Wawancara":
            appendix_item = paragraph
        elif text == "LAMPIRAN":
            appendix_heading = paragraph
            break
    if appendix_heading is not None and appendix_item is not None:
        appendix_heading.paragraph_format.keep_with_next = False
        appendix_item.paragraph_format.keep_with_next = False
        appendix_item.paragraph_format.keep_together = True
        sibling = appendix_heading._p.getnext()
        while sibling is not None and sibling is not appendix_item._p:
            following = sibling.getnext()
            if (
                sibling.tag == qn("w:p")
                and not "".join(sibling.itertext()).strip()
            ):
                sibling.getparent().remove(sibling)
            sibling = following
        sibling = appendix_item._p.getnext()
        while sibling is not None and sibling.tag != qn("w:sectPr"):
            following = sibling.getnext()
            if (
                sibling.tag == qn("w:p")
                and not "".join(sibling.itertext()).strip()
            ):
                sibling.getparent().remove(sibling)
            sibling = following

    document.save(args.output_docx)
    print(f"body_start={body_start}")
    print(f"image_paragraphs={image_paragraphs}")
    print(f"resized_images={resized_images}")
    print(f"figure_captions={figure_captions}")
    print(f"table_header_rows={table_header_rows}")
    print(args.output_docx)


if __name__ == "__main__":
    main()
