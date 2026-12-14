# -*- coding: utf-8 -*-
"""把每篇 PDF 按页抽取文本，存 _cand/text/{code}.json（页号从 1 起）"""
import json, os, re
from pypdf import PdfReader

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
OUT = os.path.join(BASE, "_cand", "text")
os.makedirs(OUT, exist_ok=True)

rows = json.load(open(os.path.join(BASE, "_cand", "rows_final.json"), encoding="utf-8"))
ok = fail = 0
for r in rows:
    code, p = r["code"], r["pdf"]
    dst = os.path.join(OUT, code + ".json")
    if os.path.exists(dst):
        ok += 1
        continue
    if not p or not os.path.exists(p):
        continue
    try:
        rd = PdfReader(p)
        pages = []
        for i, pg in enumerate(rd.pages, 1):
            t = pg.extract_text() or ""
            t = re.sub(r"[ \t]+", " ", t)
            t = re.sub(r"\n{2,}", "\n", t)
            pages.append({"p": i, "t": t})
        json.dump({"code": code, "title": r["title"], "n": len(pages), "pages": pages},
                  open(dst, "w", encoding="utf-8"), ensure_ascii=False)
        ok += 1
        print(f"OK {code} {len(pages)}p")
    except Exception as e:
        fail += 1
        print(f"FAIL {code} {e}")
print("done", ok, "fail", fail)
