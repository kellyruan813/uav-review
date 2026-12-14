# -*- coding: utf-8 -*-
"""定向补充检索：① 喷头构型与旋翼下洗 ② 飞行轨迹与喷洒控制 ③ 实时变量喷施闭环"""
import json, os, time, urllib.parse, subprocess

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "_cand")
UA = "WorkBuddy-Research/1.0 (mailto:research@example.edu)"

GROUPS = {
    "A_nozzle_downwash": [
        "UAV spraying nozzle configuration",
        "rotor downwash spray deposition unmanned aerial vehicle",
        "nozzle arrangement aerial spraying uniformity",
        "rotor wake droplet deposition UAV plant protection",
        "spray boom nozzle spacing UAV deposition",
    ],
    "B_flight_spray_control": [
        "UAV aerial spraying trajectory tracking",
        "spray control unmanned aerial vehicle path following",
        "flight speed spray rate control aerial application",
        "UAV attitude spray deposition control",
        "coverage path planning aerial spraying UAV",
    ],
    "C_vra_closedloop": [
        "UAV variable rate spraying closed-loop control",
        "real-time variable rate spray drone PWM",
        "prescription map variable spraying UAV control",
        "site-specific aerial spraying control system",
        "variable rate application unmanned aerial sprayer sensor",
    ],
}


def get(url):
    for _ in range(3):
        r = subprocess.run(["curl", "-sS", "-L", "--max-time", "45", "-A", UA, url],
                           capture_output=True, text=True, encoding="utf-8", errors="ignore")
        try:
            return json.loads(r.stdout)
        except Exception:
            time.sleep(2)
    return None


def inv2abs(inv):
    if not inv:
        return ""
    pos = [(i, w) for w, idxs in inv.items() for i in idxs]
    pos.sort()
    return " ".join(w for _, w in pos)


out = {}
for g, qs in GROUPS.items():
    rows = []
    for q in qs:
        url = ("https://api.openalex.org/works?search=" + urllib.parse.quote(q) +
               "&filter=type:article,from_publication_date:2016-01-01"
               "&sort=relevance_score:desc&per-page=30&mailto=research@example.edu")
        d = get(url)
        if not d:
            print("!! fail", q)
            continue
        for w in d.get("results", []):
            doi = (w.get("doi") or "").replace("https://doi.org/", "").lower()
            if not doi:
                continue
            loc = w.get("best_oa_location") or {}
            rows.append({
                "doi": doi,
                "title": (w.get("title") or "").strip(),
                "year": w.get("publication_year"),
                "cites": w.get("cited_by_count"),
                "venue": ((w.get("primary_location") or {}).get("source") or {}).get("display_name", ""),
                "oa": bool(loc.get("pdf_url")),
                "pdf": loc.get("pdf_url") or "",
                "license": loc.get("license") or "",
                "abstract": inv2abs(w.get("abstract_inverted_index"))[:1400],
                "q": q,
            })
        print(g, q, len(d.get("results", [])))
        time.sleep(0.3)
    seen = {}
    for r in rows:
        k = r["doi"]
        if k not in seen or (r["oa"] and not seen[k]["oa"]):
            seen[k] = r
    vals = sorted(seen.values(), key=lambda x: (not x["oa"], -(x["cites"] or 0)))
    out[g] = vals
    print(f"== {g}: {len(vals)} unique, OA {sum(1 for v in vals if v['oa'])}")

json.dump(out, open(os.path.join(OUT, "supp_cand.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
