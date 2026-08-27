from pathlib import Path
from copy import deepcopy
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI DIAGRAM DAN KETERANGAN FINAL.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI SPASI TABEL DAN LAYOUT FINAL.docx"
)

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
}
W = f"{{{NS['w']}}}"


def insert_ppr_first(paragraph):
    ppr = paragraph.find(f"{W}pPr")
    if ppr is None:
        ppr = etree.Element(f"{W}pPr")
        paragraph.insert(0, ppr)
    return ppr


def set_single_spacing(paragraph):
    ppr = insert_ppr_first(paragraph)
    spacing = ppr.find(f"{W}spacing")
    if spacing is None:
        spacing = etree.Element(f"{W}spacing")

        # Keep the standard Word paragraph-property ordering stable.
        insert_before = {
            f"{W}contextualSpacing",
            f"{W}mirrorIndents",
            f"{W}suppressOverlap",
            f"{W}jc",
            f"{W}textDirection",
            f"{W}textAlignment",
            f"{W}textboxTightWrap",
            f"{W}outlineLvl",
            f"{W}divId",
            f"{W}cnfStyle",
            f"{W}rPr",
            f"{W}sectPr",
            f"{W}pPrChange",
        }
        position = len(ppr)
        for index, child in enumerate(ppr):
            if child.tag in insert_before:
                position = index
                break
        ppr.insert(position, spacing)

    spacing.set(f"{W}before", "0")
    spacing.set(f"{W}after", "0")
    spacing.set(f"{W}line", "240")
    spacing.set(f"{W}lineRule", "auto")

    # Disable automatic paragraph spacing if it was present on the source.
    spacing.attrib.pop(f"{W}beforeAutospacing", None)
    spacing.attrib.pop(f"{W}afterAutospacing", None)


def prevent_row_split(row):
    trpr = row.find(f"{W}trPr")
    if trpr is None:
        trpr = etree.Element(f"{W}trPr")
        row.insert(0, trpr)
    if trpr.find(f"{W}cantSplit") is None:
        trpr.append(etree.Element(f"{W}cantSplit"))


def split_final_testing_row(root):
    """Keep the repeated header visible above the last row of Tabel 3.4."""
    matches = []
    for table in root.xpath(".//w:tbl", namespaces=NS):
        text = "".join(table.xpath(".//w:t/text()", namespaces=NS))
        if (
            "Antarmuka yang Diuji" in text
            and "Cara Pengujian" in text
            and "Hasil yang Sebenarnya" in text
        ):
            matches.append(table)

    if len(matches) != 1:
        raise RuntimeError(
            "Tabel rancangan pengujian harus ditemukan tepat satu kali."
        )

    table = matches[0]
    rows = table.xpath("./w:tr", namespaces=NS)
    if len(rows) != 21:
        raise RuntimeError(
            "Tabel rancangan pengujian tidak memiliki 1 header dan 20 baris data."
        )

    new_table = etree.Element(f"{W}tbl")
    for child in table:
        if child.tag in {f"{W}tblPr", f"{W}tblGrid"}:
            new_table.append(deepcopy(child))

    header_row = deepcopy(rows[0])
    final_row = rows[-1]
    table.remove(final_row)
    new_table.append(header_row)
    new_table.append(final_row)

    # A normal repeated header was omitted by LibreOffice when only the final
    # data row flowed onto the next page. Split that row into a small
    # continuation table and start it on the next page so its copied header is
    # always displayed.
    break_paragraph = etree.Element(f"{W}p")
    ppr = etree.SubElement(break_paragraph, f"{W}pPr")
    spacing = etree.SubElement(ppr, f"{W}spacing")
    spacing.set(f"{W}before", "0")
    spacing.set(f"{W}after", "0")
    spacing.set(f"{W}line", "20")
    spacing.set(f"{W}lineRule", "exact")
    run = etree.SubElement(break_paragraph, f"{W}r")
    break_element = etree.SubElement(run, f"{W}br")
    break_element.set(f"{W}type", "page")

    parent = table.getparent()
    position = parent.index(table)
    parent.insert(position + 1, break_paragraph)
    parent.insert(position + 2, new_table)
    return 1


def main():
    with ZipFile(SOURCE, "r") as source_zip:
        root = etree.fromstring(source_zip.read("word/document.xml"))
        testing_table_split = split_final_testing_row(root)

        table_paragraphs = root.xpath(".//w:tc//w:p", namespaces=NS)
        for paragraph in table_paragraphs:
            set_single_spacing(paragraph)

        table_rows = root.xpath(".//w:tbl/w:tr", namespaces=NS)
        for row in table_rows:
            prevent_row_split(row)

        # These nodes only record where Word broke a page during an earlier
        # render. They are not authored page breaks and can create stale gaps
        # after table rows become shorter. Real pageBreakBefore/manual breaks
        # remain untouched.
        rendered_breaks = root.xpath(".//w:lastRenderedPageBreak", namespaces=NS)
        for rendered_break in rendered_breaks:
            rendered_break.getparent().remove(rendered_break)

        # LibreOffice produced an extra blank page when the BAB V heading kept
        # its stale pageBreakBefore after the table reflow. Remove that direct
        # property; the heading's keep-with-next behavior naturally places the
        # complete chapter opening on the following page without an empty page.
        bab_v_adjusted = 0
        for paragraph in root.xpath(".//w:body/w:p", namespaces=NS):
            text = "".join(paragraph.xpath(".//w:t/text()", namespaces=NS))
            if text != "BAB VKESIMPULAN DAN SARAN":
                continue
            ppr = paragraph.find(f"{W}pPr")
            page_break_before = (
                ppr.find(f"{W}pageBreakBefore") if ppr is not None else None
            )
            if page_break_before is not None:
                ppr.remove(page_break_before)

            bab_v_adjusted += 1

        if bab_v_adjusted != 1:
            raise RuntimeError(
                "Judul BAB V untuk koreksi halaman harus ditemukan tepat satu kali."
            )

        kebutuhan_adjusted = 0
        for paragraph in root.xpath(".//w:body/w:p", namespaces=NS):
            text = "".join(paragraph.xpath(".//w:t/text()", namespaces=NS))
            if text != "Kebutuhan Fungsional":
                continue
            ppr = paragraph.find(f"{W}pPr")
            page_break_before = (
                ppr.find(f"{W}pageBreakBefore") if ppr is not None else None
            )
            if page_break_before is not None:
                ppr.remove(page_break_before)
            kebutuhan_adjusted += 1

        if kebutuhan_adjusted != 1:
            raise RuntimeError(
                "Judul Kebutuhan Fungsional harus ditemukan tepat satu kali."
            )

        updated_xml = etree.tostring(
            root,
            xml_declaration=True,
            encoding="UTF-8",
            standalone=True,
        )

        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(OUTPUT, "w", compression=ZIP_DEFLATED) as output_zip:
            for entry in source_zip.infolist():
                data = (
                    updated_xml
                    if entry.filename == "word/document.xml"
                    else source_zip.read(entry.filename)
                )
                output_zip.writestr(entry, data)

    with ZipFile(OUTPUT, "r") as verify_zip:
        bad_entry = verify_zip.testzip()
        if bad_entry:
            raise RuntimeError(f"ZIP rusak pada entri: {bad_entry}")

        check_root = etree.fromstring(verify_zip.read("word/document.xml"))
        paragraphs = check_root.xpath(".//w:tc//w:p", namespaces=NS)
        invalid = []
        for index, paragraph in enumerate(paragraphs, start=1):
            spacing = paragraph.find("./w:pPr/w:spacing", namespaces=NS)
            if spacing is None:
                invalid.append(index)
                continue
            values = (
                spacing.get(f"{W}before"),
                spacing.get(f"{W}after"),
                spacing.get(f"{W}line"),
                spacing.get(f"{W}lineRule"),
            )
            if values != ("0", "0", "240", "auto"):
                invalid.append(index)

        if invalid:
            raise RuntimeError(
                "Format spasi tabel belum konsisten pada paragraf: "
                + ", ".join(map(str, invalid[:20]))
            )

    print(OUTPUT)
    print(f"Tabel: {len(check_root.xpath('.//w:tbl', namespaces=NS))}")
    print(f"Paragraf sel diperbarui: {len(paragraphs)}")
    print(f"Baris tabel dicegah terbelah: {len(table_rows)}")
    print(f"Penanda pagination lama dibersihkan: {len(rendered_breaks)}")
    print(f"Page break lama BAB V dibersihkan: {bab_v_adjusted}")
    print(f"Gap sebelum Kebutuhan Fungsional dibersihkan: {kebutuhan_adjusted}")
    print(f"Baris terakhir tabel pengujian diberi header lanjutan: {testing_table_split}")


if __name__ == "__main__":
    main()
