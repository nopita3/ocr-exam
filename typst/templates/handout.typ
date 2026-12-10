// ============================================================================
// Physics Teaching Handout Template (Typst)
// - Monochrome (ขาว-ดำ), clean academic layout matching reference PDF
// - A4 portrait, 2.5cm margins
// - Thai: TH Sarabun New (~13pt at 1.30em) + English/Math: Latin Modern (10pt)
// - Borders ONLY on content blocks (เนื้อหา/สูตร/หมายเหตุ)
// - Problems: NO borders, NO written solutions, source tag at start of stem,
//   vertical 1-column choices on LEFT + diagram on RIGHT when figure is given,
//   1–3 problems per page with generous evenly distributed blank workspace
// ============================================================================

#let problem-counter = counter("physics-problem")

// Main document show-rule template
#let handout(
  title: "เอกสารประกอบการสอนวิชาฟิสิกส์",
  subtitle: none,
  base-size: 10pt,
  thai-scale: 1.40em,
  margin: 2.5cm,
  show-title: true,
  body,
) = {
  set document(title: title)

  // A4 portrait, 1 column, 2.5cm margins, simple centered page number in footer
  set page(
    paper: "a4",
    margin: margin,
    header: none,
    footer: align(center)[
      #set text(font: "Latin Modern Roman", size: 9.5pt, fill: black)
      #context counter(page).display("1")
    ],
  )

  // Base typography: Latin Modern Roman (10pt) for English/numbers, Thai language rules
  set text(
    font: ("Latin Modern Roman", "TH Sarabun New"),
    size: base-size,
    lang: "th",
    fill: black,
  )

  // Scale Thai Unicode block (U+0E00–U+0E7F) to TH Sarabun New (~13pt)
  // so optical height and line density match Latin Modern 10pt cleanly.
  show regex("[\u{0E00}-\u{0E7F}]+"): set text(
    font: "TH Sarabun New",
    size: thai-scale,
  )

  // Math font: Latin Modern Math
  show math.equation: set text(font: "Latin Modern Math")

  // Crisp, airy line leading matching reference PDF
  set par(
    leading: 0.90em,
    spacing: 0.75em,
    justify: false,
  )

  // Clean monochrome headings (explicit base-size so Typst's built-in 1.4em
  // heading scale does NOT multiply on top -> Thai = exact 14pt bold)
  show heading.where(level: 1): it => {
    v(1.0em, weak: true)
    block(
      breakable: false,
      {
        set text(size: base-size, weight: "bold")
        it.body
      },
    )
    v(0.55em, weak: true)
  }

  show heading.where(level: 2): it => {
    v(0.75em, weak: true)
    block(
      breakable: false,
      {
        set text(size: base-size, weight: "bold")
        it.body
      },
    )
    v(0.4em, weak: true)
  }

  // Simple centered title on page 1 only (Thai title = 18pt, subtitle = 16pt)
  if show-title and title != none {
    align(center)[
      #text(size: (18 / 14) * base-size, weight: "bold")[#title]
      #if subtitle != none {
        v(0.35em)
        text(size: (16 / 14) * base-size)[#subtitle]
      }
    ]
    v(1.1em)
  }

  body
}

// ============================================================================
// Content Components (มีเส้นกรอบเฉพาะส่วนเนื้อหา — โทนขาว-ดำ)
// ============================================================================

/// กล่องสรุปเนื้อหา / นิยาม (มีเส้นกรอบสีดำ)
#let content-box(
  title: none,
  breakable: true,
  body,
) = {
  block(
    width: 100%,
    stroke: 0.7pt + black,
    inset: (x: 12pt, y: 10pt),
    above: 0.85em,
    below: 0.95em,
    breakable: breakable,
    {
      if title != none {
        block(
          width: 100%,
          inset: (bottom: 5pt),
          below: 8pt,
          stroke: (bottom: 0.45pt + black),
          text(weight: "bold")[#title],
        )
      }
      body
    },
  )
}

/// กล่องสูตรสำคัญ (เส้นกรอบดำหนาขึ้นเล็กน้อย พร้อมหัวข้อเป็นระเบียบ)
#let formula-box(
  title: "สูตรสำคัญ",
  breakable: false,
  body,
) = {
  block(
    width: 100%,
    stroke: 0.95pt + black,
    inset: (x: 12pt, y: 10pt),
    above: 0.85em,
    below: 0.95em,
    breakable: breakable,
    {
      if title != none {
        block(
          width: 100%,
          inset: (bottom: 5pt),
          below: 8pt,
          stroke: (bottom: 0.45pt + black),
          text(weight: "bold")[#title],
        )
      }
      body
    },
  )
}

/// กล่องหมายเหตุ / ข้อควรระวัง (เส้นประสีดำ)
#let note-box(
  title: "หมายเหตุ",
  breakable: true,
  body,
) = {
  block(
    width: 100%,
    stroke: (paint: black, thickness: 0.6pt, dash: "dashed"),
    inset: (x: 11pt, y: 8pt),
    above: 0.75em,
    below: 0.85em,
    breakable: breakable,
    {
      if title != none {
        text(weight: "bold")[#title: ]
      }
      body
    },
  )
}

// ============================================================================
// Problem Components (ไม่มีกรอบ, ไม่มีเฉลย, รูปอยู่ขวาคู่ตัวเลือกแบบต้นแบบ)
// ============================================================================

/// แสดงตัวเลือกของโจทย์ (ค่าเริ่มต้นเรียงแนวตั้ง 1 คอลัมน์แบบต้นแบบ)
/// ปรับการวัดความสูงบรรทัดให้รองรับเศษส่วน/สมการสูงโดยไม่ซ้อนทับกัน
#let choice-list(
  choices,
  cols: 1,
  labels: ("1.", "2.", "3.", "4.", "5."),
) = {
  set text(top-edge: "bounds", bottom-edge: "bounds")
  show math.equation.where(block: false): it => box(inset: (y: 1.5pt), it)
  grid(
    columns: if cols == 1 { (1fr,) } else { (1fr,) * cols },
    column-gutter: 1.0em,
    row-gutter: 0.55em,
    ..choices.enumerate().map(((i, item)) => {
      let lbl = if i < labels.len() { labels.at(i) } else { str(i + 1) + "." }
      grid(
        columns: (1.6em, 1fr),
        column-gutter: 0.3em,
        align: (horizon + left, horizon + left),
        [#lbl],
        [#item],
      )
    }),
  )
}

/// โจทย์แต่ละข้อ — ไม่มีกรอบ ไม่มีเฉลย ป้ายแหล่งข้อสอบอยู่ต้นประโยค
/// - `number`: เลขข้อ (default: auto นับต่อเนื่องอัตโนมัติ, ตัวธรรมดาไม่หนา)
/// - `source`: แหล่งที่มาของข้อสอบ เช่น "PAT2 มี.ค. 64" (แสดงต้นประโยคหลังเลขข้อ)
/// - `choices`: array ของตัวเลือก (เรียงแนวตั้ง 1 คอลัมน์เป็นค่าเริ่มต้น)
/// - `choice-cols`: จำนวนคอลัมน์ของตัวเลือก (default: 1)
/// - `choice-labels`: ป้ายตัวเลือก เช่น ("1.", "2.", "3.", "4.", "5.")
/// - `figure`: รูปประกอบ (content เช่น `image("/typst/...", width: 100%)` หรือ path string)
///   - ถ้ามีทั้ง `choices` และ `figure`: วางตัวเลือกด้านซ้าย + รูปด้านขวาอัตโนมัติ
///   - ถ้ามีเฉพาะ `figure` (ไม่มีตัวเลือก): วางรูปใต้โจทย์ชิดขวา/กลาง
/// - `figure-width`: ความกว้างช่องรูปด้านขวาเมื่อวางคู่ตัวเลือก (default: 42%)
/// - `space`: พื้นที่ว่างใต้โจทย์ (เมื่อใช้ใน problem-page ให้ใช้ `none`)
#let problem(
  number: auto,
  source: none,
  choices: none,
  choice-cols: 1,
  choice-labels: ("1.", "2.", "3.", "4.", "5."),
  figure: none,
  figure-width: 42%,
  space: 6.0cm,
  body,
) = {
  let num-display = if number == auto {
    problem-counter.step()
    context problem-counter.display("1.")
  } else {
    [#number.]
  }

  let fig-content = if type(figure) == str {
    image(figure, width: 100%)
  } else {
    figure
  }

  block(
    width: 100%,
    breakable: false,
    {
      grid(
        columns: (2.0em, 1fr),
        column-gutter: 0.25em,
        [#num-display],
        {
          // Problem stem with source tag at the start (matching reference PDF)
          if source != none {
            [(#source) ]
          }
          body

          // Below stem: choices and/or side-by-side figure
          if choices != none and fig-content != none {
            v(0.65em)
            grid(
              columns: (1fr, figure-width),
              column-gutter: 1.2em,
              align: (top + left, top + right),
              choice-list(choices, cols: choice-cols, labels: choice-labels),
              fig-content,
            )
          } else if choices != none {
            v(0.65em)
            choice-list(choices, cols: choice-cols, labels: choice-labels)
          } else if fig-content != none {
            v(0.65em)
            align(center)[
              #box(width: figure-width)[#fig-content]
            ]
          }
        },
      )
    },
  )

  if space != none {
    v(space)
  }
}

/// จัดหน้าโจทย์ 1 หน้า: บังคับ 1–3 ข้อต่อหน้า และแบ่งพื้นที่ว่างสำหรับทดเท่าๆ กันอัตโนมัติ
#let problem-page(
  heading-text: none,
  min-space: 1.8cm,
  ..items,
) = {
  let list = items.pos()
  assert(
    list.len() >= 1 and list.len() <= 3,
    message: "แต่ละหน้าควรมีโจทย์ 1–3 ข้อเท่านั้น (ได้รับ " + str(list.len()) + " ข้อ)",
  )

  pagebreak(weak: true)

  if heading-text != none {
    heading(level: 1)[#heading-text]
  }

  for item in list {
    item
    v(min-space)
    v(1fr)
  }
}

// ============================================================================
// Physics Helpers (ตัวช่วยหน่วย SI และรูปประกอบโจทย์)
// ============================================================================

/// แสดงหน่วยแบบตัวตรงในสมการ เช่น #u("m/s") หรือ #si(9.8, $upright("m/s")^2$)
#let u(unit) = $upright(#unit)$
#let si(val, unit) = $#val thin #unit$

/// รูปประกอบโจทย์จัดกึ่งกลาง (ใช้กรณีแทรกกลางเนื้อหาโจทย์)
#let problem-figure(path, width: 45%, caption: none) = {
  v(0.4em)
  align(center)[
    #image(path, width: width)
    #if caption != none {
      v(0.2em)
      text(size: 0.9em)[#caption]
    }
  ]
  v(0.4em)
}
