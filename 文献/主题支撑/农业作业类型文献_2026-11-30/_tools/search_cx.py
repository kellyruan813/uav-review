# -*- coding: utf-8 -*-
"""Crossref 相关性检索 -> OpenAlex 批量补 OA PDF 链接"""
import json, os, time, urllib.parse, subprocess, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "_cand")
os.makedirs(OUT, exist_ok=True)
UA = "WorkBuddy-Research/1.0 (mailto:research@example.edu)"

TYPES = {
    "01": ["unmanned aerial spraying system plant protection deposition drift",
           "UAV pesticide spraying variable rate nozzle droplet",
           "agricultural drone spray application canopy deposition"],
    "02": ["UAV aerial seeding rice direct seeding drone",
           "unmanned aerial vehicle sowing seed metering device",
           "drone seeding germination uniformity field"],
    "03": ["UAV granular fertilizer spreading application uniformity",
           "unmanned aerial vehicle variable rate fertilization crop",
           "aerial topdressing drone fertilizer distribution"],
    "04": ["UAV artificial pollination drone pollen",
           "unmanned aerial vehicle pollination kiwifruit date palm",
           "aerial pollination mechanism flower drone"],
    "05": ["aerial robot tree pruning UAV manipulator",
           "UAV crop thinning topping end effector",
           "drone pruning branches aerial manipulator"],
    "06": ["aerial manipulator fruit harvesting UAV grasping",
           "drone fruit picking end effector orchard",
           "unmanned aerial vehicle harvesting robot canopy"],
    "07": ["aerial manipulator agricultural contact operation",
           "UAV canopy sampling manipulation agriculture",
           "aerial robotic manipulation farming task payload"],
}

def curl_json(url):
    for _ in range(3):
        r = subprocess.run(["curl", "-sS", "-L", "--max-time", "45", "-A", UA, url],
                           capture_output=True, text=True, encoding="utf-8", errors="ignore")
        try:
            return json.loads(r.stdout)
        except Exception:
            time.sleep(2)
    return None

def crossref(q, rows=25):
    url = ("https://api.crossref.org/works?query.bibliographic=" + urllib.parse.quote(q) +
           "&rows=%d&select=DOI,title,issued,container-title,is-referenced-by-count,type,abstract" % rows +
           "&filter=from-pub-date:2014-01-01,type:journal-article&mailto=research@example.edu")
    d = curl_json(url)
    if not d:
        return []
    out = []
    for it in d["message"]["items"]:
        t = (it.get("title") or [""])[0]
        if not t:
            continue
        out.append({
            "doi": it["DOI"].lower(),
            "title": re.sub(r"\s+", " ", t).strip(),
            "year": (it.get("issued", {}).get("date-parts") or [[None]])[0][0],
            "venue": (it.get("container-title") or [""])[0],
            "cites": it.get("is-referenced-by-count", 0),
            "abstract": re.sub(r"<[^>]+>", " ", it.get("abstract", "") or "")[:1500],
        })
    return out

def oa_map(dois):
    """OpenAlex 批量取 OA 链接"""
    res = {}
    for i in range(0, len(dois), 40):
        chunk = dois[i:i + 40]
        f = "doi:" + "|".join(chunk)
        url = ("https://api.openalex.org/works?filter=" + urllib.parse.quote(f, safe=":|") +
               "&per-page=50&select=doi,open_access,best_oa_location,locations")
        d = curl_json(url)
        if not d:
            continue
        for w in d.get("results", []):
            doi = (w.get("doi") or "").replace("https://doi.org/", "").lower()
            best = (w.get("open_access") or {}).get("oa_url") or ""
            pdfs = []
            for loc in (w.get("locations") or []):
                if loc.get("pdf_url"):
                    pdfs.append(loc["pdf_url"])
            if (w.get("best_oa_location") or {}).get("pdf_url"):
                pdfs.insert(0, w["best_oa_location"]["pdf_url"])
            res[doi] = {"oa": bool(w.get("open_access", {}).get("is_oa")),
                        "oa_url": best, "pdfs": list(dict.fromkeys(pdfs))}
        time.sleep(0.3)
    return res

allout = {}
for code, queries in TYPES.items():
    rows = {}
    for q in queries:
        for r in crossref(q):
            k = r["doi"]
            if k not in rows:
                rows[k] = r
        time.sleep(0.5)
    m = oa_map(list(rows))
    for k, r in rows.items():
        info = m.get(k, {})
        r["oa"] = info.get("oa", False)
        r["oa_url"] = info.get("oa_url", "")
        r["pdfs"] = info.get("pdfs", [])
    vals = sorted(rows.values(), key=lambda x: (len(x["pdfs"]) == 0, -(x["cites"] or 0)))
    allout[code] = vals
    json.dump(vals, open(os.path.join(OUT, f"cx_{code}.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"== {code}: {len(vals)} unique, 有PDF链接 {sum(1 for v in vals if v['pdfs'])}")

json.dump(allout, open(os.path.join(OUT, "cx_all.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
