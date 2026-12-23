# -*- coding: utf-8 -*-
"""Build the editable Q-Gate implementation workbook."""
from __future__ import annotations

import sys
import math
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.cell_range import MultiCellRange
from openpyxl.formatting.rule import FormulaRule, CellIsRule
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties
from openpyxl.chart import BarChart, Reference

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from sources import SOURCES  # noqa: E402

OUT = ROOT / "交付物" / "03_团队统一门禁_落地工具包.xlsx"
FONT = "Microsoft YaHei"
NAVY = "102A43"
TEAL = "0B8F8C"
BLUE = "2D5F8A"
ORANGE = "D9791A"
RED = "B84A42"
GREEN = "2F7D5A"
BODY = "1D2B38"
GREY = "627D98"
ALT = "F3F7FA"
WHITE = "FFFFFF"
INPUT_FILL = "FFF2CC"
AUTO_FILL = "E8F3ED"
NOTE_FILL = "E8F5F4"
BORDER = "D6E0E8"
SAMPLE_FILL = "F2F2F2"

thin = Side(style="thin", color=BORDER)
BORDER_ALL = Border(left=thin, right=thin, top=thin, bottom=thin)


def fill(hex_color):
    return PatternFill("solid", start_color=hex_color, end_color=hex_color)


def title_block(ws, title, subtitle, ncols):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
    c = ws.cell(1, 1, title)
    c.fill = fill(NAVY); c.font = Font(name=FONT, size=18, bold=True, color=WHITE)
    c.alignment = Alignment(vertical="center", horizontal="left")
    ws.row_dimensions[1].height = 38
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncols)
    c = ws.cell(2, 1, subtitle)
    c.fill = fill("EDF3F6"); c.font = Font(name=FONT, size=10, color=GREY)
    c.alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[2].height = 30


def section(ws, row, text, ncols, color=TEAL, fill_hex=None, size=11.5):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
    c = ws.cell(row, 1, text)
    c.fill = fill(fill_hex or "E2F4F2")
    c.font = Font(name=FONT, size=size, bold=True, color=color)
    c.alignment = Alignment(vertical="center")
    ws.row_dimensions[row].height = 25


def header_row(ws, row, headers, widths=None, height=34, color=NAVY, text_color=WHITE, size=10):
    for ci, h in enumerate(headers, 1):
        c = ws.cell(row, ci, h)
        c.fill = fill(color)
        c.font = Font(name=FONT, size=size, bold=True, color=text_color)
        c.alignment = Alignment(vertical="center", wrap_text=True)
        c.border = BORDER_ALL
    ws.row_dimensions[row].height = height
    if widths:
        for ci, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(ci)].width = w


def write_row(ws, row, values, widths=None, bold_first=False, fill_hex=None, num_formats=None,
              fonts=None, height=None, align="left", border=True):
    for ci, v in enumerate(values, 1):
        c = ws.cell(row, ci, v)
        c.font = fonts[ci - 1] if fonts else Font(name=FONT, size=10, bold=(bold_first and ci == 1), color=BODY)
        c.alignment = Alignment(vertical="top", wrap_text=True, horizontal=align)
        if fill_hex:
            c.fill = fill(fill_hex)
        if border:
            c.border = BORDER_ALL
        if num_formats and ci - 1 < len(num_formats) and num_formats[ci - 1]:
            c.number_format = num_formats[ci - 1]
        if widths:
            ws.column_dimensions[get_column_letter(ci)].width = widths[ci]
    if height:
        ws.row_dimensions[row].height = height


def merge_note(ws, row, text, ncols, height=30, fill_hex=NOTE_FILL, font_color=BODY, size=9.5, bold=False):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
    c = ws.cell(row, 1, text)
    c.fill = fill(fill_hex)
    c.font = Font(name=FONT, size=size, color=font_color, bold=bold)
    c.alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = height


def add_validation(ws, formula, ranges, prompt=None, allow_blank=True):
    if isinstance(ranges, str):
        ranges = [ranges]
    dv = DataValidation(type="list", formula1=formula, allow_blank=allow_blank)
    dv.error = "请从下拉列表中选择"
    dv.errorTitle = "输入无效"
    if prompt:
        dv.prompt = prompt
        dv.promptTitle = "提示"
    dv.sqref = MultiCellRange(" ".join(ranges))
    ws.add_data_validation(dv)


def setup_sheet(ws, tab_color):
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = tab_color
    ws.freeze_panes = "A4"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.print_options.horizontalCentered = True
    ws.page_margins.left = ws.page_margins.right = 0.25
    ws.page_margins.top = ws.page_margins.bottom = 0.4


def autoheight(ws, min_row=3, max_height=170, line_pt=14.2, pad=6):
    """Increase (never decrease) row heights so wrapped table text is not clipped."""
    merged_spans = set()
    for rng in ws.merged_cells.ranges:
        if rng.max_col > rng.min_col:
            for rr in range(rng.min_row, rng.max_row + 1):
                for cc in range(rng.min_col, rng.max_col + 1):
                    merged_spans.add((rr, cc))
    for r in range(min_row, ws.max_row + 1):
        need = 0
        for c in range(1, ws.max_column + 1):
            cell = ws.cell(r, c)
            v = cell.value
            if (r, c) in merged_spans:
                continue
            if not isinstance(v, str) or v.startswith("="):
                continue
            if not cell.alignment or not cell.alignment.wrap_text:
                continue
            colw = ws.column_dimensions[get_column_letter(c)].width or 10
            cap = max(4.0, colw * 1.15)
            lines = 0
            for part in v.split("\n"):
                units = sum(2 if ord(ch) > 127 else 1 for ch in part)
                lines += max(1, math.ceil(units / cap))
            need = max(need, lines * line_pt + pad)
        if need > 0:
            cur = ws.row_dimensions[r].height or 15
            if need > cur:
                ws.row_dimensions[r].height = min(max_height, need)


wb = Workbook()

# ============================================================== 00 使用说明
ws = wb.active
ws.title = "00_使用说明"
ws.sheet_view.showGridLines = False
ws.sheet_properties.tabColor = NAVY
ws.column_dimensions["A"].width = 4
ws.column_dimensions["B"].width = 28
ws.column_dimensions["C"].width = 98
ws.merge_cells("A1:C1")
ws["A1"] = "Q-Gate 团队统一门禁 · 落地工具包"
ws["A1"].fill = fill(NAVY); ws["A1"].font = Font(name=FONT, size=22, bold=True, color=WHITE)
ws["A1"].alignment = Alignment(vertical="center")
ws.row_dimensions[1].height = 52
ws.merge_cells("A2:C2")
ws["A2"] = "配套《AI 时代的软件质量保障与团队统一门禁》调研报告 ｜ 版本 V1.0 ｜ 2026 年 12 月 ｜ 公开资料检索截至 2026-12-23"
ws["A2"].fill = fill("EDF3F6"); ws["A2"].font = Font(name=FONT, size=10, color=GREY)
ws["A2"].alignment = Alignment(vertical="center", wrap_text=True)
ws.row_dimensions[2].height = 30

ws.merge_cells("A4:C4")
ws["A4"] = "使用说明"
ws["A4"].fill = fill("E2F4F2"); ws["A4"].font = Font(name=FONT, size=14, bold=True, color=TEAL)
ws.row_dimensions[4].height = 28

steps = [
    ("1", "先做盘点", "在“01_存量盘点”中登记全部规范、模板、Skills、规则与评测集。只填有证据的事实；没有证据就写“待验证”，不要填估计值。"),
    ("2", "定范围和风险", "与 Sponsor 确认试点团队与仓库，并在“02_风险分级与门禁”中完成 R0/R1/R2 标注；先从不含敏感数据的 1—2 个仓库起步。"),
    ("3", "选初始门禁", "从基线包中选构建、测试、密钥、SAST/SCA、许可证、必需评审等确定性检查；每条规则必须指定 Owner 与系统承载方式。"),
    ("4", "先评测，再阻断", "用“03_评测集规划”建立私有评测 v0；代码评审/测试生成先影子运行，达到门槛后仅对新增/修改代码阻断；不达标就一直告警。"),
    ("5", "按季度推进", "用“05_2027路线图”跟踪交付物与退出标准，用“08_90天行动清单”启动落地；Q2 末用真实数据复盘，不先承诺 ROI 或提效百分比。"),
    ("6", "统一口径并复盘", "用“04_指标字典”统一 DORA、执行率、误报、豁免、绕过等口径；用“06_投入测算”填财务数据与询价；用“07_来源索引”追溯公开证据。"),
]
r = 6
for num, name, desc in steps:
    ws.cell(r, 1, num).fill = fill(TEAL); ws.cell(r, 1).font = Font(name=FONT, size=13, bold=True, color=WHITE)
    ws.cell(r, 1).alignment = Alignment(horizontal="center", vertical="center")
    ws.cell(r, 2, name).font = Font(name=FONT, size=11, bold=True, color=NAVY)
    ws.cell(r, 2).alignment = Alignment(vertical="center", wrap_text=True)
    ws.cell(r, 3, desc).font = Font(name=FONT, size=10.2, color=BODY)
    ws.cell(r, 3).alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[r].height = 40
    r += 1

r = 14
ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
ws.cell(r, 1, "颜色与填写约定").fill = fill("E2F4F2"); ws.cell(r, 1).font = Font(name=FONT, size=12, bold=True, color=TEAL)
r += 1
for col, label, desc in [
    (INPUT_FILL, "黄色单元格：待填 / 可编辑输入", "本团队数据、责任人、日期、价格、人日等；不要改动已给的建议范围而不记录理由。"),
    (AUTO_FILL, "绿色单元格：自动计算", "公式结果，一般不要覆盖；确有调整请复制表另存版本。"),
    (SAMPLE_FILL, "灰色：示例 / 待验证", "示例仅说明如何填，不是现状结论；完成后请用“已确认”或“验证中”状态区分。"),
]:
    ws.cell(r, 1).fill = fill(col); ws.cell(r, 1).border = BORDER_ALL
    ws.cell(r, 2, label).font = Font(name=FONT, size=10.5, bold=True, color=NAVY)
    ws.cell(r, 3, desc).font = Font(name=FONT, size=10, color=BODY); ws.cell(r, 3).alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[r].height = 32
    r += 1

r += 1
ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
ws.cell(r, 1, "工作簿导航").fill = fill("E2F4F2"); ws.cell(r, 1).font = Font(name=FONT, size=12, bold=True, color=TEAL)
r += 1
header_row(ws, r, ["", "工作表", "用途 / 何时用"], widths=[4, 28, 98], height=26)
r += 1
for name, desc in [
    ("01_存量盘点", "回答“有哪些、谁在用、覆盖哪些环节、实际效果如何”。Q1 第一张要填的表。"),
    ("02_风险分级与门禁", "定义 R0/R1/R2 与 G0—G5、G-AI 的初始门禁；明确机器阻断、人工裁决与责任。"),
    ("03_评测集规划", "规划私测覆盖与晋级门槛；逐条用例登记在下一张表 03b。"),
    ("03b_评测用例登记", "一条用例一行：真实历史、事故、注入缺陷、干净对照；双标/仲裁/留出集都在这里记录。"),
    ("04_指标字典", "统一五组指标口径、数据源、频次与反作弊规则；避免执行率/拦截率/误报率各说各话。"),
    ("05_2027路线图", "四季度工作流、交付物与 Go/No-Go 退出标准；状态与预计人日可随季度更新。"),
    ("06_投入测算", "按角色 FTE、成本项、收益项做内部 BP 测算；所有价格均为待填，不预置厂商报价。"),
    ("07_来源索引", "54 项公开来源的标题、机构、日期、URL、用途、证据边界与访问日期。完整可追溯。"),
    ("08_90天行动清单", "从批准到首个试点的 30/60/90 天任务清单；可直接拆到周会与责任人。"),
]:
    ws.cell(r, 2, name).font = Font(name=FONT, size=10.5, bold=True, color=TEAL)
    ws.cell(r, 2).hyperlink = f"#'{name}'!A1"
    ws.cell(r, 2).style = "Hyperlink"
    ws.cell(r, 3, desc).font = Font(name=FONT, size=10, color=BODY); ws.cell(r, 3).alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[r].height = 30
    r += 1

r += 1
merge_note(ws, r, "边界说明：本工作簿中的现状只引用需求说明。workspace 中未随附 dedataproject 仓库、Skills 文件、使用日志与质量数据；四类资产的名称来自需求说明，版本、人数、使用证据与效果列均为待盘点，不代表已验证结论。公开研究的引用与局限见“07_来源索引”。", 3, height=58, fill_hex="FFF2E2", size=10)
ws.freeze_panes = "A4"

# ============================================================== 01 存量盘点
ws = wb.create_sheet("01_存量盘点")
setup_sheet(ws, TEAL)
headers = ["资产编号", "资产名称", "类型", "所属项目 / 路径", "当前版本 / 日期", "Owner", "备份 Owner",
           "主要使用团队 / 人群", "实际使用者（人数，待验证）", "主要宿主 / 载体", "已入 Git / 制品库", "覆盖阶段",
           "月使用次数（口径）", "使用证据（日志/PR/访谈）", "质量证据（评测/缺陷/误报/事故）", "已知问题 / 风险",
           "建议处置（保留/重构/合并/停用）", "目标状态", "盘点状态", "下一步 / 负责人", "截止日期", "备注"]
widths = [12, 24, 14, 24, 17, 14, 14, 22, 15, 24, 14, 16, 16, 30, 30, 30, 22, 12, 13, 28, 12, 26]
ncols = len(headers)
title_block(ws, "01｜存量盘点：到底有哪些规范与 Skills？", "目的：形成一份可查询、带 Owner、版本与证据的资产账本。已预置需求说明提到的四类资产，名称是事实，其余列为待盘点。", ncols)
ws.merge_cells(start_row=4, start_column=1, end_row=4, end_column=7)
ws.cell(4, 1, "盘点概览").fill = fill("E2F4F2"); ws.cell(4, 1).font = Font(name=FONT, size=12, bold=True, color=TEAL)
ws.cell(5, 1, "已登记资产数"); ws.cell(5, 2, "=COUNTA(A12:A200)")
ws.cell(5, 4, "状态=已确认"); ws.cell(5, 5, '=COUNTIF(S12:S200,"已确认")')
ws.cell(5, 7, "状态=验证中"); ws.cell(5, 8, '=COUNTIF(S12:S200,"验证中")')
for cell in ["A5", "D5", "G5"]:
    ws[cell].font = Font(name=FONT, size=10, bold=True, color=NAVY)
for cell in ["B5", "E5", "H5"]:
    ws[cell].fill = fill(AUTO_FILL); ws[cell].font = Font(name=FONT, size=12, bold=True, color=GREEN); ws[cell].border = BORDER_ALL
merge_note(ws, 7, "填写纪律：①“已确认”必须有 Owner、版本与至少一种使用证据；②没有日志/访谈就写“待验证”，不要估数字；③质量证据不是“感觉好用”，而是评测结果、缺陷/误报记录、事故或回放；④资产路径可按现有仓库调整，但禁止填个人电脑上的绝对路径。", ncols, height=46)
header_row(ws, 11, headers, widths=widths, height=46)
pre = [
    ["DA-001", "dedataproject", "规范", "待填（仓库/路径）", "待填（版本/日期）", "待填", "待填", "待确认", "", "待确认（个人电脑/仓库）", "待盘点", "需求文档、设计、测试、交付等", "", "", "", "", "可作为统一质量契约；补 Schema/链接/必备字段校验", "L2→L3", "待盘点", "明确 Owner 与版本；确认使用证据与仓库位置", "", "需求说明明确已开发"],
    ["SK-001", "代码评审 Skill", "Skill", "待填（仓库/路径）", "待填（版本/日期）", "待填", "待填", "待确认", "", "待确认（个人电脑/编码 Agent）", "待盘点", "G1/G2 作者侧、评审", "", "", "", "版本可能分散；是否泄露敏感代码待评估", "统一 rubric + 打包注册；先评论不上报批准", "L2→L3", "待盘点", "收集使用样例与误报；建初始评测集", "", "需求说明明确已沉淀"],
    ["SK-002", "测试生成 Skill", "Skill", "待填（仓库/路径）", "待填（版本/日期）", "待填", "待填", "待确认", "", "待确认（个人电脑/编码 Agent）", "待盘点", "G1/G2 测试", "", "", "", "需验证生成测试是否能抓缺陷、是否稳定、是否只刷覆盖率", "以缺陷检出/变异杀伤为目标；仅保留稳定有效测试", "L2→L3", "待盘点", "选历史缺陷样本测试；评估编译/稳定性/变异杀伤", "", "需求说明明确已沉淀"],
    ["SK-003", "规范检查 Skill", "Skill", "待填（仓库/路径）", "待填（版本/日期）", "待填", "待填", "待确认", "", "待确认（个人电脑/编码 Agent）", "待盘点", "G0/G1/G2 规范", "", "", "", "哪些能转确定性 lint/policy 待梳理；避免长篇建议", "能规则化的转 lint/policy；专家判断留人工", "L1→L2", "待盘点", "梳理规则清单；去重、给样例、分级", "", "需求说明明确有规范检查"],
]
for i, row in enumerate(pre, 12):
    write_row(ws, i, row, bold_first=True, fill_hex=SAMPLE_FILL, height=56, fonts=[Font(name=FONT, size=9.5, bold=(j == 0), color=BODY) for j in range(ncols)])
# blank editable rows
for rr in range(16, 81):
    for cc in range(1, ncols + 1):
        c = ws.cell(rr, cc)
        c.border = BORDER_ALL
        c.font = Font(name=FONT, size=9.5, color=BODY)
        c.alignment = Alignment(vertical="top", wrap_text=True)
    ws.row_dimensions[rr].height = 24
# status/input fills
for rr in range(16, 201):
    for cc in [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22]:
        ws.cell(rr, cc).fill = fill(INPUT_FILL)
    for cc in range(1, ncols + 1):
        ws.cell(rr, cc).border = BORDER_ALL
add_validation(ws, '"规范,模板,Skill,规则,评测集,脚本,其他"', "C12:C200")
add_validation(ws, '"是,否,部分,待盘点"', "K12:K200")
add_validation(ws, '"L0-L1,L2,L3,L4"', "R12:R200")
add_validation(ws, '"待盘点,验证中,已确认,搁置"', "S12:S200")
ws.conditional_formatting.add("S12:S200", FormulaRule(formula=['$S12="待盘点"'], fill=fill("FFF2E2")))
ws.conditional_formatting.add("S12:S200", FormulaRule(formula=['$S12="已确认"'], fill=fill("E8F3ED")))
ws.auto_filter.ref = "A11:V200"
ws.freeze_panes = "D12"
ws.page_setup.orientation = "landscape"

# ============================================================== 02 风险分级与门禁
ws = wb.create_sheet("02_风险分级与门禁")
setup_sheet(ws, BLUE)
title_block(ws, "02｜风险分级与门禁矩阵：哪些自动拦，哪些必须人判？",
            "先用风险分级决定“严到哪里”，再用门禁矩阵明确证据与责任。R0/R1/R2 的示例划分和初始判决需要在 Q1 与 Sponsor 确认。", 11)
section(ws, 4, "A. 风险分级（示例判据，Q1 盘点后确认）", 11)
hdr = ["等级", "判定示例", "评审与证据", "发布与运行", "例外批准"]
header_row(ws, 5, hdr, widths=[14, 44, 50, 46, 26], height=32)
tiers = [
    ["R0 关键", "身份认证/授权、资金/交易、核心生产链路、敏感个人信息、密钥与签名、面向公众且可调用工具的 AI/Agent、受监管功能", "至少 2 名独立评审人，其中 1 名领域或安全负责人；威胁建模/数据影响评估；自动化基线全开；关键模块变异测试或等价强度验证；Agent 产出的变更须人工确认", "预发验证、灰度/金丝雀、可观测性、明确回滚；禁止无人工审批直上生产；AI 不得作为唯一批准人", "仓库 Owner + 安全/质量负责人；限时、补偿措施明确"],
    ["R1 标准生产", "一般业务服务、内部生产工具、面向用户的非关键功能", "至少 1 名代码 Owner 批准；构建/测试/SAST/SCA/密钥/许可证基线通过；新增代码差异覆盖率从试点基线起步", "常规自动化发布；有基本健康检查与回滚路径", "团队技术负责人；限时并登记"],
    ["R2 低风险", "文档、演示/原型、无生产数据的实验、内部脚本", "快速 lint/测试与密钥扫描；不强制全套安全/发布仪式；不得使用真实敏感数据或生产凭据", "可自动合并/简单部署；不得接入生产数据或生产凭据", "团队 Owner 备案即可；留痕"],
]
for i, row in enumerate(tiers, 6):
    write_row(ws, i, row, bold_first=True, height=67)
    ws.cell(i, 1).font = Font(name=FONT, size=11, bold=True, color={"R0 关键": RED, "R1 标准生产": BLUE, "R2 低风险": GREY}[row[0]])

section(ws, 10, "B. 团队门禁矩阵（建议初版；从 G2 服务端必需检查开始）", 11)
hdr2 = ["门", "阶段", "默认放什么 / 关键证据", "适用风险等级", "触发方式", "初始判决", "人工责任", "规则 Owner（待填）", "系统 / 工具（待填）", "启用计划（建议）", "备注 / 禁区"]
header_row(ws, 11, hdr2, widths=[14, 26, 43, 30, 24, 22, 26, 16, 22, 24, 30], height=38)
gates = [
    ["G0", "需求与设计", "dedataproject 文档结构/链接/Schema、验收标准、风险等级、R0 威胁建模、数据与 AI 影响评估", "R0/R1 必填；R2 轻量", "人工评审 + 文档校验", "R0/R1 强制字段缺失禁止进入开发；其他以清单辅助", "产品负责人 + 技术负责人（R0 安全/合规参与）", "待填", "文档 Schema 校验器 / 现有文档库", "Q1—Q2 人工 checklist + lint；先不改历史文档", "不按文档字数/页数；防止为过门禁写空文档"],
    ["G1", "作者侧（IDE/Agent/pre-commit）", "格式化、lint、类型、快测、密钥、依赖存在性、自审清单、测试生成、AI 代码评审", "R0/R1/R2（按语言）", "本地 hook / Agent / IDE", "建议与快速修复，不构成放行依据", "作者本人", "待填", "待选：统一 CLI / Agent 适配", "Q1 试点快速反馈；与 CI 同源规则", "本地可跳过，不是控制边界；不与 CI 结果互相替代"],
    ["G2", "PR/MR 评审", "构建、单测、新增/修改代码覆盖率、SAST、SCA/许可证、密钥、必需评审人、PR 描述与测试证据、变更大小提示；AI 评审辅助", "R0 加严；R1 基线；R2 简化", "PR/MR 必需检查（服务端）", "确定性失败阻断；AI 发现默认评论；必需批准绑定最终提交", "代码 Owner / 领域评审人；R0 指定安全负责人", "待填", "SCM 规则集 + CI 必需检查 + 扫描器", "Q1 试点 ≥3 项；Q2 ≥50% 生产仓库；Q3 全部 R0/R1", "不对存量债务一次性全红；新提交后旧批准失效；限制普通权限绕过"],
    ["G3", "合并 / 集成", "最新基线构建、契约/集成/回归/E2E、数据迁移检查、脆弱测试治理、合并队列", "R0/R1 必做；R2 按需", "合并队列 / 主干 CI", "必需集成检查失败不合并；高风险迁移须人工确认", "平台/测试负责人 + 服务 Owner", "待填", "CI / 合并队列 / 测试套件", "Q2 对试点 R0/R1；Q3 扩面", "脆弱测试隔离有 Owner、有期限；重试成功不算稳定"],
    ["G4", "发布门", "预发冒烟、制品 SBOM/来源证明/签名、发布说明、回滚方案、可观测性、R0 安全/性能测试、金丝雀计划", "按等级配置（SLSA 渐进）", "CD 流水线 / 发布审批", "必备发布证据缺失或冒烟失败阻断；R0 必须具名批准", "发布负责人 / 技术负责人 / 安全（R0）", "待填", "CD 流水线 / 制品库 / 监控", "Q3 优先 R0 证据；Q4 常规化", "制品签名不等于代码质量；不冒称 SLSA 认证"],
    ["G5", "运行与反馈", "金丝雀指标、SLO/错误预算、错误率/延迟/崩溃、合成监控、自动回滚、事故复盘回灌", "R0/R1 先接关键业务指标", "运行时监控自动化", "阈值触发自动暂停/回滚；复盘触发规则与评测更新", "服务 Owner / on-call；质量/安全参与复盘", "待填", "APM / 日志 / 告警 / 发布系统", "Q1 基线；Q3—Q4 先接 R0", "缺乏流量/指标基线时转人工，不做硬判"],
    ["G-AI", "AI 产品/Agent 横向专项", "模型/提示词/检索/工具版本、评测集结果、红队、安全与越权、成本延迟、上线后漂移与人工抽检", "所有含 AI 功能的交付物（按风险分级）", "AI 产品 CI / 发布评审 / 线上监控", "重大版本变更必须回归评测；高风险由具名的人批准；不达门槛不得全量", "AI 产品 Owner + 算法负责人 + 业务 Owner", "待填", "评测/红队框架（与 Agent 评测方向共用）", "与 Agent 评测方向共框架；本方向 Q4 前先做方法准备", "代码通过 ≠ 输出正确；不要用覆盖率替代评测"],
]
for i, row in enumerate(gates, 12):
    write_row(ws, i, row, bold_first=True, height=78)
    ws.cell(i, 1).font = Font(name=FONT, size=10.2, bold=True, color=TEAL)

section(ws, 20, "C. 判决状态与例外的统一定义", 11)
header_row(ws, 21, ["状态 / 对象", "含义", "允许动作 / 必须记录", "", "", "", "", "", "", "", ""], height=28)
states = [
    ["PASS", "必需证据均满足", "自动放行；记录 run_id、规则版本与证据 URI"],
    ["WARN", "有建议或非阻断问题", "不阻止合并；开发者可标记有用/误报；进入周度噪音治理"],
    ["BLOCK", "必须满足的政策未满足", "禁止正常合并；给修复路径、申诉窗口与责任人"],
    ["EXEMPTED", "经授权的限时风险接受", "记录审批人、范围、理由、补偿控制、到期日；到期自动恢复阻断"],
    ["ERROR", "门禁系统错误（超时/故障）", "不静默当通过；关键检查失败关闭或重试并人工升级；记录事故 ID"],
    ["无记录绕过", "未通过必需检查或正式流程而合入", "目标为 0；包括管理员绕过、跳过检查、过期豁免继续用；每月审计"],
]
r = 22
for row in states:
    write_row(ws, r, row + [""] * 8, bold_first=True, height=30)
    r += 1
merge_note(ws, r + 1, "豁免最小字段：waiver_id、适用范围、规则ID/版本、理由、补偿控制、申请人、批准人、生效/到期时间、工单、复审记录。建议默认最长 90 天；同一规则对同一范围连续续期须触发规则复审。", 11, height=36)

# ============================================================== 03 评测集规划
ws = wb.create_sheet("03_评测集规划")
setup_sheet(ws, ORANGE)
title_block(ws, "03｜私有评测集规划：先评裁判，再上阻断",
            "首版建议 150—300 例；先覆盖高频高损；每个拟阻断类别至少 50 个已确认正例 + 200 个干净/无该类缺陷对照；留出集不参与调参，季度更新。", 8)
ws.cell(3, 1, "已登记用例数").font = Font(name=FONT, size=10, bold=True, color=NAVY)
ws.cell(3, 2, "=COUNTA('03b_评测用例登记'!A5:A124)").fill = fill(AUTO_FILL)
ws.cell(3, 2).font = Font(name=FONT, size=12, bold=True, color=GREEN); ws.cell(3, 2).border = BORDER_ALL
ws.cell(3, 4, "锁定留出用例数").font = Font(name=FONT, size=10, bold=True, color=NAVY)
ws.cell(3, 5, '=COUNTIF(\'03b_评测用例登记\'!P5:P124,"是")').fill = fill(AUTO_FILL)
ws.cell(3, 5).font = Font(name=FONT, size=12, bold=True, color=GREEN); ws.cell(3, 5).border = BORDER_ALL
merge_note(ws, 4, "使用顺序：①定类别与配额 → ②收集真实 PR/事故/注入缺陷/干净难负例 → ③写标注手册、双标与仲裁 → ④在调参/标定集上调试 → ⑤锁定留出集做 Go/No-Go 判断。阈值是内部建议初值（见下表），不是行业统一标准；样本不足时保持告警。", 8, height=44)
section(ws, 6, "A. 覆盖配额（9 类起步；可按实际情况调整）", 8)
header_row(ws, 7, ["类别", "代码评审要考什么", "测试生成要考什么", "文档 / 规范检查", "建议起点数量", "已登记数量（公式）", "目标负责人（待填）", "备注"], widths=[21, 34, 30, 30, 42, 14, 18, 28], height=36)
cats = [
    ("正确性与边界", "空值、边界、逻辑反例、错误异常处理", "边界、无效输入、状态转换、回归", "验收标准不完整/不可测", 30),
    ("身份、权限与隐私", "访问控制缺失、越权、敏感信息进日志/提示词", "权限矩阵、拒绝路径、脱敏", "数据分类/隐私说明缺失", 25),
    ("注入与输入安全", "SQL/命令/模板注入、SSRF、不安全反序列化", "恶意输入、编码绕过、错误回显", "安全要求未映射到测试", 20),
    ("数据完整性与迁移", "事务边界、幂等、回滚、迁移丢数据", "幂等重试、部分失败、旧数据兼容", "数据字典/迁移方案缺失", 20),
    ("并发与可靠性", "竞态、死锁、资源泄漏、超时/重试风暴", "并发、超时、补偿路径", "SLO/降级方案缺失", 20),
    ("接口与兼容性", "破坏性 API 变更、序列化不兼容、契约漂移", "契约、版本兼容、灰度回滚", "需求—设计—测试不一致", 15),
    ("测试自身质量", "缺断言、只测 happy path、伪造的‘通过’", "能否杀变异体/抓注入缺陷、是否脆弱", "测试计划空洞或与需求脱节", 25),
    ("供应链与运行", "幻觉包、危险构建脚本、许可证、过宽凭据", "依赖缺失/降级、配置错误、可观测性", "发布/回滚/运维文档缺失", 15),
    ("规范与可维护性", "重复代码、隐藏副作用、过度工程、命名与风格", "测试可读性、维护成本、重复度", "链接失效、模板字段缺失、过期说明", 15),
]
r = 8
for name, review, test, doc, count in cats:
    write_row(ws, r, [name, review, test, doc, count, f'=COUNTIF(\'03b_评测用例登记\'!$B$5:$B$124,A{r})', "", ""], bold_first=True, height=43)
    ws.cell(r, 5).fill = fill(INPUT_FILL)
    ws.cell(r, 6).fill = fill(AUTO_FILL)
    r += 1
ws.cell(17, 1, "合计").font = Font(name=FONT, size=10.5, bold=True, color=NAVY)
ws.cell(17, 5, "=SUM(E8:E16)").fill = fill(AUTO_FILL)
ws.cell(17, 6, "=SUM(F8:F16)").fill = fill(AUTO_FILL)
for cc in range(1, 9):
    ws.cell(17, cc).border = BORDER_ALL

section(ws, 19, "B. 评测对象与建议门槛（内部初值，不是行业标准）", 8)
header_row(ws, 20, ["评测对象", "指标", "建议/告警阶段门槛", "窄范围阻断门槛", "样本与口径", "", "", ""], height=33)
metrics = [
    ["代码评审/规范建议", "总体一致率（对仲裁后人工）", "≥80%", "≥90%", "独立、平衡的验证/留出集；总体一致不等于正确率"],
    ["代码评审/规范建议", "Cohen’s κ（校正随机一致）", "≥0.60", "≥0.70", "同时报告 95% 置信区间与混淆矩阵"],
    ["代码评审/规范建议", "严重缺陷召回（Critical/High）", "≥90%", "≥95%", "优先看严重类召回，不被低价值问题平均"],
    ["代码评审/规范建议", "阻断精确率", "—", "≥95%", "100 次阻断中最多约 5 次误伤；确认误阻断持续 >5% 自动降级"],
    ["代码评审/规范建议", "类别召回 / 样本量", "—", "≥90%；每类≥50正例+200对照", "点估计达标且样本/置信区间足够；稀有高危可用全部可得正例+100%人工复核，不冒称高召回"],
    ["测试生成", "编译/运行与稳定性", "必须通过", "必须通过", "在隔离环境重复运行稳定；不得访问未授权资源；不修改生产代码迎合测试"],
    ["测试生成", "缺陷检出 / 变异杀伤", "不低于人工基线", "不低于人工基线，关键模块有增量", "内部注入缺陷或变异测试；覆盖率为辅助证据；不看生成用例数量"],
    ["LLM Judge", "偏差与漂移校准", "仅低风险分流/建议", "高风险不得单独使用", "长度匹配、顺序交换、模型盲化；每次换模型/Prompt/规则后重测；季度人工重标"],
]
r = 21
for row in metrics:
    write_row(ws, r, row + [""] * 4, height=48, bold_first=False)
    ws.cell(r, 1).font = Font(name=FONT, size=9.5, bold=True, color=TEAL)
    r += 1

ws_case = wb.create_sheet("03b_评测用例登记")
setup_sheet(ws_case, ORANGE)
title_block(ws_case, "03b｜评测用例登记：一条用例一行",
            "配套“03_评测集规划”使用。建议先做 150—300 例；每个拟阻断类别至少 ≥50 个正例 + 200 个对照。留出集不参与调参。", 18)
merge_note(ws_case, 3, "填写示例：真实历史 PR 标注“来源=真实历史”，填修订前后版本与证据链接；事故用“事故复盘”；主动构造用“受控注入”；无缺陷相似变更填“干净对照”。同一缺陷类型尽量同时有正例与难负例。禁止记录明文密钥/个人敏感信息。", 18, height=38, fill_hex="FFF2E2")
case_headers = ["用例ID", "类别", "来源类型", "仓库/项目", "语言/框架", "风险等级", "变更/PR链接或版本", "案例描述", "期望结论（通过/告警/阻断）", "真实缺陷/严重级", "缺陷类别/CWE", "标注人1/结论/日期", "标注人2/结论/日期", "仲裁结论（通过/告警/阻断）", "阻断正例？（是/否）", "锁定留出？（是/否）", "数据版本", "备注"]
header_row(ws_case, 4, case_headers, widths=[12, 18, 16, 16, 13, 10, 24, 38, 18, 20, 18, 22, 22, 20, 14, 14, 13, 26], height=56, size=9.3)
for rr in range(5, 125):
    for cc in range(1, 19):
        c = ws_case.cell(rr, cc)
        c.border = BORDER_ALL
        c.font = Font(name=FONT, size=9.5, color=BODY)
        c.alignment = Alignment(vertical="top", wrap_text=True)
        if cc in (2, 3, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18):
            c.fill = fill(INPUT_FILL)
    ws_case.row_dimensions[rr].height = 26
add_validation(ws_case, '"正确性与边界,身份、权限与隐私,注入与输入安全,数据完整性与迁移,并发与可靠性,接口与兼容性,测试自身质量,供应链与运行,规范与可维护性"', "B5:B124")
add_validation(ws_case, '"真实历史,事故复盘,受控注入,干净对照,文档边界,外部基准"', "C5:C124")
add_validation(ws_case, '"R0,R1,R2"', "F5:F124")
add_validation(ws_case, '"通过,告警,阻断"', "I5:I124")
add_validation(ws_case, '"Critical,High,Medium,Low,Info,无"', "J5:J124")
add_validation(ws_case, '"通过,告警,阻断,待仲裁"', "L5:L124")
add_validation(ws_case, '"通过,告警,阻断,待仲裁"', "M5:M124")
add_validation(ws_case, '"通过,告警,阻断"', "N5:N124")
add_validation(ws_case, '"是,否"', "O5:P124")
ws_case.auto_filter.ref = "A4:R124"
ws_case.freeze_panes = "H5"

# ============================================================== 04 指标字典
ws = wb.create_sheet("04_指标字典")
setup_sheet(ws, GREEN)
title_block(ws, "04｜指标字典：统一口径，让数字能触发动作",
            "以 DORA 五项与严重缺陷逃逸看结果，以门禁有效性/覆盖执行看控制，以流程体验与 AI 专项看可持续性。指标用于改进团队系统，不用于个人排行。", 9)
merge_note(ws, 4, "统一原则：按应用/服务看；同时报 P50/P90 或中位数与分布；明确时间窗口与排除项（如用户取消、计划维护）；数据质量差时如实标注。任何指标若不能触发一个决策，就先不采集。", 9, height=36, fill_hex="FFF2E2")
header_row(ws, 5, ["组别", "指标ID", "指标", "口径 / 计算公式", "数据来源", "统计频次", "初始目标 / 阈值（待基线校准）", "解读与防作弊", "Owner（待填）"], widths=[14, 17, 25, 52, 28, 12, 32, 44, 16], height=40)
metrics = [
    ["A 交付结果", "DORA-CLT", "变更前置时间", "从变更首次提交到版本控制，至成功部署到生产的时间；报中位数与 P90", "SCM + CD + 发布记录", "周/月", "先建基线", "明确起点；不混入本地编码时间；不要用平均掩盖长尾", ""],
    ["A 交付结果", "DORA-DF", "部署频率", "单位时间内成功进入生产的部署次数；按应用统计", "CD / 发布记录", "周/月", "先建基线", "不拆空部署；频率是吞吐指标，不代表价值", ""],
    ["A 交付结果", "DORA-FDRT", "失败部署恢复时间", "从失败部署被确认到服务恢复（回滚完成或热修上线）的时间；报中位数", "事件时间线 / 发布记录", "月/季", "先建基线", "按恢复完成，不只按工单关闭；分清事故与计划维护", ""],
    ["A 交付结果", "DORA-CFR", "变更失败率", "需要立即干预的部署数 ÷ 总部署数；干预包括回滚、热修、关闭功能开关", "发布记录 + 事件分级", "月/季", "先建基线；H2 不高于 H1", "公布定义并抽样对账；不鼓励隐瞒回滚", ""],
    ["A 交付结果", "DORA-DRR", "部署返工率", "因生产事件而发生的非计划部署数 ÷ 总部署数", "发布记录 + 事件", "月/季", "先建基线；H2 不高于 H1", "捕捉不回滚但持续打补丁的隐藏返工", ""],
    ["A 交付结果", "OUT-ESC", "严重缺陷逃逸", "经确认在门禁通过后才首次在生产发现的严重缺陷数；可报告为每 100 次生产变更归一化", "缺陷跟踪 + 事故 + 发布记录", "月/季", "Q2 建基线；H2 相对 H1 挑战 -20%", "需缺陷/事故分级与首次发现阶段；抽样审计防漏报", ""],
    ["B 有效性", "GATE-PREC", "建议 / 阻断精确率", "经人工确认有效的问题数 ÷ 全部建议数；或应当拦截的阻断决定数 ÷ 全部阻断决定数", "评测集 + 申诉/复核 + 抽样审计", "月/季", "建议阶段看趋势；阻断精确率≥95%（拟议）", "分别统计建议误报与阻断误伤；低精确率规则退回告警", ""],
    ["B 有效性", "GATE-REC", "严重缺陷召回", "被规则发现的严重真实缺陷数 ÷ 该类全部已确认严重缺陷数（在标注评测/抽检集上）", "私测集、事故回灌、人工抽检", "季 / 规则变更时", "建议 ≥90%；阻断严重缺陷≥95%（拟议）", "分层按类别；不要用大量低价值问题平均召回；样本不足不宣称高召回", ""],
    ["B 有效性", "GATE-VOID", "漏放行 / 人工抽检", "随机抽取已放行变更，由独立评审确认本应被某规则发现却未被发现的问题数 ÷ 抽检数", "定期人工抽检样本", "季度", "先设抽检流程，不预设数值", "必须盲抽，不专挑可疑变更；结果反哺评测集", ""],
    ["B 有效性", "GATE-VALID", "有效拦截数", "经确认被门禁在合入前发现并按严重度加权的缺陷数", "门禁账本 + 缺陷/申诉确认", "月", "诊断用，不设越高越好目标", "与精确率/体验同看；防止为了拦截数加高噪规则", ""],
    ["C 覆盖执行", "COV-REPO", "应纳入仓库覆盖率", "完成风险分级并启用适用基线必需检查的生产仓库数 ÷ 应纳入生产仓库数", "仓库清单 + SCM 规则 API", "月", "Q2 ≥50%；Q3—Q4 100%", "分母要经各组确认；“配置了”不等于不可绕过", ""],
    ["C 覆盖执行", "EXEC-CHECK", "必需检查执行率", "合格合并中全部必需检查实际完成并得到判决的合并数 ÷ 合格合并数", "SCM + CI 账本", "周/月", "目标 ≥95%（最终求 100%，记录豁免）", "区分覆盖率与执行率；检查 infra 错误单列；无记录绕过目标 0", ""],
    ["C 覆盖执行", "EXEMPT-RATE", "豁免率 / 到期率", "使用正式豁免的合并数 ÷ 合格合并数；到期未续/主动关闭的豁免数 ÷ 全部豁免数", "豁免账本", "月", "透明、限时；100% 有 Owner/到期/补偿", "豁免不是失败；零豁免可能是偷偷绕过；连续续期触发复审", ""],
    ["C 覆盖执行", "BYPASS-RATE", "无记录绕过率", "未完成必需检查/未经正式豁免而合入的合并数 ÷ 全部合并数；含管理员绕过、跳过、过期豁免继续用", "SCM 审计日志 + 合并事件", "月", "0（任何事件均须调查）", "与管理员的正式例外区分；所有路径进同一账本；不公开个人排行", ""],
    ["D 流程体验", "FLOW-FB", "首次有意义反馈时延", "PR 打开到收到第一条可操作结果（明确通过/失败/需修复）的 P50、P95；分开记录平台故障", "CI + SCM 事件", "周", "内部 SLO 建议：G2 P95 ≤15 分钟；按团队基线调整", "快不等于跳过检查；与检查完整性同看", ""],
    ["D 流程体验", "FLOW-FLAKY", "脆弱测试率 / 管道中断率", "无代码变更下非确定性失败的必需测试运行 ÷ 必需测试运行；平台/工具错误未完成 ÷ 全部门禁运行", "测试结果 + CI 元数据", "周/月", "先建基线；隔离有 Owner、有期限", "重试只能识别，不把重试成功算稳定；看趋势而非归罪个人", ""],
    ["D 流程体验", "DEVX-SURVEY", "开发者体验调查", "季度匿名：有用性、可操作性、被误拦经历、感知耗时、信任、绕过意图；开放题", "问卷 + 访谈", "季度", "建议：≥60% 认可有帮助；被误拦比例下降", "不用于个人考核；按团队/规则下钻；差评是产品改进输入", ""],
    ["E AI 专项", "AI-EVAL", "AI 评测指标集", "精确率、严重缺陷召回、κ、误放行、弃权率、稳定性、P95 延迟、每条有效发现成本", "03_评测集规划 + 运行日志", "每次模型/规则变更 + 季度", "见 03 表：Advisory 80%/0.60/90%；Blocking 95%/90%/95%", "只在版本化评测集上比较；不把 token、建议数、生成测试数当质量", ""],
    ["E AI 专项", "AI-TEST", "测试生成效用", "变异杀伤率/注入缺陷检出相对人工基线增量；脆弱率；保留的有效断言；审查耗时", "变异工具、测试结果、评审反馈", "月/季", "不低于人工基线；关键模块有增量", "覆盖率为辅助；生成数量不等于质量；测试须能失败", ""],
    ["E AI 专项", "AI-COST", "每有效变更的 AI 成本", "(AI 工具/推理/人工审查增量成本) ÷ 成功合入的生产变更数；可另算每条被采纳有效发现成本", "账单、token/额度、审查工时", "月/季", "仅作运营诊断；先建基线", "来源标记不完整时不能当因果；不用 AI 使用量证明 ROI", ""],
]
r = 6
for row in metrics:
    write_row(ws, r, row, height=46, fonts=[Font(name=FONT, size=9.1, color=BODY, bold=(i == 1)) for i in range(9)])
    r += 1
ws.auto_filter.ref = f"A5:I{r-1}"
ws.freeze_panes = "D6"

# ============================================================== 05 2027路线图
ws = wb.create_sheet("05_2027路线图")
setup_sheet(ws, TEAL)
title_block(ws, "05｜2027 年路线图：每个季度以可验证的退出标准收口",
            "不以“宣讲完成/上线一个工具”收口；用可检查的交付物与 Go/No-Go 条件结束每个季度。季度末由 Sponsor 主持复盘。", 9)
header_row(ws, 4, ["季度", "参考时间", "工作流", "关键交付物 / 动作", "退出标准（Go/No-Go）", "主责角色", "支持角色", "预计人日（待填）", "状态"], widths=[8, 15, 17, 52, 52, 18, 22, 14, 13], height=38)
roadmap = [
    ["Q1", "1—3 月", "治理与资产", "成立 Sponsor / 产品负责人 / 质量委员会；盘点仓库、风险、规范、Skills、工具链；风险分级规则 v0；质量基线 v0", "资产台账经各组确认；风险分级与基线可发布；试点团队/仓库确定", "Q-Gate 产品负责人", "Sponsor、各组 Owner、安全", "", "未开始"],
    ["Q1", "1—3 月", "平台与 CI", "1—2 个试点仓库；至少 3 项确定性检查在服务端强制；证据账本 MVP；PR 评论回写", "必需检查生效且不可被普通权限绕过；结果与耗时能查到；无严重误拦风暴", "平台/CI 工程师", "试点团队、SCM/CI 管理员", "", "未开始"],
    ["Q1", "1—3 月", "评测与 AI", "评测集种子（真实 PR/缺陷/对照）；标注手册 v0；影子运行方案与工具选型", "首批 20—30 例可双标；标注一致性可接受；影子运行流程定义", "QA/评测工程师", "算法、领域专家、安全", "", "未开始"],
    ["Q1", "1—3 月", "价值与运营", "启动 DORA 五项、缺陷逃逸、PR 等待/失败数据采集；试点团队访谈", "指标口径 v0；可拉到至少一个团队的基线数据；访谈记录", "数据/度量接口人", "平台、QA、仓库 Owner", "", "未开始"],
    ["Q2", "4—6 月", "治理与资产", "质量仓库；Skill 清单/版本/发布；Owner/备份 Owner；规则管家工作坊；质量委员会月度例会", "试点范围资产 100% 有 Owner/版本/状态；发布流程可回退", "Q-Gate 产品负责人", "领域规则管家、各组", "", "未开始"],
    ["Q2", "4—6 月", "平台与 CI", "统一 CLI/CI 模板；证据账本 v1；看板 v1；扩展至 3—5 个团队 / ≥50% 应纳入生产仓库；例外与申诉流程", "≥50% 范围内仓库启用基线；阻断项都有 Owner 和申诉通道；P95 时延有数据", "平台/CI 工程师", "SCM/CI、各组、安全", "", "未开始"],
    ["Q2", "4—6 月", "评测与 AI", "私有评测集 v1（150—300 例）；双标仲裁与锁定留出；AI 评审/测试生成影子运行", "完成首轮双标/仲裁；影子结果报告；无达标证据不进入阻断", "QA/评测工程师", "算法、领域专家", "", "未开始"],
    ["Q2", "4—6 月", "价值与运营", "DORA / 缺陷 / 经验基线冻结；开发者体验调查 v1；Q2 末复盘与扩面决策", "形成基线报告；经验调查有结果；Sponsor 给出 Go/No-Go 与预算决定", "Q-Gate 产品负责人", "数据、QA、各组", "", "未开始"],
    ["Q3", "7—9 月", "治理与资产", "CODEOWNERS / 审批过期策略；规则晋级/降级记录；月度复审与豁免抽查", "全部 R0/R1 生产仓库覆盖；规则状态与证据可追溯；无长期高噪规则", "Q-Gate 产品负责人", "质量委员会、各组", "", "未开始"],
    ["Q3", "7—9 月", "平台与 CI", "R0/R1 全部强制；只对新增/修改代码启用质量预算；R0 加严（2 审/安全/发布证据）；关键模块变异测试试点", "必需检查执行率 ≥95%；无记录绕过趋近 0；R0 发布证据 100% 纳入", "平台/CI 工程师", "安全、QA、仓库 Owner", "", "未开始"],
    ["Q3", "7—9 月", "评测与 AI", "达标 AI 规则窄范围阻断；无达标则保持告警；模型/Prompt 变更重测", "至少 1 类 AI 规则过门槛并稳定运行（不强行凑数）；误报高自动降级", "QA/评测工程师", "算法、质量委员会", "", "未开始"],
    ["Q3", "7—9 月", "价值与运营", "周度噪音治理；月度委员会；薄弱团队结对/培训", "所有 SLO 内；开发者体验有改善证据；每季度问题都有关闭记录", "Q-Gate 产品负责人", "平台、各团队", "", "未开始"],
    ["Q4", "10—12 月", "治理与资产", "年度规则/风险复审；供应商组合去重；规则库清理；成熟度自评；2028 路线与预算建议", "复审有书面结论；过期规则清理；下一年计划获 Sponsor 认可", "Q-Gate 产品负责人", "质量委员会、安全、财务", "", "未开始"],
    ["Q4", "10—12 月", "平台与 CI / 运营", "SLO 复盘、内外部审计、H2 结果复盘、开发者调查；常态运行与 2028 计划", "纳入范围仓库覆盖 100%；H2 结果可解释；形成 2028 预算决定", "Q-Gate 产品负责人", "Sponsor、各组、数据/QA", "", "未开始"],
]
r = 5
qfill = {"Q1": "EAF2F8", "Q2": "E2F4F2", "Q3": "FFF2E2", "Q4": "E8F3ED"}
for row in roadmap:
    write_row(ws, r, row, height=48, fonts=[Font(name=FONT, size=9.3, color=BODY) for _ in range(9)])
    ws.cell(r, 1).font = Font(name=FONT, size=12, bold=True, color=NAVY)
    ws.cell(r, 1).fill = fill(qfill[row[0]])
    ws.cell(r, 8).fill = fill(INPUT_FILL)
    ws.cell(r, 9).fill = fill(INPUT_FILL)
    r += 1
for rr in range(r, 40):
    for cc in range(1, 10):
        c = ws.cell(rr, cc); c.border = BORDER_ALL
        c.font = Font(name=FONT, size=9.3, color=BODY); c.alignment = Alignment(vertical="top", wrap_text=True)
        if cc in (8, 9):
            c.fill = fill(INPUT_FILL)
    ws.row_dimensions[rr].height = 24
add_validation(ws, '"未开始,进行中,完成,已延期,取消"', f"I5:I39")
ws.conditional_formatting.add("I5:I39", FormulaRule(formula=['$I5="进行中"'], fill=fill("FFF2CC")))
ws.conditional_formatting.add("I5:I39", FormulaRule(formula=['$I5="完成"'], fill=fill("E8F3ED")))
ws.conditional_formatting.add("I5:I39", FormulaRule(formula=['$I5="已延期"'], fill=fill("FCEDEA")))
ws.freeze_panes = "C5"
ws.auto_filter.ref = "A4:I18"

# ============================================================== 06 投入测算
ws = wb.create_sheet("06_投入测算")
setup_sheet(ws, ORANGE)
title_block(ws, "06｜2027 投入测算：先算全成本，再谈 ROI",
            "本表不预置任何厂商报价或薪酬。黄色单元格填本公司财务/询价数据；绿色为公式。未填时显示 0，不代表实际成本为零。币种：人民币。", 6)
ws.column_dimensions["A"].width = 32
ws.column_dimensions["B"].width = 17
ws.column_dimensions["C"].width = 21
ws.column_dimensions["D"].width = 21
ws.column_dimensions["E"].width = 56
ws.column_dimensions["F"].width = 16
section(ws, 4, "A. 角色与增量 FTE（推荐方案 B）", 6)
header_row(ws, 5, ["角色 / 能力", "建议增量 FTE", "边界说明", "", "", ""], widths=[32, 17, 21, 21, 56, 16], height=28)
ws.merge_cells("C5:E5")
roles = [
    ["平台 / DevEx 工程师", 1.0, "负责 SCM/CI 集成、规则、账本、看板；核心"],
    ["QA / 评测工程师", 0.5, "测试策略、私测、标注、Judge 校准、抽检"],
    ["数据 / 度量接口人", 0.2, "事件模型、指标口径、看板、调查"],
    ["安全代表", 0.2, "安全基线、威胁建模、例外共签、流水线安全"],
    ["产品 / 变革负责人", 0.3, "路线、跨组协调、推广、汇报；建议软件工程师zyf"],
]
r = 6
for name, fte, desc in roles:
    write_row(ws, r, [name, fte, desc, "", "", ""], height=28)
    ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=5)
    ws.cell(r, 2).fill = fill(INPUT_FILL); ws.cell(r, 2).number_format = "0.0"
    r += 1
write_row(ws, 11, ["合计", "=SUM(B6:B10)", "推荐方案 B 约 2.2 FTE；另需各组规则管家约 10%—20% 工时", "", "", ""], height=29, fill_hex=AUTO_FILL)
ws.merge_cells("C11:E11")
ws.cell(11, 1).font = Font(name=FONT, size=11, bold=True, color=NAVY)
ws.cell(11, 2).font = Font(name=FONT, size=14, bold=True, color=GREEN)

section(ws, 13, "B. 年度成本输入（黄色待填）", 6)
header_row(ws, 14, ["成本项", "数量", "单位成本（元）", "年度成本（元）", "说明", ""], widths=[32, 17, 21, 21, 56, 16], height=28)
cost_rows = [
    ("核心团队人力（全成本口径）", "=B11", "元 / 人年", "=IF(OR(B15=\"\",C15=\"\"),0,B15*C15)", "用财务的全成本口径，不只基本工资；可含内部转岗但必须释放工时"),
    ("评测标注人工", 30, "元 / 人日", "=IF(OR(B16=\"\",C16=\"\"),0,B16*C16)", "首版 150—300 例的估计 20—40 人日，这里取 30 作为初值，可改"),
    ("AI 评审 / 修复许可", "", "元 / 席位·年", "=IF(OR(B17=\"\",C17=\"\"),0,B17*C17)", "按实际询价；PoC 前不签年框（另在 PoC 行）"),
    ("SAST / SCA / 密钥等增量", 1, "元 / 年（或套）", "=IF(OR(B18=\"\",C18=\"\"),0,B18*C18)", "已有工具先复用；只计算新增或升级差额"),
    ("CI / 构建 / 模型推理增量", 1, "元 / 年", "=IF(OR(B19=\"\",C19=\"\"),0,B19*C19)", "以试点实际消耗估算；不要用总量估全量"),
    ("培训 / 变革", "", "元 / 场或年", "=IF(OR(B20=\"\",C20=\"\"),0,B20*C20)", "内部讲师可只算工时；外部培训按报价"),
    ("PoC / 一次性费用", "", "元", "=IF(OR(B21=\"\",C21=\"\"),0,B21*C21)", "4—6 周盲测；不成功不续约"),
    ("其他", "", "元", "=IF(OR(B22=\"\",C22=\"\"),0,B22*C22)", ""),
]
r = 15
for name, qty, unit, formula, desc in cost_rows:
    write_row(ws, r, [name, qty, unit if False else "", formula, desc, ""], height=30)
    # C holds a label; actual unit cost goes in a helper column F to keep table readable.
    ws.cell(r, 3, "待填" if isinstance(qty, str) and str(qty).startswith("=") else unit)
    r += 1
# Rebuild cost table cleanly: use A item, B qty, C unit cost numeric, D total, E explanation; unit labels in E text.
# (Keep the row labels already written; overwrite C/E for clarity.)
units = ["元 / 人年", "元 / 人日", "元 / 席位·年", "元 / 年", "元 / 年", "元 / 年", "元 / 次", "元 / 年"]
r = 15
for i, (name, qty, unit_label, formula, desc) in enumerate(cost_rows):
    ws.cell(r, 3).value = None if i == 0 else (30 if False else None)
    ws.cell(r, 3).number_format = '#,##0'
    ws.cell(r, 2).fill = fill(INPUT_FILL); ws.cell(r, 3).fill = fill(INPUT_FILL)
    ws.cell(r, 2).number_format = '0.0' if i == 0 else '#,##0'
    ws.cell(r, 3).value = None
    ws.cell(r, 5).value = desc + (" ｜ 单位：" + unit_label if i > 0 or True else "")
    r += 1
# set specific defaults: row 15 qty formula, row16 30, rest blank
ws.cell(15, 2, "=B11"); ws.cell(15, 3, None)
ws.cell(16, 2, 30); ws.cell(16, 3, None)
for rr in range(17, 23):
    ws.cell(rr, 2, None); ws.cell(rr, 3, None)
# recalc formulas: D15..D22
for rr in range(15, 23):
    ws.cell(rr, 4, f'=IF(OR(B{rr}="",C{rr}=""),0,B{rr}*C{rr})').fill = fill(AUTO_FILL)
    ws.cell(rr, 4).number_format = '"¥"#,##0'
    ws.cell(rr, 4).font = Font(name=FONT, size=10.2, bold=True, color=GREEN)
    for cc in range(1, 6):
        ws.cell(rr, cc).border = BORDER_ALL
        ws.cell(rr, cc).alignment = Alignment(vertical="center", wrap_text=True)
write_row(ws, 23, ["成本小计（元）", "", "", "=SUM(D15:D22)", "", ""], height=28, fill_hex=AUTO_FILL)
ws.cell(23, 4).number_format = '"¥"#,##0'; ws.cell(23, 4).font = Font(name=FONT, size=12, bold=True, color=GREEN)
write_row(ws, 24, ["预备费", 0.15, "比例（输入）", "=IF(ISNUMBER(B24),D23*B24,0)", "建议 15%—20%；覆盖价格/用量/人员波动", ""], height=28)
ws.cell(24, 2).fill = fill(INPUT_FILL); ws.cell(24, 2).number_format = "0%"; ws.cell(24, 4).fill = fill(AUTO_FILL); ws.cell(24, 4).number_format = '"¥"#,##0'
write_row(ws, 25, ["年度总预算（元）", "", "", "=D23+D24", "", ""], height=32, fill_hex="FFF2E2")
ws.cell(25, 4).number_format = '"¥"#,##0'; ws.cell(25, 4).font = Font(name=FONT, size=15, bold=True, color=ORANGE)

section(ws, 27, "C. 可量化收益输入（可选；保守估计，不填不影响成本）", 6)
header_row(ws, 28, ["收益项", "年减少数量", "单位价值（元）", "年度可避免损失（元）", "说明", ""], widths=[32, 17, 21, 21, 56, 16], height=28)
benefit_rows = [
    ("减少的严重事件 / 故障", 0, 0, "例如减少了 2 次/年、平均单次损失……请用财务/风险数据填"),
    ("减少的返工工时", 0, 0, "返工小时 = 开发人数 × 年人均减少小时（保守）"),
    ("减少的人工检查 / 审计工时", 0, 0, "例如过去人工对账/审计小时 × 全成本时薪"),
]
for i, (name, qty, val, desc) in enumerate(benefit_rows):
    rr = 29 + i
    write_row(ws, rr, [name, qty, val, f'=IF(OR(B{rr}="",C{rr}=""),0,B{rr}*C{rr})', desc, ""], height=30)
    ws.cell(rr, 2).fill = fill(INPUT_FILL); ws.cell(rr, 3).fill = fill(INPUT_FILL)
    ws.cell(rr, 3).number_format = '"¥"#,##0'; ws.cell(rr, 4).fill = fill(AUTO_FILL); ws.cell(rr, 4).number_format = '"¥"#,##0'
write_row(ws, 32, ["量化收益合计", "", "", "=SUM(D29:D31)", "", ""], height=29, fill_hex=AUTO_FILL)
ws.cell(32, 4).number_format = '"¥"#,##0'; ws.cell(32, 4).font = Font(name=FONT, size=12, bold=True, color=GREEN)
write_row(ws, 33, ["年度净收益（元）", "", "", '=D32-D25', "", ""], height=29)
ws.cell(33, 4).number_format = '"¥"#,##0'; ws.cell(33, 4).font = Font(name=FONT, size=12, bold=True, color=NAVY)
write_row(ws, 34, ["收益 / 成本比", "", "", '=IFERROR(D32/D25,"")', "未填成本或收益时为空；不要用此表替代财务正式测算", ""], height=29)
ws.cell(34, 4).number_format = "0.00"; ws.cell(34, 4).font = Font(name=FONT, size=12, bold=True, color=NAVY)
merge_note(ws, 36, "三种资源情景：A 轻量 0.8—1.0 FTE（2—4 个团队试点，难承诺全量）；B 推荐 2.0—2.2 FTE（本表默认，覆盖 SCM/CI、QA/评测、数据、安全、产品）；C 加速 3.0—4.0 FTE（需 Q1 盘点证明范围后另议）。若无增编，应降低覆盖承诺，而不是硬撑。", 6, height=44)
merge_note(ws, 37, "ROI 纪律：先算出全成本与基线，再用保守收益估算；不把未经验证的“AI 提效百分比”写进收益。工具/模型价格与条款以正式合同为准，本表不预置报价。", 6, height=34, fill_hex="FFF2E2")
# Override row 14 header for clarity (table has 6 columns)
ws.cell(14, 3, "单位成本（元）"); ws.cell(14, 2, "数量"); ws.cell(14, 5, "说明（含单位）")

# ============================================================== 07 来源索引
ws = wb.create_sheet("07_来源索引")
setup_sheet(ws, NAVY)
title_block(ws, "07｜来源索引：54 项公开证据，可追溯、带边界",
            "按主题组织；访问日期均为 2026-12-23。点击链接可打开原文。完整 URL 同时保存在本表“链接”列。", 9)
header_row(ws, 4, ["编号", "标题", "机构 / 作者", "类型", "发布日期 / 版本", "链接", "用于本报告", "证据定位与局限", "访问日期"], widths=[18, 52, 30, 18, 20, 48, 42, 44, 14], height=34)
r = 5
for s in SOURCES:
    vals = [s["key"], s["title"], s["org"], s["type"], s["date"], "打开原文", s["used"], s["evidence"], "2026-12-23"]
    write_row(ws, r, vals, height=46, fonts=[Font(name=FONT, size=9.0, color=BODY, bold=(i == 0)) for i in range(9)])
    c = ws.cell(r, 6)
    c.hyperlink = s["url"]
    c.font = Font(name=FONT, size=9.0, color="0563C1", underline="single")
    r += 1
ws.auto_filter.ref = f"A4:I{r-1}"
ws.freeze_panes = "B5"

# ============================================================== 08 90天行动清单
ws = wb.create_sheet("08_90天行动清单")
setup_sheet(ws, "6B46C1")
title_block(ws, "08｜90 天行动清单：从批准到首个可用门禁",
            "建议在获批后第 1 天启动。目标不是“大平台上线”，而是 30 天内拿到一份台账与可强制的基础检查，60 天内拿到影子评测，90 天内用数据决定是否扩面。", 8)
header_row(ws, 4, ["周次", "工作流", "任务", "交付物 / 验收标准", "主责角色", "协作", "预计人日（待填）", "状态"], widths=[11, 17, 58, 50, 20, 24, 14, 13], height=36)
tasks = [
    ["第 1—2 周", "治理", "确认 Sponsor、Q-Gate 产品负责人与质量委员会；召开启动会；确定试点团队选择标准", "启动纪要；具名角色清单；试点候选名单（1—2 个，含至少 1 个 R0/R1 生产仓库）", "产品负责人", "Sponsor、各组负责人", "", "未开始"],
    ["第 1—2 周", "盘点", "用“01_存量盘点”登记现有规范、Skills、规则与评测集；补齐 Owner、版本、使用证据", "台账 v1，状态为“已确认/验证中/待验证”；无证据项不被当成现状结论", "平台工程师 / QA", "资产创建者、各组", "", "未开始"],
    ["第 1—2 周", "仓库/工具链", "梳理生产仓库、语言/框架、SCM/CI 能力、分支保护/管理员绕过、现有扫描与测试", "仓库与风险初分清单；工具链能力差距清单；必须修的安全权限项", "平台工程师", "SCM/CI 管理员、安全", "", "未开始"],
    ["第 3—4 周", "质量基线", "定义基线 v0：构建、单测、密钥、SAST/SCA、许可证、必需评审等；确定 R0/R1/R2 初稿", "一页基线（规则、严重度、Owner、判决、适用等级）；质量委员会确认", "产品负责人 + QA", "安全、各组技术负责人", "", "未开始"],
    ["第 3—4 周", "评测", "写标注手册 v0；抽取 20—30 个真实 PR/事故做种子评测；尝试双标并统计分歧", "标注手册；种子集；一致率/分歧记录；需要扩大的类别清单", "QA/评测工程师", "领域专家、算法", "", "未开始"],
    ["第 5—6 周", "平台", "在 1—2 个试点仓库启用至少 3 项服务端必需检查；接入统一入口/PR 评论；开始记录 run 事件", "必需检查生效；PR 能看到可操作反馈；事件账本能按提交查看", "平台工程师", "SCM/CI 管理员、试点团队", "", "未开始"],
    ["第 5—7 周", "评测", "把种子扩展到 150—300 例：真实历史、事故复盘、受控注入、难负例；双标与仲裁；锁定留出集", "私有评测 v1 + 版本号；留出集访问受控；数据脱敏检查完成", "QA/评测工程师", "领域专家、安全、算法", "", "未开始"],
    ["第 7—8 周", "AI 影子", "将代码评审/测试生成以“只评论/不阻断”的方式接入 1—2 个试点；收集有用/误报/耗时", "影子运行报告：样例、采纳/误报、P95 时延；不上阻断", "QA/评测工程师", "平台、算法、试点团队", "", "未开始"],
    ["第 8 周", "度量", "统一指标口径：DORA 五项、严重缺陷逃逸、门禁执行/误报/豁免/绕过；拉取基线", "指标字典 v0（本工作簿 04 表）；至少 1 个团队可算；数据缺口清单", "数据/度量接口人", "平台、QA、各组", "", "未开始"],
    ["第 9—10 周", "评测校准", "若计划使用 LLM Judge/AI 评审：做偏差测试、人工一致率、严重缺陷召回；未达到门槛则保持告警", "校准结果与 Go/No-Go；如未达标，明确继续只评论", "QA/评测工程师", "算法、质量委员会", "", "未开始"],
    ["第 9—10 周", "运营", "设计误报申诉与豁免流程；培训试点团队；确认紧急通道与管理员绕过审计方法", "豁免模板/表单；培训记录；审计样例；谁批准写入政策", "产品负责人", "平台、安全、试点团队", "", "未开始"],
    ["第 11—12 周", "复盘与决策", "做试点开发者体验调查；统计误报与耗时；向 Sponsor 汇报并决定是否扩面", "90 天复盘：事实、问题、改进项、Go/No-Go；若扩面，批准 Q2 资源和范围", "产品负责人", "Sponsor、质量委员会、全体试点", "", "未开始"],
]
r = 5
for row in tasks:
    write_row(ws, r, row, height=48, fonts=[Font(name=FONT, size=9.4, color=BODY) for _ in range(8)])
    ws.cell(r, 7).fill = fill(INPUT_FILL); ws.cell(r, 8).fill = fill(INPUT_FILL)
    r += 1
for rr in range(r, 25):
    for cc in range(1, 9):
        c = ws.cell(rr, cc); c.border = BORDER_ALL
        c.font = Font(name=FONT, size=9.4, color=BODY); c.alignment = Alignment(vertical="top", wrap_text=True)
        if cc in (7, 8): c.fill = fill(INPUT_FILL)
    ws.row_dimensions[rr].height = 24
add_validation(ws, '"未开始,进行中,完成,已延期"', f"H5:H24")
ws.conditional_formatting.add("H5:H24", FormulaRule(formula=['$H5="进行中"'], fill=fill("FFF2CC")))
ws.conditional_formatting.add("H5:H24", FormulaRule(formula=['$H5="完成"'], fill=fill("E8F3ED")))
ws.conditional_formatting.add("H5:H24", FormulaRule(formula=['$H5="已延期"'], fill=fill("FCEDEA")))
ws.freeze_panes = "C5"
ws.auto_filter.ref = "A4:H16"

for _ws in wb.worksheets:
    autoheight(_ws)

# workbook properties
wb.properties.title = "Q-Gate 团队统一门禁落地工具包（2027 BP）"
wb.properties.subject = "AI 软件质量保障、统一门禁、2027 BP"
wb.properties.creator = "AI 质量保障调研"
wb.properties.description = "配套调研报告的实施模板：盘点、风险分级与门禁、评测集、指标、路线图、投入、来源与90天行动清单。"
wb.calculation.fullCalcOnLoad = True
wb.calculation.forceFullCalc = True
wb.calculation.calcMode = "auto"
OUT.parent.mkdir(parents=True, exist_ok=True)
wb.save(OUT)
print("saved", OUT, OUT.stat().st_size)
