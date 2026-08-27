#!/usr/bin/env python3

from argparse import ArgumentParser
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree
from pypdf import PdfReader


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS}


def w_attr(local_name):
    return f"{{{W_NS}}}{local_name}"


def normalize(text):
    return re.sub(r"\s+", " ", text or "").strip()


def canonical(text):
    value = normalize(text)
    value = re.sub(r"(?<=\d)\s*\.\s*(?=\d)", ".", value)
    value = re.sub(r"\(\s+", "(", value)
    value = re.sub(r"\s+\)", ")", value)
    value = re.sub(r"\s+([,:;])", r"\1", value)
    return value


def roman(number):
    values = (
        (1000, "m"),
        (900, "cm"),
        (500, "d"),
        (400, "cd"),
        (100, "c"),
        (90, "xc"),
        (50, "l"),
        (40, "xl"),
        (10, "x"),
        (9, "ix"),
        (5, "v"),
        (4, "iv"),
        (1, "i"),
    )
    result = []
    for value, symbol in values:
        while number >= value:
            result.append(symbol)
            number -= value
    return "".join(result)


def paragraph_text(paragraph):
    return normalize(
        " ".join(
            item
            for item in paragraph.xpath(".//w:t/text()", namespaces=NS)
        )
    )


def paragraph_style_id(paragraph):
    style = paragraph.find("w:pPr/w:pStyle", NS)
    return style.get(w_attr("val")) if style is not None else None


def find_body_start(paragraphs, page_texts):
    document_index = None
    for index, paragraph in enumerate(paragraphs):
        if (
            paragraph_style_id(paragraph) == "Heading2"
            and paragraph_text(paragraph) == "BAB I PENDAHULUAN"
        ):
            document_index = index
            break
    if document_index is None:
        raise RuntimeError("BAB I aktual tidak ditemukan di DOCX")

    page_candidates = [
        index + 1
        for index, text in enumerate(page_texts)
        if "BAB I PENDAHULUAN" in text and "1.1 Latar Belakang" in text
    ]
    if not page_candidates:
        raise RuntimeError(
            f"Halaman awal BAB I ambigu: {page_candidates}"
        )
    # Entri Daftar Isi juga memuat "BAB I" dan "1.1 Latar Belakang".
    # Kemunculan terakhir adalah halaman pembuka BAB I yang sebenarnya.
    return document_index, max(page_candidates)


def build_bookmark_map(paragraphs):
    paragraph_indices = {id(paragraph): index for index, paragraph in enumerate(paragraphs)}
    bookmarks = {}
    for paragraph in paragraphs:
        for bookmark in paragraph.xpath(
            ".//w:bookmarkStart[@w:name]",
            namespaces=NS,
        ):
            name = bookmark.get(w_attr("name"))
            if not name.startswith("_Toc"):
                continue
            bookmarks[name] = {
                "paragraph": paragraph,
                "paragraph_index": paragraph_indices[id(paragraph)],
                "text": paragraph_text(paragraph),
                "style_id": paragraph_style_id(paragraph),
            }
    return bookmarks


def choose_front_page(text, candidates):
    if text in {"ABSTRAK", "KATA PENGANTAR"}:
        return min(candidates)
    if text in {"DAFTAR ISI", "DAFTAR GAMBAR", "DAFTAR TABEL"}:
        return max(candidates)
    return min(candidates)


def choose_target_page(
    target,
    *,
    page_texts,
    canonical_page_texts,
    body_document_index,
    body_physical_page,
    old_value,
    field_style_id,
):
    text = target["text"]
    if not text:
        raise RuntimeError("Bookmark target tidak memiliki teks")

    target_canonical = canonical(text)
    candidates = [
        index + 1
        for index, page_text in enumerate(canonical_page_texts)
        if target_canonical in page_text
    ]

    is_front = target["paragraph_index"] < body_document_index
    if is_front:
        candidates = [
            page for page in candidates if page < body_physical_page
        ]
    else:
        candidates = [
            page for page in candidates if page >= body_physical_page
        ]

    if not candidates:
        # Beberapa caption panjang dapat berubah spasi ketika diekstrak dari
        # PDF. Prefiks bernomor tetap cukup unik untuk mencari halamannya.
        prefix = target_canonical[: min(72, len(target_canonical))]
        candidates = [
            index + 1
            for index, page_text in enumerate(canonical_page_texts)
            if prefix in page_text
            and (
                (is_front and index + 1 < body_physical_page)
                or (not is_front and index + 1 >= body_physical_page)
            )
        ]

    if not candidates:
        raise RuntimeError(
            f"Halaman target tidak ditemukan: {text!r}"
        )

    if is_front:
        physical_page = choose_front_page(text, candidates)
        return physical_page, roman(physical_page), candidates

    numeric_old = int(old_value) if old_value.isdigit() else None
    if len(candidates) == 1 or numeric_old is None:
        physical_page = max(candidates)
    else:
        if field_style_id and field_style_id.startswith("TOC"):
            # Daftar Isi sumber masih memakai nomor halaman kontinu yang
            # nilainya umumnya satu angka di bawah halaman fisik PDF.
            physical_hint = numeric_old + 1
        else:
            # Daftar Gambar/Tabel sumber sudah memakai nomor halaman isi.
            physical_hint = body_physical_page + numeric_old - 1
        physical_page = min(
            candidates,
            key=lambda page: (abs(page - physical_hint), -page),
        )
    page_label = str(physical_page - body_physical_page + 1)
    return physical_page, page_label, candidates


def find_pageref_result_text(instr_text):
    hyperlink = instr_text.xpath("ancestor::w:hyperlink[1]", namespaces=NS)
    container = hyperlink[0] if hyperlink else instr_text.xpath(
        "ancestor::w:p[1]",
        namespaces=NS,
    )[0]
    nodes = list(container.iter())
    instr_index = nodes.index(instr_text)
    after_separator = False
    for node in nodes[instr_index + 1 :]:
        if node.tag == f"{{{W_NS}}}fldChar":
            field_type = node.get(w_attr("fldCharType"))
            if field_type == "separate":
                after_separator = True
                continue
            if field_type == "end":
                break
        if after_separator and node.tag == f"{{{W_NS}}}t":
            return node
    raise RuntimeError(
        f"Hasil PAGEREF tidak ditemukan untuk {instr_text.text!r}"
    )


def main():
    parser = ArgumentParser()
    parser.add_argument("input_docx", type=Path)
    parser.add_argument("rendered_pdf", type=Path)
    parser.add_argument("output_docx", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    xml_parser = etree.XMLParser(remove_blank_text=False)
    with ZipFile(args.input_docx, "r") as source_zip:
        infos = source_zip.infolist()
        parts = {
            info.filename: source_zip.read(info.filename)
            for info in infos
        }

    document_root = etree.fromstring(
        parts["word/document.xml"],
        xml_parser,
    )
    paragraphs = document_root.xpath("//w:body//w:p", namespaces=NS)
    bookmarks = build_bookmark_map(paragraphs)

    reader = PdfReader(args.rendered_pdf)
    page_texts = [
        normalize(page.extract_text() or "")
        for page in reader.pages
    ]
    canonical_page_texts = [canonical(text) for text in page_texts]
    body_document_index, body_physical_page = find_body_start(
        paragraphs,
        page_texts,
    )

    updates = []
    unresolved = []
    ambiguous = []
    instructions = document_root.xpath(
        "//w:instrText[contains(., 'PAGEREF')]",
        namespaces=NS,
    )
    for instruction in instructions:
        match = re.search(r"PAGEREF\s+(\S+)", instruction.text or "")
        if not match:
            continue
        bookmark_name = match.group(1)
        target = bookmarks.get(bookmark_name)
        if target is None:
            unresolved.append((bookmark_name, "bookmark missing"))
            continue
        try:
            result_text = find_pageref_result_text(instruction)
            old_value = result_text.text or ""
            field_paragraph = instruction.xpath(
                "ancestor::w:p[1]",
                namespaces=NS,
            )[0]
            field_style_id = paragraph_style_id(field_paragraph)
            physical_page, page_label, candidates = choose_target_page(
                target,
                page_texts=page_texts,
                canonical_page_texts=canonical_page_texts,
                body_document_index=body_document_index,
                body_physical_page=body_physical_page,
                old_value=old_value,
                field_style_id=field_style_id,
            )
        except RuntimeError as error:
            unresolved.append((bookmark_name, str(error)))
            continue

        updates.append(
            (
                bookmark_name,
                target["text"],
                old_value,
                page_label,
                physical_page,
            )
        )
        if len(candidates) > 1:
            ambiguous.append(
                (bookmark_name, target["text"], candidates, physical_page)
            )
        if not args.dry_run:
            result_text.text = page_label

    print(f"body_document_index={body_document_index}")
    print(f"body_physical_page={body_physical_page}")
    print(f"bookmarks={len(bookmarks)}")
    print(f"PAGEREF_fields={len(instructions)}")
    print(f"updates={len(updates)}")
    print(f"unresolved={len(unresolved)}")
    print(f"ambiguous={len(ambiguous)}")
    for item in unresolved[:20]:
        print("UNRESOLVED", item)
    for item in ambiguous[:20]:
        print("AMBIGUOUS", item)
    for item in updates[:12]:
        print("UPDATE", item)

    if unresolved:
        raise RuntimeError(
            f"Terdapat {len(unresolved)} PAGEREF yang belum terpetakan"
        )

    if args.dry_run:
        return

    parts["word/document.xml"] = etree.tostring(
        document_root,
        xml_declaration=True,
        encoding="UTF-8",
        standalone="yes",
    )
    args.output_docx.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.output_docx, "w", ZIP_DEFLATED) as output_zip:
        for info in infos:
            output_zip.writestr(info, parts[info.filename])
    print(args.output_docx)


if __name__ == "__main__":
    main()
