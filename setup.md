# Physics Exam Transcriber — Agent Setup

Execute this setup in the current repository. Git and Playwright MCP are already configured. Inspect existing files, preserve configuration, and do not run git init again. Detect whether the host is Codex or OpenCode. Do not commit changes unless requested.

## 1. Project structure

```text
physics-exam-transcriber/
├── AGENTS.md
├── README.md
├── .gitignore
├── .agents/skills/physics-transcriber/SKILL.md   # Codex
├── .opencode/skills/physics-transcriber/SKILL.md # OpenCode
└── output/
    ├── A-Level/
    │   └── 2559/
    │       ├── questions.md
    │       ├── metadata.json
    │       ├── progress.json
    │       └── images/
    ├── PAT2/
    │   └── 2564/03/
    ├── PAT3/
    ├── TPAT3/
    ├── POSN/
    ├── IPST/
    ├── TPhO/
    ├── IJSO/
    ├── O-NET/
    ├── TEDET/
    └── etc/
```

Create only the skill path appropriate to the host; do not duplicate skills unnecessarily. The tree illustrates future outputs, not files to populate during setup. Create exam directories dynamically using `output/<exam-type>/<BE-year>/<MM>/`. Use Buddhist Era years and two-digit months. Omit the month if unverified. Classify historical 9 วิชาสามัญ physics exams under A-Level, preserving the original title in metadata. If multiple distinct sessions share a directory, use a session subdirectory to avoid overwriting.

## 2. Master instructions for the agent

### Objective and setup

Automate the existing manual workflow: open an online exam PDF, capture page images, read them using model vision, and transcribe authorized questions into Markdown and LaTeX.

Primary source: https://sites.google.com/view/tonsonphysics

Create or carefully merge `AGENTS.md`, `README.md`, `.gitignore`, and the reusable `physics-transcriber` skill. Preserve existing MCP settings. The skill must have YAML frontmatter with `name: physics-transcriber` and a description explaining when to use it. Place the workflow below in SKILL.md. Keep AGENTS.md concise: instruct future agents to load the skill, follow output conventions, validate against screenshots, resume progress, and never fabricate content. README.md should explain setup, usage and output layout. Ignore temporary screenshots and browser credentials, not final question diagrams or Markdown outputs.

### Skill workflow

**Discover:** Use Playwright MCP to open the source site, locate the requested exam category, year and session, and identify the Google Drive PDF link. Record the source URL and original document title. Process only the requested exam and question range.

**Open:** Follow the Drive link, switch tabs if necessary, wait for actual PDF rendering, identify page count if available, and adjust viewport and zoom for readable Thai text and equations.

**Capture and read:** Use the available Playwright screenshot tool (typically `browser_take_screenshot`) and prefer image responses delivered directly to the vision-capable model. Inspect actual images rather than relying on accessibility snapshots. Scroll systematically, overlap screenshots for split questions, and recapture unclear areas. Verify the model actually receives image content. If not, try reading a saved screenshot using an available image-reading tool. Do not treat a screenshot filename alone as evidence of visual inspection.

**Transcribe:** Reproduce only questions the user is authorized to reproduce. Preserve original Thai/English wording, question numbers, choices, numerical values, units, tables, graphs and equations. Use `$...$` for inline LaTeX and `$$...$$` for display math. Do not solve, paraphrase or invent content. Mark unreadable portions `[อ่านไม่ชัด]`. Preserve original PDF page references.

**Diagrams:** When permitted, save original diagram crops as `images/q001_fig01.png`, `images/q005_fig02.png`, etc. Reference them with relative Markdown paths. Do not redraw unless requested. Verify that referenced files exist.

**Validate:** Compare each transcription against the screenshot; check numbering, choices, units, numerical values, equations, diagrams, missing questions and duplicates. Mark uncertain questions for review rather than verified.

**Save and resume:** Write `questions.md` incrementally without duplicating existing questions. Maintain `metadata.json` with original title, category, verified year/month, source URLs, and page/question counts if known. Maintain `progress.json` with source URL, current page, completed and pending question numbers, review items and completion status. Resume from the last verified question. Do not mark the exam complete unless all requested questions are accounted for.

### Tool policy

Use existing Playwright MCP, model vision and filesystem tools first. No PyMuPDF, OCR, Python scripts or additional dependencies by default. If Drive fails to render, try an alternative permitted reading method and report limitations. Ask before installing additional dependencies. Never bypass authentication or document access/download restrictions. Do not fabricate inaccessible content.

### Acceptance test

After setup, verify MCP availability and skill discovery. Open Tonsonphysics, locate the historical 9 วิชาสามัญ physics exam for 2559, open its Drive viewer, and verify actual screenshot delivery and visual inspection. Do not transcribe the entire exam during setup. Report files created, skill path, output convention, actual test results and blockers. Do not claim success without evidence.

## 3. Expected Markdown output

The following is a synthetic formatting example, NOT a real question from the 2559 exam.

```markdown
# ข้อสอบฟิสิกส์ 9 วิชาสามัญ ปี 2559

- Category: A-Level
- Year: 2559
- Source: [Original PDF](URL)

---

## ข้อ 1

(วิชาสามัญ มี.ค. 2559)วัตถุมวล $2\,\mathrm{kg}$ เคลื่อนที่ด้วยความเร็ว $5\,\mathrm{m/s}$ วัตถุมีพลังงานจลน์เท่าใด

1. $10\,\mathrm{J}$
2. $15\,\mathrm{J}$
3. $20\,\mathrm{J}$
4. $25\,\mathrm{J}$
5. $50\,\mathrm{J}$

<!-- Source: PDF page 1 -->

---

## ข้อ 2

(วิชาสามัญ มี.ค. 2559)ข้อความโจทย์...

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
    A[User requests exam and question range] --> B[Read AGENTS.md and load physics-transcriber skill]
    B --> C[Playwright opens Tonsonphysics]
    C --> D[Open Google Drive PDF viewer]
    D --> E[Capture screenshot and inspect with Vision]
    E --> F[Transcribe and validate]
    F --> G[Save questions, diagrams, metadata and progress]
    G --> H{Requested range complete?}
    H -->|No| E
    H -->|Yes| I[Report output and unresolved review items]
```

Example commands after setup:

- `ถอดโจทย์ A-Level ฟิสิกส์ ปี 2559 ทุกข้อ`
- `ถอดโจทย์ PAT2 มีนาคม 2564 ข้อ 1-25`
- `Resume A-Level 2559`
- `ตรวจสอบสมการและตัวเลือก A-Level 2559 เทียบกับ PDF ต้นฉบับ`

Start by inspecting the current repository and implementing the setup above. Stop after the acceptance test and report results.
