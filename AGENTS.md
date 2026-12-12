# OCR-Exam & Teaching Handout Workspace

## Project Map

```text
.
├── AGENTS.md                                      # Workspace rules and navigation map
├── README.md                                      # Project overview and human usage guide
├── setup.md                                       # Universal automated setup guide (macOS/Linux/Windows)
├── opencode.json                                  # Pre-configured Playwright MCP for OpenCode
├── .agents/skills/
│   ├── exam-transcriber/SKILL.md                  # Multi-subject PDF -> Markdown + LaTeX transcription
│   ├── tikz-diagrams/SKILL.md                     # Standalone TikZ diagram authoring, compilation, and visual QA
│   └── typst-to-docx/SKILL.md                     # Typst teaching handout -> native Word (.docx) converter
├── output/                                        # Exam database (populated dynamically; gitignored)
│   └── <subject>/<exam-type>/<BE-year>/<MM>/      # questions.md, metadata.json, progress.json, images/
└── typst/                                         # Typst teaching handout system
    ├── fonts/                                     # Bundled TH Sarabun New (desktop SIPA edition)
    ├── templates/handout.typ                      # Standard monochrome A4 handout template
    ├── examples/                                  # Reference examples and font calibration sheets
    ├── output/<topic>/                            # Generated handouts (main.typ, main.pdf, sections/, figures/, catalog.md)
    ├── build.sh                                   # CLI helper: compile, watch, png, clean-figs, fonts
    ├── Makefile                                   # Convenience targets for example builds
    └── README.md                                  # Typst template and CLI reference
```

## Exam Transcription Rules (`exam-transcriber`)

- For exam discovery, transcription, resumption, or verification across any subject, load `exam-transcriber`.
- Prioritize user-provided URLs or local files first. When searching online, locate official or publicly accessible sources appropriate to the requested subject rather than defaulting to a single hardcoded website.
- Write results to `output/<subject>/<exam-type>/<BE-year>/<MM>/` using a lowercase subject slug (e.g., `physics`, `math`, `chemistry`, `biology`, `english`, `thai`, `social`); omit an unverified month and use session subdirectories for distinct sittings that would otherwise share a path. Classify historical 9 วิชาสามัญ exams under `A-Level` within their subject directory.
- Check each transcription against actual screenshots and keep `metadata.json` and `progress.json` current. Resume from the last verified question without duplicating existing entries.
- Preserve the source wording and page references. Never fabricate content; mark unreadable text `[อ่านไม่ชัด]` and flag uncertain questions for review.

## Diagrams & Teaching Handouts (`tikz-diagrams` + `typst/`)

- For creating, redrawing, or verifying vector diagrams, load `tikz-diagrams` and compile standalone `.tex` figures with `xelatex`, running safety checks and visual QA before embedding.
- Build teaching handouts in `typst/output/<topic>/` using `typst/templates/handout.typ` and `./typst/build.sh compile <file.typ>` (which automatically loads `typst/fonts/` with `--root`).
- Keep handout formatting consistent with `typst/templates/handout.typ` unless the user requests otherwise: monochrome A4, `2.5cm` margins, Word-matched `TH Sarabun New` (`14pt` body/headings, `16pt` subtitle, `18pt` title) + `Latin Modern` (`10pt`), framed theory/formula/note boxes, unboxed problems with no written solutions, 1–3 problems per page, and vertical choices paired side-by-side with figures.
- After visual verification passes, always clean up temporary build and QA files (`*.aux`, `*.log`, `*-visual-qa.json`, `contact-sheet.png`, and standalone figure `*.pdf` not embedded by Typst) via `./typst/build.sh clean-figs <figures-dir>`, leaving only the `.tex` sources and final `.png` figures.
