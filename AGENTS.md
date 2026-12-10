# Exam Transcriber

- For exam discovery, transcription, resumption, or verification across any subject, load `exam-transcriber`.
- Prioritize user-provided URLs or local files first. When searching online, locate official or publicly accessible sources appropriate to the requested subject rather than defaulting to a single hardcoded website.
- Write results to `output/<subject>/<exam-type>/<BE-year>/<MM>/` using a lowercase subject slug (e.g., `physics`, `math`, `chemistry`, `biology`, `english`, `thai`, `social`); omit an unverified month and use session subdirectories for distinct sittings that would otherwise share a path. Classify historical 9 วิชาสามัญ exams under `A-Level` within their subject directory.
- Check each transcription against actual screenshots and keep `metadata.json` and `progress.json` current. Resume from the last verified question without duplicating existing entries.
- Preserve the source wording and page references. Never fabricate content; mark unreadable text `[อ่านไม่ชัด]` and flag uncertain questions for review.
