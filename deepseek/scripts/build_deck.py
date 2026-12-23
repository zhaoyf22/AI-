# -*- coding: utf-8 -*-
"""Build the leadership presentation for the 2027 BP discussion."""
from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
OUT = ROOT / "交付物" / "02_AI软件开发质量保障与统一门禁_领导汇报_2027BP.pptx"
FONT = "Microsoft YaHei"

C = {
    "navy": "102A43", "dark": "0B1F33", "deep": "14334D",
    "teal": "0B8F8C", "teal_dark": "0A6E6C", "teal_light": "E2F4F2",
    "blue": "2D5F8A", "blue_light": "E9F0F8",
    "orange": "D9791A", "orange_light": "FFF2E2",
    "red": "B84A42", "red_light": "FCEDEA",
    "green": "2F7D5A", "green_light": "E8F3ED",
    "grey": "627D98", "grey_light": "EEF3F7", "border": "CFDCE6",
    "bg": "F8FAFC", "white": "FFFFFF", "text": "1D2B38",
    "muted": "C8D6E5", "line": "DCE5EC",
}
SW, SH = 13.333, 7.5
TOTAL = 18


def rgb(v):
    return RGBColor.from_string(v)


def set_font(run, size=16, color="text", bold=False, font=FONT):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = rgb(C.get(color, color))
    rPr = run._r.get_or_add_rPr()
    # East Asian typeface for Chinese text
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = rPr.makeelement(qn("a:ea"), {})
        rPr.append(ea)
    ea.set("typeface", font)


def add_text(slide, x, y, w, h, text, size=16, color="text", bold=False,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.08,
             space_after=3, margins=(0, 0, 0, 0), font=FONT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(margins[0])
    tf.margin_right = Inches(margins[1])
    tf.margin_top = Inches(margins[2])
    tf.margin_bottom = Inches(margins[3])
    lines = str(text).split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = line
        set_font(r, size, color, bold, font)
    return tb


def add_rich_line(slide, x, y, w, h, parts, size=13, align=PP_ALIGN.LEFT,
                  anchor=MSO_ANCHOR.TOP, line_spacing=1.06, space_after=0):
    """parts = [(text, bold, color, size_override or None), ...]"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    p.space_after = Pt(space_after)
    for part in parts:
        text, bold, color, *rest = part
        s = rest[0] if rest and rest[0] else size
        r = p.add_run()
        r.text = text
        set_font(r, s, color, bold)
    return tb


def shape(slide, x, y, w, h, fill=None, line=None, radius=None, kind=MSO_SHAPE.ROUNDED_RECTANGLE,
          line_w=1.0, transparent=False):
    sh = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius is not None and kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            sh.adjustments[0] = radius
        except Exception:
            pass
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = rgb(C.get(fill, fill))
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = rgb(C.get(line, line))
        sh.line.width = Pt(line_w)
    sh.shadow.inherit = False
    sh.text_frame.clear()
    return sh


def line(slide, x, y, w, h, color="border"):
    return shape(slide, x, y, w, h, fill=color, line=None, kind=MSO_SHAPE.RECTANGLE)


def badge(slide, x, y, d, text, fill="teal", color="white", size=12):
    sh = shape(slide, x, y, d, d, fill=fill, line=None, kind=MSO_SHAPE.OVAL)
    tf = sh.text_frame
    tf.clear()
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(text); set_font(r, size, color, True)
    return sh


def add_header(slide, n, kicker, title, title_size=None):
    add_text(slide, 0.65, 0.24, 10.0, 0.27, kicker.upper(), 9.5, "teal", True)
    if title_size is None:
        title_size = 24.5 if len(title) > 27 else 27
    add_text(slide, 0.65, 0.49, 12.03, 0.64, title, title_size, "navy", True, line_spacing=1.0)
    line(slide, 0.65, 1.105, 12.03, 0.018, "line")
    line(slide, 0.65, 1.09, 0.95, 0.05, "teal")


def add_footer(slide, n, source=None, dark=False):
    col = "muted" if dark else "grey"
    if source:
        add_text(slide, 0.65, 6.77, 12.03, 0.32, source, 7.6, col, line_spacing=1.0)
    line(slide, 0.65, 7.105, 12.03, 0.008, "line" if not dark else "deep")
    add_text(slide, 0.65, 7.17, 9.6, 0.18, "2027 BP 讨论稿 · AI 软件质量保障与团队统一门禁", 7.8, col)
    add_text(slide, 11.75, 7.17, 0.93, 0.18, f"{n:02d} / {TOTAL:02d}", 7.8, col, align=PP_ALIGN.RIGHT)


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def add_table(slide, x, y, w, h, data, col_widths, font_size=11, header_size=11,
              header_fill="navy", row_fills=("white", "blue_light"), header_color="white",
              text_color="text", first_col_bold=True, row_h=None, align_center=None):
    rows, cols = len(data), len(data[0])
    table_shape = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(h))
    table = table_shape.table
    # Set px-wide pptx table columns; widths normalized to w
    total = sum(col_widths)
    for i, cw in enumerate(col_widths):
        table.columns[i].width = Inches(w * cw / total)
    if row_h:
        for i, rh in enumerate(row_h):
            table.rows[i].height = Inches(rh)
    for ri in range(rows):
        for ci in range(cols):
            cell = table.cell(ri, ci)
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.045)
            cell.margin_bottom = Inches(0.035)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = rgb(C.get(header_fill, header_fill))
            else:
                fill = row_fills[(ri - 1) % len(row_fills)] if isinstance(row_fills, (tuple, list)) else row_fills
                cell.fill.fore_color.rgb = rgb(C.get(fill, fill))
            tf = cell.text_frame
            tf.clear()
            tf.word_wrap = True
            lines = str(data[ri][ci]).split("\n")
            for li, s in enumerate(lines):
                p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                p.alignment = PP_ALIGN.LEFT
                p.line_spacing = 1.02
                p.space_after = Pt(0)
                r = p.add_run()
                r.text = s
                set_font(r, header_size if ri == 0 else font_size,
                         header_color if ri == 0 else text_color,
                         True if ri == 0 else (first_col_bold and ci == 0))
    return table


def new_slide(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    fill = s.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(C["bg"])
    return s


# ------------------------------------------------------------------ slides
def slide_cover(prs):
    s = new_slide(prs)
    fill = s.background.fill
    fill.solid(); fill.fore_color.rgb = rgb(C["dark"])
    line(s, 0.65, 0.55, 0.055, 6.25, "teal")
    add_text(s, 0.98, 0.62, 8.0, 0.28, "2027 BP  /  TECHNOLOGY QUALITY  /  RESEARCH", 10.5, "teal", True)
    add_text(s, 0.98, 1.55, 11.6, 1.2, "AI 提效，质量保底", 46, "white", True)
    add_text(s, 0.98, 2.78, 11.5, 0.9, "AI 时代的软件质量保障与团队统一门禁", 25, "teal_light", True)
    add_text(s, 0.98, 3.68, 10.8, 0.7, "从个人 Skills 到组织级质量控制系统\n行业对标 · 团队蓝图 · 评测体系 · 2027 投入路线", 14.5, "muted", False, line_spacing=1.25)
    # watermark
    add_text(s, 9.25, 4.05, 3.35, 1.55, "Q-Gate", 55, "deep", True, align=PP_ALIGN.RIGHT, line_spacing=0.9)
    add_text(s, 9.25, 5.25, 3.35, 0.32, "QUALITY CONTROL PLANE", 9.5, "teal", True, align=PP_ALIGN.RIGHT)
    # three concept chips
    chips = [("1 个控制面", "统一入口 · 版本 · 证据"), ("3 级风险", "R0 / R1 / R2"), ("4 个闭环", "作者 → 合并 → 运行 → 评测"), ("5 类度量", "结果 · 有效性 · 执行 · 体验 · AI")]
    x = 0.98
    for i, (t, sub) in enumerate(chips):
        w = 2.75 if i < 3 else 2.92
        shape(s, x, 5.22, w, 0.86, fill="deep", line=None, radius=0.12)
        add_text(s, x + 0.17, 5.32, w - 0.28, 0.27, t, 15.5, "white", True)
        add_text(s, x + 0.17, 5.64, w - 0.26, 0.24, sub, 9.5, "muted")
        x += w + 0.14
    add_text(s, 0.98, 6.72, 10.5, 0.25, "调研讨论稿  ·  2026 年 12 月  ·  公开资料检索截至 2026-12-23", 9.5, "grey")
    add_notes(s, "开场只讲一句话：AI 让代码生产更便宜，但验证会越来越贵。2027 年不是继续写更多提示词，而是把已有的 dedataproject 和质量 Skills 接入服务端执行面、做成能评测、能度量、能追溯的团队能力。")


def slide_exec(prs, n):
    s = new_slide(prs)
    add_header(s, n, "Executive summary / 核心判断", "一页结论：2027 年，把个人实践升级为团队质量控制系统")
    add_text(s, 0.68, 1.42, 2.6, 0.25, "CORE MESSAGE", 9.5, "teal", True)
    add_text(s, 0.65, 1.7, 7.2, 2.7,
             "AI 让写代码更便宜，\n让验证越来越贵。\n门禁要把验证变成基础设施。",
             29, "navy", True, line_spacing=1.14)
    line(s, 0.67, 4.48, 1.2, 0.055, "teal")
    add_rich_line(s, 0.67, 4.7, 7.1, 1.55, [
        ("起点　", True, "teal", 13), ("已有 dedataproject 与质量 Skills，但主要在个人电脑上各自使用。\n", False, "text", 13),
        ("矛盾　", True, "teal", 13), ("没有统一入口、没有强制约束、效果无法度量。\n", False, "text", 13),
        ("方向　", True, "teal", 13), ("统一入口、统一执行、接入 CI，再用评测与度量持续运营。", False, "text", 13),
    ], size=13, line_spacing=1.55)
    # right dark card
    shape(s, 8.25, 1.35, 4.43, 4.02, fill="navy", line=None, radius=0.07)
    add_text(s, 8.55, 1.57, 3.8, 0.3, "2027 / 四步走", 10, "teal_light", True)
    steps = [
        ("Q1", "盘点 + 试点", "1—2 个仓库；至少 3 项确定性检查在服务端强制"),
        ("Q2", "产品化 + 扩面", "统一 CLI / CI 模板；≥50% 生产仓库；私有评测集 v1"),
        ("Q3", "强制 + AI 晋级", "全部 R0/R1 覆盖；达标规则仅对新增代码窄范围阻断"),
        ("Q4", "常态化 + 证明", "100% 纳入范围仓库；年报、审计、2028 投入决策"),
    ]
    yy = 1.9
    for q, t, sub in steps:
        badge(s, 8.57, yy + 0.01, 0.34, q, fill="teal", size=8.5)
        add_text(s, 9.04, yy - 0.03, 3.3, 0.3, t, 15, "white", True)
        add_text(s, 9.04, yy + 0.3, 3.18, 0.55, sub, 10.2, "muted", line_spacing=1.1)
        yy += 0.81
    # bottom four cards
    metrics = [
        ("1 个", "Q-Gate 控制面", "统一管理规范、Skills、规则、评测集、豁免与证据", "teal"),
        ("3 级", "风险分层", "R0 关键 / R1 标准 / R2 低风险，只把严格用在值得的地方", "blue"),
        ("4 个", "质量闭环", "作者内环、合并门环、发布运行环、评测学习环", "navy"),
        ("2.0—2.2", "增量 FTE", "推荐方案 B；另需各组规则管家约 10%—20% 工时", "orange"),
    ]
    x = 0.65
    for i, (val, title, sub, col) in enumerate(metrics):
        w = 2.86
        shape(s, x, 5.5, w, 1.08, fill="white", line="border", radius=0.12)
        line(s, x, 5.5, 0.085, 1.08, col)
        add_text(s, x + 0.2, 5.56, w - 0.28, 0.35, val, 20, col, True)
        add_text(s, x + 0.2, 5.92, w - 0.28, 0.24, title, 10.2, "navy", True)
        add_text(s, x + 0.2, 6.18, w - 0.28, 0.35, sub, 8.6, "grey", line_spacing=1.02)
        x += w + 0.19
    add_text(s, 0.65, 6.72, 12.0, 0.24, "建议决策：服务端强制 · 方案 B 投入 · 守住人的责任边界 · 评测先行 · 先 PoC 后采购", 10, "orange", True)
    add_footer(s, n)
    add_notes(s, "强调三点：1）已有沉淀是资产，不是没有基础；2）最大缺口是强制执行与评测/度量；3）2027 四步走，每步有退出标准。建议决策一页最后再展开。")
    return s


def slide_why(prs, n):
    s = new_slide(prs)
    add_header(s, n, "01 / Why now", "为什么是现在：AI 是放大器，不是免检章")
    cards = [
        ("2024", "DORA 2024", "AI 采用度 +25% 时，估计与吞吐约 -1.5%、稳定性约 -7.2% 相关", "早期警示：不要把采用率当收益", "blue", "blue_light"),
        ("2025", "DORA 2025", "90% 使用；>80% 自评提效\n约 30% 很少或完全不信任\n更高采用度 ↔ 吞吐↑、不稳定↑", "AI 放大已有系统能力与缺陷", "navy", "navy"),
        ("2026", "DORA 2026", "对 1,110 条 Google 工程师反馈的分析：\n“验证税”成为新的隐藏成本", "省下的写作时间，转去审计与修正", "teal", "teal_light"),
    ]
    x = 0.65
    for i, (year, label, stat, take, col, tint) in enumerate(cards):
        w = 3.86
        dark = col == "navy"
        shape(s, x, 1.38, w, 2.55, fill=tint, line=col if not dark else None, radius=0.07, line_w=1.5)
        add_text(s, x + 0.25, 1.55, 1.7, 0.26, label, 9.5, "teal_light" if dark else col, True)
        add_text(s, x + 0.23, 1.82, 1.7, 0.62, year, 30, "white" if dark else col, True)
        add_text(s, x + 0.25, 2.54, w - 0.5, 1.0, stat, 13.2, "white" if dark else "text", True if i != 1 else False, line_spacing=1.22)
        add_text(s, x + 0.25, 3.55, w - 0.5, 0.25, take, 9.8, "teal_light" if dark else col, True)
        x += w + 0.16
    # bottom statement
    shape(s, 0.65, 4.25, 12.03, 1.45, fill="white", line="border", radius=0.06)
    add_text(s, 0.92, 4.43, 1.25, 0.55, "“", 52, "teal", True)
    add_text(s, 1.62, 4.46, 10.75, 0.55, "AI 是组织能力的放大器：放大好系统，也放大坏流程。", 22, "navy", True)
    add_text(s, 1.62, 5.05, 10.75, 0.38, "所以问题不是“要不要门禁”，而是把质量约束做成系统能力：验证前置、证据可查、风险可控。", 12.5, "grey")
    # evidence notes
    add_text(s, 0.65, 5.94, 5.7, 0.62, "调查数据是相关性，不是因果；2024→2025 吞吐方向甚至相反。", 10.2, "grey")
    add_text(s, 6.7, 5.94, 5.95, 0.62, "确定的是：如果评审、测试、发布与回滚不随代码产量扩容，\n增量产出会更难被安全消化。", 10.2, "navy", True)
    add_footer(s, n, "来源：DORA 2024 / 2025 / 2026（报告、AI Capabilities Model、Balancing AI tensions）。完整链接见报告附录 A。")
    add_notes(s, "用时间线讲演变，但不要把 2024 的数字说成永久结论。重点：2025 年 90% 使用、>80% 自感提效，可约 30% 仍很少/不信任；同时更高采用度既关联更高吞吐，也关联更高不稳定性。2026 年的定性研究解释为何：验证成为隐形税。")


def slide_evidence(prs, n):
    s = new_slide(prs)
    add_header(s, n, "02 / Evidence", "生产率证据是混合的：不能用别人的百分比做我们的预算")
    cards = [
        ("GOOGLE RCT · 2024", "+21%", "任务耗时估计缩短", "96 名 Google 工程师；一个企业级任务；置信区间较宽；特定内部工具。", "blue", "blue_light"),
        ("METR RCT · 2025", "+19%", "任务耗时反而增加", "16 名资深开源开发者、246 个真实任务；事后仍自感快了约 20%。", "orange", "orange_light"),
        ("METR 更新 · 2026", "不确定", "后期可能提速，但证据很弱", "作者指出参与者与任务选择偏差严重，不能给出可靠的当期点估计。", "grey", "grey_light"),
        ("STACK OVERFLOW · 2025", "46%", "不信任 AI 输出的准确性", "84% 使用或计划使用；信任约 33%；开发者自选样本，自报数据。", "red", "red_light"),
    ]
    x = 0.65
    for label, val, headline, sub, col, tint in cards:
        w = 2.86
        shape(s, x, 1.38, w, 3.35, fill=tint, line=None, radius=0.07)
        line(s, x + 0.22, 1.58, 0.62, 0.045, col)
        add_text(s, x + 0.22, 1.73, w - 0.35, 0.24, label, 8.7, col, True)
        add_text(s, x + 0.2, 2.08, w - 0.35, 0.8, val, 36 if len(val) < 5 else 29, col, True)
        add_text(s, x + 0.22, 2.92, w - 0.38, 0.28, headline, 12.5, "navy", True)
        add_text(s, x + 0.22, 3.3, w - 0.38, 1.12, sub, 10.3, "text", False, line_spacing=1.22)
        x += w + 0.16
    shape(s, 0.65, 5.06, 12.03, 1.18, fill="navy", line=None, radius=0.07)
    add_text(s, 0.94, 5.21, 2.0, 0.26, "对 BP 的启示", 10, "teal_light", True)
    add_text(s, 0.94, 5.53, 11.4, 0.45, "不要把“AI 提效 20%”放进收益承诺；把它当作可检验假设——用同一团队的前后数据和缺陷/返工结果来验证。", 15.4, "white", True)
    add_footer(s, n, "来源：Paradis et al., arXiv:2410.12944；METR 2025-07-10 / 2026-02-24；Stack Overflow Developer Survey 2025。")
    add_notes(s, "四个数字放在一起看，避免单点叙事：Google 的 RCT 有正面结果，但只在一个企业级任务上；METR 早起发现负向；2026 更新不确定；Stack Overflow 显示信任仍未建立。管理结论是设计自己的测量，而不是否定或神化 AI。")


def slide_bottleneck(prs, n):
    s = new_slide(prs)
    add_header(s, n, "03 / The bottleneck", "真正的变化：瓶颈从“写代码”转向“确认它是对的”")
    shape(s, 0.65, 1.4, 6.0, 3.7, fill="navy", line=None, radius=0.07)
    add_text(s, 0.98, 1.65, 1.3, 0.5, "“", 52, "teal", True)
    add_text(s, 1.0, 2.1, 5.25, 1.5, "写下来省的时间，\n经常被重新花在审计、\n验证和修正提示上。", 27, "white", True, line_spacing=1.22)
    add_text(s, 1.0, 3.88, 5.25, 0.68, "DORA 2026 对 1,110 条 Google 工程师反馈的分析\n把评审与验证称为 AI 的“隐藏税”。", 12, "muted", line_spacing=1.25)
    add_text(s, 1.0, 4.62, 5.25, 0.24, "— DORA / Balancing AI tensions, 2026-03-10", 9.2, "teal_light")
    # right three actions
    actions = [
        ("1", "把确定性验证前移", "编译、类型、单测、静态分析、密钥在作者侧先跑；别把机器能判的丢给人。", "teal"),
        ("2", "让 AI 在作者侧先处理", "自审、生成候选测试、解释风险、定位缺口；到人面前的是更小、更有证据的变更。", "blue"),
        ("3", "控制进入评审的批量", "小批量、原子化提交、变更大小提示、评审 WIP 上限；生成越快越要限流。", "orange"),
    ]
    y = 1.42
    for num, title, sub, col in actions:
        badge(s, 6.98, y + 0.02, 0.42, num, fill=col, size=12)
        add_text(s, 7.6, y - 0.04, 5.0, 0.32, title, 17, "navy", True)
        add_text(s, 7.6, y + 0.36, 5.02, 0.6, sub, 11.8, "text", line_spacing=1.22)
        y += 1.2
    add_text(s, 6.98, 5.16, 5.45, 0.48, "不是再加一个 AI 评审机器人；是让验证更早、更自动、更有证据。", 12.3, "teal_dark", True)
    # study strip
    shape(s, 0.65, 5.56, 12.03, 0.88, fill="teal_light", line=None, radius=0.08)
    add_text(s, 0.93, 5.67, 11.5, 0.6,
             "Level Up! 2026（24 次访谈 + 2,590 份问卷）：AI 辅助写作因作者把关不足、PR 更大更多而加重评审者负担；使用 AI 评审与跟上 PR 数量并不相关。",
             12.8, "teal_dark", True, line_spacing=1.2)
    add_footer(s, n, "来源：DORA, Balancing AI tensions（2026-03-10）；Newman et al., Level Up!, arXiv:2611.18939（2026-11-13）。")
    add_notes(s, "这页是整个方案的逻辑支点：AI 让写作变快，但验证是另一个认知任务，而且会被转移给评审者。Level Up 的发现很关键：使用 AI 评审并不自动解决跟不上 PR 数量的问题。所以要把验证前移到作者侧、让 AI 先做预处理，并用小批量减少评审队列压力。")


# ------------------------------------------------------------------ placeholder for remaining slides
def build():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    slide_cover(prs)
    slide_exec(prs, 2)
    slide_why(prs, 3)
    slide_evidence(prs, 4)
    slide_bottleneck(prs, 5)
    if "slides_rest" in globals():
        slides_rest(prs)
    prs.core_properties.title = "AI 提效，质量保底：团队统一门禁 2027 BP 领导汇报"
    prs.core_properties.author = "AI 质量保障调研"
    prs.core_properties.subject = "AI 软件质量保障、统一门禁、2027 BP"
    prs.core_properties.keywords = "AI, 质量门禁, 统一门禁, 2027 BP"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT)
    print("saved", OUT, OUT.stat().st_size)


if __name__ == "__main__":
    build()
