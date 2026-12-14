# -*- coding: utf-8 -*-
"""按维度探针在 _cand/text/<code>.json 中定位页码与片段，供逐篇精提引用页码。"""
import json, os, re, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROBES = {
    "任务": [r"object", r"target", r"task", r"purpose", r"aim", r"goal"],
    "交互": [r"contact", r"interact", r"touch", r"impact", r"collision"],
    "构型": [r"mechanism", r"prototype", r"designed", r"structure", r"device", r"mounted", r"frame"],
    "创新": [r"novel", r"innovativ", r"compared with", r"advantage", r"improve", r"unlike"],
    "运动学": [r"kinematic", r"denavit", r"workspace", r"degree of freedom"],
    "动力学": [r"dynamic model", r"dynamics", r"lagrange", r"newton-euler", r"equation of motion", r"coupling"],
    "控制": [r"control", r"controller", r"PID", r"algorithm", r"feedback"],
    "验证": [r"experiment", r"test", r"trial", r"field", r"simulation", r"validation"],
    "不足": [r"limitation", r"future work", r"further", r"however", r"drawback", r"shortcoming"],
}


def load(code):
    p = os.path.join(BASE, "_cand", "text", code + ".json")
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding="utf-8"))


def probe(code, dims=None, ctx=110, maxn=2):
    d = load(code)
    if d is None:
        print("==== %s 无全文" % code)
        return
    print("==== %s (%d pages)" % (code, len(d["pages"])))
    for dim, pats in PROBES.items():
        if dims and dim not in dims:
            continue
        seen = []
        for pg in d["pages"]:
            t = re.sub(r"\s+", " ", pg["t"])
            for pat in pats:
                m = re.search(pat, t, re.I)
                if m:
                    s = max(0, m.start() - ctx // 2)
                    e = min(len(t), m.end() + ctx)
                    seg = t[s:e]
                    key = seg[:40]
                    if key in seen:
                        continue
                    seen.append(key)
                    print("  [%s] p%d %s" % (dim, pg["p"], seg))
                    break
            if len(seen) >= maxn:
                break


if __name__ == "__main__":
    dims = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] else None
    for c in sys.argv[2:]:
        probe(c, dims)
