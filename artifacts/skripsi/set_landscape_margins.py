from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from lxml import etree


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI PENGKODEAN SISTEM.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI MARGIN LANDSCAPE.docx"
)

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W_NS}
W = f"{{{W_NS}}}"

# Microsoft Word stores page margins in twentieths of a point (twips).
CM_3 = "1701"
CM_4 = "2268"


def clone_zip_info(info):
    cloned = ZipInfo(info.filename, info.date_time)
    cloned.compress_type = info.compress_type
    cloned.comment = info.comment
    cloned.extra = info.extra
    cloned.internal_attr = info.internal_attr
    cloned.external_attr = info.external_attr
    cloned.create_system = info.create_system
    cloned.flag_bits = info.flag_bits
    return cloned


with ZipFile(SOURCE, "r") as source_zip:
    root = etree.fromstring(source_zip.read("word/document.xml"))
    landscape_sections = []

    for section in root.xpath(".//w:sectPr", namespaces=NS):
        page_size = section.find(W + "pgSz")
        if (
            page_size is not None
            and page_size.get(W + "orient") == "landscape"
        ):
            landscape_sections.append(section)

    if len(landscape_sections) != 1:
        raise RuntimeError(
            f"Expected one landscape section, found {len(landscape_sections)}"
        )

    page_margins = landscape_sections[0].find(W + "pgMar")
    if page_margins is None:
        raise RuntimeError("Landscape section does not contain page margins")

    page_margins.set(W + "top", CM_4)
    page_margins.set(W + "left", CM_3)
    page_margins.set(W + "right", CM_3)
    page_margins.set(W + "bottom", CM_3)

    revised_xml = etree.tostring(
        root,
        encoding="UTF-8",
        xml_declaration=True,
        standalone=True,
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUTPUT, "w", compression=ZIP_DEFLATED) as output_zip:
        for info in source_zip.infolist():
            data = (
                revised_xml
                if info.filename == "word/document.xml"
                else source_zip.read(info.filename)
            )
            output_zip.writestr(clone_zip_info(info), data)

OUTPUT.chmod(0o644)
print(OUTPUT)
