#!/usr/bin/env python3

import argparse

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Emu
from docx.text.paragraph import Paragraph


CAPTION = "Gambar 3.4 Activity diagram Kelola Data User"


def normalized_text(paragraph):
    return " ".join(paragraph.text.split())


def previous_paragraph_with_drawing(paragraph):
    node = paragraph._p.getprevious()
    while node is not None:
        if node.tag == qn("w:p") and node.xpath(".//w:drawing | .//w:pict"):
            return Paragraph(node, paragraph._parent)
        node = node.getprevious()
    return None


def clear_content(paragraph):
    for child in list(paragraph._p):
        if child.tag != qn("w:pPr"):
            paragraph._p.remove(child)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_docx")
    parser.add_argument("diagram_image")
    parser.add_argument("output_docx")
    args = parser.parse_args()

    document = Document(args.input_docx)
    caption = next(
        (p for p in document.paragraphs if normalized_text(p) == CAPTION),
        None,
    )
    if caption is None:
        raise RuntimeError(f"Caption tidak ditemukan: {CAPTION}")

    image_paragraph = previous_paragraph_with_drawing(caption)
    if image_paragraph is None:
        raise RuntimeError("Gambar sebelum caption tidak ditemukan")

    extents = image_paragraph._p.xpath(
        ".//wp:inline/wp:extent | .//wp:anchor/wp:extent"
    )
    if not extents:
        raise RuntimeError("Ukuran gambar lama tidak ditemukan")
    width = Emu(int(extents[0].get("cx")))
    height = Emu(int(extents[0].get("cy")))

    clear_content(image_paragraph)
    image_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    image_paragraph.paragraph_format.space_before = 0
    image_paragraph.paragraph_format.space_after = 0
    image_paragraph.paragraph_format.keep_with_next = True
    image_paragraph.add_run().add_picture(
        args.diagram_image,
        width=width,
        height=height,
    )

    document.save(args.output_docx)
    print(args.output_docx)


if __name__ == "__main__":
    main()
