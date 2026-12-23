from pypdf import PdfReader
from pathlib import Path

r = PdfReader("work/preview_report.pdf")
out = []
for i, p in enumerate(r.pages):
    txt = (p.extract_text() or "").strip()
    if len(txt) < 300:
        out.append(f"=== p{i+1} chars={len(txt)} ===\n{txt[:500]}")
Path("work/page_fill.txt").write_text("\n\n".join(out), encoding="utf-8")
print("wrote page_fill", len(out))
