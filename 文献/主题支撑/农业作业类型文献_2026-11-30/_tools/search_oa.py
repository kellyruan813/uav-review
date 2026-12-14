# -*- coding: utf-8 -*-
"""按 7 类农业作业类型检索 OpenAlex，输出候选（含 OA PDF 链接）"""
import json, os, sys, time, urllib.parse, subprocess, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "_cand")
os.makedirs(OUT, exist_ok=True)
UA = "WorkBuddy-Research/1.0 (mailto:research@example.edu)"

TYPES = {
    "01": ["pesticide spraying UAV", "plant protection UAV deposition drift", "unmanned aerial spraying system variable rate"],
    "02": ["aerial seeding UAV", "drone seeding rice", "UAV sowing seed dispersal mechanism"],
    "03": ["fertilizer application UAV", "drone fertilization variable rate nitrogen", "aerial granular fertilizer spreader"],
    "04": ["UAV artificial pollination", "drone pollination mechanism", "aerial pollination kiwifruit date palm"],
    "05": ["aerial robotic pruning", "UAV thinning crop", "drone topping pruning end effector"],
    "06": ["aerial robotic harvesting", "UAV fruit harvesting manipulator", "drone picking end effector"],
    "07": ["agricultural aerial manipulation", "UAV canopy sampling contact", "aerial manipulator agriculture task"],
}

def get(url):
    for i in range(3):
        r = subprocess.run(["curl", "-sS", "-L", "--max-time", "40", "-A", UA, url],
                           capture_output=True, text=True, encoding="utf-8", errors="ignore")
        try:
            return json.loads(r.stdout)
        except Exception:
            time.sleep(2)
    return None

def inv2abs(inv):
    if not inv:
        return ""
    pos = []
    for w, idxs in inv.items():
        for i in idxs:
            pos.append((i, w))
    pos.sort()
    return " ".join(w for _, w in pos)

allrows = {}
for code, queries in TYPES.items():
    rows = []
    for q in queries:
        url = ("https://api.openalex.org/works?search=" + urllib.parse.quote(q) +
               "&filter=type:article,from_publication_date:2014-01-01"
               "&sort=cited_by_count:desc&per-page=25&mailto=research@example.edu")
        d = get(url)
        if not d:
            print("  !! fail", code, q); continue
        for w in d.get("results", []):
            doi = (w.get("doi") or "").replace("https://doi.org/", "").lower()
            if not doi:
                continue
            loc = w.get("best_oa_location") or {}
            rows.append({
                "doi": doi, "title": (w.get("title") or "").strip(),
                "year": w.get("publication_year"), "cites": w.get("cited_by_count"),
                "venue": ((w.get("primary_location") or {}).get("source") or {}).get("display_name", ""),
                "oa": bool(loc.get("pdf_url")), "pdf": loc.get("pdf_url") or "",
                "license": loc.get("license") or "",
                "abstract": inv2abs(w.get("abstract_inverted_index"))[:1200],
                "q": q,
            })
        print(code, q, len(d.get("results", [])))
        time.sleep(0.3)
    # 去重，OA 优先 + 引用量
    seen = {}
    for r in rows:
        k = r["doi"]
        if k not in seen or (r["oa"] and not seen[k]["oa"]):
            seen[k] = r
    vals = sorted(seen.values(), key=lambda x: (not x["oa"], -(x["cites"] or 0)))
    allrows[code] = vals
    json.dump(vals, open(os.path.join(OUT, f"cand_{code}.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"== {code}: {len(vals)} unique, OA {sum(1 for v in vals if v['oa'])}")

json.dump(allrows, open(os.path.join(OUT, "cand_all.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
