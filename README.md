# Exam Transcriber — ถอดข้อสอบหลายวิชาจาก PDF

เวิร์กโฟลว์สำหรับถอดโจทย์ข้อสอบภาษาไทยและภาษาอังกฤษหลายวิชา (เช่น ฟิสิกส์ คณิตศาสตร์ เคมี ชีววิทยา ภาษาอังกฤษ ภาษาไทย สังคมศึกษา ฯลฯ) เป็น **Markdown** และเขียนสมการ/สูตรด้วย **LaTeX** พร้อมชุดเทมเพลต **Typst** สำหรับจัดทำชีทสรุปและคลังโจทย์เป็น PDF ใช้ได้กับ **Antigravity, Claude Code, Codex, OpenCode** หรือเอเจนต์ตัวอื่นที่เรียก MCP อ่านภาพ และบันทึกไฟล์ในโปรเจกต์ได้ เลือกใช้เพียงตัวเดียวก็พอ

เมื่อสั่งงาน เอเจนต์จะเปิด **ลิงก์ PDF หรือไฟล์ที่คุณระบุเป็นอันดับแรก** หากไม่ได้ระบุลิงก์ไว้ เอเจนต์จะค้นหาจากแหล่งทางการหรือคลังข้อสอบสาธารณะที่ตรงกับวิชาและปีที่ขอ จากนั้นใช้ **Playwright MCP** ควบคุมเบราว์เซอร์และถ่ายภาพหน้าข้อสอบ โมเดลจะอ่านภาพ ถอดโจทย์ และตรวจคำ ตัวเลือก หน่วย สูตร และสมการเทียบกับต้นฉบับ ใช้กับเอกสารที่คุณมีสิทธิ์เข้าถึงและทำซ้ำ

## 1. เตรียมเครื่องและดาวน์โหลดจาก GitHub

1. ติดตั้ง [Node.js](https://nodejs.org/) เวอร์ชัน 20 ขึ้นไป (แนะนำรุ่น LTS) เพื่อให้มี `npx` ตรวจด้วย `node --version` และ `npx --version`
2. ติดตั้งเอเจนต์ที่ต้องการตามคู่มือ: **Antigravity** · [Claude Code](https://code.claude.com/docs/en/setup) · [Codex CLI](https://developers.openai.com/codex/cli) · [OpenCode v2](https://opencode.ai/docs/) เข้าสู่ระบบหรือเชื่อมผู้ให้บริการโมเดลตามคู่มือ แล้วเลือกโมเดลที่อ่านภาพได้ (Vision)
3. ติดตั้ง [Git](https://git-scm.com/downloads) หากยังไม่มี แล้วดาวน์โหลดโปรเจกต์จาก [GitHub](https://github.com/nopita3/ocr-exam) ด้วยคำสั่ง:

   ```sh
   git clone https://github.com/nopita3/ocr-exam.git
   cd ocr-exam
   ```

   หรือเลือก **Code → Download ZIP** บน GitHub แล้วแตกไฟล์ หากเป็น repo แบบ Private ให้ใช้บัญชี GitHub ที่มีสิทธิ์เข้าถึง เปิดเทอร์มินัลในโฟลเดอร์ที่มี `README.md` และ `AGENTS.md` แล้วรันคำสั่งตั้งค่าด้านล่างจากโฟลเดอร์นี้

## 2. ติดตั้ง Chromium และเชื่อม Playwright MCP

ติดตั้งเบราว์เซอร์ Chromium รุ่นที่มากับแพ็กเกจ MCP:

```sh
npx --yes --package=@playwright/mcp@latest -- playwright install chromium
```

จากนั้นเลือกวิธีเชื่อม MCP ตามเอเจนต์ที่ใช้ ตัวเอเจนต์จะเรียก `npx` เพื่อดาวน์โหลดและเปิดเซิร์ฟเวอร์ Playwright MCP บนเครื่องให้อัตโนมัติเมื่อเชื่อมต่อ

### Antigravity

เปิดโฟลเดอร์โปรเจกต์ `ocr-exam` เป็น workspace ใน **Antigravity** ระบบจะโหลดกฎจาก [`AGENTS.md`](AGENTS.md) และค้นพบสกิลใน `.agents/skills/` โดยอัตโนมัติ (ทั้ง [`exam-transcriber`](.agents/skills/exam-transcriber/SKILL.md) และ [`tikz-diagrams`](.agents/skills/tikz-diagrams/SKILL.md))

สำหรับการเชื่อม **Playwright MCP** ให้เพิ่มเซิร์ฟเวอร์ `playwright` ในหน้าตั้งค่า MCP ของ Antigravity (หรือไฟล์ `mcp_config.json`) ด้วยรูปแบบนี้:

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

เมื่อเชื่อมแล้วสามารถสั่งถอดข้อสอบได้ทันทีในแชต โดยไม่ต้องคัดลอกไฟล์สกิลเพิ่ม

### Claude Code

```sh
claude mcp add --transport stdio --scope local playwright -- npx -y @playwright/mcp@latest --headless --isolated --browser chromium
claude mcp list
claude
```

`--scope local` ใช้การตั้งค่านี้เฉพาะคุณในโปรเจกต์นี้ ตรวจว่า `playwright` ขึ้น `Connected` จากเทอร์มินัลหรือเมนู `/mcp` ใน Claude Code

ถ้าต้องการเรียกสกิลด้วย `/exam-transcriber` ให้คัดลอกโฟลเดอร์ `.opencode/skills/exam-transcriber/` ไปไว้ที่ `.claude/skills/exam-transcriber/` ก่อนเปิด Claude Code หรือใช้ข้อความทดสอบด้านล่างเพื่อให้ Claude อ่านไฟล์ต้นฉบับโดยตรง

### Codex

```sh
codex mcp add playwright -- npx -y @playwright/mcp@latest --headless --isolated --browser chromium
codex mcp list
codex
```

คำสั่ง `mcp add` บันทึกการตั้งค่าระดับผู้ใช้ ตรวจว่า `playwright` อยู่ในรายการและเปิดใช้งาน แล้วใช้ `/mcp` ใน Codex เพื่อตรวจเครื่องมือ ถ้าต้องการตั้งค่าเฉพาะโปรเจกต์ ให้ดูวิธีใช้ `.codex/config.toml` ใน[คู่มือ MCP ของ Codex](https://developers.openai.com/codex/extend/mcp)

โปรเจกต์มีสกิลพร้อมใช้ที่ `.agents/skills/exam-transcriber/` อยู่แล้ว สามารถเรียกใช้ `$exam-transcriber` ได้ทันที หรือใช้ข้อความทดสอบด้านล่างเพื่อให้ Codex อ่านไฟล์ต้นฉบับโดยตรง

### OpenCode v2

โปรเจกต์มีการตั้งค่า MCP ใน [`opencode.json`](opencode.json) และ OpenCode จะค้นพบสกิล `exam-transcriber` เองเมื่อเปิดจากโฟลเดอร์โปรเจกต์

```sh
opencode mcp list
opencode
```

ตรวจว่า `playwright` ขึ้น `connected` หากยังไม่ได้เชื่อมผู้ให้บริการโมเดล ให้ใช้ `/connect` ใน OpenCode

### เอเจนต์ตัวอื่น

เปิดโฟลเดอร์โปรเจกต์ในเอเจนต์ที่รองรับ MCP แบบ **local / stdio** แล้วเพิ่มเซิร์ฟเวอร์ชื่อ `playwright` ตามคู่มือของเอเจนต์นั้น ใช้ `npx` เป็นคำสั่งและใส่อาร์กิวเมนต์ทีละตัวตามตัวอย่างนี้ หากเอเจนต์รับการตั้งค่ารูปแบบ `mcpServers` ให้นำ JSON นี้ไปใช้ได้:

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

ถ้าเอเจนต์มีระบบสกิลของตัวเอง คุณสามารถนำ [`SKILL.md`](.agents/skills/exam-transcriber/SKILL.md) ไปวางในตำแหน่งที่รองรับ หรือสั่งให้อ่านจากพาธเดิมได้เลย

## 3. ทดสอบก่อนถอดข้อสอบ

ส่งข้อความนี้ในแชตของเอเจนต์ (แนบลิงก์ PDF หรือระบุวิชา/สนามสอบ/ปีที่ต้องการ):

```text
อ่าน AGENTS.md และ .agents/skills/exam-transcriber/SKILL.md
ใช้ Playwright MCP เปิดลิงก์ข้อสอบนี้ <URL-PDF> (หรือค้นหาข้อสอบ A-Level คณิตศาสตร์ ปี 2567 จากแหล่งสาธารณะ)
เปิด PDF ต้นฉบับ ถ่ายภาพหน้าที่มีโจทย์ และบอกเลขหน้ากับเลขข้อที่เห็นจากภาพจริง
ถ้ายังไม่ได้รับภาพหรือเปิด PDF ไม่ได้ ให้บอกว่าติดตรงไหน ยังไม่ต้องถอดโจทย์หรือเขียนไฟล์
```

เมื่อเอเจนต์เปิด PDF และอ่านเลขข้อจากภาพได้แล้ว ลองสั่งถอดทีละ 1–2 ข้อก่อนขยายช่วง:

- **เริ่มถอด (มีลิงก์):** `ใช้สกิล exam-transcriber ถอดโจทย์ A-Level คณิตศาสตร์ ปี 2567 ข้อ 1–2 จาก <URL> แล้วบันทึกผลลง output/math/A-Level/2567/03/`
- **เริ่มถอด (ให้ค้นหา):** `ใช้สกิล exam-transcriber ค้นหาและถอดโจทย์ A-Level เคมี ปี 2567 ข้อ 1–5 แล้วบันทึกผลลง output/`
- **ถอดต่อ:** `ถอด A-Level ฟิสิกส์ ปี 2568 ต่อถึงข้อ 10 โดยอ่าน progress.json และเริ่มจากข้อที่ตรวจแล้วล่าสุด ไม่เขียนข้อเดิมซ้ำ`
- **ตรวจทาน:** `ตรวจสมการ สูตร หน่วย และตัวเลือกของข้อ 1–5 เทียบกับภาพจาก PDF ต้นฉบับ`

ถ้ามี URL ต้นฉบับหรือไฟล์ในเครื่อง ให้แนบในคำสั่งพร้อมวิชา ปี พ.ศ. รอบสอบ (ถ้าทราบ) และช่วงข้อที่ต้องการ

## ไฟล์ผลลัพธ์

เอเจนต์จะสร้าง `output/<วิชา>/<ประเภทข้อสอบ>/<ปี พ.ศ.>/<เดือน>/` เมื่อเริ่มถอด ใช้ชื่อวิชาภาษาอังกฤษตัวพิมพ์เล็ก (เช่น `physics`, `math`, `chemistry`, `biology`, `english`, `thai`, `social`) และเดือนสองหลัก เช่น:

- `output/physics/A-Level/2568/03/`
- `output/math/A-Level/2567/03/`
- `output/chemistry/PAT2/2564/03/`

หากยืนยันเดือนไม่ได้ให้ละส่วนเดือน และหากมีหลายรอบตรงกันให้แยกโฟลเดอร์ย่อยตามรอบ ข้อสอบ 9 วิชาสามัญในอดีตเก็บใต้ `A-Level` ภายในโฟลเดอร์วิชานั้นๆ โดยยังเก็บชื่อเอกสารเดิมไว้ใน `metadata.json`

| ไฟล์หรือโฟลเดอร์ | เนื้อหา |
| --- | --- |
| `questions.md` | โจทย์ ตัวเลือก สมการ/สูตร และเลขหน้า PDF ต้นฉบับ |
| `metadata.json` | วิชา ชื่อเอกสารเดิม ประเภท ปีและเดือนที่ยืนยันได้ URL/พาธต้นฉบับ และจำนวนหน้าหรือข้อเมื่อทราบ |
| `progress.json` | หน้าปัจจุบัน ข้อที่ตรวจแล้ว ข้อที่เหลือ รายการที่ต้องทบทวน และสถานะงาน |
| `images/` | ภาพประกอบที่ได้รับอนุญาตให้บันทึก เช่น `images/q001_fig01.png` |

ข้อความที่อ่านไม่ออกจะระบุ `[อ่านไม่ชัด]` และเก็บข้อที่ยังไม่แน่ใจไว้ในรายการทบทวน หากเปลี่ยนเอเจนต์ ให้เปิดโปรเจกต์เดิมที่มีไฟล์ใน `output/` แล้วสั่งถอดต่อได้

## จัดทำชีทสรุปและโจทย์ฝึกหัดด้วย Typst

โปรเจกต์มีชุดตั้งค่า [Typst](https://typst.app/docs/) ในโฟลเดอร์ [`typst/`](typst/) สำหรับนำข้อสอบจาก `output/` มาจัดหน้าเป็นชีทสรุปเนื้อหาและโจทย์ฝึกหัดแบบ PDF โทนขาว-ดำ ขนาด A4 แนวตั้ง 1 คอลัมน์ พร้อมฟอนต์ `TH Sarabun New` + `Latin Modern` และเทมเพลต [`typst/templates/handout.typ`](typst/templates/handout.typ) (รองรับกล่องสรุป/สูตร/หมายเหตุ, จัดโจทย์ 1–3 ข้อต่อหน้าพร้อมพื้นที่ทด, และแทรกรูปจาก `/output/<subject>/...` หรือรูปวาดเวกเตอร์ใหม่จากสกิล `tikz-diagrams`)

คำสั่งพื้นฐานจากโฟลเดอร์หลักของโปรเจกต์:

```sh
# ตรวจฟอนต์ที่พร้อมใช้งาน
./typst/build.sh fonts

# คอมไพล์ไฟล์ตัวอย่างเป็น PDF
./typst/build.sh compile typst/examples/sample-handout.typ

# โหมด watch (บันทึกแล้วคอมไพล์ใหม่อัตโนมัติ)
./typst/build.sh watch typst/examples/sample-handout.typ

# เรนเดอร์ทุกหน้าเป็น PNG (200 PPI) เพื่อตรวจหน้ากระดาษ
./typst/build.sh png typst/examples/sample-handout.typ /tmp/preview
```

ดูรายละเอียดคอมโพเนนต์ การตั้งค่าฟอนต์ และตัวอย่างการใช้งานเพิ่มเติมได้ที่ [`typst/README.md`](typst/README.md)

## ถ้าตั้งค่าแล้วใช้งานไม่ได้

| อาการ | วิธีตรวจหรือแก้ |
| --- | --- |
| ไม่เห็น `playwright` | ตรวจว่าเปิดเอเจนต์จากโฟลเดอร์โปรเจกต์ และ `npx --version` ใช้ได้ในเทอร์มินัลเดียวกัน |
| MCP เชื่อมได้ แต่เบราว์เซอร์เปิดไม่ได้ | รันคำสั่งติดตั้ง Chromium ในขั้นที่ 2 อีกครั้ง หาก Linux แจ้งว่าขาดไลบรารีระบบ ให้ดู[คู่มือติดตั้งเบราว์เซอร์ของ Playwright](https://playwright.dev/docs/browsers#install-system-dependencies) |
| เอเจนต์ได้เพียงพาธไฟล์ภาพ | ให้เอเจนต์เปิดภาพที่บันทึกด้วยเครื่องมืออ่านไฟล์ภาพ หากยังอ่านไม่ได้ ให้ตรวจว่าเอเจนต์ส่งภาพให้โมเดลได้และโมเดลรองรับ Vision |
| Google Drive หรือเว็บต้นทางไม่แสดง PDF หรือขอสิทธิ์ | ตรวจลิงก์และสิทธิ์เข้าถึง หรือใช้ลิงก์/ไฟล์ต้นฉบับอื่นที่คุณมีสิทธิ์เปิดและทำซ้ำ |
