# -*- coding: utf-8 -*-
"""Build the editable Chinese Word report from the Markdown parts."""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from sources import SOURCES  # noqa: E402

PARTS_DIR = ROOT / "work" / "report_parts"
ASSETS = ROOT / "assets"
OUT = ROOT / "交付物" / "01_AI软件开发质量保障与团队统一门禁_调研报告.docx"
FULL_MD = ROOT / "交付物" / "04_调研报告全文.md"

FONT_BODY = "Microsoft YaHei"
FONT_MONO = "Consolas"
NAVY = RGBColor(0x10, 0x2A, 0x43)
TEAL = RGBColor(0x0B, 0x8F, 0x8C)
GREY = RGBColor(0x62, 0x7D, 0x98)
DARK = RGBColor(0x1D, 0x2B, 0x38)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLUE = RGBColor(0x2D, 0x5F, 0x8A)

NAVY_HEX = "102A43"
TEAL_HEX = "0B8F8C"
HDR_FILL = "102A43"
ALT_FILL = "F3F7FA"
CODE_FILL = "F2F5F7"
CALLOUT_FILL = "E8F5F4"
LIGHT_BORDER = "D6E0E8"

SOURCE_MAP = {s["key"]: s for s in SOURCES}


# ------------------------------------------------------------------ low level
def set_run(run, size=10.5, bold=False, color=None, italic=False, mono=False):
    run.font.name = FONT_MONO if mono else FONT_BODY
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), FONT_BODY)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def set_cell_shading(cell, hex_color: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tcPr.append(shd)
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)


def shade_paragraph(paragraph, hex_color: str):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    # schema order: put shd before spacing/jc if they exist
    inserted = False
    for tag in ("w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap", "w:overflowPunct",
                "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd",
                "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing", "w:mirrorIndents",
                "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment", "w:textboxTightWrap",
                "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange"):
        el = pPr.find(qn(tag))
        if el is not None:
            el.addprevious(shd)
            inserted = True
            break
    if not inserted:
        pPr.append(shd)


def add_page_field(paragraph, size=8.5, color=GREY):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    set_run(run, size=size, color=color)


def add_bottom_border(paragraph, color="0B8F8C", size="16", space="4"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), space)
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pStyle = pPr.find(qn("w:pStyle"))
    if pStyle is not None:
        pStyle.addnext(pBdr)
    else:
        pPr.insert(0, pBdr)


def add_hyperlink(paragraph, url: str, text: str, size=8.6, color="0B7675", bold=False):
    part = paragraph.part
    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), FONT_BODY)
    rFonts.set(qn("w:hAnsi"), FONT_BODY)
    rFonts.set(qn("w:eastAsia"), FONT_BODY)
    rPr.append(rFonts)
    c = OxmlElement("w:color"); c.set(qn("w:val"), color); rPr.append(c)
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(int(size * 2))); rPr.append(sz)
    if bold:
        b = OxmlElement("w:b"); rPr.append(b)
    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)
    return hyperlink


INLINE_RE = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|\[[A-Z][A-Z0-9-]+\]|\n)")


def add_inline(paragraph, text: str, size=10.5, color=None, bold=False, italic=False):
    """Inline: **bold**, `code`, [label](url), [SOURCE-KEY], newlines."""
    pos = 0
    for m in INLINE_RE.finditer(text):
        if m.start() > pos:
            r = paragraph.add_run(text[pos:m.start()])
            set_run(r, size=size, bold=bold, color=color, italic=italic)
        tok = m.group(0)
        if tok == "\n":
            paragraph.add_run().add_break()
        elif tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            add_inline(paragraph, tok[2:-2], size=size, color=color, bold=True, italic=italic)
        elif tok.startswith("`") and tok.endswith("`"):
            r = paragraph.add_run(tok[1:-1])
            set_run(r, size=max(size - 0.7, 7.0), bold=bold, color=RGBColor(0x8A, 0x31, 0x4A) if color is None else color,
                    italic=italic, mono=True)
        elif tok.startswith("[") and "](" in tok and tok.endswith(")"):
            label = tok[1:tok.index("](")]
            url = tok[tok.index("](") + 2:-1]
            add_hyperlink(paragraph, url, label, size=size, color="0B7675", bold=bold)
        elif tok.startswith("[") and tok.endswith("]"):
            key = tok[1:-1]
            if key in SOURCE_MAP:
                add_hyperlink(paragraph, SOURCE_MAP[key]["url"], tok, size=max(size - 1.2, 7.0), color="0B7675")
            else:
                r = paragraph.add_run(tok)
                set_run(r, size=size, bold=bold, color=color, italic=italic)
        pos = m.end()
    if pos < len(text):
        r = paragraph.add_run(text[pos:])
        set_run(r, size=size, bold=bold, color=color, italic=italic)


# ------------------------------------------------------------------ styles
def setup_styles(doc: Document):
    normal = doc.styles["Normal"]
    normal.font.name = FONT_BODY
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT_BODY)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.35
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    lang = OxmlElement("w:lang")
    lang.set(qn("w:val"), "en-US")
    lang.set(qn("w:eastAsia"), "zh-CN")
    normal.element.rPr.append(lang)

    specs = {"Heading 1": (19, NAVY, 0, 10), "Heading 2": (13.5, NAVY, 12, 5), "Heading 3": (11.3, TEAL, 9, 3)}
    for name, (size, color, before, after) in specs.items():
        st = doc.styles[name]
        st.font.name = FONT_BODY
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color
        st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT_BODY)
        pf = st.paragraph_format
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        pf.keep_with_next = True
        pf.line_spacing = 1.15
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    doc.styles["Heading 1"].paragraph_format.page_break_before = True


# ------------------------------------------------------------------ blocks
def add_body(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.38
    p.paragraph_format.space_after = Pt(5.5)
    add_inline(p, text)
    return p


def add_bullet(doc: Document, text: str, ordered_num: str | None = None):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.68)
    pf.first_line_indent = Cm(-0.42)
    pf.space_after = Pt(3)
    pf.line_spacing = 1.3
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    marker = "•  " if ordered_num is None else f"{ordered_num}  "
    r = p.add_run(marker)
    set_run(r, size=10.2, bold=ordered_num is None, color=TEAL if ordered_num is None else NAVY)
    add_inline(p, text)
    return p


def add_heading(doc: Document, level: int, title: str):
    h = doc.add_heading(level=min(level, 3))
    # Keep heading runs on the paragraph style so Word's outline levels and
    # typography stay intact (titles in this report contain no inline markup).
    h.add_run(title)
    if level == 1:
        add_bottom_border(h, color=TEAL_HEX, size="18", space="6")
        # Avoid near-empty pages at the end of these sections; their content
        # flows naturally into the next chapter instead of forcing a new page.
        if (title.startswith("1　") or title.startswith("2　")
                or title.startswith("附录")):
            h.paragraph_format.page_break_before = False
    return h


def add_callout(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.25)
    p.paragraph_format.right_indent = Cm(0.2)
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.32
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    shade_paragraph(p, CALLOUT_FILL)
    r = p.add_run("▍ ")
    set_run(r, size=11, bold=True, color=TEAL)
    add_inline(p, text, size=10.2, color=DARK)
    return p


def add_code_block(doc: Document, lines: list[str]):
    for i, line in enumerate(lines):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Cm(0.3)
        pf.right_indent = Cm(0.15)
        pf.space_before = Pt(4 if i == 0 else 0)
        pf.space_after = Pt(4 if i == len(lines) - 1 else 0)
        pf.line_spacing = 1.0
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        shade_paragraph(p, CODE_FILL)
        r = p.add_run(line if line else " ")
        set_run(r, size=8.0, color=RGBColor(0x24, 0x33, 0x42), mono=True)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def _clean_for_width(s: str) -> str:
    s = s.replace("<br>", " ")
    s = re.sub(r"\*\*|`", "", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"\[[A-Z][A-Z0-9-]+\]", "      ", s)
    return s


def _set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), LIGHT_BORDER)
        borders.append(el)
    tblPr.append(borders)


def _set_cell_margins(cell, top=55, bottom=55, left=85, right=85):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for name, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement(f"w:{name}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        tcMar.append(el)
    tcPr.append(tcMar)


def _mark_header_repeat(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)


def _cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    cantSplit = OxmlElement("w:cantSplit")
    trPr.append(cantSplit)


def add_table(doc: Document, raw_rows: list[list[str]]):
    rows = [[c.replace("<br>", "\n").strip() for c in r] for r in raw_rows]
    ncols = max(len(r) for r in rows)
    for r in rows:
        while len(r) < ncols:
            r.append("")
    header, body = rows[0], rows[1:]
    font_size = {2: 9.3, 3: 8.9, 4: 8.5, 5: 8.05, 6: 7.65}.get(ncols, 7.4)
    is_source_table = header[0].strip() == "编号" and header[-1].strip() == "原文"
    if is_source_table:
        font_size = 7.7
    table = doc.add_table(rows=1, cols=ncols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _set_table_borders(table)
    usable_cm = 16.85
    # Column widths weighted by text length (sublinear to avoid extreme columns)
    if is_source_table:
        widths = [3.95, 5.65, 5.15, 2.10]
    else:
        weights = []
        for ci in range(ncols):
            lens = [len(_clean_for_width(r[ci])) for r in rows]
            avg = sum(lens) / max(len(lens), 1)
            weights.append(max(1.3, min(32.0, avg ** 0.72)))
        total_w = sum(weights)
        widths = [usable_cm * w / total_w for w in weights]
        # enforce minimum 1.35cm on most tables when possible
        for _ in range(2):
            for i, w in enumerate(widths):
                if w < 1.35:
                    need = 1.35 - w
                    widths[i] = 1.35
                    donor = widths.index(max(widths))
                    if donor != i:
                        widths[donor] -= need
    hdr = table.rows[0].cells
    for i, txt in enumerate(header):
        hdr[i].text = ""
        hdr[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        _set_cell_margins(hdr[i])
        set_cell_shading(hdr[i], HDR_FILL)
        p = hdr[i].paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.1
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_inline(p, txt, size=font_size, color=WHITE, bold=True)
        hdr[i].width = Cm(widths[i])
    _mark_header_repeat(table.rows[0])
    _cant_split(table.rows[0])
    for ri, row in enumerate(body):
        cells = table.add_row().cells
        _cant_split(table.rows[-1])
        for ci, txt in enumerate(row[:ncols]):
            cells[ci].text = ""
            cells[ci].vertical_alignment = WD_ALIGN_VERTICAL.TOP
            _set_cell_margins(cells[ci])
            set_cell_shading(cells[ci], ALT_FILL if ri % 2 == 0 else "FFFFFF")
            p = cells[ci].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.12
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_inline(p, txt, size=font_size, color=DARK)
            cells[ci].width = Cm(widths[ci])
    # set grid widths
    for i, col in enumerate(table.columns):
        col.width = Cm(widths[i])
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)
    sp.paragraph_format.line_spacing = 0.6


def add_image(doc: Document, alt: str, rel_path: str):
    img_path = ROOT / rel_path
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(img_path), width=Cm(16.2))


def add_caption(doc: Document, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(text)
    set_run(r, size=8.7, color=GREY, italic=False)


def render_markdown(doc: Document, text: str):
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        raw = lines[i]
        s = raw.strip()
        if not s:
            i += 1
            continue
        if s.startswith("```"):
            i += 1
            code = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i].rstrip("\n"))
                i += 1
            i += 1
            add_code_block(doc, code)
            continue
        # markdown table
        if s.startswith("|") and s.count("|") >= 2:
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c or "---") for c in cells):
                    rows.append(cells)
                i += 1
            if rows:
                add_table(doc, rows)
            continue
        # image
        m = re.match(r"^!\[(.*?)\]\((.+?)\)$", s)
        if m:
            add_image(doc, m.group(1), m.group(2))
            i += 1
            # caption on next non-empty line
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines):
                cap = lines[j].strip()
                cm = re.match(r"^\*(.+)\*$", cap)
                if cm:
                    add_caption(doc, cm.group(1))
                    i = j + 1
                    continue
            continue
        if re.fullmatch(r"-{3,}", s):
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            add_heading(doc, len(m.group(1)), m.group(2).strip())
            i += 1
            continue
        if s.startswith(">"):
            add_callout(doc, s[1:].lstrip())
            i += 1
            continue
        m = re.match(r"^([-*+])\s+(.*)$", s)
        if m:
            add_bullet(doc, m.group(2))
            i += 1
            continue
        m = re.match(r"^(\d+)[.)]\s+(.*)$", s)
        if m:
            add_bullet(doc, m.group(2), ordered_num=m.group(1) + ".")
            i += 1
            continue
        # standalone italic caption-like paragraph (source note)
        cm = re.match(r"^\*(.+)\*$", s)
        if cm and not s.startswith("**"):
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = 1.2
            r = p.add_run(cm.group(1))
            set_run(r, size=9, color=GREY, italic=True)
            i += 1
            continue
        add_body(doc, s)
        i += 1


# ------------------------------------------------------------------ cover & guide
def add_cover(doc: Document):
    # top band
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    shade_paragraph(p, NAVY_HEX)
    r = p.add_run("  2027 BP  ·  TECHNOLOGY QUALITY  ·  调研讨论稿")
    set_run(r, size=10, bold=True, color=WHITE)

    for _ in range(2):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("AI 时代的软件质量保障")
    set_run(r, size=32, bold=True, color=NAVY)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run("与团队统一门禁")
    set_run(r, size=32, bold=True, color=TEAL)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(15)
    r = p.add_run("从个人 Skills 到组织级质量控制系统")
    set_run(r, size=15, color=GREY)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(20)
    r = p.add_run("行业对标  /  团队蓝图  /  评测体系  /  2027 投入路线")
    set_run(r, size=11.5, color=BLUE, bold=True)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(15)
    p.paragraph_format.line_spacing = 1.25
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    shade_paragraph(p, CALLOUT_FILL)
    r = p.add_run("AI 提效，门禁保底。让质量约束不依赖个人自觉，\n让每一个进入主干的变更都经过可执行、可阻断、可追溯的验证。")
    set_run(r, size=14, bold=True, color=NAVY)

    for _ in range(3):
        doc.add_paragraph()

    # info 2x3 table
    info = [
        ["调研主题", "AI 软件开发质量保障与团队统一门禁", "主责方向", "软件工程师zyf"],
        ["文件版本", "V1.0 · 讨论稿", "编制时间", "2026 年 12 月"],
        ["公开资料检索截至", "2026-12-23", "适用场景", "领导汇报 / 2027 年 BP 讨论"],
    ]
    table = doc.add_table(rows=0, cols=4)
    table.autofit = False
    info_widths = [2.6, 5.8, 2.6, 5.9]
    for ri, row in enumerate(info):
        cells = table.add_row().cells
        _cant_split(table.rows[-1])
        for ci, val in enumerate(row):
            _set_cell_margins(cells[ci], 65, 65, 85, 85)
            cells[ci].width = Cm(info_widths[ci])
            p = cells[ci].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            if ci % 2 == 0:
                set_run(r, size=9.2, bold=True, color=TEAL)
                set_cell_shading(cells[ci], "F2F7F8")
            else:
                set_run(r, size=9.7, color=DARK)
    # remove table borders visually
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tblPr.append(borders)
    for ci, width in enumerate(info_widths):
        table.columns[ci].width = Cm(width)

    doc.add_paragraph()
    p = doc.add_paragraph()
    r = p.add_run("内部讨论资料  ·  公开事实、推断建议与待验证项已分别标注  ·  团队现状以盘点结果为准")
    set_run(r, size=8.5, color=GREY)


def add_reading_guide(doc: Document):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("READING GUIDE")
    set_run(r, size=9.5, bold=True, color=TEAL)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run("如何阅读这份报告")
    set_run(r, size=26, bold=True, color=NAVY)
    add_bottom_border(p, color=TEAL_HEX, size="18", space="8")
    add_body(doc, "这是一份面向决策的调研报告，也是一份可以直接启动落地的方案草案。先看结论，再按角色进入相应章节；需要行动时直接使用配套工具包。")

    rows = [
        ["读者", "建议阅读路径", "建议时间"],
        ["领导 / Sponsor", "执行摘要 → 第 10 章（路线图、投入、五项决策）→ 第 2、4 章的结论表", "15 分钟"],
        ["技术负责人 / 架构师", "第 2、3、4 章（业界与标准）→ 第 6 章（Q-Gate 架构）→ 第 7 章（评测门槛）", "45 分钟"],
        ["质量 / QA / 安全负责人", "第 5、6、7、8、9 章；配套工具包中的门禁矩阵、评测集、指标字典", "60 分钟"],
        ["落地项目组", "先读执行摘要与第 5—10 章，再按工具包逐表填写；从 Q1 的盘点与试点开始", "按项目节奏"],
    ]
    add_table(doc, rows)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("报告的三条主线")
    set_run(r, size=12.5, bold=True, color=NAVY)
    for b in [
        "**证据**：AI 时代为什么必须加强而不是放松质量门禁；哪些是事实，哪些只是厂商信号。",
        "**设计**：怎样把 `dedataproject`、代码评审/测试生成等 Skills 升级成统一控制面、风险分层和评测驱动。",
        "**经营**：2027 年按什么节奏、投多少、如何度量、如何避免门禁变成新的官僚负担。",
    ]:
        add_bullet(doc, b)
    add_callout(doc, "**一页速读：** 统一入口只是起点。只有把规则放进服务端必需检查、把 AI 判断放进可校准的评测体系、把例外放进可审计的账本，团队才真正拥有“不依赖个人自觉”的质量能力。")
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    r = p.add_run("全报告引用编号可在【附录 A 权威来源索引】点击查看；每个编号也出现在配套 Excel 的“来源索引”工作表中。")
    set_run(r, size=9, color=GREY)
    p.add_run().add_break()
    r = p.add_run("正文中的事实均注明来源；管理建议、门槛初值与投入估算均为本报告研判，需结合 Q1 盘点与本团队基线校准。")
    set_run(r, size=9, color=GREY)


# ------------------------------------------------------------------ appendix A
def build_appendix_a_md() -> str:
    lines = [
        "# 附录 A　权威来源索引",
        "",
        "以下 54 项来源均为调研中实际引用的一手材料或研究，按主题分组列示，访问日期为 **2026-12-23**。点击“原文”可打开链接；完整 URL、证据定位与已用于报告的章节也保存在配套 Excel 工具包的“来源索引”中。厂商博客/产品文档仅用于说明能力或实践存在，不作为效果因果证明；自报数据和预印本已在条目中标注局限。",
        "",
        "| 编号 | 来源（机构 · 日期 · 类型） | 本报告用途与证据边界 | 原文 |",
        "|---|---|---|---|",
    ]
    for s in SOURCES:
        first = f"**{s['key']}**<br>{s['title']}<br>{s['org']} · {s['date']} · {s['type']}"
        second = f"{s['used']}<br>**证据边界：** {s['evidence']}"
        third = f"[原文]({s['url']})"
        first = first.replace("|", "\\|")
        second = second.replace("|", "\\|")
        lines.append(f"| {first} | {second} | {third} |")
    lines.append("")
    lines.append("> **引用说明：** 行业调研与厂商材料各有样本、利益相关和时效边界；DORA、Stack Overflow、METR 等为相关性或特定场景研究，不能简单写成“AI 导致”。报告正文将公开事实、本团队推断与待内部验证项分开表述。")
    lines.append("")
    return "\n".join(lines)


# ------------------------------------------------------------------ assembly
def build():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    setup_styles(doc)
    props = doc.core_properties
    props.title = "AI 时代的软件质量保障与团队统一门禁：2027 BP 调研报告"
    props.subject = "AI 软件质量保障、统一质量门禁、2027 BP"
    props.author = "AI 质量保障调研"
    props.keywords = "AI, 质量门禁, 统一门禁, 软件质量, 2027 BP, Q-Gate, DORA"
    props.comments = "内部讨论稿；公开资料检索截至 2026-12-23。"

    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.15)
    sec.bottom_margin = Cm(1.85)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(2.0)
    sec.header_distance = Cm(0.8)
    sec.footer_distance = Cm(0.85)
    sec.different_first_page_header_footer = True

    # header (not first page)
    hp = sec.header.paragraphs[0]
    hp.paragraph_format.tab_stops.add_tab_stop(Cm(16.85), WD_TAB_ALIGNMENT.RIGHT)
    r = hp.add_run("AI 时代的软件质量保障与团队统一门禁")
    set_run(r, size=8.2, color=GREY)
    r = hp.add_run("\t2027 BP 调研讨论稿")
    set_run(r, size=8.2, color=TEAL)
    add_bottom_border(hp, color="D6E0E8", size="6", space="3")
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("内部讨论稿 · 公开资料检索截至 2026-12-23  ｜  第 ")
    set_run(r, size=8.2, color=GREY)
    add_page_field(fp)
    r = fp.add_run(" 页")
    set_run(r, size=8.2, color=GREY)

    add_cover(doc)
    doc.add_page_break()
    add_reading_guide(doc)

    part_files = sorted(PARTS_DIR.glob("*.md"))
    full_parts = []
    for p in part_files:
        txt = p.read_text(encoding="utf-8")
        full_parts.append(txt.rstrip())
        # insert appendix A before appendix B
        if p.name == "11_appendix.md":
            app_a = build_appendix_a_md()
            render_markdown(doc, app_a)
            full_parts.append(app_a.rstrip())
        render_markdown(doc, txt)
    doc.save(OUT)
    FULL_MD.write_text("\n\n".join(full_parts) + "\n", encoding="utf-8")
    print("saved", OUT, OUT.stat().st_size)
    print("saved", FULL_MD, FULL_MD.stat().st_size)


if __name__ == "__main__":
    build()
