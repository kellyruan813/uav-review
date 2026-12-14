# -*- coding: utf-8 -*-
"""抽取补充 15 篇文本；缺全文的写空占位"""
import json, os, re
import pymupdf

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
OUT = os.path.join(BASE, "_cand", "text")
os.makedirs(OUT, exist_ok=True)
items = json.load(open(os.path.join(BASE, "_cand", "supp_meta.json"), encoding="utf-8"))

# 手工补记实际文件名（下载脚本命名规则与手工下载不同）
MANUAL = {
    "01-11": "08_喷施构型与控制补充/A_喷头构型与旋翼下洗/01-11_Tang2017_IJABE_downwash-airflow.pdf",
    "01-14": "08_喷施构型与控制补充/A_喷头构型与旋翼下洗/01-14_Maruccio2023_FrontPlantSci_nozzle-arrangement-angle.pdf",
    "01-25": "08_喷施构型与控制补充/C_实时变量喷施闭环/01-25_Talaviya2022_SciRep_real-time-precision-spraying.pdf",
}

for it in items:
    code = it["code"]
    p = it.get("pdf") or ""
    if not p or not os.path.exists(p):
        p2 = os.path.join(BASE, MANUAL.get(code, ""))
        p = p2 if os.path.exists(p2) else p
    dst = os.path.join(OUT, code + ".json")
    if not p or not os.path.exists(p):
        json.dump({"code": code, "title": it["title"], "n": 0, "pages": []},
                  open(dst, "w", encoding="utf-8"), ensure_ascii=False)
        print("EMPTY", code)
        continue
    try:
        d = pymupdf.open(p)
        pages = []
        for i, pg in enumerate(d, 1):
            t = pg.get_text() or ""
            t = re.sub(r"[ \t]+", " ", t)
            t = re.sub(r"\n{2,}", "\n", t)
            pages.append({"p": i, "t": t})
        json.dump({"code": code, "title": it["title"], "n": len(pages), "pages": pages},
                  open(dst, "w", encoding="utf-8"), ensure_ascii=False)
        it["pdf"] = p
        print("OK", code, len(pages), "p")
    except Exception as e:
        print("FAIL", code, e)

json.dump(items, open(os.path.join(BASE, "_cand", "supp_meta.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
