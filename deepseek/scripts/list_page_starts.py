from pypdf import PdfReader
from pathlib import Path

r = PdfReader("work/preview_report.pdf")
out = []
for i, p in enumerate(r.pages):
    txt = (p.extract_text() or "").replace("\n", " | ")
    out.append(f"p{i+1}: {txt[:140]}")
Path("work/page_starts.txt").write_text("\n".join(out), encoding="utf-8")
