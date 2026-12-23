from pypdf import PdfReader
from pathlib import Path

r = PdfReader("work/preview_report.pdf")
terms = ["为什么是现在：AI 改变了质量的经济学", "业界通用门禁：从“检查清单”到“受控决策”",
         "标准与框架地图：各自解决什么", "头部公司怎么建：六个可核对的样本",
         "团队现状：有“个人实践资产”", "目标架构：Q-Gate 团队统一门禁",
         "评测集与 AI 判断的可信度", "度量与运营：用一组相互制衡", "组织与协同：中心定义",
         "2027 年 BP：路线图、投入与收益承诺", "权威来源索引", "可直接采用的模板",
         "盘点与访谈提纲", "术语表"]
out = []
for term in terms:
    hits = []
    for i, p in enumerate(r.pages):
        txt = p.extract_text() or ""
        if term in txt:
            hits.append(i + 1)
    out.append(f"{term}: {hits[:5]}")
Path("work/page_index.txt").write_text("\n".join(out), encoding="utf-8")
print("pages", len(r.pages))
