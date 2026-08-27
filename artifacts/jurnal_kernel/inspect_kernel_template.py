from __future__ import annotations

from pathlib import Path
from zipfile import ZipFile
import hashlib
import json

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn


PATH = Path("/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Jurnal Kernel/Template .docx")


def font_info(run):
    rpr = run._element.rPr
    rfonts = rpr.rFonts if rpr is not None else None
    return {
        "text": run.text[:80],
        "name": run.font.name,
        "ascii": rfonts.get(qn("w:ascii")) if rfonts is not None else None,
        "size_pt": round(run.font.size.pt, 2) if run.font.size else None,
        "bold": run.bold,
        "italic": run.italic,
        "underline": bool(run.underline),
        "superscript": run.font.superscript,
    }


def paragraph_info(index, paragraph):
    pf = paragraph.paragraph_format
    return {
        "index": index,
        "style": paragraph.style.name,
        "text": paragraph.text[:240],
        "alignment": str(paragraph.alignment),
        "left_indent_cm": round(pf.left_indent.cm, 2) if pf.left_indent else None,
        "first_line_indent_cm": round(pf.first_line_indent.cm, 2) if pf.first_line_indent else None,
        "space_before_pt": round(pf.space_before.pt, 2) if pf.space_before else None,
        "space_after_pt": round(pf.space_after.pt, 2) if pf.space_after else None,
        "line_spacing": pf.line_spacing,
        "keep_with_next": pf.keep_with_next,
        "page_break_before": pf.page_break_before,
        "runs": [font_info(run) for run in paragraph.runs if run.text][:8],
    }


doc = Document(PATH)
result = {
    "sha256": hashlib.sha256(PATH.read_bytes()).hexdigest(),
    "paragraphs": [paragraph_info(i, p) for i, p in enumerate(doc.paragraphs)],
    "tables": [],
    "headers": [],
    "footers": [],
}

for ti, table in enumerate(doc.tables):
    result["tables"].append(
        {
            "index": ti,
            "style": table.style.name if table.style else None,
            "rows": len(table.rows),
            "cols": len(table.columns),
            "autofit": table.autofit,
            "cells": [
                {
                    "row": ri,
                    "col": ci,
                    "width_cm": round(cell.width.cm, 2) if cell.width else None,
                    "text": cell.text[:400],
                    "paragraphs": [paragraph_info(pi, p) for pi, p in enumerate(cell.paragraphs)],
                }
                for ri, row in enumerate(table.rows)
                for ci, cell in enumerate(row.cells)
            ],
        }
    )

for si, section in enumerate(doc.sections):
    for kind, part in (("header", section.header), ("first_header", section.first_page_header)):
        result["headers"].append(
            {
                "section": si,
                "kind": kind,
                "paragraphs": [paragraph_info(i, p) for i, p in enumerate(part.paragraphs)],
            }
        )
    for kind, part in (("footer", section.footer), ("first_footer", section.first_page_footer)):
        result["footers"].append(
            {
                "section": si,
                "kind": kind,
                "paragraphs": [paragraph_info(i, p) for i, p in enumerate(part.paragraphs)],
            }
        )

with ZipFile(PATH) as archive:
    result["parts"] = [
        {
            "path": name,
            "size": len(archive.read(name)),
            "sha256": hashlib.sha256(archive.read(name)).hexdigest(),
        }
        for name in archive.namelist()
    ]

print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
