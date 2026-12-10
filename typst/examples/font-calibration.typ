#set page(paper: "a4", margin: 1.5cm)
#set text(font: "Latin Modern Roman", size: 11pt, lang: "th")
#show math.equation: set text(font: "Latin Modern Math")

#let sample-row(base-size, scale-val) = {
  let thai-pt = calc.round((base-size / 1pt) * (scale-val / 1em), digits: 2)
  block(
    width: 100%,
    stroke: 0.5pt + luma(160),
    inset: 10pt,
    radius: 2pt,
    {
      set text(size: base-size)
      show regex("[\u{0E00}-\u{0E7F}]+"): set text(font: "TH Sarabun New", size: scale-val)
      set par(leading: 0.95em)
      text(weight: "bold")[Base Latin = #base-size, Thai scale = #scale-val (ไทย ≈ #(thai-pt)pt)]
      v(4pt)
      [
        วัตถุมวล $m = 2.5 "kg"$ เคลื่อนที่ด้วยความเร็วต้น $u = 10 "m/s"$ ตามแนวแกน $x$ ภายใต้แรงลัพธ์ $arrow(F)_"ลัพธ์" = m arrow(a)$ โดยความเร่งโน้มถ่วง $g = 9.8 "m/s"^2$
        *ข้อความตัวหนา Bold Text* และ _ข้อความตัวเอียง Italic Text_ รวมถึง Newton's Second Law (กฎข้อที่ 2 ของนิวตัน) และ $Delta x$, $theta = 30 degree$, $v_"เฉลี่ย" = (Delta x) / (Delta t)$ ฟิสิกส์ A-Level 2568
      ]
    }
  )
}

#align(center)[
  #show regex("[\u{0E00}-\u{0E7F}]+"): set text(font: "TH Sarabun New", size: 1.25em)
  #text(size: 14pt, weight: "bold")[Font Calibration (Refined): TH Sarabun New + Latin Modern]
]

#v(6pt)
#sample-row(11pt, 1.15em)
#sample-row(11pt, 1.20em)
#sample-row(11pt, 1.25em)
#sample-row(11pt, 1.30em)
#sample-row(12pt, 1.25em)
#sample-row(12pt, 1.30em)
