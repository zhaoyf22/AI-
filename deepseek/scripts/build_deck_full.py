# -*- coding: utf-8 -*-
"""Slides 6-18 for the 2027 BP leadership deck (uses helpers from build_deck.py)."""
from __future__ import annotations

import build_deck as _base
from build_deck import *  # noqa: F401,F403


def slide_gates(prs, n):
    s = new_slide(prs)
    add_header(s, n, "04 / Industry baseline", "业界通用门禁：六道门 + 一条 AI 专项门")
    gates = [
        ("G0", "需求与设计", "人工主导", ["契约 / 风险分级", "验收标准可测试", "R0：威胁建模"], "orange", "orange_light"),
        ("G1", "作者侧", "快速反馈", ["IDE / Agent", "pre-commit", "建议，不控合并"], "grey", "grey_light"),
        ("G2", "PR / MR 门", "服务端强制", ["构建 · 单测", "差异覆盖率", "SAST · SCA · 密钥", "必需评审"], "navy", "blue_light"),
        ("G3", "合并 / 集成", "服务端强制", ["最新基线 · 队列", "契约 / 回归 / E2E", "迁移 · 脆弱测试"], "blue", "blue_light"),
        ("G4", "发布门", "风险适配", ["预发冒烟 · 回滚", "SBOM / 来源证明", "R0：人工批准"], "teal", "teal_light"),
        ("G5", "运行反馈", "监控 + 人工", ["金丝雀 · SLO", "自动暂停 / 回滚", "事故回流评测"], "red", "red_light"),
    ]
    x0, gap = 0.65, 0.18
    w = (12.03 - 5 * gap) / 6
    for i, (gid, title, tag, bullets, col, tint) in enumerate(gates):
        x = x0 + i * (w + gap)
        shape(s, x, 1.36, w, 0.48, fill=col, line=None, radius=0.14)
        add_text(s, x + 0.1, 1.43, w - 0.12, 0.3, f"{gid}  {title}", 11.4, "white", True, align=PP_ALIGN.CENTER)
        shape(s, x, 1.84, w, 2.78, fill=tint, line=col, radius=0.06, line_w=1.0)
        add_text(s, x + 0.12, 1.97, w - 0.24, 0.24, tag, 9.7, col, True, align=PP_ALIGN.CENTER)
        add_text(s, x + 0.11, 2.35, w - 0.22, 2.0, "\n".join("· " + b for b in bullets), 10.4, "text", False,
                 line_spacing=1.45, space_after=2.0)
    shape(s, 0.65, 4.85, 12.03, 0.7, fill="teal", line=None, radius=0.1)
    add_text(s, 0.9, 4.97, 1.1, 0.34, "G-AI", 18, "white", True)
    add_text(s, 1.95, 4.95, 10.45, 0.42,
             "AI 产品 / Agent 横向专项：版本化评测集 · 红队 · 上线前后回归 · 运行时护栏 · 漂移监控；高风险由具名的人验收",
             12.2, "white", True)
    add_text(s, 0.68, 5.82, 11.95, 0.45, "服务端必需检查才是控制边界；本地 hook、个人 Skills 和 AI 建议都可以被忽略。", 16.2, "navy", True)
    add_footer(s, n, "参考：NIST SSDF、OWASP SAMM、SLSA v1.2、OpenSSF Scorecard、Microsoft SDL；详见报告第 2—3 章及附录 A。")
    add_notes(s, "这页回答业界通用门禁有哪些。六道门不是六个工具，而是六个受控决策点。对普通团队最重要的三句话：G1 只是作者侧反馈，不是控制边界；G2/G3 的 SCM/CI 必需检查才是第一控制边界；G4/G5 把验证延伸到发布和运行。G-AI 是独立对象，不能用代码覆盖率替代输出评测。")


def slide_standards(prs, n):
    s = new_slide(prs)
    add_header(s, n, "05 / Standards", "标准给的是能力地图，不是可以照抄的数值红线")
    items = [
        ("NIST SSDF", "组织级安全开发实践：按风险、成本和可行性选择；不是逐项打勾。", "navy"),
        ("OWASP SAMM", "组织级安全能力成熟度；高成熟度要求构建失败即阻断，并保留人工测试。", "teal"),
        ("OpenSSF Scorecard", "开源/仓库安全健康评分：适合供应商筛查与整改排序，不是认证。", "blue"),
        ("SLSA v1.2", "制品来源证明、签名和防篡改分级；不衡量代码逻辑质量。", "green"),
        ("ISO/IEC 25010", "产品质量模型：功能、性能、可靠性、安全、可维护性等维度；不是阈值表。", "orange"),
        ("NIST AI RMF / ISO 42001", "AI 系统治理、风险管理和问责；不替代研发代码门禁。", "red"),
    ]
    for i, (title, desc, col) in enumerate(items):
        row, cc = divmod(i, 2)
        x = 0.65 + cc * 3.78
        y = 1.36 + row * 1.56
        shape(s, x, y, 3.63, 1.4, fill="white", line="border", radius=0.08)
        line(s, x, y, 0.075, 1.4, col)
        add_text(s, x + 0.19, y + 0.12, 3.3, 0.28, title, 12.3, col, True)
        add_text(s, x + 0.19, y + 0.46, 3.3, 0.8, desc, 10.3, "text", line_spacing=1.2)
    shape(s, 8.25, 1.36, 4.43, 4.52, fill="navy", line=None, radius=0.07)
    add_text(s, 8.53, 1.55, 3.8, 0.28, "数值阈值从哪里来？", 13, "teal_light", True)
    add_text(s, 8.53, 1.96, 3.85, 1.1,
             "Google Testing Blog：60 / 75 / 90 只是覆盖率的经验参考，不是强制标准。[GOOGLE-COV]",
             10.5, "white", line_spacing=1.25)
    add_text(s, 8.53, 2.83, 3.85, 1.15,
             "SonarQube 默认：新代码覆盖率 ≥80%、重复率 ≤3%——有影响力的厂商默认，可配置，不是国际标准。[SONAR-QG]",
             10.5, "white", line_spacing=1.25)
    line(s, 8.53, 3.98, 3.72, 0.012, "deep")
    add_text(s, 8.53, 4.12, 3.84, 0.3, "真正的阻断线 =", 13, "orange", True)
    add_text(s, 8.53, 4.42, 3.84, 0.55, "风险偏好 × 基线数据 × 误报成本", 16.5, "white", True)
    add_text(s, 8.53, 5.08, 3.84, 0.65, "先做安全与评审等确定性底线；覆盖率/重复率作为可调整的质量预算。", 10.2, "muted", line_spacing=1.2)
    add_text(s, 0.68, 6.1, 11.95, 0.47,
             "未查到 ISO / NIST / OWASP / ISTQB 统一强制所有软件的覆盖率硬阈值；中国面向公众的 AI 服务另适用标识、备案/安全评估等要求，需法务确认。",
             10.5, "grey", line_spacing=1.12)
    add_footer(s, n, "来源：NIST SP 800-218 v1.1；OWASP SAMM；OpenSSF Scorecard；SLSA v1.2；ISO/IEC 25010；NIST AI RMF；ISO/IEC 42001；CAC 相关规定。")
    add_notes(s, "这页纠正一个常见误区：领导常问覆盖率门槛是不是 80%。答案是：没有全球统一强制数字。Google 博客的 60/75/90 是参考，Sonar 的 80/3 是厂商默认。我们可以把 80% 新代码覆盖率和 3% 重复率作为试点初值，但要说清它是内部/厂商参考。硬底线主要来自密钥、漏洞、许可证、评审、制品完整性。")


def slide_bigtech(prs, n):
    s = new_slide(prs)
    add_header(s, n, "06 / What leaders do", "头部公司怎么建：共同点是“把正确的事变成必需”，不是审批更多")
    data = [
        ["组织", "公开可核实的做法", "我们可带走的机制"],
        ["Google", "代码健康评审标准、OWNER 评审、小批量、测试随变更；AI 迁移变更仍走构建/测试/OWNER 评审。", "小批量 + 必需评审 + 作者侧验证"],
        ["Microsoft", "SDL 十项实践贯穿设计—构建—运行；分环渐进发布，安全测试与监控进入生命周期。", "按风险嵌入全生命周期"],
        ["GitHub", "rulesets / 必需检查 / merge queue；Copilot 默认只评论，不自动计入必需审批。", "政策在 SCM 服务端执行"],
        ["Amazon", "流水线内置构建、预发、灰度与自动回滚；Zelkova 用自动推理检查 IAM 策略。", "发布门接生产信号闭环"],
        ["Meta", "Infer/Zoncolan 差量静态分析；TestGen-LLM 先过构建/稳定/覆盖再送人工。", "AI 产出先机器验证再送审"],
    ]
    add_table(s, 0.65, 1.32, 12.03, 4.35, data, [1.35, 8.15, 2.55], font_size=10.8, header_size=11.2,
              row_fills=("white", "blue_light"), row_h=[0.42, 0.78, 0.78, 0.78, 0.78, 0.78])
    shape(s, 0.65, 5.98, 12.03, 0.5, fill="teal_light", line=None, radius=0.1)
    add_text(s, 0.88, 6.06, 11.58, 0.3,
             "四个共同构件：明确标准与所有权 · 服务端必需检查 · 小批量/差量 · 高风险人审 + 渐进放量 + 回滚",
             12.0, "teal_dark", True)
    add_text(s, 0.68, 6.58, 11.95, 0.22,
             "大厂有平台、流量与专职团队；机制可借，规模不能照搬。不要先抄“主干可红”、全员可读性评审或百万级自动测试。",
             9.6, "grey")
    add_footer(s, n, "来源：Google Engineering Practices / Software Engineering at Google；Microsoft SDL；GitHub Docs & Changelog；AWS Builders’ Library；Meta CACM / TestGen-LLM。")
    add_notes(s, "头部公司案例只取一手公开材料。共同点不是审批更多，而是把可机器验证的检查变成必需，把专家判断留给高风险变更。Google 小批量、Meta 把静态分析放在 diff、Meta 的 AI 测试先过构建/稳定/覆盖过滤、GitHub 把规则做成服务端原语、Amazon 用可观测信号自动回滚。不要照搬超大平台的规模；普通团队的最小可用版本就是必需检查+小批量+人工责任。")


def slide_team(prs, n):
    s = new_slide(prs)
    add_header(s, n, "07 / Our starting point", "团队现状：有“个人实践资产”，缺“组织执行系统”")
    shape(s, 0.65, 1.35, 4.0, 3.66, fill="white", line="teal", radius=0.07, line_w=1.3)
    add_text(s, 0.9, 1.55, 3.5, 0.27, "已有沉淀", 11, "teal", True)
    add_text(s, 0.88, 1.93, 3.5, 0.55, "dedataproject", 22, "navy", True)
    add_text(s, 0.9, 2.48, 3.5, 0.32, "工程项目文档规范", 13, "grey")
    line(s, 0.9, 2.95, 3.25, 0.015, "border")
    add_text(s, 0.9, 3.1, 3.5, 0.36, "质量保障 Skills", 13.5, "navy", True)
    add_text(s, 0.9, 3.52, 3.4, 0.7, "代码评审 · 测试生成\n规范检查", 14, "text", line_spacing=1.3)
    add_text(s, 0.9, 4.35, 3.45, 0.48, "真实项目语境 + 显性知识 + AI 原生工作方式", 10.2, "grey", line_spacing=1.15)
    shape(s, 4.81, 2.75, 0.54, 0.52, fill="teal", line=None, kind=MSO_SHAPE.RIGHT_ARROW)
    shape(s, 5.52, 1.35, 7.16, 3.66, fill="navy", line=None, radius=0.07)
    add_text(s, 5.82, 1.55, 6.4, 0.28, "但还不是门禁 —— 缺的是组织化执行能力", 12.5, "teal_light", True)
    gaps = [("统一入口与版本", "资产散落在个人电脑，版本与宿主不统一"),
            ("服务端强制", "依赖个人自觉，可被忽略、跳过或绕过"),
            ("私有评测与证据", "不知道有没有效，也难证明能抓出严重缺陷"),
            ("度量与运营", "没有统一账本，就没有趋势、误报治理和复盘")]
    yy = 2.04
    for i, (title, sub) in enumerate(gaps):
        badge(s, 5.82, yy + 0.02, 0.38, i + 1, fill="teal", size=11)
        add_text(s, 6.35, yy - 0.03, 5.95, 0.27, title, 14.3, "white", True)
        add_text(s, 6.35, yy + 0.3, 5.95, 0.28, sub, 11.2, "muted")
        yy += 0.7
    add_text(s, 0.68, 5.23, 4.0, 0.25, "成熟度路径（建议）", 10, "grey", True)
    ladder = [
        ("L1", "规范化", "现在：已有资产", "orange", "orange_light"),
        ("L2", "集中化", "2027 H1：统一入口/版本", "blue", "blue_light"),
        ("L3", "强制化", "2027 目标：服务端必需检查", "navy", "navy"),
        ("L4", "闭环化", "2028+：评测-生产反馈", "green", "green_light"),
    ]
    x = 0.65
    for i, (lev, name, when, col, tint) in enumerate(ladder):
        w = 2.86
        dark = tint == "navy"
        shape(s, x, 5.55, w, 0.86, fill=tint, line=col if not dark else None, radius=0.1)
        add_text(s, x + 0.15, 5.62, 0.58, 0.24, lev, 13, "teal_light" if dark else col, True)
        add_text(s, x + 0.69, 5.62, w - 0.8, 0.27, name, 13.8, "white" if dark else "navy", True)
        add_text(s, x + 0.16, 5.99, w - 0.27, 0.27, when, 9.4, "muted" if dark else "grey")
        if i < 3:
            add_text(s, x + w - 0.03, 5.82, 0.25, 0.24, "›", 19, "grey", True)
        x += w + 0.16
    add_text(s, 0.68, 6.55, 11.9, 0.25, "依据需求说明判断大致在 L1；仓库、Skills 数量、使用者与效果日志未随附，须在 Q1 盘点后校准。", 9.8, "grey")
    add_footer(s, n)
    add_notes(s, "现状只依据需求说明：有 dedataproject、有质量 Skills，但停留在个人电脑、各自使用，没有统一入口、强制约束、效果度量。工作目录没有实际仓库和日志，所以不虚构数量和使用率，也不打成熟度分数。说“大致在 L1 规范化”，Q1 盘点后校准。2027 目标主态是 L3：服务端必需检查、只卡新增、例外可审计。")


def slide_blueprint(prs, n):
    s = new_slide(prs)
    add_header(s, n, "08 / Target blueprint", "Q-Gate 总体架构：1 个控制面，4 个闭环")
    shape(s, 0.65, 1.32, 12.03, 0.46, fill="navy", line=None, radius=0.1)
    add_text(s, 0.9, 1.4, 11.5, 0.26,
             "治理与责任层｜Sponsor · Q-Gate 产品负责人 · 质量委员会 · 领域规则管家 · 仓库 / 服务 Owner",
             11.2, "white", True)
    shape(s, 0.65, 1.92, 8.05, 2.38, fill="white", line="navy", radius=0.06, line_w=1.2)
    add_text(s, 0.88, 2.02, 7.3, 0.29, "控制面：唯一事实源、版本、准入与发布", 13.3, "navy", True)
    assets = [
        ("规范契约", "dedataproject\nSchema / 模板\n验收与风险分级", "orange", "orange_light"),
        ("Skills / 提示词", "声明式清单\n版本 + 评测\n薄宿主适配", "blue", "blue_light"),
        ("可执行规则", "测试 / 扫描 / 策略\nCI 必需检查\n确定性证据", "teal", "teal_light"),
        ("私有评测集", "真实缺陷 / 难负例\n留出集 / Judge\n校准与漂移", "green", "green_light"),
    ]
    x = 0.88
    for title, desc, col, tint in assets:
        shape(s, x, 2.4, 1.82, 1.66, fill=tint, line=col, radius=0.09, line_w=1.0)
        add_text(s, x + 0.1, 2.52, 1.62, 0.3, title, 11.7, col, True, align=PP_ALIGN.CENTER)
        add_text(s, x + 0.11, 2.94, 1.62, 0.98, desc, 9.7, "text", align=PP_ALIGN.CENTER, line_spacing=1.22, space_after=1)
        x += 1.91
    shape(s, 8.86, 1.92, 3.82, 2.38, fill="teal_light", line="teal", radius=0.06, line_w=1.2)
    add_text(s, 9.08, 2.03, 3.4, 0.29, "证据与运营面", 13.1, "teal_dark", True)
    items = ["门禁事件账本：run / rule / version / decision", "指标看板：DORA、有效性、执行、体验", "误报申诉与人工裁决", "豁免 / 绕过：限时、批准、到期", "评测反馈：晋级、降级、事故回灌"]
    yy = 2.42
    for it in items:
        add_text(s, 9.11, yy, 0.16, 0.23, "●", 9, "teal")
        add_text(s, 9.34, yy - 0.005, 3.18, 0.26, it, 9.55, "text")
        yy += 0.35
    loops = [
        ("A  作者内环", "秒—分钟", "IDE / Agent / pre-commit\n同源规则，先修复再送审", "blue", "blue_light"),
        ("B  合并门环", "分钟—小时", "PR/MR · CI 必需检查\n人工评审 / 合并队列", "navy", "blue_light"),
        ("C  发布运行环", "小时—天", "CD · 金丝雀 · SLO\n自动暂停 / 自动回滚", "red", "red_light"),
        ("D  评测学习环", "周—季度", "私测 · 影子 · 事故回灌\n规则晋级 / 降级", "green", "green_light"),
    ]
    x = 0.65
    for title, cadence, desc, col, tint in loops:
        shape(s, x, 4.5, 2.89, 1.3, fill=tint, line=col, radius=0.1, line_w=1.25)
        add_text(s, x + 0.16, 4.61, 2.55, 0.28, title, 12.8, col, True)
        add_text(s, x + 0.16, 4.91, 2.55, 0.22, cadence, 9.5, "grey")
        add_text(s, x + 0.16, 5.21, 2.58, 0.48, desc, 10.25, "navy", True, line_spacing=1.2, space_after=1)
        if x < 9.7:
            add_text(s, x + 2.9, 4.98, 0.2, 0.3, "›", 18, "grey", True)
        x += 3.05
    shape(s, 0.65, 5.98, 12.03, 0.48, fill="navy", line=None, radius=0.1)
    add_text(s, 0.9, 6.07, 11.5, 0.27, "证据闭环：每条判决 → 账本 → 指标 / 申诉 / 事故 → 规则与评测更新 → 再执行", 12.3, "white", True)
    add_text(s, 0.68, 6.56, 11.95, 0.24, "确定性证据优先 · 服务端强制 · 风险分层 · 例外留痕 · 评测先于晋级", 11.4, "teal_dark", True)
    add_footer(s, n)
    add_notes(s, "这页是方案总图。控制面不直接写代码，它管理四类资产：规范契约、Skills、规则、评测集。执行分四个闭环：作者内环、合并门环、发布运行环、评测学习环。右侧证据面让每次判决可查询，并反向驱动规则升级/降级。最终要做的不是更多提示词，而是这四类资产在一个控制面下形成闭环。")


def slide_decisions(prs, n):
    s = new_slide(prs)
    add_header(s, n, "09 / What blocks what", "拦什么、谁来判：机器负责证据，人负责风险取舍")
    tiers = [
        ("R0 关键", "身份/资金/敏感数据/核心链路/高风险 Agent：2 人评审 + 安全/领域负责人；全量基线 + 发布证据；AI 不得唯一批准", "red", "red_light"),
        ("R1 标准生产", "一般业务服务：1 名 Owner；构建、测试、密钥、SAST/SCA；差异覆盖率从试点基线起步", "blue", "blue_light"),
        ("R2 低风险", "文档/原型/内部脚本：lint、快测、密钥扫描；轻量流程；不得接生产数据或凭据", "grey", "grey_light"),
    ]
    x = 0.65
    for title, desc, col, tint in tiers:
        w = 3.88
        shape(s, x, 1.32, w, 0.93, fill=tint, line=col, radius=0.08, line_w=1.05)
        add_text(s, x + 0.17, 1.4, w - 0.3, 0.27, title, 12.3, col, True)
        add_text(s, x + 0.17, 1.71, w - 0.32, 0.47, desc, 9.1, "text", line_spacing=1.06)
        x += w + 0.18
    cols = [
        ("硬阻断｜确定性证据", "navy", "teal_light", "navy", [
            "构建 / 必需测试失败", "真实密钥 / 禁用许可证", "确认的可利用高危漏洞", "缺少必需评审 / 批准过期", "R0 缺发布证据或回滚方案"]),
        ("告警 + 人裁决", "orange_light", "navy", "orange", [
            "语义逻辑 / 边界 / 并发风险", "架构、可读性、设计取舍", "测试是否验证了业务意图", "AI 评审的发现与置信度"]),
        ("只能由具名的人负责", "teal_light", "navy", "teal_dark", [
            "R0 发布与上线批准", "风险接受 / 例外批准", "应急绕过 / 事故根因", "AI 产品高风险验收"]),
    ]
    x = 0.65
    for title, tint, title_col, accent, items in cols:
        w = 3.88
        shape(s, x, 2.48, w, 3.28, fill=tint, line=None, radius=0.07)
        header_col = accent if accent in ("navy", "teal_dark", "orange") else accent
        shape(s, x, 2.48, w, 0.56, fill=header_col, line=None, radius=0.08)
        add_text(s, x + 0.19, 2.57, w - 0.3, 0.3, title, 13.2, "white", True)
        text_col = "white" if tint == "navy" else "text"
        bullet_col = "teal_light" if tint == "navy" else accent
        yy = 3.26
        for it in items:
            add_text(s, x + 0.22, yy, 0.14, 0.25, "•", 12, bullet_col, True)
            add_text(s, x + 0.44, yy - 0.01, w - 0.58, 0.38, it, 11.7, text_col, False, line_spacing=1.12)
            yy += 0.45
        x += w + 0.18
    shape(s, 0.65, 5.98, 12.03, 0.53, fill="orange_light", line=None, radius=0.1)
    add_text(s, 0.9, 6.08, 11.5, 0.3,
             "起点：只对新增/修改代码启用质量预算；存量设祖父基线；先影子 → 再告警 → 再阻断；误报高自动降级。",
             12.1, "navy", True)
    add_text(s, 0.68, 6.58, 11.95, 0.22,
             "GitHub 已在 2026-09 开放可选的 Copilot 审批（公开预览，默认关闭）；能力可用 ≠ 风险可接受：我们建议 R0 仍由人负责。",
             9.2, "grey")
    add_footer(s, n, "参考：SLSA、OpenSSF Scorecard、GitHub Docs / Changelog、OWASP CI/CD Top 10；完整说明见报告第 2、6 章。")
    add_notes(s, "机器最适合处理确定性的、可复现的证据；语义问题、架构取舍、风险接受保留给人。R0/R1/R2 是分层，不是放宽底线：密钥、真实高危漏洞、必需评审在所有等级都不能忽略。GitHub 已经提供可选的 AI 审批能力，但默认关闭；我们的建议是 R0 仍由具名的人负责。")


def slide_asset_path(prs, n):
    s = new_slide(prs)
    add_header(s, n, "10 / From skills to gates", "把已有资产做成产品：从个人 Skill 到可阻断规则")
    stages = [
        ("1", "规范化", "Owner · 版本 · 接口 · 变更记录", "orange"),
        ("2", "集中化", "统一入口，输出机器可判定", "blue"),
        ("3", "影子运行", "真实 PR 只记录，用私测校准", "teal"),
        ("4", "达标阻断", "过门槛，只卡新增，可随时降级", "navy"),
    ]
    x = 0.65
    for i, (num, title, sub, col) in enumerate(stages):
        w = 2.88
        shape(s, x, 1.34, w, 0.88, fill="white", line=col, radius=0.1, line_w=1.25)
        badge(s, x + 0.15, 1.52, 0.43, num, fill=col, size=12)
        add_text(s, x + 0.72, 1.43, w - 0.8, 0.28, title, 13.2, col, True)
        add_text(s, x + 0.72, 1.77, w - 0.8, 0.32, sub, 9.4, "grey", line_spacing=1.05)
        if i < 3:
            add_text(s, x + w - 0.07, 1.63, 0.22, 0.25, "›", 18, "grey", True)
        x += w + 0.17
    data = [
        ["已有资产", "门禁化后的第一步", "关键判据 / 不要做什么"],
        ["dedataproject", "模板 → Schema、链接、必备字段机器校验；作为评审与测试生成的上下文。", "不按字数/页数；按风险决定文档深度。"],
        ["代码评审 Skill", "统一 rubric：位置、证据、严重级、置信度；PR 默认评论，不冒充批准。", "先过私测；高置信窄类才可阻断。"],
        ["测试生成 Skill", "只把能编译、稳定、能杀变异/抓注入缺陷的测试纳入回归。", "不看用例数；覆盖率高 ≠ 断言强。"],
        ["规范检查 Skill", "能形式化的转 lint / policy；专家判断留给人工评审。", "不把长篇建议包装成‘自动门禁’。"],
    ]
    add_table(s, 0.65, 2.42, 12.03, 3.33, data, [2.05, 5.25, 4.73], font_size=10.6, header_size=11.0,
              row_fills=("white", "blue_light"), row_h=[0.4, 0.72, 0.72, 0.72, 0.72])
    shape(s, 0.65, 5.98, 12.03, 0.54, fill="navy", line=None, radius=0.1)
    add_text(s, 0.9, 6.08, 11.5, 0.3, "Skill 不是门禁。门禁 = 政策 + 证据 + 判决 + 责任。", 14.0, "white", True)
    add_text(s, 0.68, 6.61, 11.95, 0.22,
             "验证思路：先让测试通过编译/稳定性过滤，再看变异杀伤或注入缺陷检出；模型、Prompt、规则变更后都要重跑私测。",
             9.2, "grey")
    add_footer(s, n, "依据：DORA 2026 建议把 AI 反馈前移到作者；Meta TestGen-LLM 的构建/稳定性/覆盖过滤；Google 小批量与 OWNER 评审。")
    add_notes(s, "现有资产不是推翻重来，而是按四级路径晋级。dedataproject 做可验证契约；代码评审先评论不批准；测试生成以缺陷检出和稳定性为目标，不以数量/覆盖率；规范检查能转确定性规则的就不要靠模型。晋级到阻断必须过私测，只卡新增代码，并且可以降级。")


def slide_eval(prs, n):
    s = new_slide(prs)
    add_header(s, n, "11 / Evaluation & calibration", "评测先于晋级：一致率只是门槛之一，不是正确性证明")
    shape(s, 0.65, 1.32, 5.45, 1.55, fill="navy", line=None, radius=0.07)
    add_text(s, 0.92, 1.42, 1.2, 0.35, "“", 42, "teal", True)
    add_text(s, 0.94, 1.79, 4.9, 0.38, "“80% 一致”可能是表面偏好", 20, "white", True)
    add_text(s, 0.94, 2.2, 4.85, 0.55,
             "Kumar 2026：MT-Bench 多数一致来自长度/格式偏好；去掉表面线索后，真正质量判断可降到接近随机。[KUMAR26]",
             9.3, "muted", line_spacing=1.15)
    bullets = [
        ("LLM 评审有偏差", "位置、冗长、自我偏好；高风险不能用单次分数挡住。", "orange"),
        ("覆盖率高 ≠ 测试强", "TestBench 报告行覆盖约 92.51%，变异杀伤约 26.10%。[TESTBENCH25]", "blue"),
        ("AI 测试先过滤再送审", "Meta TestGen-LLM：73% 被接受，但只有 11.5% 的目标类改进。[META-TESTGEN]", "teal"),
        ("私测资产", "真实 PR / 事故 + 缺陷注入 + 难负例；150—300 例起步；双标仲裁；锁定留出；季度更新。", "green"),
    ]
    yy = 3.02
    for title, desc, col in bullets:
        shape(s, 0.7, yy + 0.07, 0.07, 0.63, fill=col, line=None, radius=0.02)
        add_text(s, 0.92, yy - 0.01, 4.95, 0.25, title, 11.4, col, True)
        add_text(s, 0.92, yy + 0.25, 4.95, 0.4, desc, 9.2, "text", line_spacing=1.1)
        yy += 0.75
    shape(s, 6.35, 1.32, 6.33, 2.05, fill="blue_light", line="blue", radius=0.07, line_w=1.1)
    add_text(s, 6.62, 1.46, 5.7, 0.27, "建议阶段  ADVISORY", 10, "blue", True)
    add_text(s, 6.62, 1.78, 5.7, 0.35, "可以提示，不阻断合并", 17.5, "navy", True)
    add_text(s, 6.62, 2.22, 5.75, 0.72,
             "总体一致率 ≥80%　·　κ ≥0.60　·　严重缺陷召回 ≥90%\n只发评论 / 建议；必须可解释、可反馈、可撤回。",
             11.4, "text", line_spacing=1.25)
    shape(s, 6.35, 3.52, 6.33, 2.23, fill="navy", line=None, radius=0.07)
    add_text(s, 6.62, 3.67, 5.7, 0.27, "窄范围阻断  BLOCKING", 10, "teal_light", True)
    add_text(s, 6.62, 3.98, 5.7, 0.35, "只对新增代码、只对达标类别", 17.5, "white", True)
    add_text(s, 6.62, 4.42, 5.75, 0.82,
             "阻断精确率 ≥95%　·　类别召回 ≥90%　·　严重缺陷召回 ≥95%\n一致率 ≥90%　·　κ ≥0.70",
             11.3, "white", line_spacing=1.28)
    add_text(s, 6.62, 5.23, 5.75, 0.3,
             "样本：每拟阻断类别 ≥50 个正例 + 200 个对照；报告置信区间。", 9.1, "muted")
    add_text(s, 6.48, 5.93, 6.05, 0.24, "晋级路径：影子 → 告警 → 窄阻断 → 可一键降级", 11.1, "teal_dark", True)
    add_text(s, 0.68, 6.39, 12.0, 0.24, "以上为本报告建议初值，不是行业标准；每次换模型、提示词或规则都要在锁定留出集上重测。", 10.0, "orange", True)
    add_footer(s, n, "来源：Zheng et al. 2023；Kumar 2026；TestBench 2025；Meta TestGen-LLM；本报告第 7 章。")
    add_notes(s, "评测是门禁的裁判。先讲为什么一致率不够：早期 MT-Bench 的 80% 一致有表面偏好问题；LLM 裁判还存在位置、冗长、自我偏好；高覆盖率也可能没有强断言。我们的建议：建议阶段 80%/κ0.6/严重召回 90%，阻断阶段精确率 95%、严重召回 95%，而且只对新增代码的窄类别阻断。私测集 150—300 例起步，每个阻断类别至少 50 正例、200 对照，双标仲裁、锁定留出、季度更新。这些是我们建议的内部初值，不是行业标准。")


def slide_metrics(prs, n):
    s = new_slide(prs)
    add_header(s, n, "12 / Measurement & operations", "度量与运营：五组指标相互制衡，不造“单一质量分”")
    groups = [
        ("A  交付结果", "navy", ["DORA 五项：变更前置时间 / 部署频率 / 失败部署恢复时间 / 变更失败率 / 部署返工率", "严重缺陷逃逸"]),
        ("B  门禁有效性", "teal", ["有效拦截（按严重度）", "建议 / 阻断精确率", "严重缺陷召回", "人工抽检漏放行"]),
        ("C  覆盖与执行", "blue", ["应纳入仓库覆盖率", "必需检查执行率", "豁免率 / 到期率", "无记录绕过率"]),
        ("D  流程与体验", "orange", ["首次反馈 P50 / P95", "管道时长 / 脆弱测试率", "季度开发者调查", "规则可用性 / 信任"]),
        ("E  AI 专项", "green", ["评测集精确率 / 召回", "Judge 一致率 / κ", "变异杀伤增量", "每条有效发现成本"]),
    ]
    x = 0.65
    for title, col, items in groups:
        w = 2.31
        shape(s, x, 1.34, w, 3.15, fill="white", line="border", radius=0.07)
        shape(s, x, 1.34, w, 0.5, fill=col, line=None, radius=0.1)
        add_text(s, x + 0.13, 1.43, w - 0.18, 0.28, title, 11.4, "white", True)
        yy = 2.0
        for it in items:
            add_text(s, x + 0.15, yy, 0.11, 0.2, "·", 12, col, True)
            add_text(s, x + 0.29, yy - 0.02, w - 0.38, 0.66, it, 9.7, "text", line_spacing=1.13)
            yy += 0.7 if len(it) > 20 else 0.52
        x += w + 0.12
    shape(s, 0.65, 5.14, 7.4, 1.05, fill="teal_light", line=None, radius=0.08)
    add_text(s, 0.9, 5.26, 6.95, 0.25, "北极星（不是单一分数）", 9.5, "teal_dark", True)
    add_text(s, 0.9, 5.52, 6.95, 0.55, "在可接受的等待与负担下，让生产变更具有可验证的质量证据，并减少本可更早发现的缺陷逃逸。", 13.0, "teal_dark", True, line_spacing=1.15)
    shape(s, 8.2, 5.14, 4.48, 1.05, fill="navy", line=None, radius=0.07)
    add_text(s, 8.44, 5.24, 4.05, 0.25, "三条纪律", 9.5, "teal_light", True)
    add_text(s, 8.44, 5.52, 4.05, 0.56, "不搞个人排行\n生成量 / token / 建议采纳率不是质量", 11.4, "white", True, line_spacing=1.17)
    add_text(s, 0.68, 6.4, 12.0, 0.42,
             "统一定义：拦截率 ≠ 有效拦截；误报分“发现误报 / 阻断误伤”；绕过率包含管理员绕过、过期豁免与所有跳过方式。",
             10.6, "orange", True)
    add_footer(s, n, "DORA 五项口径按官方指南；其余为本报告建议指标，需在 Q1 统一账本与定义。")
    add_notes(s, "度量按五组看：交付结果（DORA 五项 + 严重缺陷逃逸）、门禁有效性、覆盖与执行、流程体验、AI 专项。重点区分执行率和覆盖率；拦截率不等于有效拦截；误报分建议误报和阻断误伤；绕过包括管理员、过期豁免、静默跳过。不要个人排行，不要 token/生成量。北极星不是单一分数，而是验证有效性与速度的平衡。")


def slide_roadmap(prs, n):
    s = new_slide(prs)
    add_header(s, n, "13 / Roadmap 2027", "2027 路线图：四个季度，按可验证的退出标准收口")
    img = ASSETS / "fig_10_roadmap.png"
    w = 10.78
    h = w * 1090 / 2000
    s.shapes.add_picture(str(img), Inches((SW - w) / 2), Inches(1.23), width=Inches(w), height=Inches(h))
    add_footer(s, n)
    add_notes(s, "Q1：资产盘点、风险分级 v0、1—2 个试点仓库、至少 3 项确定性检查在服务端强制、评测集种子；Q2：质量仓库/CLI/CI 模板/看板 v1，≥50% 范围内生产仓库，私有评测集 v1，DORA 基线冻结；Q3：R0/R1 100% 基线覆盖，仅卡新增，至少 1 类 AI 规则过门槛后窄阻断，例外/绕过月报；Q4：常态化运营、年度复审、价值年报、2028 计划。每季以退出标准收口，不以‘上线了一个工具’收口。")


def slide_investment(prs, n):
    s = new_slide(prs)
    add_header(s, n, "14 / What it takes", "投入建议：约 2.0—2.2 个增量 FTE，先复用、后采购")
    shape(s, 0.65, 1.32, 6.05, 4.12, fill="white", line="border", radius=0.07)
    add_text(s, 0.94, 1.52, 4.9, 0.26, "推荐方案 B｜核心增量投入", 10.2, "teal", True)
    add_text(s, 0.9, 1.8, 5.3, 0.95, "2.0—2.2", 47, "orange", True)
    add_text(s, 4.0, 2.22, 2.35, 0.34, "个增量 FTE", 17, "navy", True)
    add_text(s, 0.94, 2.79, 5.35, 0.45, "不含各组规则管家约 10%—20% 的兼职工时；可由现有骨干转任/借调。", 10.3, "grey")
    bx, by, bw, bh = 0.94, 3.35, 5.5, 0.5
    segs = [("平台 / CI", 1.0, "blue"), ("QA / 评测", 0.5, "teal"), ("数据", 0.2, "green"), ("安全", 0.2, "red"), ("产品 / 变革", 0.3, "orange")]
    total = 2.2
    xx = bx
    for label, val, col in segs:
        wseg = bw * val / total
        shape(s, xx, by, wseg, bh, fill=col, line=None, radius=0.03, kind=MSO_SHAPE.RECTANGLE)
        xx += wseg
    add_text(s, bx, 3.92, 5.2, 0.22, "0 ————————— 2.2 个 FTE", 8.3, "grey")
    yy = 4.35
    for i, (label, val, col) in enumerate(segs):
        cx = bx + (i % 3) * 1.86
        cy = yy + (i // 3) * 0.5
        shape(s, cx, cy + 0.07, 0.13, 0.13, fill=col, line=None, radius=0.04, kind=MSO_SHAPE.RECTANGLE)
        add_text(s, cx + 0.22, cy, 1.7, 0.26, f"{label}  {val:.1f}", 10.5, "text", False)
    right = [
        ("先复用", "SCM/CI 原生规则 + 现有/开源扫描；把门禁做成一条可复制的黄金路径。", "teal", "teal_light"),
        ("再采购", "AI 评审/修复先做 4—6 周盲测；看精确率、严重召回、误报、延迟、每条有效发现成本。", "orange", "orange_light"),
        ("不自建", "SCM/CI 引擎、SAST 引擎、基础模型；AI 修复只开 PR，人审复扫后再合入。", "red", "red_light"),
    ]
    yy = 1.33
    for title, desc, col, tint in right:
        shape(s, 6.98, yy, 5.7, 1.2, fill=tint, line=None, radius=0.08)
        line(s, 6.98, yy, 0.08, 1.2, col)
        add_text(s, 7.22, yy + 0.12, 5.15, 0.28, title, 14, col, True)
        add_text(s, 7.22, yy + 0.48, 5.18, 0.62, desc, 10.6, "text", line_spacing=1.18)
        yy += 1.29
    add_text(s, 7.0, 5.31, 5.62, 0.62, "首版评测约 20—40 人日；工具/模型以询价为准，未测出基线前不承诺精确 ROI。", 10.1, "grey", line_spacing=1.15)
    shape(s, 0.65, 6.17, 12.03, 0.45, fill="navy", line=None, radius=0.1)
    add_text(s, 0.9, 6.25, 11.5, 0.27, "轻量 0.8—1.0 FTE　｜　推荐 2.0—2.2 FTE　｜　加速 3.0—4.0 FTE　—— 若无增编，降低覆盖承诺，不硬撑。", 11.2, "white", True)
    add_footer(s, n, "人员为增量估算，非报价；测算表见工具包。ROI 先算全成本：人、工具、CI、标注、培训、评审等待。")
    add_notes(s, "推荐方案 B：约 2.0—2.2 个增量 FTE，构成是平台/CI 1.0、QA/评测 0.5、数据 0.2、安全 0.2、产品/变革 0.3；各组规则管家另计 10%—20% 工时。轻量 0.8—1.0 只够 2—4 个团队试点，无法承诺全量覆盖；加速 3—4 需要盘点后另议。采购先做 4—6 周真实仓库盲测，不自研基础引擎。评测首版 20—40 人日，不预设精确 ROI。")


def slide_ask(prs, n):
    s = new_slide(prs)
    add_header(s, n, "15 / Decisions requested", "今天请领导拍板的五件事")
    items = [
        ("授权", "把“服务端必需检查 + 例外留痕 + 禁止静默绕过”定为 2027 研发质量基线；Q1 先试点，Q3 覆盖 R0/R1。", "teal"),
        ("组织", "确认 Sponsor；任命 Q-Gate 产品负责人（建议软件工程师zyf）与质量委员会；指定安全 / QA / 算法接口人。", "blue"),
        ("资源", "批准方案 B：2.0—2.2 个增量 FTE + 首轮评测 20—40 人日；各组规则管家时间进计划。", "orange"),
        ("边界", "AI 不做 R0 唯一批准人；AI 评审/测试默认建议，达标后仅窄范围阻断；AI 审批试点另立项。", "red"),
        ("机制", "先立基线再承诺结果；先评测再阻断；先试点再推广；采购先 PoC 后决策。", "navy"),
    ]
    yy = 1.33
    for i, (title, desc, col) in enumerate(items, 1):
        shape(s, 0.65, yy, 12.03, 0.78, fill="white", line="border", radius=0.07)
        badge(s, 0.86, yy + 0.17, 0.43, i, fill=col, size=13)
        add_text(s, 1.5, yy + 0.13, 1.42, 0.27, title, 12.0, col, True)
        add_text(s, 1.5, yy + 0.41, 10.55, 0.28, desc, 10.8, "text")
        yy += 0.87
    shape(s, 0.65, 5.86, 12.03, 0.6, fill="orange", line=None, radius=0.1)
    add_text(s, 0.92, 5.97, 11.45, 0.34, "建议今天批准：Q1 盘点与试点 + 方案 B；Q2 末用数据复盘，再决定是否全量。", 15.0, "white", True)
    add_text(s, 0.68, 6.62, 12.0, 0.22, "30 天：资产台账 + 1—2 个试点 + 门禁基线 v0　｜　90 天：CI 必需检查 + 私有评测 v0 + 首个季度报告", 9.7, "grey")
    add_footer(s, n)
    add_notes(s, "今天只需要拍五件事：授权、组织、资源、边界、机制。最具体的请求是：批准 Q1 盘点与试点，以及方案 B 的 2.0—2.2 个增量 FTE；Q2 末用数据决定是否全量。若只问一个问题：哪个 R0 仓库愿意做第一个试点？")


def slide_sources(prs, n):
    s = new_slide(prs)
    add_header(s, n, "Appendix / Evidence notes", "证据口径与关键来源")
    shape(s, 0.65, 1.33, 4.6, 1.3, fill="teal_light", line=None, radius=0.08)
    add_text(s, 0.9, 1.46, 4.15, 0.28, "证据分层", 12.5, "teal_dark", True)
    add_text(s, 0.9, 1.78, 4.12, 0.68, "官方标准 / 同行评审 / 官方工程实践 / 行业调查 / 厂商文档。\n事实、推断、待验证项分别表述；不以相关性写因果。", 10.2, "text", line_spacing=1.2)
    shape(s, 0.65, 2.8, 4.6, 1.3, fill="white", line="border", radius=0.08)
    add_text(s, 0.9, 2.93, 4.15, 0.28, "重要提醒", 12.5, "orange", True)
    add_text(s, 0.9, 3.25, 4.12, 0.68, "DORA/METR/Stack Overflow 是特定样本与自报数据；厂商文档只证能力，不证效果；本文门槛初值不是行业标准。", 10.2, "text", line_spacing=1.2)
    shape(s, 0.65, 4.27, 4.6, 1.3, fill="navy", line=None, radius=0.08)
    add_text(s, 0.9, 4.4, 4.15, 0.28, "内部事实边界", 12.5, "teal_light", True)
    add_text(s, 0.9, 4.72, 4.12, 0.68, "现状仅来自需求说明；dedataproject、Skills、使用记录未随附。Q1 盘点后校准团队成熟度与投入。", 10.2, "muted", line_spacing=1.2)
    add_text(s, 0.68, 5.82, 4.5, 0.5, "完整 54 项来源、链接与证据边界见：\nWord 报告附录 A / Excel 工具包“来源索引”", 9.3, "grey", line_spacing=1.2)
    shape(s, 5.55, 1.33, 7.13, 5.2, fill="white", line="border", radius=0.07)
    add_text(s, 5.82, 1.48, 6.55, 0.28, "关键来源（完整清单 54 项）", 12.4, "navy", True)
    sources = [
        ("DORA 2025 / 2026", "State of AI-assisted Software Development；Balancing AI tensions；ROI of AI"),
        ("METR 2025 / 2026", "Early-2025 AI productivity RCT；2026 experiment update"),
        ("Google / Stack Overflow", "Google enterprise RCT (2024)；Developer Survey 2025"),
        ("Level Up! 2026", "arXiv:2611.18939 — AI-driven challenges to code review"),
        ("Standards", "NIST SP 800-218 v1.1；OWASP SAMM；OpenSSF Scorecard；SLSA v1.2；ISO/IEC 25010"),
        ("AI governance", "NIST AI RMF / GenAI Profile；ISO/IEC 42001；OWASP LLM Top 10 2025；CAC 相关规定"),
        ("Company practices", "Google Engineering Practices / SEG；Microsoft SDL；GitHub Docs / Changelog；AWS Builders’ Library；Meta CACM / TestGen-LLM"),
        ("Evaluation research", "Zheng et al. 2023；Kumar 2026；TestBench 2025；SWE-bench Verified（OpenAI 2026）；SWE-bench+"),
        ("Product capabilities", "SonarQube quality gates / AI Code Assurance；Semgrep；Snyk；GitHub CodeQL / Copilot Autofix 等"),
    ]
    yy = 1.92
    for key, title in sources:
        add_text(s, 5.82, yy, 1.62, 0.25, key, 9.15, "teal_dark", True)
        add_text(s, 7.48, yy - 0.01, 5.0, 0.32, title, 9.1, "text", line_spacing=1.05)
        yy += 0.48
    add_text(s, 5.82, 6.12, 6.5, 0.24, "可点击的完整 URL、发布日期与用途：报告附录 A + Excel 来源索引。", 8.8, "grey")
    add_footer(s, n, "检索截至 2026-12-23。本材料是内部讨论稿，不构成法律意见或厂商背书。")
    add_notes(s, "这只是附录。若被问到来源，强调：我们没有引用二手软文来证明头部公司效果；产品文档只说明能力，不等于采用或效果；DORA/METR 等是特定样本的相关性或实验证据，不把相关性写成因果。团队现状也仅依据需求说明，不虚构盘点结果。")


def slides_rest(prs):
    slide_gates(prs, 6)
    slide_standards(prs, 7)
    slide_bigtech(prs, 8)
    slide_team(prs, 9)
    slide_blueprint(prs, 10)
    slide_decisions(prs, 11)
    slide_asset_path(prs, 12)
    slide_eval(prs, 13)
    slide_metrics(prs, 14)
    slide_roadmap(prs, 15)
    slide_investment(prs, 16)
    slide_ask(prs, 17)
    slide_sources(prs, 18)


if __name__ == "__main__":
    _base.slides_rest = slides_rest
    _base.build()
