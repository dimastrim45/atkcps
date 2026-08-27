from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/5/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/5/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI DAFTAR ISI ROMAWI "
    "DAN LAMPIRAN.docx"
)

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
XML = "http://www.w3.org/XML/1998/namespace"
NS = {"w": W, "w14": W14}


def qn(namespace: str, local: str) -> str:
    return f"{{{namespace}}}{local}"


def paragraph_text(paragraph: etree._Element) -> str:
    return "".join(paragraph.xpath(".//w:t/text()", namespaces=NS)).strip()


def paragraph_style(paragraph: etree._Element) -> str:
    values = paragraph.xpath("./w:pPr/w:pStyle/@w:val", namespaces=NS)
    return values[0] if values else ""


def field_run(kind: str, *, dirty: bool = False) -> etree._Element:
    run = etree.Element(qn(W, "r"))
    fld_char = etree.SubElement(run, qn(W, "fldChar"))
    fld_char.set(qn(W, "fldCharType"), kind)
    if dirty:
        fld_char.set(qn(W, "dirty"), "true")
    return run


def instruction_run(text: str) -> etree._Element:
    run = etree.Element(qn(W, "r"))
    instruction = etree.SubElement(run, qn(W, "instrText"))
    instruction.set(qn(XML, "space"), "preserve")
    instruction.text = text
    return run


def add_tc_field(
    paragraph: etree._Element,
    entry: str,
    *,
    bookmark_id: int | None = None,
    bookmark_name: str | None = None,
    omit_page_number: bool = False,
) -> None:
    paragraph.append(field_run("begin"))
    paragraph.append(instruction_run(' TC "'))
    if bookmark_id is not None and bookmark_name is not None:
        start = etree.Element(qn(W, "bookmarkStart"))
        start.set(qn(W, "id"), str(bookmark_id))
        start.set(qn(W, "name"), bookmark_name)
        paragraph.append(start)
    paragraph.append(instruction_run(entry))
    if bookmark_id is not None and bookmark_name is not None:
        end = etree.Element(qn(W, "bookmarkEnd"))
        end.set(qn(W, "id"), str(bookmark_id))
        paragraph.append(end)
    switch = '" \\f C \\l "1"'
    if omit_page_number:
        switch += " \\n"
    switch += " "
    paragraph.append(instruction_run(switch))
    paragraph.append(field_run("end"))


with ZipFile(SOURCE) as source_zip:
    document_root = etree.fromstring(source_zip.read("word/document.xml"))
    styles_root = etree.fromstring(source_zip.read("word/styles.xml"))
    settings_root = etree.fromstring(source_zip.read("word/settings.xml"))

    paragraphs = document_root.xpath("/w:document/w:body/w:p", namespaces=NS)

    statement_matches = [
        p
        for p in paragraphs
        if paragraph_text(p) == "SURAT PERNYATAAN KEASLIAN SKRIPSI"
    ]
    if len(statement_matches) != 1:
        raise RuntimeError(f"Expected one statement heading, found {len(statement_matches)}")
    statement_paragraph = statement_matches[0]

    bookmark_ids = [
        int(value)
        for value in document_root.xpath(".//w:bookmarkStart/@w:id", namespaces=NS)
        if value.isdigit()
    ]
    statement_bookmark_id = max(bookmark_ids, default=0) + 1
    statement_bookmark_name = "_TocCodexRomanIV"
    add_tc_field(
        statement_paragraph,
        "SURAT PERNYATAAN KEASLIAN SKRIPSI",
        bookmark_id=statement_bookmark_id,
        bookmark_name=statement_bookmark_name,
    )

    approval_entries = [
        p
        for p in paragraphs
        if paragraph_style(p) == "TOC1"
        and paragraph_text(p) == "LEMBAR PERSETUJUANiii"
    ]
    if len(approval_entries) != 1:
        raise RuntimeError(
            f"Expected one cached approval TOC entry, found {len(approval_entries)}"
        )
    statement_entry = deepcopy(approval_entries[0])
    statement_entry.set(qn(W14, "paraId"), "C0D3A001")
    statement_entry.set(qn(W14, "textId"), "C0D3A002")
    hyperlink = statement_entry.find(qn(W, "hyperlink"))
    if hyperlink is None:
        raise RuntimeError("Cached approval TOC entry has no hyperlink")
    hyperlink.set(qn(W, "anchor"), statement_bookmark_name)
    visible_text_nodes = hyperlink.xpath(".//w:t", namespaces=NS)
    if len(visible_text_nodes) < 2:
        raise RuntimeError("Cached approval TOC entry is missing its page result")
    visible_text_nodes[0].text = "SURAT PERNYATAAN KEASLIAN SKRIPSI"
    visible_text_nodes[-1].text = "iv"
    page_instructions = hyperlink.xpath(".//w:instrText", namespaces=NS)
    if len(page_instructions) != 1:
        raise RuntimeError("Cached approval TOC entry has an unexpected PAGEREF layout")
    page_instructions[0].text = f" PAGEREF {statement_bookmark_name} \\h "
    approval_entries[0].addnext(statement_entry)

    lampiran_heading_matches = [
        p
        for p in paragraphs
        if paragraph_style(p) == "Heading1" and paragraph_text(p) == "LAMPIRAN"
    ]
    if len(lampiran_heading_matches) != 1:
        raise RuntimeError(
            f"Expected one appendix heading, found {len(lampiran_heading_matches)}"
        )
    lampiran_heading = lampiran_heading_matches[0]
    style_node = lampiran_heading.find("./w:pPr/w:pStyle", namespaces=NS)
    if style_node is None:
        raise RuntimeError("Appendix heading has no paragraph style")
    style_node.set(qn(W, "val"), "LampiranNoTOC")
    add_tc_field(lampiran_heading, "LAMPIRAN", omit_page_number=True)

    lampiran_entry_matches = [
        p
        for p in paragraphs
        if paragraph_style(p) == "TOC1" and paragraph_text(p) == "LAMPIRAN125"
    ]
    if len(lampiran_entry_matches) != 1:
        raise RuntimeError(
            f"Expected one cached appendix TOC entry, found {len(lampiran_entry_matches)}"
        )
    lampiran_entry = lampiran_entry_matches[0]
    lampiran_hyperlink = lampiran_entry.find(qn(W, "hyperlink"))
    if lampiran_hyperlink is None:
        raise RuntimeError("Cached appendix TOC entry has no hyperlink")
    lampiran_children = list(lampiran_hyperlink)
    if not lampiran_children:
        raise RuntimeError("Cached appendix TOC entry is empty")
    for child in lampiran_children[1:]:
        lampiran_hyperlink.remove(child)

    # Mark the TOC result dirty so Office 365 offers/executes a full refresh.
    toc_instructions = document_root.xpath(
        './/w:instrText[contains(., "TOC \\o")]', namespaces=NS
    )
    if len(toc_instructions) != 1:
        raise RuntimeError(f"Expected one main TOC field, found {len(toc_instructions)}")
    toc_paragraph = toc_instructions[0].getparent().getparent()
    begin_nodes = toc_paragraph.xpath(
        './w:r/w:fldChar[@w:fldCharType="begin"]', namespaces=NS
    )
    if not begin_nodes:
        raise RuntimeError("Main TOC field has no begin marker")
    begin_nodes[0].set(qn(W, "dirty"), "true")

    existing_custom_style = styles_root.xpath(
        './w:style[@w:styleId="LampiranNoTOC"]', namespaces=NS
    )
    if existing_custom_style:
        raise RuntimeError("LampiranNoTOC style already exists")
    style = etree.Element(qn(W, "style"))
    style.set(qn(W, "type"), "paragraph")
    style.set(qn(W, "customStyle"), "1")
    style.set(qn(W, "styleId"), "LampiranNoTOC")
    name = etree.SubElement(style, qn(W, "name"))
    name.set(qn(W, "val"), "Lampiran Tanpa Nomor Halaman di TOC")
    based_on = etree.SubElement(style, qn(W, "basedOn"))
    based_on.set(qn(W, "val"), "Heading1")
    next_style = etree.SubElement(style, qn(W, "next"))
    next_style.set(qn(W, "val"), "Normal")
    priority = etree.SubElement(style, qn(W, "uiPriority"))
    priority.set(qn(W, "val"), "9")
    etree.SubElement(style, qn(W, "semiHidden"))
    etree.SubElement(style, qn(W, "unhideWhenUsed"))
    paragraph_properties = etree.SubElement(style, qn(W, "pPr"))
    outline_level = etree.SubElement(paragraph_properties, qn(W, "outlineLvl"))
    outline_level.set(qn(W, "val"), "9")
    styles_root.append(style)

    update_fields = settings_root.find(qn(W, "updateFields"))
    if update_fields is None:
        update_fields = etree.SubElement(settings_root, qn(W, "updateFields"))
    update_fields.set(qn(W, "val"), "true")

    patched = {
        "word/document.xml": etree.tostring(
            document_root,
            xml_declaration=True,
            encoding="UTF-8",
            standalone=True,
        ),
        "word/styles.xml": etree.tostring(
            styles_root,
            xml_declaration=True,
            encoding="UTF-8",
            standalone=True,
        ),
        "word/settings.xml": etree.tostring(
            settings_root,
            xml_declaration=True,
            encoding="UTF-8",
            standalone=True,
        ),
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUTPUT, "w", ZIP_DEFLATED) as output_zip:
        for info in source_zip.infolist():
            output_zip.writestr(info, patched.get(info.filename, source_zip.read(info.filename)))

print(OUTPUT)
