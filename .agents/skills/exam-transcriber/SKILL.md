---
name: exam-transcriber
description: Use when locating, transcribing, resuming, or verifying exam questions across any subject (e.g., physics, math, chemistry, biology, English, Thai, social studies) from PDFs or images with Playwright screenshots, Markdown, and LaTeX.
---

# Exam transcription

1. **Discover.** Prioritize sources in this order:
   - **First priority:** Use the exact URL, Google Drive link, or local PDF/image file provided by the user.
   - **Second priority:** If the user did not supply a link or file, search for the requested subject, exam series, Buddhist Era year, and sitting from official or publicly accessible exam repositories appropriate to that subject (e.g., NIETS/สทศ., TCAS/mytcas, POSN/สอวน., IPST/สสวท., or other public archives) using web search or Playwright MCP.
   Record the source listing URL (if any), PDF/document URL or local path, and the original document title. Process only the requested exam and question range.
2. **Open.** Open the local document or follow the online/Drive link via Playwright MCP, switch tabs if necessary, and wait for the actual PDF or page to render. Record the page count if available. Adjust viewport and zoom until Thai/English text, equations, chemical formulas, tables, and diagrams are readable.
3. **Capture and inspect.** Use the available Playwright screenshot tool (typically `browser_take_screenshot`). Prefer direct image responses and confirm you actually received and inspected the image. If the tool only provides a path, read the saved screenshot with an image-reading tool. Accessibility snapshots and screenshot filenames do not establish visual verification. Scroll in order, overlap captures where questions span views or pages, and recapture unclear regions.
4. **Transcribe.** Reproduce only questions the user is authorized to reproduce. Preserve Thai and English wording, numbering, choices, numerical values, units, mathematical equations, chemical formulas/reactions, reading passages, tables, and graphs. Use `$...$` for inline LaTeX and `$$...$$` for display math. Use headings such as `## ข้อ 1`. Start the first line of each question with the exam prefix described below. Preserve PDF page references, e.g. `<!-- Source: PDF page 1 -->`; list all applicable pages when a question spans pages. Do not solve, paraphrase, or invent content. Mark unreadable text `[อ่านไม่ชัด]`.
5. **Save diagrams.** When permitted, crop original diagrams into `images/` with names such as `q001_fig01.png` and `q005_fig02.png`. Reference them with relative Markdown links and verify that every referenced file exists. Redraw a diagram only if requested.
6. **Validate.** Compare each question with the actual screenshot. Check numbering, choices, units, values, equations, formulas, passages, diagrams, missing questions, and duplicates. Put uncertain questions on the review list rather than marking them verified.
7. **Save and resume.** Use the output layout below. Update files incrementally as work proceeds. When resuming, check `progress.json` against `questions.md`, use the recorded source and current page to find the last verified question, and continue without duplicating existing entries. Keep pending and review items visible; mark the exam complete only when every requested question is accounted for and verified.

## Exam prefix

Start each question body with `(<exam series> <abbreviated Thai month> <sitting year BE>)` immediately followed by the original question text, with no separating space:

```markdown
## ข้อ 14

(วิชาสามัญ ธ.ค. 2558)ข้อความโจทย์ต้นฉบับ...
```

Use the original exam series name (`วิชาสามัญ` in this example) and the actual sitting date verified from the exam or its official listing. The sitting year may differ from the academic year used in the output path. Omit unverified date components from the prefix and flag them for review.

## Parallel transcription

When the user requests exams from multiple years, sittings, or subjects, you may delegate independent exams to multiple subagents in parallel. Give each subagent its assigned subject, exam, year, sitting, source URL/path (if known), and question range, and instruct it to load this skill. Have each subagent use its own browser tab or isolated context, distinct temporary screenshot paths, and a separate final output directory so no two agents edit the same files. Verify each returned set for question coverage, prefixes, source references, and image links before reporting the combined result.

## Output layout

Create `output/<subject>/<exam-type>/<BE-year>/<MM>/` on demand. Use a lowercase English slug for `<subject>` (e.g., `physics`, `math`, `chemistry`, `biology`, `english`, `thai`, `social`, `science`, `general`). Use a Buddhist Era year and a two-digit month if verified; otherwise omit the month segment. Put historical 9 วิชาสามัญ exams under `A-Level` within their subject directory (e.g., `output/math/A-Level/2564/04/`) while retaining their original document title in `metadata.json`. If distinct sittings would share a path, put each in a separate session subdirectory.

- `questions.md`: Append each question once; update existing question sections in place when correcting them.
- `metadata.json`: Record `subject`, original title, category, verified year and month, source URLs/paths, and page and question counts if known. If the printed sitting date differs from the source listing year, record the date separately and preserve the distinction.
- `progress.json`: Record source URL/path, current PDF page, completed and pending question numbers, review items, and completion status.
- `images/`: Store final diagram crops referenced by `questions.md`.

## Tools and source access

Use existing Playwright MCP, model vision, and filesystem tools first. Do not default to PyMuPDF, OCR, Python scripts, or additional dependencies. If a viewer (such as Google Drive) does not render, try another permitted way to read the source and report any remaining limitations. Ask before installing dependencies. Never bypass authentication or access/download restrictions, and never fabricate inaccessible content.
