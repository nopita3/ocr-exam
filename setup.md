# OCR-Exam & Physics Handout — Universal Agent Setup Guide

> **สำหรับผู้ใช้ทั่วไป (Non-Tech / ไม่มี VS Code หรือ Antigravity):**
> ไม่จำเป็นต้องพิมพ์คำสั่งเอง แค่เปิดเอเจนต์ตัวใดก็ได้ที่มีบนเครื่อง (**Claude Code**, **Codex**, **Gemini CLI**, **OpenCode**, **Antigravity**, หรือเอเจนต์ที่รันคำสั่งเทอร์มินัลได้) แล้วคัดลอกข้อความนี้ส่งให้เอเจนต์:
>
> ```text
> ช่วยโคลนและตั้งค่าโปรเจกต์ https://github.com/nopita3/ocr-exam ตามไฟล์ setup.md ให้ครบทุกส่วน
> (Playwright MCP + exam-transcriber + Typst + ฟอนต์ TH Sarabun New/Latin Modern + TikZ/XeLaTeX)
> ตรวจระบบปฏิบัติการบนเครื่องฉันอัตโนมัติ ติดตั้งส่วนที่ขาด และรันทดสอบจนพร้อมใช้งาน
> ```

---

## 0. Agent Execution Protocol

You are setting up the **`ocr-exam`** workspace for a user who may be **non-technical** and may not have VS Code or an IDE installed. Execute the steps below autonomously and carefully:

1. **Detect environment first:**
   - OS & architecture (`uname -s`, `uname -m` on macOS/Linux, or PowerShell `$env:OS` / `winget` on Windows).
   - Host AI agent (**Claude Code**, **Codex**, **Gemini CLI**, **OpenCode**, **Antigravity**, or generic MCP client).
   - Whether the current working directory is already inside `ocr-exam`. If not, clone it:
     ```sh
     git clone https://github.com/nopita3/ocr-exam.git
     cd ocr-exam
     ```
2. **Preserve existing state:** Do **not** run `git init` again, do **not** overwrite existing `output/` exam files or user credentials, and do **not** commit changes unless asked.
3. **Ask before privileged installs:** If installing system packages (`apt`, `brew`, `winget`, `choco`, `sudo`) is required, briefly list what is missing and why, then proceed once permitted (or install into user-space where possible).
4. **Verify every component with real command output** (Section 5) before reporting setup complete.

---

## 1. Repository Structure

```text
ocr-exam/
├── AGENTS.md                                      # Core workspace rules for all agents
├── README.md                                      # Human-readable project overview
├── setup.md                                       # This universal setup guide
├── opencode.json                                  # Pre-configured Playwright MCP for OpenCode
├── .gitignore
├── .agents/skills/
│   ├── exam-transcriber/SKILL.md                  # Multi-subject PDF -> Markdown/LaTeX exam OCR
│   └── tikz-diagrams/                             # Monochrome TikZ diagram creation + visual QA
├── typst/
│   ├── fonts/                                     # Desktop SIPA TH Sarabun New (Regular/Bold/Italic/BoldItalic)
│   ├── templates/handout.typ                      # A4 monochrome teaching handout template
│   ├── examples/sample-handout.typ                # Ready-to-compile sample handout
│   ├── output/<topic>/                            # Generated teaching handouts (main.typ, sections/, figures/)
│   ├── build.sh                                   # Helper: compile, watch, png, clean-figs, fonts
│   ├── Makefile
│   └── README.md
└── output/
    └── <subject>/<exam-type>/<BE-year>/<MM>/      # Transcribed exams (questions.md, metadata.json, progress.json, images/)
```

---

## 2. Install Dependencies (Check First, Install Only What Is Missing)

Run a quick check before installing anything:

```sh
git --version || true
node --version || true
npx --version || true
typst --version || true
xelatex --version || true
pdftoppm -v || true
python3 --version || true
python3 -c "import PIL, fitz; print('PIL+PyMuPDF OK')" || true
```

### 2.1 Core Runtime (Git + Node.js >= 20)

- **macOS:** `brew install git node`
- **Ubuntu/Debian Linux:** `sudo apt-get update && sudo apt-get install -y git curl xz-utils nodejs npm` (ensure Node >= 20 via NodeSource or `nvm` if distro Node is older)
- **Windows (PowerShell):** `winget install --id Git.Git -e && winget install --id OpenJS.NodeJS.LTS -e`

### 2.2 Playwright MCP & Browser (For Reading Exam PDFs)

Install Chromium for `@playwright/mcp`:

```sh
npx --yes --package=@playwright/mcp@latest -- playwright install chromium
```

*(If Playwright MCP reports `chrome-for-testing is not installed`, run `npx @playwright/mcp install-browser chrome-for-testing`.)*

Register the **`playwright`** MCP server **only for the detected host agent**:

- **Claude Code:**
  ```sh
  claude mcp add --transport stdio --scope local playwright -- npx -y @playwright/mcp@latest --headless --isolated --browser chromium
  ```
- **Codex:**
  ```sh
  codex mcp add playwright -- npx -y @playwright/mcp@latest --headless --isolated --browser chromium
  ```
- **Gemini CLI** (merge into `~/.gemini/settings.json` or `.gemini/settings.json`):
  ```json
  {
    "mcpServers": {
      "playwright": {
        "command": "npx",
        "args": ["-y", "@playwright/mcp@latest", "--headless", "--isolated", "--browser", "chromium"]
      }
    }
  }
  ```
- **OpenCode:** Already configured in `opencode.json`. Verify with `opencode mcp list`.
- **Other MCP-capable agents:** Add the same `mcpServers.playwright` stdio config above.

### 2.3 Typst CLI & Fonts (For Teaching Handouts)

#### Install Typst CLI
- **macOS:** `brew install typst`
- **Linux (`x86_64`):**
  ```sh
  curl -fsSL -o /tmp/typst.tar.xz https://github.com/typst/typst/releases/latest/download/typst-x86_64-unknown-linux-musl.tar.xz
  tar --no-same-owner -xJf /tmp/typst.tar.xz -C /tmp
  sudo install -m 0755 /tmp/typst-x86_64-unknown-linux-musl/typst /usr/local/bin/typst
  ```
  *(For `aarch64`/ARM64 Linux, replace `x86_64` with `aarch64`. If no `sudo`, install to `~/.local/bin/typst` and add to `PATH`.)*
- **Windows (PowerShell):** `winget install --id Typst.Typst -e`

#### Verify / Install Fonts
1. **TH Sarabun New (SIPA Desktop Edition — 1:1 Microsoft Word sizing):**
   - Already bundled in `typst/fonts/THSarabunNew-{Regular,Bold,Italic,BoldItalic}.ttf`.
   - **Important:** Do **not** replace these with upscaled webfonts (which have `xHeight/UPM ≈ 0.520` and render ~1.5x larger than Word). Desktop SIPA `TH Sarabun New` has `xHeight/UPM = 0.340`.
   - If the files are missing, download from:
     ```sh
     mkdir -p typst/fonts
     curl -fsSL -o typst/fonts/THSarabunNew-Regular.ttf    "https://raw.githubusercontent.com/epsilonxe/SIPAFonts/master/THSarabunNew.ttf"
     curl -fsSL -o typst/fonts/THSarabunNew-Bold.ttf       "https://raw.githubusercontent.com/epsilonxe/SIPAFonts/master/THSarabunNew%20Bold.ttf"
     curl -fsSL -o typst/fonts/THSarabunNew-Italic.ttf     "https://raw.githubusercontent.com/epsilonxe/SIPAFonts/master/THSarabunNew%20Italic.ttf"
     curl -fsSL -o typst/fonts/THSarabunNew-BoldItalic.ttf "https://raw.githubusercontent.com/epsilonxe/SIPAFonts/master/THSarabunNew%20BoldItalic.ttf"
     ```
2. **Latin Modern Roman & Latin Modern Math:**
   - Installed automatically with TeX Live / MacTeX / MiKTeX (Section 2.4).
   - Verify Typst sees all three families (`TH Sarabun New`, `Latin Modern Roman`, `Latin Modern Math`):
     ```sh
     ./typst/build.sh fonts
     ```

### 2.4 TikZ Diagram Toolchain (`xelatex` + Poppler + Python QA)

Required by `.agents/skills/tikz-diagrams/` to redraw crisp monochrome physics/math/science diagrams and run automated visual QA:

- **Ubuntu/Debian Linux:**
  ```sh
  sudo apt-get update
  sudo apt-get install -y texlive-xetex texlive-pictures texlive-latex-extra texlive-fonts-recommended lmodern poppler-utils python3 python3-pip
  python3 -m pip install --user pillow pymupdf
  ```
- **macOS:**
  ```sh
  brew install --cask mactex-no-gui
  brew install poppler python
  python3 -m pip install pillow pymupdf
  ```
  *(Or lightweight `brew install --cask basictex` followed by `sudo tlmgr install standalone pgf pgfplots xetex fontspec polyglossia lm lm-math tcolorbox enumitem`.)*
- **Windows (PowerShell):**
  ```powershell
  winget install --id MiKTeX.MiKTeX -e
  winget install --id Python.Python.3.12 -e
  winget install --id oschwartz10612.Poppler -e
  py -m pip install pillow pymupdf
  ```
- **Optional (only for TikZ animations):** `ffmpeg` (`apt install ffmpeg` / `brew install ffmpeg` / `winget install Gyan.FFmpeg`).

---

## 3. Register Project Skills for the Detected Agent

The repository already ships both skills under `.agents/skills/`:
- `.agents/skills/exam-transcriber/SKILL.md`
- `.agents/skills/tikz-diagrams/SKILL.md`

Map them **only** if the detected host reads from a different folder:

| Host Agent | Skill Discovery Path | Action |
| :--- | :--- | :--- |
| **Codex / Antigravity / Gemini CLI** | `.agents/skills/` | Already ready — no copy needed |
| **Claude Code** | `.claude/skills/` | `mkdir -p .claude/skills && ln -sfn ../../.agents/skills/exam-transcriber .claude/skills/exam-transcriber && ln -sfn ../../.agents/skills/tikz-diagrams .claude/skills/tikz-diagrams` |
| **OpenCode** | `.opencode/skills/` | Sync `exam-transcriber` and `tikz-diagrams` into `.opencode/skills/` if missing |

Ensure `typst/build.sh` is executable on macOS/Linux:

```sh
chmod +x typst/build.sh
```

---

## 4. Workspace Conventions (Summary for Future Sessions)

1. **Exam Transcription (`exam-transcriber`):**
   - Prioritize user-provided URLs or local PDFs first; otherwise search official/public sources appropriate to the subject.
   - Save outputs to `output/<subject>/<exam-type>/<BE-year>/<MM>/` using lowercase English subject slugs (`physics`, `math`, `chemistry`, `biology`, `english`, `thai`, `social`), BE years, and 2-digit months (omit month if unverified; classify historical 9 วิชาสามัญ under `A-Level`).
   - Always inspect actual screenshots via Vision, keep `metadata.json` and `progress.json` current, preserve original wording/page refs, mark unreadable text `[อ่านไม่ชัด]`, and never fabricate content.
2. **Typst Teaching Handouts (`typst/templates/handout.typ`):**
   - A4 portrait, 1 column, `2.5cm` margins, monochrome (black & white).
   - **Word-matched typography:** `TH Sarabun New` `14pt` body/headings, `16pt` subtitle, `18pt` title, paired with `Latin Modern Roman` / `Latin Modern Math` `10pt`.
   - Borders ONLY on theory/formula/note boxes (`#content-box`, `#formula-box`, `#note-box`).
   - Problems (`#problem` + `#problem-page`) have NO borders, NO written solutions, source tag at the start of the stem, vertical 1-column choices on the left + figure on the right (`figure:`), generous blank workspace, and **1–3 problems per page**.
3. **Mandatory Post-Build Cleanup:**
   - Whenever TikZ figures are compiled and verified for a Typst handout (`typst/output/<topic>/figures/`), **always delete temporary build & QA artifacts** (`*.aux`, `*.log`, `*-visual-qa.json`, `contact-sheet.png`, standalone figure `*.pdf`) via:
     ```sh
     ./typst/build.sh clean-figs typst/output/<topic>/figures
     ```
     leaving only the `.tex` sources and final `.png` figures.

---

## 5. Acceptance Tests (Agent MUST Run Before Finishing)

Run all checks below and report actual results (do not claim success without evidence):

```sh
# 1. Verify toolchain versions
node --version
typst --version
xelatex --version | head -n 1
pdftoppm -v 2>&1 | head -n 1
python3 -c "import PIL, fitz; print('Python PIL + PyMuPDF OK')"

# 2. Verify fonts (must show TH Sarabun New 4 weights + Latin Modern Roman + Latin Modern Math)
./typst/build.sh fonts

# 3. Verify Typst handout compilation
./typst/build.sh compile typst/examples/sample-handout.typ

# 4. Verify TikZ safety checker script runs on the bundled template
python3 .agents/skills/tikz-diagrams/scripts/check_tikz_safety.py .agents/skills/tikz-diagrams/templates/standalone.tex
```

5. **Verify Playwright MCP:** Confirm the `playwright` MCP server is connected and can open a test page or user-provided PDF link and deliver a screenshot.
6. **Report to the user** in a clear summary table (`PASS` / `FAIL` / `MISSING`) covering:
   - Playwright MCP + Browser
   - Skills (`exam-transcriber`, `tikz-diagrams`)
   - Typst CLI + Fonts (`TH Sarabun New`, `Latin Modern`) + `sample-handout.pdf` build
   - XeLaTeX + Poppler + Python (`Pillow`, `PyMuPDF`)
   - Any remaining blocker or manual step (if any).

---

## 6. Example User Prompts After Setup

- **ถอดข้อสอบจาก PDF:** `ใช้สกิล exam-transcriber ถอดโจทย์ A-Level ฟิสิกส์ ปี 2568 ข้อ 1–5 จาก <URL หรือพาธไฟล์>`
- **ถอดต่อจากที่ค้างไว้:** `ถอดข้อสอบต่อจาก progress.json ใน output/physics/A-Level/2568/03/ จนถึงข้อ 15`
- **สร้างชีทประกอบการสอน Typst + วาดรูป TikZ:** `ช่วยค้นหาข้อสอบเรื่องบีต การสั่นพ้อง และดอปเพลอร์จาก output/ แล้วสร้างชีท Typst โทนขาว-ดำไว้ที่ typst/output/<topic>/ พร้อมวาดรูปประกอบใหม่ด้วย tikz-diagrams`
- **คอมไพล์ชีทด้วยตัวเอง (ถ้าต้องการ):**
  ```sh
  ./typst/build.sh compile typst/examples/sample-handout.typ
  ./typst/build.sh watch typst/examples/sample-handout.typ
  ```
