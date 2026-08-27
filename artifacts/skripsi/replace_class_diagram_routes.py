from __future__ import annotations

import os
import stat
import tempfile
import zipfile
from pathlib import Path


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI CLASS DIAGRAM.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - REVISI CLASS DIAGRAM V2.docx"
)
REVISED_IMAGE = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/skripsi/"
    "class_diagram_revised/class_diagram_2_revised.png"
)
MEDIA_ENTRY = "word/media/image32.png"


def main() -> None:
    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)
    if not REVISED_IMAGE.exists():
        raise FileNotFoundError(REVISED_IMAGE)

    fd, temporary_name = tempfile.mkstemp(
        prefix="revisi_jalur_class_diagram_", suffix=".docx", dir=OUTPUT.parent
    )
    os.close(fd)
    temporary_path = Path(temporary_name)

    try:
        with zipfile.ZipFile(SOURCE, "r") as source_zip:
            if MEDIA_ENTRY not in source_zip.namelist():
                raise RuntimeError(f"Media entry tidak ditemukan: {MEDIA_ENTRY}")

            with zipfile.ZipFile(temporary_path, "w") as output_zip:
                for item in source_zip.infolist():
                    data = (
                        REVISED_IMAGE.read_bytes()
                        if item.filename == MEDIA_ENTRY
                        else source_zip.read(item.filename)
                    )
                    output_zip.writestr(item, data)

        os.replace(temporary_path, OUTPUT)
        OUTPUT.chmod(
            stat.S_IRUSR
            | stat.S_IWUSR
            | stat.S_IRGRP
            | stat.S_IROTH
        )
        print(OUTPUT)
    finally:
        temporary_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
