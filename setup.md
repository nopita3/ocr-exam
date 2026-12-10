# Exam Transcriber — Agent Setup

Execute this setup in the current repository. Git and Playwright MCP are already configured. Inspect existing files, preserve configuration, and do not run git init again. Detect whether the host is Codex or OpenCode. Do not commit changes unless requested.

## 1. Project structure

```text
ocr-exam/
├── AGENTS.md
├── README.md
├── .gitignore
├── .agents/skills/exam-transcriber/SKILL.md   # Codex / Antigravity
├── .opencode/skills/exam-transcriber/SKILL.md # OpenCode
└── output/
    ├── physics/
    │   ├── A-Level/
    │   │   └── 2568/03/
    │   │       ├── questions.md
    │   │       ├── metadata.json
    │   │       ├── progress.json
    │   │       └── images/
    │   ├── PAT2/
    │   ├── TPAT3/
    │   ├── A-Net/
    │   └── Ent/
    ├── math/
    │   └── A-Level/2567/03/
    ├── chemistry/
    │   └── A-Level/2567/03/
    ├── biology/
    ├── english/
    ├── thai/
    └── social/
```

Create only the skill path appropriate to the host; do not duplicate skills unnecessarily. The tree illustrates future outputs, not files to populate during setup. Create exam directories dynamically using `output/<subject>/<exam-type>/<BE-year>/<MM>/`. Use lowercase English subject slugs (e.g., `physics`, `math`, `chemistry`, `biology`, `english`, `thai`, `social`), Buddhist Era years, and two-digit months. Omit the month if unverified. Classify historical 9 วิชาสามัญ exams under `A-Level` within their subject directory, preserving the original title in metadata. If multiple distinct sessions share a directory, use a session subdirectory to avoid overwriting.

## 2. Master instructions for the agent

### Objective and setup

Automate the existing manual workflow: open an exam PDF (from a user-provided URL/file or a public/official source matching the requested subject), capture page images, read them using model vision, and transcribe authorized questions into Markdown and LaTeX.

Source discovery priority:
1. User-provided URL, Google Drive link, or local PDF/image file.
2. Official or publicly accessible exam repositories appropriate to the requested subject (e.g., NIETS/สทศ., TCAS/mytcas, POSN/สอวน., IPST/สสวท., or other public archives). Do not hardcode a single subject-specific website as the default source.

Create or carefully merge `AGENTS.md`, `README.md`, `.gitignore`, and the reusable `exam-transcriber` skill. Preserve existing MCP settings. The skill must have YAML frontmatter with `name: exam-transcriber` and a description explaining when to use it. Place the workflow below in SKILL.md. Keep AGENTS.md concise: instruct future agents to load the skill, follow source priority and output conventions, validate against screenshots, resume progress, and never fabricate content. README.md should explain setup, usage and output layout. Ignore temporary screenshots and browser credentials, not final question diagrams or Markdown outputs.

### Skill workflow

**Discover:** Use the user-provided URL or local file first. If none is provided, search official or public sources for the requested subject, exam category, year, and session, and identify the PDF link. Record the source URL/path and original document title. Process only the requested exam and question range.

**Open:** Open the local document or follow the online/Drive link via Playwright MCP, switch tabs if necessary, wait for actual PDF rendering, identify page count if available, and adjust viewport and zoom for readable Thai/English text, equations, formulas, and diagrams.

**Capture and read:** Use the available Playwright screenshot tool (typically `browser_take_screenshot`) and prefer image responses delivered directly to the vision-capable model. Inspect actual images rather than relying on accessibility snapshots. Scroll systematically, overlap screenshots for split questions, and recapture unclear areas. Verify the model actually receives image content. If not, try reading a saved screenshot using an available image-reading tool. Do not treat a screenshot filename alone as evidence of visual inspection.

**Transcribe:** Reproduce only questions the user is authorized to reproduce. Preserve original Thai/English wording, question numbers, choices, numerical values, units, mathematical equations, chemical formulas, reading passages, tables, and graphs. Use `$...$` for inline LaTeX and `$$...$$` for display math. Do not solve, paraphrase or invent content. Mark unreadable portions `[อ่านไม่ชัด]`. Preserve original PDF page references.

**Diagrams:** When permitted, save original diagram crops as `images/q001_fig01.png`, `images/q005_fig02.png`, etc. Reference them with relative Markdown paths. Do not redraw unless requested. Verify that referenced files exist.

**Validate:** Compare each transcription against the screenshot; check numbering, choices, units, numerical values, equations, formulas, passages, diagrams, missing questions and duplicates. Mark uncertain questions for review rather than verified.

**Save and resume:** Write `questions.md` incrementally without duplicating existing questions. Maintain `metadata.json` with subject, original title, category, verified year/month, source URLs/paths, and page/question counts if known. Maintain `progress.json` with source URL/path, current page, completed and pending question numbers, review items and completion status. Resume from the last verified question. Do not mark the exam complete unless all requested questions are accounted for.

### Tool policy

Use existing Playwright MCP, model vision and filesystem tools first. No PyMuPDF, OCR, Python scripts or additional dependencies by default. If a viewer fails to render, try an alternative permitted reading method and report limitations. Ask before installing additional dependencies. Never bypass authentication or document access/download restrictions. Do not fabricate inaccessible content.

### Acceptance test

After setup, verify MCP availability and skill discovery. Open a user-provided PDF link (or locate a public exam PDF for a requested subject), open its viewer, and verify actual screenshot delivery and visual inspection. Do not transcribe the entire exam during setup. Report files created, skill path, output convention, actual test results and blockers. Do not claim success without evidence.

## 3. Expected Markdown output

The following is a synthetic formatting example, NOT a real question.

```markdown
# ข้อสอบคณิตศาสตร์ A-Level ปี 2567

- Subject: math
- Category: A-Level
- Year: 2567
- Source: [Original PDF](URL)

---

## ข้อ 1

(A-Level มี.ค. 2567)กำหนดให้ $f(x) = x^2 - 4x + 3$ ค่าต่ำสุดของ $f(x)$ เท่ากับข้อใด

1. $-2$
2. $-1$
3. $0$
4. $1$
5. $3$

<!-- Source: PDF page 1 -->

---

## ข้อ 2

(A-Level มี.ค. 2567)ข้อความโจทย์...

![รูปประกอบข้อ 2](images/q002_fig01.png)

1. ...
2. ...
3. ...
4. ...
5. ...

<!-- Source: PDF page 1 -->
```

## 4. Runtime workflow

```mermaid
flowchart TD
    A[User requests subject, exam, range, and optional source] --> B[Read AGENTS.md and load exam-transcriber skill]
    B --> C{User provided URL or file?}
    C -->|Yes| D[Open provided source via Playwright or viewer]
    C -->|No| E[Search official or public sources for the subject]
    E --> D
    D --> F[Capture screenshot and inspect with Vision]
    F --> G[Transcribe and validate]
    G --> H[Save questions, diagrams, metadata and progress]
    H --> I{Requested range complete?}
    I -->|No| F
    I -->|Yes| J[Report output and unresolved review items]
```

Example commands after setup:

- `ถอดโจทย์ A-Level คณิตศาสตร์ ปี 2567 ข้อ 1-10 จาก <URL>`
- `ถอดโจทย์ A-Level เคมี ปี 2567 ข้อ 1-5`
- `Resume physics A-Level 2568`
- `ตรวจสอบสมการและตัวเลือก output/physics/A-Level/2568/03/ เทียบกับ PDF ต้นฉบับ`

Start by inspecting the current repository and implementing the setup above. Stop after the acceptance test and report results.
