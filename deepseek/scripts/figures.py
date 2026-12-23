# -*- coding: utf-8 -*-
"""Generate clean Chinese report diagrams with Pillow (no matplotlib required)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)

REG = r"C:\Windows\Fonts\msyh.ttc"
BOLD = r"C:\Windows\Fonts\msyhbd.ttc"

NAVY = "#102A43"
NAVY_2 = "#1E3A5F"
TEAL = "#0B8F8C"
TEAL_DARK = "#0A6E6C"
TEAL_LIGHT = "#E2F4F2"
BLUE = "#2D5F8A"
BLUE_LIGHT = "#E6F0F8"
ORANGE = "#D9791A"
ORANGE_LIGHT = "#FFF1DE"
RED = "#B84A42"
RED_LIGHT = "#FDECEA"
GREEN = "#2F7D5A"
GREEN_LIGHT = "#E7F3EC"
GREY = "#627D98"
GREY_LIGHT = "#EEF3F7"
BORDER = "#CFDCE6"
WHITE = "#FFFFFF"
BG = "#F8FAFC"


def F(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, size=size)


def rounded(draw, box, radius=24, fill=WHITE, outline=None, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def text(draw, xy, s, font, fill=NAVY, anchor="la", spacing=10, align="left"):
    draw.multiline_text(xy, s, font=font, fill=fill, anchor=anchor, spacing=spacing, align=align)


def center_text(draw, box, lines, font_sizes, colors=None, gap=10, bold=None, y_offset=0):
    """lines: list of str; font_sizes: list[int] or int."""
    n = len(lines)
    if isinstance(font_sizes, int):
        font_sizes = [font_sizes] * n
    elif len(font_sizes) == 1 and n > 1:
        font_sizes = font_sizes * n
    elif len(font_sizes) < n:
        font_sizes = font_sizes + [font_sizes[-1]] * (n - len(font_sizes))
    if colors is None:
        colors = [NAVY] * n
    elif len(colors) == 1 and n > 1:
        colors = colors * n
    elif len(colors) < n:
        colors = colors + [colors[-1]] * (n - len(colors))
    if bold is None:
        bold = [True] + [False] * (n - 1)
    if isinstance(bold, bool):
        bold = [bold] * n
    elif len(bold) == 1 and n > 1:
        bold = bold * n
    elif len(bold) < n:
        bold = bold + [bold[-1]] * (n - len(bold))
    fonts = [F(font_sizes[i], bold[i]) for i in range(n)]
    heights = []
    for i, ln in enumerate(lines):
        bb = draw.textbbox((0, 0), ln, font=fonts[i])
        heights.append(bb[3] - bb[1])
    total_h = sum(heights) + gap * (n - 1)
    x0, y0, x1, y1 = box
    y = y0 + (y1 - y0 - total_h) / 2 + y_offset
    for i, ln in enumerate(lines):
        bb = draw.textbbox((0, 0), ln, font=fonts[i])
        w = bb[2] - bb[0]
        draw.text((x0 + (x1 - x0 - w) / 2, y - bb[1]), ln, font=fonts[i], fill=colors[i])
        y += heights[i] + gap


def wrap_chars(s, n):
    return "\n".join(s[i:i + n] for i in range(0, len(s), n))


def arrow(draw, start, end, fill=NAVY, width=7, head=24):
    x1, y1 = start
    x2, y2 = end
    draw.line([(x1, y1), (x2, y2)], fill=fill, width=width)
    dx, dy = x2 - x1, y2 - y1
    length = (dx * dx + dy * dy) ** 0.5
    if length == 0:
        return
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    bx, by = x2 - ux * head, y2 - uy * head
    draw.polygon([(x2, y2), (bx + px * head * 0.55, by + py * head * 0.55),
                  (bx - px * head * 0.55, by - py * head * 0.55)], fill=fill)


def fig_logic():
    W, H = 2000, 840
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # left lane
    rounded(d, (55, 85, 590, 400), radius=28, fill=BLUE_LIGHT, outline=BLUE, width=3)
    rounded(d, (55, 85, 590, 160), radius=28, fill=BLUE)
    d.rectangle((55, 135, 590, 160), fill=BLUE)
    center_text(d, (55, 85, 590, 160), ["AI for SE｜AI 辅助研发"], [34], [WHITE], bold=True)
    center_text(d, (55, 177, 590, 390), [
        "需求 → 设计 → 编码 → 评审",
        "测试 → 发布 → 运行反馈",
        "作者、Agent、人工评审者、发布者",
        "关注：变更质量与交付结果",
    ], [25, 25, 24, 24], [NAVY, NAVY, GREY, NAVY], gap=12, bold=[True, True, False, False])
    # right lane
    rounded(d, (1410, 85, 1945, 400), radius=28, fill=TEAL_LIGHT, outline=TEAL, width=3)
    rounded(d, (1410, 85, 1945, 160), radius=28, fill=TEAL)
    d.rectangle((1410, 135, 1945, 160), fill=TEAL)
    center_text(d, (1410, 85, 1945, 160), ["SE for AI｜AI 产品与 Agent"], [34], [WHITE], bold=True)
    center_text(d, (1410, 177, 1945, 390), [
        "模型 · 提示词 · 检索 · 数据 · 工具调用",
        "AI 产品团队、算法、测试、业务 Owner",
        "关注：输出、行为与运行时风险",
    ], [24, 24, 24], [NAVY, GREY, NAVY], gap=22, bold=[True, False, False])
    # center control plane
    rounded(d, (690, 65, 1310, 420), radius=36, fill=NAVY)
    center_text(d, (690, 90, 1310, 165), ["Q-Gate 统一控制面"], [48], [WHITE], bold=True)
    center_text(d, (690, 160, 1310, 210), ["同一套质量语言，不依赖个人自觉"], [25], ["#C8D6E5"])
    chips = [("质量契约", "#2C4A67"), ("资产与版本", "#2C4A67"),
             ("规则与执行", "#226A78"), ("评测与证据", "#226A78")]
    for i, (label, col) in enumerate(chips):
        cx = 730 + (i % 2) * 270
        cy = 240 + (i // 2) * 82
        rounded(d, (cx, cy, cx + 250, cy + 60), radius=16, fill=col)
        center_text(d, (cx, cy, cx + 250, cy + 60), [label], [26], [WHITE], bold=True)
    # arrows to center
    arrow(d, (600, 240), (680, 240), fill=BLUE, width=9, head=26)
    arrow(d, (1400, 240), (1320, 240), fill=TEAL, width=9, head=26)
    # bottom outcome bar
    rounded(d, (360, 535, 1640, 705), radius=34, fill=WHITE, outline=TEAL, width=4)
    center_text(d, (360, 535, 1640, 705), [
        "有证据，才放行；有风险，能阻断；有例外，必留痕；有结果，再改进"
    ], [38], [TEAL_DARK], bold=True)
    arrow(d, (1000, 430), (1000, 525), fill=NAVY, width=9, head=26)
    # bottom small notes
    center_text(d, (180, 750, 1820, 810), [
        "质量契约 · 可执行检查 · 私有评测集 · 统一证据账本    →    面向 2027 的团队质量基础设施"
    ], [27], [GREY], bold=False)
    im.save(OUT / "fig_0_logic.png", quality=95)


def fig_gates():
    W, H = 2000, 1060
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    gates = [
        ("G0", "需求与设计", "人工主导", ["文档 Schema 校验", "风险分级与验收标准", "R0：威胁建模", "数据 / AI 影响评估"], ORANGE, ORANGE_LIGHT),
        ("G1", "作者侧", "快速反馈", ["IDE / Agent", "pre-commit", "格式化 · lint · 快测", "建议，不是控制边界"], GREY, GREY_LIGHT),
        ("G2", "PR / MR 门", "服务端强制", ["构建 · 单测", "差异覆盖率", "SAST · SCA · 密钥", "许可证 · 必需评审", "AI 评审只作辅助评论"], NAVY, "#E9EFF5"),
        ("G3", "合并 / 集成", "服务端强制", ["最新基线 · 合并队列", "契约 / 回归 / E2E", "数据迁移检查", "脆弱测试有主有期"], BLUE, BLUE_LIGHT),
        ("G4", "发布门", "风险适配", ["预发冒烟 · 回滚方案", "SBOM · 来源证明", "制品签名", "R0：人工批准与安全证据"], TEAL, TEAL_LIGHT),
        ("G5", "运行反馈", "监控 + 人工", ["金丝雀 · SLO", "错误预算", "自动暂停 / 回滚", "事故回流规则与评测"], RED, RED_LIGHT),
    ]
    card_w, gap = 286, 40
    x0 = 52
    top = 180
    # pipeline base line
    d.line([(70, 125), (1920, 125)], fill=BORDER, width=5)
    for i, (gid, title, tag, bullets, col, tint) in enumerate(gates):
        x = x0 + i * (card_w + gap)
        # connecting arrow above
        if i > 0:
            arrow(d, (x - gap + 4, 125), (x - 4, 125), fill=GREY, width=5, head=18)
        rounded(d, (x, top, x + card_w, top + 435), radius=26, fill=tint, outline=col, width=3)
        rounded(d, (x, top, x + card_w, top + 78), radius=26, fill=col)
        d.rectangle((x, top + 48, x + card_w, top + 78), fill=col)
        center_text(d, (x, top, x + card_w, top + 78), [f"{gid}  {title}"], [30], [WHITE], bold=True)
        # tag capsule
        rounded(d, (x + 40, top + 100, x + card_w - 40, top + 154), radius=27, fill=WHITE, outline=col, width=2)
        center_text(d, (x + 40, top + 100, x + card_w - 40, top + 154), [tag], [25], [col], bold=True)
        center_text(d, (x + 10, top + 170, x + card_w - 10, top + 425), bullets, [22], [NAVY], gap=20, bold=False)
    # andon band
    rounded(d, (52, 678, 1948, 832), radius=26, fill="#E7F5F4", outline=TEAL, width=3)
    rounded(d, (52, 678, 340, 832), radius=26, fill=TEAL)
    d.rectangle((290, 678, 340, 832), fill=TEAL)
    center_text(d, (52, 678, 340, 832), ["G-AI", "横向专项"], [30, 42], [WHITE, WHITE], gap=6, bold=True)
    center_text(d, (375, 678, 1920, 832), [
        "AI 产品 / Agent 的独立评测门：版本化评测集 · 红队 · 上线前后回归 · 运行时护栏 · 漂移监控",
        "代码通过 ≠ 输出正确；高风险场景必须由具名的人作出最终验收结论"
    ], [29, 27], [TEAL_DARK, NAVY], gap=18, bold=[True, False])
    # legend
    lx = 110
    legend = [("建议 / 反馈", GREY), ("服务端强制", NAVY), ("人必须负责", ORANGE), ("运行自动止损", RED)]
    for label, col in legend:
        d.ellipse((lx, 905, lx + 25, 930), fill=col)
        d.text((lx + 38, 900), label, font=F(24), fill=GREY)
        lx += 330
    center_text(d, (100, 965, 1900, 1040), ["目标：把机器能判的交给机器，把人的判断留给真正重要的事"], [26], [GREY], bold=False)
    im.save(OUT / "fig_2_gates.png", quality=95)


def fig_blueprint():
    W, H = 2000, 1230
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # governance bar
    rounded(d, (60, 45, 1940, 150), radius=24, fill=NAVY)
    center_text(d, (60, 45, 1940, 150), [
        "治理与责任层｜Sponsor · Q-Gate 产品负责人 · 质量委员会 · 领域规则管家 · 仓库 / 服务 Owner"
    ], [31], [WHITE], bold=True)
    # control plane
    rounded(d, (60, 185, 1330, 590), radius=28, fill=WHITE, outline=NAVY, width=3)
    center_text(d, (60, 185, 1330, 260), ["控制面：唯一事实源、版本、准入与发布"], [34], [NAVY], bold=True)
    assets = [("规范契约", "dedataproject 模板\nSchema · 可验收性", ORANGE, ORANGE_LIGHT),
              ("Skills / 提示词", "薄宿主适配\n声明式清单 + 评测", BLUE, BLUE_LIGHT),
              ("可执行规则", "测试 · 扫描 · 策略\nCI 必需检查 / 工具", TEAL, TEAL_LIGHT),
              ("私有评测集", "真实缺陷 · 难负例\n留出集 · Judge 校准", GREEN, GREEN_LIGHT)]
    for i, (title, sub, col, tint) in enumerate(assets):
        x = 92 + i * 305
        rounded(d, (x, 285, x + 278, 552), radius=20, fill=tint, outline=col, width=2)
        rounded(d, (x, 285, x + 278, 352), radius=20, fill=col)
        d.rectangle((x, 326, x + 278, 352), fill=col)
        center_text(d, (x, 285, x + 278, 352), [title], [27], [WHITE], bold=True)
        center_text(d, (x + 8, 370, x + 270, 540), sub.split("\n"), [24, 22], [NAVY, GREY], gap=16, bold=[True, False])
    # evidence plane
    rounded(d, (1370, 185, 1940, 590), radius=28, fill="#EFF9F8", outline=TEAL, width=3)
    center_text(d, (1370, 195, 1940, 265), ["证据与运营面"], [34], [TEAL_DARK], bold=True)
    items = ["门禁事件账本：run / rule / version / decision", "指标看板：DORA、有效性、执行、体验", "误报申诉与人工裁决", "豁免 / 绕过：限时、批准、到期", "评测反馈：晋级、降级、事故回灌"]
    for i, s in enumerate(items):
        y = 288 + i * 54
        d.ellipse((1400, y + 9, 1418, y + 27), fill=TEAL)
        d.text((1432, y), s, font=F(23), fill=NAVY)
    # arrows between layers
    for x in (690, 1000, 1560):
        d.line((x, 592, x, 642), fill=BORDER, width=4)
    arrow(d, (1000, 595), (1000, 645), fill=NAVY, width=7, head=20)
    # four loops
    loops = [
        ("A  作者内环", "秒—分钟", "IDE · 编码 Agent · pre-commit", "同源规则，先修复后送审", BLUE, BLUE_LIGHT),
        ("B  合并门环", "分钟—小时", "PR/MR · CI 必需检查 · 合并队列", "第一控制边界 + 人工评审", NAVY, "#E9EFF5"),
        ("C  发布运行环", "小时—天", "CD · 金丝雀 · SLO · 回滚", "用生产结果继续判质量", RED, RED_LIGHT),
        ("D  评测学习环", "周—季度", "私测 · 影评 · 事故复盘 · 校准", "决定规则晋级 / 降级", GREEN, GREEN_LIGHT),
    ]
    for i, (title, cadence, line1, line2, col, tint) in enumerate(loops):
        x = 60 + i * 472
        rounded(d, (x, 700, x + 440, 940), radius=24, fill=tint, outline=col, width=3)
        center_text(d, (x + 20, 720, x + 420, 775), [title], [31], [col], bold=True)
        center_text(d, (x + 20, 775, x + 420, 815), [cadence], [22], [GREY], bold=False)
        center_text(d, (x + 14, 827, x + 426, 920), [line1, line2], [23, 23], [NAVY, NAVY], gap=14, bold=[True, False])
        if i < 3:
            arrow(d, (x + 444, 820), (x + 468, 820), fill=GREY, width=5, head=17)
    # bottom feedback band
    rounded(d, (60, 1000, 1940, 1155), radius=26, fill=NAVY)
    center_text(d, (60, 1000, 1940, 1155), [
        "证据闭环：每条判决 → 账本 → 指标 / 申诉 / 事故 → 规则与评测更新 → 再执行",
        "原则：确定性证据优先 · 服务端强制 · 风险分层 · 例外留痕 · 评测先于晋级"
    ], [30, 26], [WHITE, "#C8D6E5"], gap=18, bold=[True, False])
    im.save(OUT / "fig_6_blueprint.png", quality=95)


def fig_roadmap():
    W, H = 2000, 1090
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    cols_x = [370, 780, 1190, 1600]
    col_w = 380
    # headers
    headers = [("Q1", "盘点与试点"), ("Q2", "产品化与扩面"), ("Q3", "强制化与 AI 晋级"), ("Q4", "常态化与价值证明")]
    for i, (q, t) in enumerate(headers):
        x = cols_x[i]
        rounded(d, (x, 45, x + col_w, 155), radius=22, fill=NAVY if i == 0 else (BLUE if i == 1 else (TEAL if i == 2 else GREEN)))
        center_text(d, (x, 45, x + col_w, 155), [f"{q}  {t}"], [29], [WHITE], bold=True)
    rows = [
        ("治理与资产", NAVY, "#E9EFF5", [
            ["存量台账 · 风险分级", "v0"],
            ["资产注册表", "Owner / 版本"],
            ["规则管家 · 培训交接"],
            ["年度复审 · 规则清理"],
        ]),
        ("平台\n与 CI", BLUE, BLUE_LIGHT, [
            ["试点必需检查", "证据账本 MVP"],
            ["统一 CLI / CI 模板", "看板 v1"],
            ["R0 / R1 全部强制", "CODEOWNERS 审批"],
            ["SLO 复盘 · 审计", "常态运行"],
        ]),
        ("评测与\nAI 晋级", TEAL, TEAL_LIGHT, [
            ["评测种子", "标注手册 v0"],
            ["私有评测集 v1", "影子运行"],
            ["达标 AI 规则", "窄范围阻断"],
            ["重校准 · 降级 / 复用"],
        ]),
        ("价值与运营", ORANGE, ORANGE_LIGHT, [
            ["启动 DORA / 缺陷", "基线测量"],
            ["Q2 基线冻结", "体验调查 v1"],
            ["月度委员会 · 周报", "修复闭环"],
            ["年报 · 2028 计划", "投资决策"],
        ]),
    ]
    lane_top = 205
    lane_h = 165
    lane_gap = 20
    for r, (name, col, tint, cells) in enumerate(rows):
        y = lane_top + r * (lane_h + lane_gap)
        # lane label
        rounded(d, (55, y, 335, y + lane_h), radius=22, fill=col)
        center_text(d, (55, y, 335, y + lane_h), name.split("\n"), [29], [WHITE], gap=10, bold=True)
        for c in range(4):
            x = cols_x[c]
            rounded(d, (x, y, x + col_w, y + lane_h), radius=22, fill=tint, outline=col, width=2)
            # milestone small circles in a vertical accent
            d.rounded_rectangle((x + 20, y + 30, x + 29, y + lane_h - 30), radius=4, fill=col)
            # center wrapped text
            center_text(d, (x + 48, y + 18, x + col_w - 18, y + lane_h - 18), cells[c], [25], [NAVY], gap=16, bold=True)
    # bottom note
    rounded(d, (55, 980, 1980 - 20, 1048), radius=18, fill="#E7F5F4", outline=TEAL, width=2)
    center_text(d, (75, 980, 1950, 1048), ["季度收口看“可验证的退出标准”，不以“上线了一个工具”作为完成"], [27], [TEAL_DARK], bold=True)
    im.save(OUT / "fig_10_roadmap.png", quality=95)


if __name__ == "__main__":
    fig_logic()
    fig_gates()
    fig_blueprint()
    fig_roadmap()
    for p in sorted(OUT.glob("fig_*.png")):
        print(p.name, p.stat().st_size)
