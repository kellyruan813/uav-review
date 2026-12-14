# -*- coding: utf-8 -*-
"""为每篇生成精读包：摘要 / 方法 / 实验 / 结论 关键段 + 页码"""
import json, os, re

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
TXT = os.path.join(BASE, "_cand", "text")
OUT = os.path.join(BASE, "_cand", "read")
os.makedirs(OUT, exist_ok=True)

LIG = {"\ufb01": "fi", "\ufb02": "fl", "\ufb00": "ff", "\ufb03": "ffi",
       "\ufb04": "ffl", "\u2019": "'", "\u2013": "-", "\u2014": "-"}


def strip_caps(t):
    """去掉图注/表注行，它们挤占篇幅"""
    out=[]
    for ln in t.splitlines():
        l=ln.strip()
        if re.match(r"^(Figure|Fig\.|Table)\s*\d", l, re.I):
            continue
        if re.match(r"^\(?[a-z]\)?\s*$", l):
            continue
        out.append(ln)
    return "\n".join(out)


def clean(t):
    for k, v in LIG.items():
        t = t.replace(k, v)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"-\s*\n\s*", "", t)
    return re.sub(r"\n{2,}", "\n", t)


def grab(doc, keys, limit, from_p=1):
    """从前到后找含关键词的页，取该页文本前 limit 字符"""
    for pg in doc["pages"]:
        if pg["p"] < from_p:
            continue
        low = pg["t"].lower()
        if any(k in low for k in keys):
            return pg["p"], clean(pg["t"])[:limit]
    return None, ""


rows = json.load(open(os.path.join(BASE, "_cand", "rows_final.json"), encoding="utf-8"))
for r in rows:
    code = r["code"]
    src = os.path.join(TXT, code + ".json")
    if not os.path.exists(src):
        continue
    doc = json.load(open(src, encoding="utf-8"))
    parts = [f"### {code} | {r['title']}", f"JOURNAL: {r['journal']} {r['year']}"]

    # 摘要
    p1 = clean(doc["pages"][0]["t"])
    m = re.search(r"(abstract|ABSTRACT)\s*[:.\-]?\s*(.{200,2200}?)(keywords|Key words|1\.\s*Introduction|INTRODUCTION)",
                  p1, re.I | re.S)
    ab = m.group(2) if m else p1[:1400]
    parts.append(f"\n--- ABSTRACT (p1) ---\n{re.sub(chr(10),' ',ab)[:1600]}")

    # 方法
    p, t = grab(doc, ["materials and methods", "material and method", "2. method",
                      "system design", "methods"], 2600, from_p=1)
    if p:
        parts.append(f"\n--- METHODS (p{p}) ---\n{re.sub(chr(10),' ',t)[:2400]}")

    # 实验/结果
    p2, t2 = grab(doc, ["experiment", "field test", "results and discussion", "results"],
                  1800, from_p=(p or 2) + 1)
    if p2:
        parts.append(f"\n--- EXP/RESULTS (p{p2}) ---\n{re.sub(chr(10),' ',t2)[:1700]}")

    # 结论
    p3, t3 = grab(doc, ["conclusion", "conclusions"], 1900, from_p=(p2 or p or 2))
    if p3:
        parts.append(f"\n--- CONCLUSION (p{p3}) ---\n{re.sub(chr(10),' ',t3)[:1700]}")

    open(os.path.join(OUT, code + ".txt"), "w", encoding="utf-8").write("\n".join(parts))
    print(code, len("\n".join(parts)))
