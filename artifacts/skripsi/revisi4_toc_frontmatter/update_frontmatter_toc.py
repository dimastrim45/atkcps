from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


SOURCE_DOCX = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/4/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146.docx"
)
OUTPUT_DOCX = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/4/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - "
    "REVISI DAFTAR ISI FRONT MATTER FINAL.docx"
)

ENTRY_DATA = [
    ("LEMBAR PENGESAHAN", "_TocFrontPengesahan", "ii"),
    ("LEMBAR PERSETUJUAN", "_TocFrontPersetujuan", "iii"),
    ("ABSTRAK", "_TocFrontAbstrak", "v"),
    ("ABSTRACT", "_TocFrontAbstract", "vi"),
]


def normalized(text: str) -> str:
    return " ".join(text.split()).upper()


def next_bookmark_id(document: Document) -> int:
    ids = []
    for node in document._element.xpath("//w:bookmarkStart"):
        value = node.get(qn("w:id"))
        if value is not None and value.isdigit():
            ids.append(int(value))
    return max(ids, default=0) + 1


def add_tc_entry(paragraph, label: str, bookmark_name: str, bookmark_id: int) -> None:
    """Add an invisible official Word TC field without changing page appearance."""
    p = paragraph._p

    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(bookmark_id))
    start.set(qn("w:name"), bookmark_name)
    first_non_properties = p[1] if len(p) > 1 and p[0].tag == qn("w:pPr") else p[0]
    first_non_properties.addprevious(start)

    begin_run = OxmlElement("w:r")
    begin_char = OxmlElement("w:fldChar")
    begin_char.set(qn("w:fldCharType"), "begin")
    begin_run.append(begin_char)

    instruction_run = OxmlElement("w:r")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = f' TC "{label}" \\f C \\l "1" '
    instruction_run.append(instruction)

    end_run = OxmlElement("w:r")
    end_char = OxmlElement("w:fldChar")
    end_char.set(qn("w:fldCharType"), "end")
    end_run.append(end_char)

    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(bookmark_id))

    p.append(begin_run)
    p.append(instruction_run)
    p.append(end_run)
    p.append(end)


def find_frontmatter_paragraphs(document: Document):
    targets = {}
    for paragraph in document.paragraphs:
        text = normalized(paragraph.text)
        if text == "LEMBAR PENGESAHAN":
            targets["LEMBAR PENGESAHAN"] = paragraph
        elif text == "LEMBAR PERSETUJUAN":
            targets["LEMBAR PERSETUJUAN"] = paragraph
        elif text == "ABSTRAK":
            targets["ABSTRAK"] = paragraph
        elif (
            not text
            and paragraph._p.xpath(
                './/*[local-name()="docPr"]'
                '[@descr="English abstract certified and signed by ITATS Language Center"]'
            )
        ):
            targets["ABSTRACT"] = paragraph

    missing = [label for label, _, _ in ENTRY_DATA if label not in targets]
    if missing:
        raise RuntimeError(
            "Front-matter target paragraphs were not found: " + ", ".join(missing)
        )
    return targets


def remove_outer_toc_preamble(paragraph_element) -> None:
    """Keep only pPr and the cached entry hyperlink in a copied TOC paragraph."""
    hyperlink = paragraph_element.find(qn("w:hyperlink"))
    if hyperlink is None:
        raise RuntimeError("Cached TOC hyperlink was not found.")
    for child in list(paragraph_element):
        if child.tag not in {qn("w:pPr"), qn("w:hyperlink")}:
            paragraph_element.remove(child)


def retarget_cached_entry(
    paragraph_element, label: str, bookmark_name: str, page_text: str
) -> None:
    hyperlink = paragraph_element.find(qn("w:hyperlink"))
    if hyperlink is None:
        raise RuntimeError("Cached TOC hyperlink was not found.")
    hyperlink.set(qn("w:anchor"), bookmark_name)

    text_nodes = hyperlink.xpath(".//w:t")
    if len(text_nodes) < 2:
        raise RuntimeError("Cached TOC entry does not contain label and page text.")
    text_nodes[0].text = label
    text_nodes[-1].text = page_text

    page_fields = [
        node
        for node in hyperlink.xpath(".//w:instrText")
        if "PAGEREF" in (node.text or "").upper()
    ]
    if len(page_fields) != 1:
        raise RuntimeError("Cached TOC entry PAGEREF field was not found uniquely.")
    page_fields[0].text = f" PAGEREF {bookmark_name} \\h "


def update_cached_toc(document: Document) -> None:
    toc_first = None
    for paragraph in document.paragraphs:
        field_codes = paragraph._p.xpath(".//w:instrText")
        if any('TOC \\o "1-3"' in (node.text or "") for node in field_codes):
            toc_first = paragraph
            break
    if toc_first is None:
        raise RuntimeError("The main Table of Contents field was not found.")

    original_first = deepcopy(toc_first._p)
    original_kata = deepcopy(original_first)
    remove_outer_toc_preamble(original_kata)

    # The main TOC now reads normal outline headings plus the dedicated C entries.
    outer_fields = [
        node
        for node in toc_first._p.xpath(".//w:instrText")
        if 'TOC \\o "1-3"' in (node.text or "")
    ]
    if len(outer_fields) != 1:
        raise RuntimeError("The main TOC instruction was not found uniquely.")
    outer_fields[0].text = ' TOC \\o "1-3" \\h \\z \\u \\f C '

    # Reuse the existing first cached paragraph for the first requested entry.
    retarget_cached_entry(toc_first._p, *ENTRY_DATA[0])

    previous = toc_first._p
    for label, bookmark_name, page_text in ENTRY_DATA[1:]:
        new_entry = deepcopy(original_kata)
        retarget_cached_entry(new_entry, label, bookmark_name, page_text)
        previous.addnext(new_entry)
        previous = new_entry

    # Restore the original KATA PENGANTAR entry after the four new entries.
    previous.addnext(original_kata)


def set_update_fields(document: Document) -> None:
    settings = document.settings._element
    update_fields = settings.find(qn("w:updateFields"))
    if update_fields is None:
        update_fields = OxmlElement("w:updateFields")
        settings.append(update_fields)
    update_fields.set(qn("w:val"), "true")


def main() -> None:
    document = Document(SOURCE_DOCX)
    targets = find_frontmatter_paragraphs(document)

    bookmark_id = next_bookmark_id(document)
    for label, bookmark_name, _ in ENTRY_DATA:
        add_tc_entry(targets[label], label, bookmark_name, bookmark_id)
        bookmark_id += 1

    update_cached_toc(document)
    set_update_fields(document)
    document.save(OUTPUT_DOCX)
    print(OUTPUT_DOCX)


if __name__ == "__main__":
    main()
