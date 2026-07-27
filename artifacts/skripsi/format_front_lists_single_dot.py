#!/usr/bin/env python3

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/"
    "SKRIPSI DIMAS TRI M FIXX - REVISI HEADER TABEL GAP DAN POSISI GAMBAR.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/"
    "SKRIPSI DIMAS TRI M FIXX - REVISI SPASI DAFTAR DAN TITIK.docx"
)

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS}

STYLE_IDS = {"TOC1", "TOC2", "TOC3", "TableofFigures"}
LIST_HEADINGS = {"DAFTAR ISI", "DAFTAR GAMBAR", "DAFTAR TABEL"}
RIGHT_TAB_POSITION = "7930"


def w_tag(local_name):
    return f"{{{W_NS}}}{local_name}"


def w_attr(local_name):
    return f"{{{W_NS}}}{local_name}"


def normalized_paragraph_text(paragraph):
    return " ".join(
        text.strip()
        for text in paragraph.xpath(".//w:t/text()", namespaces=NS)
        if text.strip()
    )


def ensure_paragraph_properties(paragraph):
    p_pr = paragraph.find("w:pPr", NS)
    if p_pr is None:
        p_pr = etree.Element(w_tag("pPr"))
        paragraph.insert(0, p_pr)
    return p_pr


def ensure_style_paragraph_properties(style):
    p_pr = style.find("w:pPr", NS)
    if p_pr is None:
        p_pr = etree.Element(w_tag("pPr"))
        style.append(p_pr)
    return p_pr


def insert_before_later_property(p_pr, element, later_names):
    for index, child in enumerate(p_pr):
        if etree.QName(child).localname in later_names:
            p_pr.insert(index, element)
            return
    p_pr.append(element)


def set_single_spacing(p_pr):
    spacing = p_pr.find("w:spacing", NS)
    if spacing is None:
        spacing = etree.Element(w_tag("spacing"))
        insert_before_later_property(
            p_pr,
            spacing,
            {
                "ind",
                "contextualSpacing",
                "mirrorIndents",
                "suppressOverlap",
                "jc",
                "textDirection",
                "textAlignment",
                "textboxTightWrap",
                "outlineLvl",
                "divId",
                "cnfStyle",
                "rPr",
                "sectPr",
                "pPrChange",
            },
        )
    spacing.set(w_attr("before"), "0")
    spacing.set(w_attr("after"), "0")
    spacing.set(w_attr("line"), "240")
    spacing.set(w_attr("lineRule"), "auto")


def ensure_dotted_right_tab(p_pr):
    tabs = p_pr.find("w:tabs", NS)
    if tabs is None:
        tabs = etree.Element(w_tag("tabs"))
        insert_before_later_property(
            p_pr,
            tabs,
            {
                "suppressAutoHyphens",
                "kinsoku",
                "wordWrap",
                "overflowPunct",
                "topLinePunct",
                "autoSpaceDE",
                "autoSpaceDN",
                "bidi",
                "adjustRightInd",
                "snapToGrid",
                "spacing",
                "ind",
                "contextualSpacing",
                "mirrorIndents",
                "suppressOverlap",
                "jc",
                "textDirection",
                "textAlignment",
                "textboxTightWrap",
                "outlineLvl",
                "divId",
                "cnfStyle",
                "rPr",
                "sectPr",
                "pPrChange",
            },
        )

    right_tabs = [
        tab
        for tab in tabs.findall("w:tab", NS)
        if tab.get(w_attr("val")) == "right"
    ]
    if not right_tabs:
        tab = etree.SubElement(tabs, w_tag("tab"))
        tab.set(w_attr("val"), "right")
        tab.set(w_attr("pos"), RIGHT_TAB_POSITION)
        right_tabs = [tab]

    for tab in right_tabs:
        tab.set(w_attr("leader"), "dot")
        if not tab.get(w_attr("pos")):
            tab.set(w_attr("pos"), RIGHT_TAB_POSITION)


def patch_styles(styles_root):
    patched = []
    for style in styles_root.xpath("//w:style[@w:type='paragraph']", namespaces=NS):
        style_id = style.get(w_attr("styleId"))
        if style_id not in STYLE_IDS:
            continue
        p_pr = ensure_style_paragraph_properties(style)
        set_single_spacing(p_pr)
        ensure_dotted_right_tab(p_pr)
        patched.append(style_id)
    missing = STYLE_IDS - set(patched)
    if missing:
        raise RuntimeError(f"Style daftar tidak ditemukan: {sorted(missing)}")
    return patched


def patch_document(document_root):
    entry_counts = {"toc": 0, "figures_and_tables": 0}
    heading_count = 0

    for paragraph in document_root.xpath("//w:body//w:p", namespaces=NS):
        p_pr = paragraph.find("w:pPr", NS)
        style_id = None
        if p_pr is not None:
            p_style = p_pr.find("w:pStyle", NS)
            if p_style is not None:
                style_id = p_style.get(w_attr("val"))

        if style_id in STYLE_IDS:
            p_pr = ensure_paragraph_properties(paragraph)
            set_single_spacing(p_pr)
            ensure_dotted_right_tab(p_pr)
            if style_id.startswith("TOC"):
                entry_counts["toc"] += 1
            else:
                entry_counts["figures_and_tables"] += 1

        if normalized_paragraph_text(paragraph) in LIST_HEADINGS:
            p_pr = ensure_paragraph_properties(paragraph)
            set_single_spacing(p_pr)
            heading_count += 1

    if heading_count != 3:
        raise RuntimeError(
            f"Judul daftar yang ditemukan {heading_count}, seharusnya 3"
        )
    if entry_counts["toc"] == 0 or entry_counts["figures_and_tables"] == 0:
        raise RuntimeError(f"Entri daftar tidak ditemukan: {entry_counts}")
    return entry_counts, heading_count


def patch_settings(settings_root):
    update_fields = settings_root.find("w:updateFields", NS)
    if update_fields is None:
        update_fields = etree.Element(w_tag("updateFields"))
        settings_root.append(update_fields)
    update_fields.set(w_attr("val"), "true")


def main():
    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)

    with ZipFile(SOURCE, "r") as source_zip:
        parts = {item.filename: source_zip.read(item.filename) for item in source_zip.infolist()}

    parser = etree.XMLParser(remove_blank_text=False)
    document_root = etree.fromstring(parts["word/document.xml"], parser)
    styles_root = etree.fromstring(parts["word/styles.xml"], parser)
    settings_root = etree.fromstring(parts["word/settings.xml"], parser)

    entry_counts, heading_count = patch_document(document_root)
    patched_styles = patch_styles(styles_root)
    patch_settings(settings_root)

    parts["word/document.xml"] = etree.tostring(
        document_root,
        xml_declaration=True,
        encoding="UTF-8",
        standalone="yes",
    )
    parts["word/styles.xml"] = etree.tostring(
        styles_root,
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
        for name, content in parts.items():
            output_zip.writestr(name, content)

    print(f"output={OUTPUT}")
    print(f"headings={heading_count}")
    print(f"toc_entries={entry_counts['toc']}")
    print(
        "figure_and_table_entries="
        f"{entry_counts['figures_and_tables']}"
    )
    print(f"styles={','.join(sorted(patched_styles))}")
    print("line_spacing=single")
    print("page_number_leader=dot")
    print("update_fields=true")


if __name__ == "__main__":
    main()
