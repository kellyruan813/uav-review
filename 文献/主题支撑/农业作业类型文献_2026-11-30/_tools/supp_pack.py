# -*- coding: utf-8 -*-
"""为补充文献生成紧凑精读包：摘要 + 关键句（带页码） + 结论"""
import json, os, re

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
TXT = os.path.join(BASE, "_cand", "text")
OUT = os.path.join(BASE, "_cand", "supp_read")
os.makedirs(OUT, exist_ok=True)

CODES = [f"01-{i}" for i in range(11, 26)]
KEYS = ("nozzle", "downwash", "rotor", "deposition", "droplet", "coverage", "uniformity",
        "CV", "drift", "flow rate", "PWM", "control", "speed", "height", "variable rate",
        "prescription", "solenoid", "response time", "RMSE", "error", "experiment", "field test")


def clean(t):
    t = re.sub(r"\s+", " ", t)
    return t.strip()


for code in CODES:
    p = os.path.join(TXT, code + ".json")
    if not os.path.exists(p):
        continue
    d = json.load(open(p, encoding="utf-8"))
    if not d["pages"]:
        open(os.path.join(OUT, code + ".txt"), "w", encoding="utf-8").write("NO FULLTEXT\n")
        continue
    pages = d["pages"]
    buf = [f"### {code} | {d['title']}\n## p1 摘要区\n"]
    buf.append(clean(pages[0]["t"])[:1700])
    # 关键句：每页挑选命中关键词的句子
    buf.append("\n## 关键句（页码｜原句）\n")
    n = 0
    for pg in pages[1:]:
        sents = re.split(r"(?<=[.;])\s+", clean(pg["t"]))
        hits = [s for s in sents if any(k.lower() in s.lower() for k in KEYS) and 40 < len(s) < 320]
        for s in hits[:3]:
            buf.append(f"p{pg['p']}｜{s}\n")
            n += 1
        if n > 26:
            break
    # 结论
    last = clean(pages[-1]["t"])
    buf.append("\n## 末页/结论区\n" + last[:1100])
    open(os.path.join(OUT, code + ".txt"), "w", encoding="utf-8").write("".join(buf))
    print(code, len("".join(buf)))
