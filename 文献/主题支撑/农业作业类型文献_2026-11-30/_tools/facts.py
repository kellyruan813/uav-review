# -*- coding: utf-8 -*-
"""从 _cand/text/<code>.json 抽取指定关键词的上下文句子，用于核实 15 字段事实。"""
import json, os, re, sys

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"

STOP = re.compile(r"\s+")


def sents(text):
    t = STOP.sub(" ", text)
    return re.split(r"(?<=[.!?。])\s+", t)


def facts(code, kws, maxn=2, width=230):
    p = os.path.join(BASE, "_cand", "text", f"{code}.json")
    if not os.path.exists(p):
        print(f"===== {code} 无全文")
        return
    d = json.load(open(p, encoding="utf-8"))
    print(f"===== {code} pages={len(d['pages'])}")
    for kw in kws:
        n = 0
        for pg in d["pages"]:
            for s in sents(pg["t"]):
                if kw.lower() in s.lower():
                    s = s.strip()
                    if len(s) < 25:
                        continue
                    print(f"  p{pg['p']} [{kw}] {s[:width]}")
                    n += 1
                    if n >= maxn:
                        break
            if n >= maxn:
                break


if __name__ == "__main__":
    code = sys.argv[1]
    kws = sys.argv[2].split("|")
    maxn = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    facts(code, kws, maxn)
