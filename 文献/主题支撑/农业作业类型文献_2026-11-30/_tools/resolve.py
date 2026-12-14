# -*- coding: utf-8 -*-
"""按题目精确解析 DOI + 取 OA PDF 链接"""
import json, os, sys, time, urllib.parse, subprocess

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "WorkBuddy-Research/1.0 (mailto:research@example.edu)"

def cj(url):
    for _ in range(3):
        r = subprocess.run(["curl", "-sS", "-L", "--max-time", "45", "-A", UA, url],
                           capture_output=True, text=True, encoding="utf-8", errors="ignore")
        try:
            return json.loads(r.stdout)
        except Exception:
            time.sleep(2)
    return None

def resolve(title):
    url = ("https://api.crossref.org/works?query.bibliographic=" + urllib.parse.quote(title) +
           "&rows=3&select=DOI,title,issued,container-title,author,volume,issue,page,is-referenced-by-count,abstract"
           "&mailto=research@example.edu")
    d = cj(url)
    if not d or not d["message"]["items"]:
        return None
    it = d["message"]["items"][0]
    doi = it["DOI"].lower()
    oa = cj("https://api.openalex.org/works/doi:" + doi)
    pdfs = []
    if oa:
        locs = [oa.get("best_oa_location") or {}] + (oa.get("locations") or [])
        for loc in locs:
            if loc.get("pdf_url"):
                pdfs.append(loc["pdf_url"])
        pdfs = list(dict.fromkeys(pdfs))
    authors = []
    for a in it.get("author", [])[:12]:
        authors.append(((a.get("given") or "") + " " + (a.get("family") or "")).strip())
    return {
        "query": title, "doi": doi, "title": (it.get("title") or [""])[0],
        "year": (it.get("issued", {}).get("date-parts") or [[None]])[0][0],
        "venue": (it.get("container-title") or [""])[0],
        "volume": it.get("volume", ""), "issue": it.get("issue", ""), "page": it.get("page", ""),
        "authors": authors, "cites": it.get("is-referenced-by-count"),
        "pdfs": pdfs,
        "abstract": (oa or {}).get("abstract") or "",
    }

QUERIES = json.load(open(os.path.join(BASE, "_cand", "queries.json"), encoding="utf-8"))
out = []
for q in QUERIES:
    r = resolve(q)
    out.append(r or {"query": q, "error": True})
    if r:
        print(f"[{q[:40]:40s}] {r['doi']:35s} {r['year']} pdf:{len(r['pdfs'])} {r['title'][:55]}")
    else:
        print("FAIL", q)
    time.sleep(0.4)
json.dump(out, open(os.path.join(BASE, "_cand", "resolved.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
