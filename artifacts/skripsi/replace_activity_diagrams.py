from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from lxml import etree


SOURCE = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146.docx"
)
OUTPUT = Path(
    "/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Revisi/1/"
    "SKRIPSI DIMAS TRI M - 06.2019.1.07146 - "
    "REVISI KONEKTOR ACTIVITY DIAGRAM.docx"
)
EDITED_IMAGE_DIR = Path(
    "/Applications/XAMPP/xamppfiles/htdocs/atkcps/"
    "artifacts/skripsi/activity_edited_images"
)

RELATIONSHIP_CHANGES = {
    "rId30": "media/image19_connectors.png",
    "rId32": "media/image21_connectors.png",
    "rId33": "media/image22_connectors.png",
    "rId36": "media/image25_connectors.png",
}

NEW_MEDIA = {
    "word/media/image19_connectors.png": EDITED_IMAGE_DIR
    / "image19_connectors.png",
    "word/media/image21_connectors.png": EDITED_IMAGE_DIR
    / "image21_connectors.png",
    "word/media/image22_connectors.png": EDITED_IMAGE_DIR
    / "image22_connectors.png",
    "word/media/image25_connectors.png": EDITED_IMAGE_DIR
    / "image25_connectors.png",
}

PKG_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CONTENT_TYPE_NS = "http://schemas.openxmlformats.org/package/2006/content-types"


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


for media_path in NEW_MEDIA.values():
    if not media_path.is_file():
        raise FileNotFoundError(media_path)

with ZipFile(SOURCE, "r") as source_zip:
    relationship_name = "word/_rels/document.xml.rels"
    relationship_root = etree.fromstring(source_zip.read(relationship_name))
    relationships = {
        rel.get("Id"): rel
        for rel in relationship_root.findall(f"{{{PKG_REL_NS}}}Relationship")
    }

    for relationship_id, target in RELATIONSHIP_CHANGES.items():
        if relationship_id not in relationships:
            raise RuntimeError(f"Missing relationship: {relationship_id}")
        relationships[relationship_id].set("Target", target)

    content_types_root = etree.fromstring(
        source_zip.read("[Content_Types].xml")
    )
    png_default = content_types_root.xpath(
        "./ct:Default[@Extension='png' and @ContentType='image/png']",
        namespaces={"ct": CONTENT_TYPE_NS},
    )
    if len(png_default) != 1:
        raise RuntimeError("The document package does not define PNG content")

    revised_relationships = etree.tostring(
        relationship_root,
        encoding="UTF-8",
        xml_declaration=True,
        standalone=True,
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(OUTPUT, "w", compression=ZIP_DEFLATED) as output_zip:
        for info in source_zip.infolist():
            data = (
                revised_relationships
                if info.filename == relationship_name
                else source_zip.read(info.filename)
            )
            output_zip.writestr(clone_zip_info(info), data)

        for archive_name, media_path in NEW_MEDIA.items():
            output_zip.writestr(
                archive_name,
                media_path.read_bytes(),
                compress_type=ZIP_DEFLATED,
            )

OUTPUT.chmod(0o644)
print(OUTPUT)
