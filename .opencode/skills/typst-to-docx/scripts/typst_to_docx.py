#!/usr/bin/env python3
"""Convert a Typst teaching handout (typst/output/<topic>/main.typ) to native Word (.docx).

Uses only Python 3 stdlib + Pillow. Produces monochrome A4 (2.5 cm margins),
TH Sarabun New (14/16/18 pt), native Word OMML equations (Cambria Math), and
embedded PNG figures, then runs automatic post-build validation.
"""

import argparse
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from PIL import Image

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC_NS = "http://schemas.openxmlformats.org/drawingml/2006/picture"
XML_NS = "http://www.w3.org/XML/1998/namespace"

ET.register_namespace("w", W_NS)
ET.register_namespace("m", M_NS)
ET.register_namespace("r", R_NS)
ET.register_namespace("wp", WP_NS)
ET.register_namespace("a", A_NS)
ET.register_namespace("pic", PIC_NS)


def qn(ns, tag):
    return f"{{{ns}}}{tag}"


def el(ns, tag, attrib=None, text=None):
    e = ET.Element(qn(ns, tag), attrib or {})
    if text is not None:
        e.text = text
    return e


def sub(parent, ns, tag, attrib=None, text=None):
    e = ET.SubElement(parent, qn(ns, tag), attrib or {})
    if text is not None:
        e.text = text
    return e


def find_repo_root(start_dir):
    cur = os.path.abspath(start_dir)
    while True:
        if os.path.isdir(os.path.join(cur, "typst")) and os.path.isdir(os.path.join(cur, ".agents")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return os.path.abspath(start_dir)
        cur = parent


# --- Typst parsing helpers ---
def find_matching(s, start, open_ch, close_ch):
    depth = 0
    b_depth = 0
    in_str = False
    in_math = False
    track_str = (open_ch != "[")
    i = start
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s):
            i += 2
            continue
        if track_str and b_depth == 0 and not in_math and ch == '"':
            in_str = not in_str
        elif not in_str and ch == "$":
            in_math = not in_math
        elif not in_str and not in_math:
            if open_ch == "(" and ch == "[":
                b_depth += 1
            elif open_ch == "(" and ch == "]":
                b_depth = max(0, b_depth - 1)
            elif b_depth == 0:
                if ch == open_ch:
                    depth += 1
                elif ch == close_ch:
                    depth -= 1
                    if depth == 0:
                        return i
        i += 1
    raise ValueError(f"Unmatched {open_ch} at index {start}")


def split_top_level(s, sep=","):
    parts, buf = [], []
    p_d = b_d = c_d = 0
    in_str = in_math = False
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s):
            buf.append(ch)
            buf.append(s[i + 1])
            i += 2
            continue
        if b_d == 0 and not in_math and ch == '"':
            in_str = not in_str
        elif not in_str and ch == "$":
            in_math = not in_math
        elif not in_str and not in_math:
            if ch == "(":
                p_d += 1
            elif ch == ")":
                p_d -= 1
            elif ch == "[":
                b_d += 1
            elif ch == "]":
                b_d -= 1
            elif ch == "{":
                c_d += 1
            elif ch == "}":
                c_d -= 1
            elif ch == sep and p_d == 0 and b_d == 0 and c_d == 0:
                part = "".join(buf).strip()
                if part:
                    parts.append(part)
                buf = []
                i += 1
                continue
        buf.append(ch)
        i += 1
    part = "".join(buf).strip()
    if part:
        parts.append(part)
    return parts


def strip_comments(text):
    out = []
    for line in text.splitlines():
        in_str = False
        cut = len(line)
        for i, ch in enumerate(line):
            if ch == '"' and (i == 0 or line[i - 1] != "\\"):
                in_str = not in_str
            elif not in_str and line[i : i + 2] == "//":
                cut = i
                break
        out.append(line[:cut])
    return "\n".join(out)


def unwrap_content_or_str(val):
    val = val.strip()
    if val.startswith('"') and val.endswith('"'):
        return val[1:-1]
    if val.startswith("[") and val.endswith("]"):
        return val[1:-1].strip()
    return val


def parse_table_call(table_src):
    """Parse #table(...) or table(...) into a list of rows (each a list of cell strings)."""
    p_open = table_src.index("(")
    p_end = find_matching(table_src, p_open, "(", ")")
    inner = table_src[p_open + 1 : p_end]
    args = split_top_level(inner, ",")

    ncols = None
    cells = []
    for arg in args:
        arg = arg.strip()
        if arg.startswith("columns:"):
            cval = arg[len("columns:") :].strip()
            if cval.startswith("("):
                ce = find_matching(cval, 0, "(", ")")
                ncols = len(split_top_level(cval[1:ce], ","))
            elif cval.isdigit():
                ncols = int(cval)
        elif arg.startswith("table.header(") or arg.startswith("table.footer("):
            ho = arg.index("(")
            he = find_matching(arg, ho, "(", ")")
            for c in split_top_level(arg[ho + 1 : he], ","):
                c = c.strip()
                if c.startswith("[") and c.endswith("]"):
                    cells.append(c[1:-1].strip())
        elif arg.startswith("[") and arg.endswith("]"):
            cells.append(arg[1:-1].strip())

    if not cells:
        return []
    if not ncols or ncols <= 0:
        ncols = 3
    return [cells[i : i + ncols] for i in range(0, len(cells), ncols)]


def parse_problem_call(expr):
    expr = expr.strip()
    assert expr.startswith("problem("), f"Expected problem(: {expr[:40]}"
    p_end = find_matching(expr, expr.index("("), "(", ")")
    args_str = expr[expr.index("(") + 1 : p_end]
    rest = expr[p_end + 1 :].strip()
    body = ""
    if rest.startswith("["):
        b_end = find_matching(rest, 0, "[", "]")
        body = rest[1:b_end].strip()

    kwargs = {}
    for arg in split_top_level(args_str, ","):
        if ":" in arg:
            colon = arg.index(":")
            kwargs[arg[:colon].strip()] = arg[colon + 1 :].strip()

    source = unwrap_content_or_str(kwargs["source"]) if "source" in kwargs and kwargs["source"] != "none" else None
    choice_cols = int(kwargs.get("choice-cols", "1"))

    choices = []
    if "choices" in kwargs and kwargs["choices"].startswith("("):
        c_end = find_matching(kwargs["choices"], 0, "(", ")")
        c_inner = kwargs["choices"][1:c_end]
        for item in split_top_level(c_inner, ","):
            item = item.strip()
            if item.startswith("[") and item.endswith("]"):
                choices.append(("text", item[1:-1].strip()))
            elif item.startswith("image("):
                m = re.search(r'"([^"]+)"', item)
                choices.append(("image", m.group(1) if m else ""))
            else:
                choices.append(("text", item))

    fig_path = None
    if "figure" in kwargs and kwargs["figure"] != "none":
        m = re.search(r'"([^"]+)"', kwargs["figure"])
        if m:
            fig_path = m.group(1)

    return {
        "source": source,
        "choices": choices,
        "choice_cols": choice_cols,
        "figure": fig_path,
        "body": body,
    }


def parse_section_elements(path):
    """Parse a section .typ file in document order into headings, boxes, and problem-pages."""
    txt = strip_comments(open(path, encoding="utf-8").read())
    elems = []
    pos = 0
    n = len(txt)

    pattern = re.compile(
        r'(?m)^=\s+([^\n]+)|#(problem-page|content-box|formula-box|note-box|pagebreak)\('
    )

    while pos < n:
        m = pattern.search(txt, pos)
        if not m:
            break
        if m.group(1) is not None:
            elems.append({"type": "heading", "text": m.group(1).strip()})
            pos = m.end()
            continue

        kind = m.group(2)
        p_open = m.end() - 1
        p_end = find_matching(txt, p_open, "(", ")")
        inner = txt[p_open + 1 : p_end]
        pos = p_end + 1

        if kind == "pagebreak":
            elems.append({"type": "pagebreak"})
        elif kind in ("content-box", "formula-box", "note-box"):
            title = ""
            mt = re.search(r'title:\s*"([^"]+)"', inner)
            if mt:
                title = mt.group(1)
            # Check trailing [...] body
            rest = txt[pos:].lstrip()
            body = ""
            if rest.startswith("["):
                b_start = txt.index("[", pos)
                b_end = find_matching(txt, b_start, "[", "]")
                body = txt[b_start + 1 : b_end].strip()
                pos = b_end + 1
            elems.append({"type": "box", "kind": kind, "title": title, "body": body})
        elif kind == "problem-page":
            heading = None
            problems = []
            for item in split_top_level(inner, ","):
                item = item.strip()
                if item.startswith("heading-text:"):
                    mh = re.search(r'"([^"]+)"', item)
                    if mh:
                        heading = mh.group(1)
                elif item.startswith("problem("):
                    problems.append(parse_problem_call(item))
            elems.append({"type": "problem-page", "heading": heading, "problems": problems})

    return elems


def parse_main_typ(main_path):
    txt = strip_comments(open(main_path, encoding="utf-8").read())
    title = ""
    subtitle = ""
    m_show = re.search(r'#show:\s*handout\.with\(', txt)
    if m_show:
        p_end = find_matching(txt, m_show.end() - 1, "(", ")")
        args_str = txt[m_show.end() : p_end]
        for arg in split_top_level(args_str, ","):
            if ":" in arg:
                k, v = arg.split(":", 1)
                k = k.strip()
                if k == "title":
                    title = unwrap_content_or_str(v)
                elif k == "subtitle":
                    subtitle = unwrap_content_or_str(v)

    cover_table = None
    m_tbl = re.search(r'#?table\(', txt)
    if m_tbl:
        cover_table = parse_table_call(txt[m_tbl.start() :])

    includes = re.findall(r'#include\s+"([^"]+)"', txt)
    return title, subtitle, cover_table, includes


# --- Typst math -> Word OMML ---
GREEK_MAP = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε",
    "theta": "θ", "lambda": "λ", "mu": "μ", "pi": "π", "rho": "ρ",
    "sigma": "σ", "tau": "τ", "phi": "φ", "omega": "ω",
    "Delta": "Δ", "Sigma": "Σ", "Omega": "Ω", "Theta": "Θ", "Phi": "Φ",
    "degree": "°", "times": "×", "dot": "·", "cdot": "·", "pm": "±",
    "approx": "≈", "neq": "≠", "eq": "=", "lt": "<", "gt": ">",
    "lt.eq": "≤", "gt.eq": "≥", "arrow.r": "→", "arrow.l": "←",
    "infinity": "∞", "quad": " ", "thin": " ", "med": " ", "thick": " ",
    "space": " ", "plus": "+", "minus": "−", "div": "÷",
}


def clean_typst_math(expr):
    s = expr.strip()
    for fn in ("display", "upright", "bold", "text", "italic", "lr"):
        s = re.sub(rf'\b{fn}\s*\(([^()]*)\)', r'\1', s)
    s = re.sub(r'"([^"]*)"', r'\1', s)
    for k, v in sorted(GREEK_MAP.items(), key=lambda x: -len(x[0])):
        s = re.sub(rf'(?<![A-Za-z.]){re.escape(k)}(?![A-Za-z.])', v, s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def make_math_r(text, normal=False, size="24"):
    r = el(M_NS, "r")
    if normal:
        rpr_m = sub(r, M_NS, "rPr")
        sub(rpr_m, M_NS, "nor")
    rpr = sub(r, W_NS, "rPr")
    sub(rpr, W_NS, "rFonts", {
        qn(W_NS, "ascii"): "Cambria Math",
        qn(W_NS, "hAnsi"): "Cambria Math",
        qn(W_NS, "cs"): "TH Sarabun New",
    })
    sub(rpr, W_NS, "sz", {qn(W_NS, "val"): size})
    sub(rpr, W_NS, "szCs", {qn(W_NS, "val"): "28"})
    sub(r, M_NS, "t", {qn(XML_NS, "space"): "preserve"}, text)
    return r


def build_omml_nodes(s):
    s = s.strip()
    if not s:
        return []
    tokens, buf = [], []
    depth = 0
    for ch in s:
        if ch in "([":
            depth += 1
            buf.append(ch)
        elif ch in ")]":
            depth = max(0, depth - 1)
            buf.append(ch)
        elif depth == 0 and ch in "+−-=<>≤≥≠≈,":
            if buf:
                tokens.append(("term", "".join(buf).strip()))
                buf = []
            tokens.append(("op", ch))
        else:
            buf.append(ch)
    if buf:
        tokens.append(("term", "".join(buf).strip()))

    if len(tokens) > 1:
        nodes = []
        for kind, val in tokens:
            if kind == "op":
                nodes.append(make_math_r(f" {val} " if val != "," else ", ", normal=True))
            else:
                nodes.extend(build_omml_nodes(val))
        return nodes

    depth = 0
    slash_idx = -1
    for i, ch in enumerate(s):
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        elif ch == "/" and depth == 0:
            slash_idx = i
            break
    if slash_idx != -1:
        num = s[:slash_idx].strip()
        den = s[slash_idx + 1 :].strip()
        if num.startswith("(") and num.endswith(")"):
            num = num[1:-1].strip()
        if den.startswith("(") and den.endswith(")"):
            den = den[1:-1].strip()
        f = el(M_NS, "f")
        num_el = sub(f, M_NS, "num")
        for n in build_omml_nodes(num):
            num_el.append(n)
        den_el = sub(f, M_NS, "den")
        for n in build_omml_nodes(den):
            den_el.append(n)
        return [f]

    nodes = []
    i = 0
    n = len(s)
    while i < n:
        if s.startswith("sqrt(", i):
            end = find_matching(s, i + 4, "(", ")")
            inner = s[i + 5 : end]
            rad = el(M_NS, "rad")
            radPr = sub(rad, M_NS, "radPr")
            sub(radPr, M_NS, "degHide", {qn(M_NS, "val"): "1"})
            sub(rad, M_NS, "deg")
            e_el = sub(rad, M_NS, "e")
            for c in build_omml_nodes(inner):
                e_el.append(c)
            nodes.append(rad)
            i = end + 1
            continue
        m = re.match(r'([A-Za-z0-9α-ωΑ-Ω°·×±∞]+|\([^()]*\))', s[i:])
        if m:
            base = m.group(1)
            i += len(base)
            sub_txt = sup_txt = None
            while i < n and s[i] in "_^":
                kind = s[i]
                i += 1
                if i < n and s[i] == "(":
                    end = find_matching(s, i, "(", ")")
                    val = s[i + 1 : end]
                    i = end + 1
                else:
                    m2 = re.match(r'([A-Za-z0-9α-ωΑ-Ω+\-−]+)', s[i:])
                    val = m2.group(1) if m2 else (s[i] if i < n else "")
                    i += len(val)
                if kind == "_":
                    sub_txt = val
                else:
                    sup_txt = val
            if sub_txt is not None and sup_txt is not None:
                ss = el(M_NS, "sSubSup")
                e_el = sub(ss, M_NS, "e")
                for c in build_omml_nodes(base):
                    e_el.append(c)
                sb = sub(ss, M_NS, "sub")
                for c in build_omml_nodes(sub_txt):
                    sb.append(c)
                sp = sub(ss, M_NS, "sup")
                for c in build_omml_nodes(sup_txt):
                    sp.append(c)
                nodes.append(ss)
            elif sub_txt is not None:
                ss = el(M_NS, "sSub")
                e_el = sub(ss, M_NS, "e")
                for c in build_omml_nodes(base):
                    e_el.append(c)
                sb = sub(ss, M_NS, "sub")
                for c in build_omml_nodes(sub_txt):
                    sb.append(c)
                nodes.append(ss)
            elif sup_txt is not None:
                ss = el(M_NS, "sSup")
                e_el = sub(ss, M_NS, "e")
                for c in build_omml_nodes(base):
                    e_el.append(c)
                sp = sub(ss, M_NS, "sup")
                for c in build_omml_nodes(sup_txt):
                    sp.append(c)
                nodes.append(ss)
            else:
                is_num_or_unit = bool(re.fullmatch(r'[0-9.°·×±∞]+', base))
                nodes.append(make_math_r(base, normal=is_num_or_unit))
        else:
            nodes.append(make_math_r(s[i], normal=True))
            i += 1
    return nodes


def make_omml(expr):
    om = el(M_NS, "oMath")
    for node in build_omml_nodes(clean_typst_math(expr)):
        om.append(node)
    return om


# --- Word run / paragraph / table / image builders ---
def make_r(text, bold=False, italic=False, sz="28", vert=None):
    r = el(W_NS, "r")
    rpr = sub(r, W_NS, "rPr")
    sub(rpr, W_NS, "rFonts", {
        qn(W_NS, "ascii"): "TH Sarabun New",
        qn(W_NS, "hAnsi"): "TH Sarabun New",
        qn(W_NS, "cs"): "TH Sarabun New",
    })
    if bold:
        sub(rpr, W_NS, "b")
        sub(rpr, W_NS, "bCs")
    if italic:
        sub(rpr, W_NS, "i")
        sub(rpr, W_NS, "iCs")
    if vert:
        sub(rpr, W_NS, "vertAlign", {qn(W_NS, "val"): vert})
    sub(rpr, W_NS, "sz", {qn(W_NS, "val"): sz})
    sub(rpr, W_NS, "szCs", {qn(W_NS, "val"): sz})
    sub(r, W_NS, "t", {qn(XML_NS, "space"): "preserve"}, text)
    return r


def append_rich_text(p, text, sz="28", default_bold=False):
    t = text.replace("\\\n", "\n").replace("\\ ", " ")
    t = re.sub(r'#v\([^)]*\)', ' ', t)
    t = re.sub(r'#strong\[([^\]]+)\]', r'*\1*', t)
    t = re.sub(r'#emph\[([^\]]+)\]', r'_\1_', t)
    t = re.sub(r'\s*\n\s*', ' ', t).strip()
    parts = re.split(r'(\$[^$]+\$|#super\[[^\]]+\]|#sub\[[^\]]+\])', t)
    for part in parts:
        if not part:
            continue
        if part.startswith("$") and part.endswith("$"):
            p.append(make_omml(part[1:-1]))
        elif part.startswith("#super[") and part.endswith("]"):
            p.append(make_r(part[7:-1], bold=default_bold, sz=sz, vert="superscript"))
        elif part.startswith("#sub[") and part.endswith("]"):
            p.append(make_r(part[5:-1], bold=default_bold, sz=sz, vert="subscript"))
        else:
            subparts = re.split(r'(\*[^*]+\*)', part)
            for sp in subparts:
                if not sp:
                    continue
                if sp.startswith("*") and sp.endswith("*") and len(sp) > 2:
                    p.append(make_r(sp[1:-1], bold=True, sz=sz))
                else:
                    clean = sp.replace("\\*", "*").replace("\\#", "#").replace("\\$", "$")
                    p.append(make_r(clean, bold=default_bold, sz=sz))


class DocxBuilder:
    def __init__(self, repo_root, topic_dir):
        self.repo_root = repo_root
        self.topic_dir = topic_dir
        self.doc = el(W_NS, "document")
        self.body = sub(self.doc, W_NS, "body")
        self.media = []
        self.rid_counter = 1
        self.pic_counter = 1

    def resolve_img(self, typst_path):
        if typst_path.startswith("/"):
            return os.path.join(self.repo_root, typst_path.lstrip("/"))
        return os.path.join(self.topic_dir, typst_path)

    def add_image_rel(self, typst_path):
        abs_path = self.resolve_img(typst_path)
        rid = f"rId{self.rid_counter}"
        self.rid_counter += 1
        media_name = f"image{len(self.media) + 1}.png"
        self.media.append((rid, media_name, abs_path))
        with Image.open(abs_path) as im:
            w_px, h_px = im.size
        return rid, w_px, h_px

    def make_drawing_run(self, typst_path, max_w_emu, max_h_emu=2800000):
        rid, w_px, h_px = self.add_image_rel(typst_path)
        emu_w = int(w_px * 3048)
        emu_h = int(h_px * 3048)
        scale = min(max_w_emu / max(emu_w, 1), max_h_emu / max(emu_h, 1), 1.0)
        if emu_w < max_w_emu * 0.55:
            scale = min((max_w_emu * 0.72) / max(emu_w, 1), max_h_emu / max(emu_h, 1))
        cx = int(emu_w * scale)
        cy = int(emu_h * scale)

        pid = str(self.pic_counter)
        self.pic_counter += 1

        r = el(W_NS, "r")
        drawing = sub(r, W_NS, "drawing")
        inline = sub(drawing, WP_NS, "inline", {"distT": "0", "distB": "0", "distL": "0", "distR": "0"})
        sub(inline, WP_NS, "extent", {"cx": str(cx), "cy": str(cy)})
        sub(inline, WP_NS, "docPr", {"id": pid, "name": f"Picture {pid}"})
        cnv = sub(inline, WP_NS, "cNvGraphicFramePr")
        sub(cnv, A_NS, "graphicFrameLocks", {"noChangeAspect": "1"})
        graphic = sub(inline, A_NS, "graphic")
        gd = sub(graphic, A_NS, "graphicData", {"uri": PIC_NS})
        pic = sub(gd, PIC_NS, "pic")
        nv = sub(pic, PIC_NS, "nvPicPr")
        sub(nv, PIC_NS, "cNvPr", {"id": pid, "name": f"Picture {pid}"})
        sub(nv, PIC_NS, "cNvPicPr")
        bf = sub(pic, PIC_NS, "blipFill")
        sub(bf, A_NS, "blip", {qn(R_NS, "embed"): rid})
        st = sub(bf, A_NS, "stretch")
        sub(st, A_NS, "fillRect")
        sp = sub(pic, PIC_NS, "spPr")
        xfrm = sub(sp, A_NS, "xfrm")
        sub(xfrm, A_NS, "off", {"x": "0", "y": "0"})
        sub(xfrm, A_NS, "ext", {"cx": str(cx), "cy": str(cy)})
        pg = sub(sp, A_NS, "prstGeom", {"prst": "rect"})
        sub(pg, A_NS, "avLst")
        return r

    def add_p(self, align=None, before="0", after="60", page_break=False, border_bottom=False, left=None, hanging=None):
        p = sub(self.body, W_NS, "p")
        ppr = sub(p, W_NS, "pPr")
        if page_break:
            sub(ppr, W_NS, "pageBreakBefore")
        if align:
            sub(ppr, W_NS, "jc", {qn(W_NS, "val"): align})
        sub(ppr, W_NS, "spacing", {
            qn(W_NS, "before"): before,
            qn(W_NS, "after"): after,
            qn(W_NS, "line"): "240",
            qn(W_NS, "lineRule"): "auto",
        })
        if border_bottom:
            pbdr = sub(ppr, W_NS, "pBdr")
            sub(pbdr, W_NS, "bottom", {qn(W_NS, "val"): "single", qn(W_NS, "sz"): "8", qn(W_NS, "space"): "6", qn(W_NS, "color"): "000000"})
        if left is not None:
            ind_attr = {qn(W_NS, "left"): str(left)}
            if hanging is not None:
                ind_attr[qn(W_NS, "hanging")] = str(hanging)
            sub(ppr, W_NS, "ind", ind_attr)
        return p

    def add_boxed_section(self, title, body_text):
        tbl = sub(self.body, W_NS, "tbl")
        tblPr = sub(tbl, W_NS, "tblPr")
        sub(tblPr, W_NS, "tblW", {qn(W_NS, "w"): "9072", qn(W_NS, "type"): "dxa"})
        borders = sub(tblPr, W_NS, "tblBorders")
        for side in ("top", "left", "bottom", "right"):
            sub(borders, W_NS, side, {qn(W_NS, "val"): "single", qn(W_NS, "sz"): "6", qn(W_NS, "space"): "0", qn(W_NS, "color"): "000000"})
        tr = sub(tbl, W_NS, "tr")
        tc = sub(tr, W_NS, "tc")
        tcPr = sub(tc, W_NS, "tcPr")
        sub(tcPr, W_NS, "tcW", {qn(W_NS, "w"): "9072", qn(W_NS, "type"): "dxa"})
        if title:
            pt = sub(tc, W_NS, "p")
            ppr = sub(pt, W_NS, "pPr")
            sub(ppr, W_NS, "spacing", {qn(W_NS, "before"): "40", qn(W_NS, "after"): "40", qn(W_NS, "line"): "240", qn(W_NS, "lineRule"): "auto"})
            pt.append(make_r(title, bold=True, sz="28"))
        for raw_line in body_text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            bp = sub(tc, W_NS, "p")
            ppr = sub(bp, W_NS, "pPr")
            sub(ppr, W_NS, "spacing", {qn(W_NS, "before"): "20", qn(W_NS, "after"): "40", qn(W_NS, "line"): "240", qn(W_NS, "lineRule"): "auto"})
            if line.startswith("- "):
                sub(ppr, W_NS, "ind", {qn(W_NS, "left"): "360", qn(W_NS, "hanging"): "180"})
                bp.append(make_r("• "))
                append_rich_text(bp, line[2:])
            else:
                append_rich_text(bp, line)
        self.add_p(before="0", after="80")

    def add_bordered_table(self, rows):
        if not rows:
            return
        ncols = max(len(r) for r in rows)
        tbl = sub(self.body, W_NS, "tbl")
        tblPr = sub(tbl, W_NS, "tblPr")
        sub(tblPr, W_NS, "tblW", {qn(W_NS, "w"): "9072", qn(W_NS, "type"): "dxa"})
        sub(tblPr, W_NS, "jc", {qn(W_NS, "val"): "center"})
        borders = sub(tblPr, W_NS, "tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            sub(borders, W_NS, side, {qn(W_NS, "val"): "single", qn(W_NS, "sz"): "4", qn(W_NS, "space"): "0", qn(W_NS, "color"): "000000"})
        if ncols == 7:
            widths = [720, 4152, 900, 825, 825, 825, 825]
        else:
            w_each = 9072 // ncols
            widths = [w_each] * ncols
        for r_idx, row in enumerate(rows):
            tr = sub(tbl, W_NS, "tr")
            for c_idx, val in enumerate(row):
                tc = sub(tr, W_NS, "tc")
                tcPr = sub(tc, W_NS, "tcPr")
                sub(tcPr, W_NS, "tcW", {qn(W_NS, "w"): str(widths[min(c_idx, len(widths) - 1)]), qn(W_NS, "type"): "dxa"})
                sub(tcPr, W_NS, "vAlign", {qn(W_NS, "val"): "center"})
                p = sub(tc, W_NS, "p")
                ppr = sub(p, W_NS, "pPr")
                align = "left" if (ncols == 7 and c_idx == 1 and r_idx > 0) else "center"
                sub(ppr, W_NS, "jc", {qn(W_NS, "val"): align})
                sub(ppr, W_NS, "spacing", {qn(W_NS, "before"): "40", qn(W_NS, "after"): "40", qn(W_NS, "line"): "240", qn(W_NS, "lineRule"): "auto"})
                append_rich_text(p, val, sz="26")

    def make_borderless_table(self, col_widths):
        tbl = sub(self.body, W_NS, "tbl")
        tblPr = sub(tbl, W_NS, "tblPr")
        sub(tblPr, W_NS, "tblW", {qn(W_NS, "w"): str(sum(col_widths)), qn(W_NS, "type"): "dxa"})
        sub(tblPr, W_NS, "tblInd", {qn(W_NS, "w"): "420", qn(W_NS, "type"): "dxa"})
        borders = sub(tblPr, W_NS, "tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            sub(borders, W_NS, side, {qn(W_NS, "val"): "none"})
        return tbl

    def add_problem(self, qnum, prob, page_break=False):
        body_raw = prob["body"]
        inline_fig = None
        inline_table_rows = None
        after_fig_text = None

        m_pf = re.search(r'#problem-figure\("([^"]+)"[^)]*\)', body_raw)
        if m_pf:
            inline_fig = m_pf.group(1)
            after_fig_text = body_raw[m_pf.end() :].strip()
            body_raw = body_raw[: m_pf.start()].strip()

        m_grid = re.search(r'#grid\(', body_raw)
        if m_grid:
            g_start = m_grid.start()
            g_end = find_matching(body_raw, m_grid.end() - 1, "(", ")")
            grid_src = body_raw[g_start : g_end + 1]
            m_img = re.search(r'image\("([^"]+)"', grid_src)
            if m_img:
                inline_fig = m_img.group(1)
            m_tbl = re.search(r'table\(', grid_src)
            if m_tbl:
                inline_table_rows = parse_table_call(grid_src[m_tbl.start() :])
            body_raw = (body_raw[:g_start] + " " + body_raw[g_end + 1 :]).strip()

        p = self.add_p(before="80", after="60", page_break=page_break, left=420, hanging=420)
        p.append(make_r(f"{qnum}.\t"))
        if prob["source"]:
            p.append(make_r(f"({prob['source']}) "))
        append_rich_text(p, body_raw)

        if inline_table_rows and inline_fig:
            col_w = [4850, 3800]
            tbl = self.make_borderless_table(col_w)
            tr = sub(tbl, W_NS, "tr")
            tc_l = sub(tr, W_NS, "tc")
            tcPr_l = sub(tc_l, W_NS, "tcPr")
            sub(tcPr_l, W_NS, "tcW", {qn(W_NS, "w"): str(col_w[0]), qn(W_NS, "type"): "dxa"})
            sub(tcPr_l, W_NS, "vAlign", {qn(W_NS, "val"): "center"})
            nt = sub(tc_l, W_NS, "tbl")
            ntPr = sub(nt, W_NS, "tblPr")
            sub(ntPr, W_NS, "tblW", {qn(W_NS, "w"): "4500", qn(W_NS, "type"): "dxa"})
            nb = sub(ntPr, W_NS, "tblBorders")
            for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
                sub(nb, W_NS, side, {qn(W_NS, "val"): "single", qn(W_NS, "sz"): "4", qn(W_NS, "space"): "0", qn(W_NS, "color"): "000000"})
            ncols = max(len(r) for r in inline_table_rows)
            cw = str(4500 // ncols)
            for row in inline_table_rows:
                ntr = sub(nt, W_NS, "tr")
                for val in row:
                    ntc = sub(ntr, W_NS, "tc")
                    ntcPr = sub(ntc, W_NS, "tcPr")
                    sub(ntcPr, W_NS, "tcW", {qn(W_NS, "w"): cw, qn(W_NS, "type"): "dxa"})
                    np = sub(ntc, W_NS, "p")
                    nppr = sub(np, W_NS, "pPr")
                    sub(nppr, W_NS, "jc", {qn(W_NS, "val"): "center"})
                    sub(nppr, W_NS, "spacing", {qn(W_NS, "before"): "20", qn(W_NS, "after"): "20", qn(W_NS, "line"): "240", qn(W_NS, "lineRule"): "auto"})
                    append_rich_text(np, val, sz="26")
            sub(tc_l, W_NS, "p")
            tc_r = sub(tr, W_NS, "tc")
            tcPr_r = sub(tc_r, W_NS, "tcPr")
            sub(tcPr_r, W_NS, "tcW", {qn(W_NS, "w"): str(col_w[1]), qn(W_NS, "type"): "dxa"})
            sub(tcPr_r, W_NS, "vAlign", {qn(W_NS, "val"): "center"})
            fp = sub(tc_r, W_NS, "p")
            fppr = sub(fp, W_NS, "pPr")
            sub(fppr, W_NS, "jc", {qn(W_NS, "val"): "center"})
            fp.append(self.make_drawing_run(inline_fig, max_w_emu=2300000, max_h_emu=2000000))
        elif inline_fig:
            pf = self.add_p(align="center", before="40", after="40")
            pf.append(self.make_drawing_run(inline_fig, max_w_emu=2600000, max_h_emu=1900000))
            if after_fig_text:
                p2 = self.add_p(before="20", after="60", left=420)
                append_rich_text(p2, after_fig_text)

        choices = prob["choices"]
        fig = prob["figure"]
        has_img_choices = any(kind == "image" for kind, _ in choices)

        if has_img_choices:
            if fig:
                pf = self.add_p(align="center", before="40", after="60")
                pf.append(self.make_drawing_run(fig, max_w_emu=2600000, max_h_emu=2100000))
            col_w = [4320, 4320]
            tbl = self.make_borderless_table(col_w)
            for row_i in range(0, len(choices), 2):
                tr = sub(tbl, W_NS, "tr")
                for col_i in range(2):
                    idx = row_i + col_i
                    tc = sub(tr, W_NS, "tc")
                    tcPr = sub(tc, W_NS, "tcPr")
                    sub(tcPr, W_NS, "tcW", {qn(W_NS, "w"): str(col_w[col_i]), qn(W_NS, "type"): "dxa"})
                    sub(tcPr, W_NS, "vAlign", {qn(W_NS, "val"): "top"})
                    cp = sub(tc, W_NS, "p")
                    cppr = sub(cp, W_NS, "pPr")
                    sub(cppr, W_NS, "spacing", {qn(W_NS, "before"): "20", qn(W_NS, "after"): "40", qn(W_NS, "line"): "240", qn(W_NS, "lineRule"): "auto"})
                    if idx < len(choices):
                        kind, val = choices[idx]
                        cp.append(make_r(f"{idx + 1}. "))
                        if kind == "image":
                            cp.append(self.make_drawing_run(val, max_w_emu=2150000, max_h_emu=1500000))
                        else:
                            append_rich_text(cp, val)
        elif choices and fig:
            col_w = [4850, 3800]
            tbl = self.make_borderless_table(col_w)
            tr = sub(tbl, W_NS, "tr")
            tc_l = sub(tr, W_NS, "tc")
            tcPr_l = sub(tc_l, W_NS, "tcPr")
            sub(tcPr_l, W_NS, "tcW", {qn(W_NS, "w"): str(col_w[0]), qn(W_NS, "type"): "dxa"})
            sub(tcPr_l, W_NS, "vAlign", {qn(W_NS, "val"): "top"})
            for idx, (_, val) in enumerate(choices, 1):
                cp = sub(tc_l, W_NS, "p")
                cppr = sub(cp, W_NS, "pPr")
                sub(cppr, W_NS, "spacing", {qn(W_NS, "before"): "0", qn(W_NS, "after"): "30", qn(W_NS, "line"): "240", qn(W_NS, "lineRule"): "auto"})
                sub(cppr, W_NS, "ind", {qn(W_NS, "left"): "280", qn(W_NS, "hanging"): "280"})
                cp.append(make_r(f"{idx}. "))
                append_rich_text(cp, val)
            tc_r = sub(tr, W_NS, "tc")
            tcPr_r = sub(tc_r, W_NS, "tcPr")
            sub(tcPr_r, W_NS, "tcW", {qn(W_NS, "w"): str(col_w[1]), qn(W_NS, "type"): "dxa"})
            sub(tcPr_r, W_NS, "vAlign", {qn(W_NS, "val"): "top"})
            fp = sub(tc_r, W_NS, "p")
            fppr = sub(fp, W_NS, "pPr")
            sub(fppr, W_NS, "jc", {qn(W_NS, "val"): "center"})
            sub(fppr, W_NS, "spacing", {qn(W_NS, "before"): "0", qn(W_NS, "after"): "0", qn(W_NS, "line"): "240", qn(W_NS, "lineRule"): "auto"})
            fp.append(self.make_drawing_run(fig, max_w_emu=2300000, max_h_emu=2100000))
        elif choices:
            for idx, (_, val) in enumerate(choices, 1):
                cp = self.add_p(before="0", after="30", left=700, hanging=280)
                cp.append(make_r(f"{idx}. "))
                append_rich_text(cp, val)
        elif fig:
            pf = self.add_p(align="center", before="40", after="60")
            pf.append(self.make_drawing_run(fig, max_w_emu=2700000, max_h_emu=2200000))

        self.add_p(before="0", after="360")

    def finalize_and_write(self, path):
        sect = sub(self.body, W_NS, "sectPr")
        sub(sect, W_NS, "pgSz", {qn(W_NS, "w"): "11906", qn(W_NS, "h"): "16838"})
        sub(sect, W_NS, "pgMar", {
            qn(W_NS, "top"): "1417", qn(W_NS, "right"): "1417",
            qn(W_NS, "bottom"): "1417", qn(W_NS, "left"): "1417",
            qn(W_NS, "header"): "708", qn(W_NS, "footer"): "708", qn(W_NS, "gutter"): "0",
        })

        content_types = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="png" ContentType="image/png"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>'''

        root_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

        styles_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="TH Sarabun New" w:hAnsi="TH Sarabun New" w:cs="TH Sarabun New"/>
        <w:sz w:val="28"/>
        <w:szCs w:val="28"/>
      </w:rPr>
    </w:rPrDefault>
    <w:pPrDefault>
      <w:pPr>
        <w:spacing w:after="80" w:line="240" w:lineRule="auto"/>
      </w:pPr>
    </w:pPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
  </w:style>
</w:styles>'''

        rel_lines = [
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">',
            '  <Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
        ]
        for rid, mname, _ in self.media:
            rel_lines.append(
                f'  <Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{mname}"/>'
            )
        rel_lines.append("</Relationships>")
        doc_rels = "\n".join(rel_lines)
        doc_bytes = ET.tostring(self.doc, encoding="utf-8", xml_declaration=True)

        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", content_types)
            zf.writestr("_rels/.rels", root_rels)
            zf.writestr("word/styles.xml", styles_xml)
            zf.writestr("word/_rels/document.xml.rels", doc_rels)
            zf.writestr("word/document.xml", doc_bytes)
            for _, mname, abs_path in self.media:
                zf.write(abs_path, f"word/media/{mname}")


def verify_docx(docx_path, referenced_pngs):
    with zipfile.ZipFile(docx_path) as z:
        for name in z.namelist():
            if name.endswith(".xml") or name.endswith(".rels"):
                ET.fromstring(z.read(name))
        media = [n for n in z.namelist() if n.startswith("word/media/")]
        doc = z.read("word/document.xml").decode("utf-8")
        raw_hash = re.findall(r'#[a-zA-Z][a-zA-Z0-9_-]*', doc)
        omath_cnt = doc.count("<m:oMath>")
        draw_cnt = doc.count("<w:drawing>")
    ok = (len(media) == len(referenced_pngs)) and (len(raw_hash) == 0)
    print(
        f"XML validation OK | media: {len(media)} | referenced_pngs: {len(referenced_pngs)} "
        f"| oMath: {omath_cnt} | drawings: {draw_cnt} | raw #directives: {raw_hash}"
    )
    return ok


def main():
    ap = argparse.ArgumentParser(description="Convert a Typst handout (main.typ) to native Word (.docx).")
    ap.add_argument("input", help="Path to main.typ or topic directory containing main.typ")
    ap.add_argument("-o", "--output", help="Output .docx path (default: <topic>/main.docx)")
    args = ap.parse_args()

    inp = os.path.abspath(args.input)
    if os.path.isdir(inp):
        main_typ = os.path.join(inp, "main.typ")
    else:
        main_typ = inp
    if not os.path.isfile(main_typ):
        sys.exit(f"Error: {main_typ} not found")

    topic_dir = os.path.dirname(main_typ)
    repo_root = find_repo_root(topic_dir)
    out_docx = os.path.abspath(args.output) if args.output else os.path.join(topic_dir, "main.docx")

    title, subtitle, cover_table, includes = parse_main_typ(main_typ)
    builder = DocxBuilder(repo_root, topic_dir)

    if title:
        p_t = builder.add_p(align="center", before="0", after="40")
        append_rich_text(p_t, title, sz="36", default_bold=True)
    if subtitle:
        p_s = builder.add_p(align="center", before="0", after="180", border_bottom=True)
        append_rich_text(p_s, subtitle, sz="32")
    if cover_table:
        builder.add_p(before="0", after="80")
        builder.add_bordered_table(cover_table)

    referenced_pngs = []
    qnum = 0
    pending_break = False

    for inc in includes:
        sec_path = os.path.join(topic_dir, inc)
        sec_txt = strip_comments(open(sec_path, encoding="utf-8").read())
        referenced_pngs.extend(re.findall(r'"([^"]+\.png)"', sec_txt))

        for elem in parse_section_elements(sec_path):
            etype = elem["type"]
            if etype == "pagebreak":
                pending_break = True
            elif etype == "heading":
                ph = builder.add_p(before="120", after="80", page_break=pending_break)
                ph.append(make_r(elem["text"], bold=True, sz="30"))
                pending_break = False
            elif etype == "box":
                if pending_break:
                    builder.add_p(before="0", after="0", page_break=True)
                    pending_break = False
                builder.add_boxed_section(elem["title"], elem["body"])
            elif etype == "problem-page":
                first_on_page = True
                if elem["heading"]:
                    ph = builder.add_p(before="0", after="100", page_break=True)
                    ph.append(make_r(elem["heading"], bold=True, sz="30"))
                    first_on_page = False
                for prob in elem["problems"]:
                    qnum += 1
                    builder.add_problem(qnum, prob, page_break=first_on_page)
                    first_on_page = False
                pending_break = False

    builder.finalize_and_write(out_docx)
    print(f"Built {out_docx}: {qnum} problems, {len(builder.media)} embedded PNGs.")
    ok = verify_docx(out_docx, referenced_pngs)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
