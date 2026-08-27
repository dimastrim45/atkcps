#!/usr/bin/env python3

from copy import deepcopy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - "
    "REVISI PENOMORAN DAN BAB.docx"
)

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
XML_NS = "http://www.w3.org/XML/1998/namespace"
NS = {"w": W_NS, "r": R_NS, "a": A_NS}

CHAPTER_TITLES = (
    "BAB I PENDAHULUAN",
    "BAB II LANDASAN TEORI",
    "BAB III METODOLOGI PENELITIAN",
    "BAB IV HASIL PENELITIAN",
    "BAB V KESIMPULAN DAN SARAN",
)


def w_tag(local_name):
    return f"{{{W_NS}}}{local_name}"


def w_attr(local_name):
    return f"{{{W_NS}}}{local_name}"


def r_attr(local_name):
    return f"{{{R_NS}}}{local_name}"


def paragraph_text(paragraph):
    text = " ".join(
        item.strip()
        for item in paragraph.xpath(".//w:t/text()", namespaces=NS)
        if item.strip()
    )
    return " ".join(text.split())


def paragraph_style_id(paragraph):
    style = paragraph.find("w:pPr/w:pStyle", NS)
    return style.get(w_attr("val")) if style is not None else None


def ensure_p_pr(paragraph):
    p_pr = paragraph.find("w:pPr", NS)
    if p_pr is None:
        p_pr = etree.Element(w_tag("pPr"))
        paragraph.insert(0, p_pr)
    return p_pr


def set_page_break_before(paragraph, enabled):
    p_pr = ensure_p_pr(paragraph)
    existing = p_pr.find("w:pageBreakBefore", NS)
    if enabled and existing is None:
        element = etree.Element(w_tag("pageBreakBefore"))
        children = list(p_pr)
        insert_at = len(children)
        for index, child in enumerate(children):
            if etree.QName(child).localname in {
                "framePr",
                "widowControl",
                "numPr",
                "suppressLineNumbers",
                "pBdr",
                "shd",
                "tabs",
                "spacing",
                "ind",
                "jc",
                "rPr",
                "sectPr",
                "pPrChange",
            }:
                insert_at = index
                break
        p_pr.insert(insert_at, element)
    elif not enabled and existing is not None:
        p_pr.remove(existing)


def has_page_break(paragraph):
    return bool(
        paragraph.xpath(
            ".//w:br[not(@w:type) or @w:type='page']",
            namespaces=NS,
        )
    )


def has_section_break(paragraph):
    return paragraph.find("w:pPr/w:sectPr", NS) is not None


def find_actual_chapters(paragraphs):
    found = {}
    for index, paragraph in enumerate(paragraphs):
        text = paragraph_text(paragraph)
        if (
            text in CHAPTER_TITLES
            and paragraph_style_id(paragraph) == "Heading2"
        ):
            found[text] = (index, paragraph)

    missing = set(CHAPTER_TITLES) - set(found)
    if missing:
        raise RuntimeError(
            f"Judul BAB aktual tidak ditemukan: {sorted(missing)}"
        )
    return found


def set_page_number_type(sect_pr, *, fmt, start=None):
    page_number = sect_pr.find("w:pgNumType", NS)
    if page_number is None:
        page_number = etree.Element(w_tag("pgNumType"))
        children = list(sect_pr)
        insert_at = len(children)
        for index, child in enumerate(children):
            if etree.QName(child).localname in {
                "formProt",
                "vAlign",
                "noEndnote",
                "titlePg",
                "textDirection",
                "bidi",
                "rtlGutter",
                "docGrid",
                "printerSettings",
                "sectPrChange",
            }:
                insert_at = index
                break
        sect_pr.insert(insert_at, page_number)

    page_number.set(w_attr("fmt"), fmt)
    if start is None:
        page_number.attrib.pop(w_attr("start"), None)
    else:
        page_number.set(w_attr("start"), str(start))


def set_section_type_next_page(sect_pr):
    section_type = sect_pr.find("w:type", NS)
    if section_type is None:
        section_type = etree.Element(w_tag("type"))
        sect_pr.insert(0, section_type)
    section_type.set(w_attr("val"), "nextPage")


def attach_section_to_paragraph(paragraph, sect_pr):
    p_pr = ensure_p_pr(paragraph)
    existing = p_pr.find("w:sectPr", NS)
    if existing is not None:
        raise RuntimeError("Paragraf batas front matter sudah memiliki sectPr")
    p_pr.append(sect_pr)


def patch_sections(document_root):
    body = document_root.find("w:body", NS)
    paragraphs = document_root.xpath("//w:body//w:p", namespaces=NS)
    chapters = find_actual_chapters(paragraphs)

    body_section = body.find("w:sectPr", NS)
    paragraph_sections = document_root.xpath(
        "//w:body/w:p/w:pPr/w:sectPr",
        namespaces=NS,
    )
    if body_section is None or len(paragraph_sections) != 2:
        raise RuntimeError(
            "Struktur section sumber berubah; diharapkan tiga section"
        )

    first_existing_section = paragraph_sections[0]
    first_existing_section_paragraph = first_existing_section.getparent().getparent()

    chapter_one_index, chapter_one = chapters[CHAPTER_TITLES[0]]
    if chapter_one_index == 0:
        raise RuntimeError("BAB I tidak memiliki paragraf batas sebelumnya")
    front_boundary = paragraphs[chapter_one_index - 1]
    if paragraph_text(front_boundary):
        raise RuntimeError(
            "Paragraf tepat sebelum BAB I tidak kosong; section tidak ditambahkan"
        )

    front_section = deepcopy(first_existing_section)
    set_section_type_next_page(front_section)
    set_page_number_type(front_section, fmt="lowerRoman", start=1)
    attach_section_to_paragraph(front_boundary, front_section)

    set_page_number_type(first_existing_section, fmt="decimal", start=1)
    set_page_number_type(paragraph_sections[1], fmt="decimal", start=None)
    set_page_number_type(body_section, fmt="decimal", start=None)

    # BAB I sudah dimulai oleh section break baru. Menghapus pageBreakBefore
    # mencegah terbentuknya halaman kosong ganda.
    set_page_break_before(chapter_one, False)

    chapter_status = {}
    for title in CHAPTER_TITLES[1:]:
        index, paragraph = chapters[title]
        previous = paragraphs[index - 1]
        already_starts_new_page = (
            paragraph.find("w:pPr/w:pageBreakBefore", NS) is not None
            or has_page_break(previous)
            or has_section_break(previous)
        )
        if not already_starts_new_page:
            set_page_break_before(paragraph, True)
            chapter_status[title] = "pageBreakBefore added"
        else:
            chapter_status[title] = "existing page break preserved"

    return {
        "front_boundary_index": chapter_one_index - 1,
        "body_first_section_end_text": paragraph_text(
            first_existing_section_paragraph
        ),
        "chapter_status": chapter_status,
    }


def set_run_font_properties(run):
    r_pr = etree.SubElement(run, w_tag("rPr"))
    fonts = etree.SubElement(r_pr, w_tag("rFonts"))
    for attribute in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(w_attr(attribute), "Times New Roman")
    size = etree.SubElement(r_pr, w_tag("sz"))
    size.set(w_attr("val"), "24")
    size_cs = etree.SubElement(r_pr, w_tag("szCs"))
    size_cs.set(w_attr("val"), "24")


def build_field_run(field_type, *, text=None):
    run = etree.Element(w_tag("r"))
    set_run_font_properties(run)
    if field_type == "instr":
        instr = etree.SubElement(run, w_tag("instrText"))
        instr.set(f"{{{XML_NS}}}space", "preserve")
        instr.text = " PAGE "
    elif field_type == "result":
        value = etree.SubElement(run, w_tag("t"))
        value.text = text or "1"
    else:
        field = etree.SubElement(run, w_tag("fldChar"))
        field.set(w_attr("fldCharType"), field_type)
    return run


def patch_footer(footer_root):
    for child in list(footer_root):
        footer_root.remove(child)

    paragraph = etree.SubElement(footer_root, w_tag("p"))
    p_pr = etree.SubElement(paragraph, w_tag("pPr"))
    spacing = etree.SubElement(p_pr, w_tag("spacing"))
    spacing.set(w_attr("before"), "0")
    spacing.set(w_attr("after"), "0")
    spacing.set(w_attr("line"), "240")
    spacing.set(w_attr("lineRule"), "auto")
    alignment = etree.SubElement(p_pr, w_tag("jc"))
    alignment.set(w_attr("val"), "right")

    paragraph.append(build_field_run("begin"))
    paragraph.append(build_field_run("instr"))
    paragraph.append(build_field_run("separate"))
    paragraph.append(build_field_run("result", text="1"))
    paragraph.append(build_field_run("end"))


def replace_visible_atkcps(parts, parser):
    replacements = []
    for name, content in list(parts.items()):
        if not name.endswith(".xml"):
            continue
        try:
            root = etree.fromstring(content, parser)
        except etree.XMLSyntaxError:
            continue

        part_count = 0
        for element in root.iter():
            qname = etree.QName(element)
            if (
                qname.localname == "t"
                and qname.namespace in {W_NS, A_NS}
                and element.text
                and "ATKCPS" in element.text
            ):
                occurrences = element.text.count("ATKCPS")
                element.text = element.text.replace("ATKCPS", "ATK CPS")
                part_count += occurrences

            # Nama gambar yang tampil sebagai judul/teks alternatif juga
            # merupakan bagian yang dibaca Word dan pemeriksa aksesibilitas.
            for attribute_name, attribute_value in list(element.attrib.items()):
                if (
                    etree.QName(attribute_name).localname
                    in {"descr", "title"}
                    and "ATKCPS" in attribute_value
                ):
                    occurrences = attribute_value.count("ATKCPS")
                    element.set(
                        attribute_name,
                        attribute_value.replace("ATKCPS", "ATK CPS"),
                    )
                    part_count += occurrences

        if part_count:
            parts[name] = etree.tostring(
                root,
                xml_declaration=True,
                encoding="UTF-8",
                standalone="yes",
            )
            replacements.append((name, part_count))
    return replacements


def enable_field_updates(settings_root):
    update_fields = settings_root.find("w:updateFields", NS)
    if update_fields is None:
        update_fields = etree.Element(w_tag("updateFields"))
        settings_root.append(update_fields)
    update_fields.set(w_attr("val"), "true")


def main():
    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)

    with ZipFile(SOURCE, "r") as source_zip:
        infos = source_zip.infolist()
        parts = {
            info.filename: source_zip.read(info.filename)
            for info in infos
        }

    parser = etree.XMLParser(remove_blank_text=False)
    replacements = replace_visible_atkcps(parts, parser)

    document_root = etree.fromstring(parts["word/document.xml"], parser)
    footer_root = etree.fromstring(parts["word/footer1.xml"], parser)
    settings_root = etree.fromstring(parts["word/settings.xml"], parser)

    section_report = patch_sections(document_root)
    patch_footer(footer_root)
    enable_field_updates(settings_root)

    parts["word/document.xml"] = etree.tostring(
        document_root,
        xml_declaration=True,
        encoding="UTF-8",
        standalone="yes",
    )
    parts["word/footer1.xml"] = etree.tostring(
        footer_root,
        xml_declaration=True,
        encoding="UTF-8",
        standalone="yes",
    )
    parts["word/settings.xml"] = etree.tostring(
        settings_root,
        xml_declaration=True,
        encoding="UTF-8",
        standalone="yes",
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUTPUT, "w", ZIP_DEFLATED) as output_zip:
        for info in infos:
            output_zip.writestr(info, parts[info.filename])

    print(f"output={OUTPUT}")
    print(f"ATKCPS_replacements={sum(count for _, count in replacements)}")
    print(f"replacement_parts={replacements}")
    print("sections=4")
    print("front_page_numbering=lowerRoman,start=1")
    print("body_page_numbering=decimal,start=1")
    print("footer=PAGE field,right aligned")
    print(
        "front_boundary_paragraph="
        f"{section_report['front_boundary_index']}"
    )
    for title, status in section_report["chapter_status"].items():
        print(f"{title}: {status}")
    print("update_fields=true")


if __name__ == "__main__":
    main()
