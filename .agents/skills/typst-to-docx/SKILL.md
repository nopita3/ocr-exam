---
name: typst-to-docx
description: >-
  Convert a Typst teaching handout (typst/output/<topic>/main.typ) into a native
  Word .docx file with TH Sarabun New, OMML math equations, and embedded PNG
  figures. Use when exporting a Typst handout to Word/DOCX or fixing DOCX
  conversion issues.
---

# Typst Handout to Word (`.docx`)

Convert any handout built with `typst/templates/handout.typ` into an editable
Microsoft Word `.docx` (A4, 2.5 cm margins, `TH Sarabun New` 14/16/18 pt, native
OMML `Cambria Math`, and embedded PNG figures) using only Python 3 stdlib +
`Pillow`.

## Steps

1. Run the bundled converter from the repository root:

   ```bash
   python3 .agents/skills/typst-to-docx/scripts/typst_to_docx.py \
     typst/output/<topic>/main.typ
   ```

   By default this writes `typst/output/<topic>/main.docx` and runs post-build
   validation automatically. Pass `-o <path.docx>` to write elsewhere.

2. Inspect the validation summary printed by the script:
   - `XML validation OK` (every `.xml` and `.rels` inside the ZIP parses cleanly).
   - `media == referenced_pngs` (every `.png` referenced in `main.typ` and its
     included `sections/*.typ` is embedded).
   - `raw #directives: []` (no unparsed Typst `#...` markup leaked into Word text).

3. If any PNG is missing or a raw `#directive` leaks:
   - Check which Typst construct caused it in the target `sections/*.typ`.
   - Extend `scripts/typst_to_docx.py` to handle that construct, then rerun step 1
     until all checks pass.

## Supported Constructs & Edge Cases

- **Document chrome**: `#show: handout.with(title: ..., subtitle: ...)`,
  optional cover `#table(...)`, `#include "sections/..."`, and `= Heading`.
- **Boxes** (when present): `#content-box`, `#formula-box`, `#note-box` rendered
  as bordered single-cell monochrome Word tables.
- **Problems**: `#problem-page(heading-text: ..., problem(...)[...])` with
  page breaks per `problem-page`, vertical choices on the left + figure on the
  right in a borderless 2-column table, and 2-column grids when choices are
  images.
- **Inline elements**: `$...$` → Word OMML (`<m:oMath>` with fractions, roots,
  subscripts/superscripts, Greek symbols), `#super[...]`/`#sub[...]`,
  `#strong[...]`/`*...*`, `#problem-figure(...)`, and `#grid(..., table(...), image(...))`.
- **Image sizing**: PNGs are read with `Pillow` to preserve exact aspect ratios
  at 300 DPI, clamped to column bounds.

## Completion Criteria

Done only when:
- `<topic>/main.docx` exists and is non-empty.
- Script exits `0` with `XML validation OK`, `media == referenced_pngs`, and
  `raw #directives: []`.
