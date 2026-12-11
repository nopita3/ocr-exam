# Typst Setup สำหรับเอกสารประกอบการสอนและคลังโจทย์

ชุดตั้งค่า [Typst](https://typst.app/docs/) สำหรับจัดทำชีทสรุปเนื้อหาและโจทย์ฝึกหัดหลายวิชาในโปรเจกต์ `ocr-exam`

## โครงสร้างโฟลเดอร์

```text
typst/
├── fonts/                     # ฟอนต์ TH Sarabun New (Regular, Bold, Italic, BoldItalic)
├── templates/
│   └── handout.typ            # เทมเพลตเอกสารประกอบการสอนโทนขาว-ดำ
├── examples/
│   ├── sample-handout.typ     # ตัวอย่างชีทจริง (ดึงโจทย์ฟิสิกส์ A-Level 2568 จาก output/physics/)
│   ├── sample-handout.pdf     # ไฟล์ PDF ตัวอย่างที่คอมไพล์แล้ว
│   ├── font-calibration.typ   # แผ่นทดสอบเทียบขนาด TH Sarabun New + Latin Modern
│   └── font-calibration.pdf
├── build.sh                   # สคริปต์ช่วย compile / watch / render PNG / ตรวจฟอนต์
├── Makefile                   # คำสั่งลัดสำหรับ build ตัวอย่าง
└── README.md
```

## การตั้งค่าฟอนต์และการปรับขนาด

- **ภาษาไทย:** `TH Sarabun New` (เก็บไว้ใน `typst/fonts/` ครบทั้ง 4 น้ำหนัก)
- **ภาษาอังกฤษและตัวเลข:** `Latin Modern Roman` (ใช้จากฟอนต์ระบบ `/usr/share/texmf/fonts/opentype/public/lm/`)
- **สมการและตัวแปรคณิตศาสตร์:** `Latin Modern Math`
- **อัตราส่วนขนาดที่ปรับเทียบแล้ว:** ใช้ฟอนต์ `TH Sarabun New` รุ่นเดสก์ท็อปมาตรฐาน (SIPA, ตรงขนาด Word 1:1) ตั้ง `base-size: 10pt` (`Latin Modern`) + `thai-scale: 1.40em` (`TH Sarabun New` = **`14pt`** สำหรับเนื้อความและหัวข้อหลัก, **`18pt`** สำหรับหัวเรื่อง, **`16pt`** สำหรับหัวเรื่องรอง) ขอบกระดาษ `2.5cm`

ตรวจสอบฟอนต์ที่พร้อมใช้งานด้วยคำสั่ง:

```sh
./typst/build.sh fonts
```

## วิธีใช้งานและคอมไพล์ PDF

จากโฟลเดอร์หลักของโปรเจกต์ (`/root/ocr-exam`):

```sh
# คอมไพล์ไฟล์ .typ เป็น PDF
./typst/build.sh compile typst/examples/sample-handout.typ

# โหมด watch (บันทึกแล้วคอมไพล์ PDF ใหม่อัตโนมัติ)
./typst/build.sh watch typst/examples/sample-handout.typ

# เรนเดอร์ทุกหน้าเป็น PNG (200 PPI) เพื่อตรวจหน้ากระดาษ
./typst/build.sh png typst/examples/sample-handout.typ /tmp/preview

# ลบไฟล์ชั่วคราวจากการคอมไพล์ TikZ / QA หลังตรวจเสร็จทุกครั้ง (*.aux, *.log, *-visual-qa.json, *.pdf, contact-sheet.png)
./typst/build.sh clean-figs typst/output/sound-phenomena/figures

# หรือใช้ Makefile
make -C typst sample
make -C typst calibration
```

หรือเรียก `typst` โดยตรง:

```sh
typst compile --root . --font-path typst/fonts path/to/sheet.typ
```

## คอมโพเนนต์ใน `templates/handout.typ`

เทมเพลตตั้งค่ากระดาษ **A4 แนวตั้ง 1 คอลัมน์ ขอบ 2.5 cm โทนขาว-ดำ** หน้าแรกมีเฉพาะหัวเรื่องกึ่งกลางหน้า (ปิดได้ด้วย `show-title: false`) และท้ายกระดาษมีเฉพาะเลขหน้าตรงกลาง

### 1. ส่วนเนื้อหา (มีเส้นกรอบสีดำเฉพาะส่วนเนื้อหา)

- `#content-box(title: "...")[...]` — กล่องสรุปเนื้อหา/นิยาม (กรอบเส้นทึบ)
- `#formula-box(title: "สูตรสำคัญ")[...]` — กล่องรวมสูตร (กรอบเส้นหนาขึ้นเล็กน้อย)
- `#note-box(title: "หมายเหตุ")[...]` — กล่องข้อควรระวัง (กรอบเส้นประ)

### 2. ส่วนโจทย์ฝึกหัด (ไม่มีกรอบ ไม่มีเฉลย เว้นที่ทด และจำกัด 1–3 ข้อต่อหน้า)

- `#problem-page(heading-text: none, ..problems)` — จัดโจทย์ **1–3 ข้อต่อหน้า** (หากใส่เกิน 3 ข้อจะแจ้ง error ทันที) และแบ่งพื้นที่ว่างสำหรับเขียนวิธีทำใต้แต่ละข้อให้เท่าๆ กันอัตโนมัติ
- `#problem(source: none, choices: none, choice-cols: 1, figure: none, figure-width: 42%, space: 6.0cm)[...]` — สร้างโจทย์ 1 ข้อ (เลขข้อตัวธรรมดา, แสดงป้าย `(source)` ที่ต้นประโยค, ตัวเลือกเรียงแนวตั้ง 1 คอลัมน์ด้านซ้าย และหากระบุ `figure:` จะจัดรูปไว้ด้านขวาคู่กับตัวเลือกให้อัตโนมัติ)
- `#problem-figure("/output/<subject>/...", width: 45%)` — แทรกรูปประกอบโจทย์จากคลัง `output/` โดยอ้างอิงจาก root ของโปรเจกต์

### 3. ตัวช่วยหน่วยวิทยาศาสตร์ (SI)

- `#u("m/s")` — หน่วยแบบตัวตรงในสมการ
- `#si(9.8, $upright("m/s")^2$)` — ค่าตัวเลขพร้อมหน่วย SI แบบเว้นช่องไฟบาง
