from __future__ import annotations

import os
import stat
import tempfile
import zipfile
from pathlib import Path

from lxml import etree


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI CLASS DIAGRAM V2.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI CLASS DIAGRAM V3.docx"
)
REVISED_IMAGE = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi/"
    "class_diagram_revised/class_diagram_2_revised.png"
)

STYLES_ENTRY = "word/styles.xml"
MEDIA_ENTRY = "word/media/image32.png"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = f"{{{W_NS}}}"


def repair_styles(styles_xml: bytes) -> tuple[bytes, list[str]]:
    parser = etree.XMLParser(remove_blank_text=False)
    root = etree.fromstring(styles_xml, parser)
    repaired_style_ids: list[str] = []

    for style in root.findall(f"{W}style"):
        if style.find(f"{W}name") is not None:
            continue

        style_id = style.get(f"{W}styleId")
        if not style_id:
            raise RuntimeError("Ditemukan style tanpa w:styleId")

        name = etree.Element(f"{W}name")
        name.set(f"{W}val", f"Table Style {style_id}")
        style.insert(0, name)
        repaired_style_ids.append(style_id)

    if not repaired_style_ids:
        raise RuntimeError("Tidak ditemukan style tanpa nama untuk diperbaiki")

    repaired_xml = etree.tostring(
        root,
        encoding="UTF-8",
        xml_declaration=True,
        standalone=True,
    )
    return repaired_xml, repaired_style_ids


def main() -> None:
    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)
    if not REVISED_IMAGE.exists():
        raise FileNotFoundError(REVISED_IMAGE)

    fd, temporary_name = tempfile.mkstemp(
        prefix="revisi_class_diagram_v3_", suffix=".docx", dir=OUTPUT.parent
    )
    os.close(fd)
    temporary_path = Path(temporary_name)

    try:
        with zipfile.ZipFile(SOURCE, "r") as source_zip:
            names = set(source_zip.namelist())
            for required_entry in (STYLES_ENTRY, MEDIA_ENTRY):
                if required_entry not in names:
                    raise RuntimeError(
                        f"Bagian DOCX tidak ditemukan: {required_entry}"
                    )

            repaired_styles, repaired_style_ids = repair_styles(
                source_zip.read(STYLES_ENTRY)
            )

            with zipfile.ZipFile(temporary_path, "w") as output_zip:
                for item in source_zip.infolist():
                    if item.filename == STYLES_ENTRY:
                        data = repaired_styles
                    elif item.filename == MEDIA_ENTRY:
                        data = REVISED_IMAGE.read_bytes()
                    else:
                        data = source_zip.read(item.filename)
                    output_zip.writestr(item, data)

        os.replace(temporary_path, OUTPUT)
        OUTPUT.chmod(
            stat.S_IRUSR
            | stat.S_IWUSR
            | stat.S_IRGRP
            | stat.S_IROTH
        )
        print(OUTPUT)
        print(
            "Styles repaired:",
            len(repaired_style_ids),
            ", ".join(repaired_style_ids),
        )
    finally:
        temporary_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
