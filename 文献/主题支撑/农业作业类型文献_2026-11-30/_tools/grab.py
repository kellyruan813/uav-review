# -*- coding: utf-8 -*-
"""按关键词在指定文献的按页文本里抓证据片段，输出 页码 + 上下文。"""
import json, re, sys, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = os.path.join(BASE, "_cand", "text")


def load(code):
    p = os.path.join(TEXT, code + ".json")
    return json.load(open(p, encoding="utf-8"))


def grab(code, pats, win=150, maxn=2, pages=None):
    d = load(code)
    print("=" * 20, code, d.get("title", "")[:70])
    for pat in pats:
        n = 0
        for pg in d["pages"]:
            if pages and pg["p"] not in pages:
                continue
            t = re.sub(r"\s+", " ", pg["t"])
            for m in re.finditer(pat, t, re.I):
                print("p%s|%s| %s" % (pg["p"], pat, t[max(0, m.start() - 70):m.start() + win]))
                n += 1
                if n >= maxn:
                    break
            if n >= maxn:
                break
        if n == 0:
            print("   -- no match:", pat)


if __name__ == "__main__":
    code = sys.argv[1]
    pats = sys.argv[2].split("||")
    win = int(sys.argv[3]) if len(sys.argv) > 3 else 150
    maxn = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    grab(code, pats, win, maxn)
