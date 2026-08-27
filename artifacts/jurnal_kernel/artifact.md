# KERNEL template execution contract

## Reference

- Retained reference: `/Users/itcps/Documents/Skripsi/Skripsi/File Skripsi/Jurnal Kernel/Template .docx`
- SHA-256: `8e63b88313337dfa55d985dbd9d9ad3335ef66ed5a7892a449f6c37aebff00a9`
- Reference render: `/Applications/XAMPP/xamppfiles/htdocs/atkcps/artifacts/jurnal_kernel/template-reference-render`
- Reference pages: 8; sections: 1.
- Evidence: `section_audit.py`, `style_lint.py`, `heading_audit.py`, `images_audit.py`, `fields_report.py`, `footnotes_report.py`, and `content_controls.py` outputs reviewed on 2026-08-03.

## Page system

- A4 portrait, one column, mirror margins enabled.
- Margins: top 3.0 cm, inside/left 3.0 cm, bottom 2.5 cm, outside/right 2.5 cm.
- Header and footer distances: 1.27 cm.
- One continuous article section; different-first-page header/footer enabled.
- Maximum article length is 8 pages; template states 6-8 pages.
- Page number is a centered `PAGE` field in the footer. Header and footer geometry must be preserved.

## Recurring header/footer

- Header: four-paragraph publisher block at 9 pt, single spaced, followed by a thin bottom rule: journal name; volume/issue/date placeholder; ISSN/DOI placeholder; rule paragraph.
- First and subsequent header variants use the same wording and geometry.
- Footer: centered page number only.

## Typography and paragraph roles

- Typeface: Times New Roman throughout.
- Article title: 13 pt, bold, centered.
- Author line: 11 pt, italic, centered; superscript affiliation indices and `*` for correspondence.
- Affiliation and correspondence: 11 pt, italic, centered.
- `ABSTRACT` heading: 10 pt, bold italic, centered; English abstract is one italic 10 pt paragraph, single spaced, at most 200 words.
- `ABSTRAK` heading: 10 pt, bold, left; Indonesian abstract is one 10 pt justified paragraph, single spaced, at most 200 words.
- Article-history and keyword rail: headings 10-11 pt bold/italic as shown; entries 9 pt, single spaced. Keywords: no more than five and alphabetically ordered.
- Major section headings: 11 pt, bold, uppercase, left aligned, 18 pt before and 6 pt after.
- Subheadings: 11 pt, bold, title case, left aligned, 10 pt before and 5 pt after; no numeric subsection prefixes.
- Body: 11 pt, justified, single spaced, 1.27 cm first-line indent, no extra after spacing.
- Figure captions: centered below figures, 10 pt, single spaced; keep with the figure.
- Table captions: centered above tables, 10 pt, single spaced; tables use horizontal rules only and no vertical borders.
- References: IEEE numeric style, hanging indent, single spaced, 10-11 pt.

## Components and content flow

1. First-page title/metadata/abstract table.
2. `PENDAHULUAN`.
3. `METODE`, with optional non-numbered subheadings, figures, and tables.
4. `HASIL DAN PEMBAHASAN`, with optional non-numbered subheadings.
5. `KESIMPULAN`.
6. Optional `UCAPAN TERIMA KASIH` only when factual support is supplied.
7. `DAFTAR PUSTAKA` in IEEE order matching citations.

## Editable slot map

- `word/document.xml`, first body table row 0: article title; rewrite.
- First table row 1: author names and superscripts; rewrite to Dimas Tri Martono and Rahmi Rizkiana Putri only.
- First table row 2: affiliation and corresponding-author email; rewrite.
- First table row 3: English abstract; rewrite while preserving merged-cell layout.
- First table rows 4-7: Article History, keywords, Indonesian abstract; rewrite or leave publication dates blank.
- Body after the first table: template instructions and sample assets are removable and must be replaced by the research article.
- Headers/footers: preserve publisher placeholders and page-number fields unchanged.
- Images and tables in the research article may be inserted using the existing centered figure/caption and horizontal-rule table patterns.

## Package preservation

- Preserve: `word/styles.xml`, `word/numbering.xml`, `word/settings.xml`, `word/fontTable.xml`, `word/theme/theme1.xml`, `word/header*.xml`, `word/footer*.xml`, their relationships, `customXML/*`, core relationship structure, and content types.
- Intentionally editable: `word/document.xml`, `word/_rels/document.xml.rels`, and added media relationships required for the article figures.
- Existing sample media may remain as unused package assets; they must not render in the final article.
- No content controls, footnotes, or endnotes are present. Three `PAGE` fields exist and must remain.

## Fidelity gates

- Retained reference hash must remain unchanged.
- Final document must remain A4, one section, mirror margins, 6-8 pages, and visually recognizably KERNEL-derived.
- Publisher header, horizontal rule, footer page numbers, first-page abstract panel, heading scale, paragraph rhythm, table rule style, and grayscale figure treatment must remain consistent.
- Every final page must be rendered and inspected at 100%; no clipping, overlap, isolated captions, broken tables, or unexplained blank pages are acceptable.
