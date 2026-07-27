#!/usr/bin/env python3

import argparse

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm
from docx.text.paragraph import Paragraph


def paragraph_text(paragraph):
    return " ".join(paragraph.text.split())


def clear_paragraph_content(paragraph):
    p = paragraph._p
    for child in list(p):
        if child.tag != qn("w:pPr"):
            p.remove(child)


def previous_paragraph_with_drawing(paragraph):
    node = paragraph._p.getprevious()
    while node is not None:
        if node.tag == qn("w:p"):
            if node.xpath(".//w:drawing | .//w:pict"):
                return Paragraph(node, paragraph._parent)
        node = node.getprevious()
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_docx")
    parser.add_argument("image_png")
    parser.add_argument("output_docx")
    args = parser.parse_args()

    document = Document(args.input_docx)
    caption = next(
        (
            p
            for p in document.paragraphs
            if paragraph_text(p) == "Gambar 2.2 Sequence Diagram Login"
        ),
        None,
    )
    if caption is None:
        raise RuntimeError("Caption Gambar 2.2 Sequence Diagram Login tidak ditemukan")

    image_paragraph = previous_paragraph_with_drawing(caption)
    if image_paragraph is None:
        raise RuntimeError("Gambar sebelum caption Gambar 2.2 tidak ditemukan")

    clear_paragraph_content(image_paragraph)
    image_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    image_paragraph.paragraph_format.space_before = 0
    image_paragraph.paragraph_format.space_after = 0
    image_paragraph.paragraph_format.keep_with_next = True
    image_paragraph.add_run().add_picture(args.image_png, width=Cm(14))

    document.save(args.output_docx)
    print(args.output_docx)


if __name__ == "__main__":
    main()
