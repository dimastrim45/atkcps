from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - "
    "REVISI KONEKTOR ACTIVITY DIAGRAM.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - "
    "REVISI KONEKTOR ACTIVITY DIAGRAM V2.docx"
)
EDITED_IMAGE_DIR = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/"
    "artifacts/skripsi/activity_edited_images_v2"
)

REPLACEMENTS = {
    "word/media/image19_connectors.png": EDITED_IMAGE_DIR
    / "image19_connectors_v2.png",
    "word/media/image22_connectors.png": EDITED_IMAGE_DIR
    / "image22_connectors_v2.png",
}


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


for replacement_path in REPLACEMENTS.values():
    if not replacement_path.is_file():
        raise FileNotFoundError(replacement_path)

with ZipFile(SOURCE, "r") as source_zip:
    missing = set(REPLACEMENTS) - set(source_zip.namelist())
    if missing:
        raise RuntimeError(f"Missing media entries: {sorted(missing)}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUTPUT, "w", compression=ZIP_DEFLATED) as output_zip:
        for info in source_zip.infolist():
            data = (
                REPLACEMENTS[info.filename].read_bytes()
                if info.filename in REPLACEMENTS
                else source_zip.read(info.filename)
            )
            output_zip.writestr(clone_zip_info(info), data)

OUTPUT.chmod(0o644)
print(OUTPUT)
