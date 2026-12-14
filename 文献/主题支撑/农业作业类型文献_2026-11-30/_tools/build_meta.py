# -*- coding: utf-8 -*-
"""构建总表元数据：已有 31 条 + 新增 14 条"""
import json, os, re, subprocess, time

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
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

def inv2abs(inv):
    if not inv:
        return ""
    pos = []
    for w, idxs in inv.items():
        for i in idxs:
            pos.append((i, w))
    return " ".join(w for _, w in sorted(pos))

def meta(doi):
    d = cj("https://api.crossref.org/works/" + doi)
    o = cj("https://api.openalex.org/works/doi:" + doi)
    out = {"doi": doi}
    if d:
        m = d["message"]
        out["title"] = (m.get("title") or [""])[0]
        out["year"] = str((m.get("issued", {}).get("date-parts") or [[""]])[0][0] or "")
        out["journal"] = (m.get("container-title") or [""])[0]
        out["volume"] = m.get("volume", "") or ""
        out["issue"] = m.get("issue", "") or ""
        out["page"] = (m.get("page", "") or "").replace("–", "-")
        out["authors"] = [((a.get("given") or "") + " " + (a.get("family") or "")).strip()
                          for a in (m.get("author") or [])]
        out["type"] = m.get("type", "")
        out["abstract"] = re.sub(r"<[^>]+>", " ", m.get("abstract", "") or "").strip()
    if o:
        out["cites"] = o.get("cited_by_count")
        out["retracted"] = o.get("is_retracted")
        out["oa"] = (o.get("open_access") or {}).get("oa_status")
        out["abstract"] = out.get("abstract") or inv2abs(o.get("abstract_inverted_index"))
        src = ((o.get("primary_location") or {}).get("source") or {})
        out["publisher"] = src.get("host_organization_name") or ""
        issns = src.get("issn_l") or ""
        out["issn"] = issns
    return out

# existing codes -> 作业类型
EXIST = {
 "A-05": "01", "A-06": "01", "A-07": "01", "A-08": "01", "A-09": "01",
 "A-10": "01", "A-11": "01", "B-02": "01",
 "G01": "06", "G02": "06", "G03": "06", "G04": "06", "G05": "06",
 "G06": "04", "G07": "04", "G22": "04", "G23": "04", "G24": "04", "G25": "04",
 "G15": "05", "G16": "05", "G17": "05",
 "G08": "07", "G09": "07", "G10": "07", "G11": "07", "G12": "07",
 "G13": "07", "G14": "07", "G18": "07", "G21": "07",
}

NEW = [
 ("01-09", "01", "10.3390/drones6120383"),
 ("01-10", "01", "10.1007/s11119-024-10155-8"),
 ("02-01", "02", "10.3390/agriculture16050584"),
 ("02-02", "02", "10.3390/app10248854"),
 ("02-03", "02", "10.3390/drones6100303"),
 ("03-01", "03", "10.3390/agriculture12071019"),
 ("03-02", "03", "10.3390/agronomy13102661"),
 ("03-03", "03", "10.3390/drones9010016"),
 ("03-04", "03", "10.3390/agronomy16060662"),
 ("04-07", "04", "10.3390/machines10050364"),
 ("04-08", "04", "10.3390/agronomy13051351"),
 ("05-04", "05", "10.1186/s40638-017-0073-3"),
 ("06-06", "06", "10.3390/s19194253"),
]

existing = json.load(open(os.path.join(BASE, "_cand", "existing_sel.json"), encoding="utf-8"))
ex_by_code = {r["编号"]: r for r in existing}

items = []
for code, tp in EXIST.items():
    r = ex_by_code[code]
    m = meta(r["DOI"].strip().lower())
    m.update({"code": code, "tp": tp, "grade": r["分级"], "index": r["收录"],
              "index_note": r["收录备注"], "orig_src": "已有"})
    items.append(m)
    print(code, m.get("year"), m.get("journal", "")[:30], "|", (m.get("title") or "")[:50])
    time.sleep(0.2)

for code, tp, doi in NEW:
    m = meta(doi)
    m.update({"code": code, "tp": tp, "grade": "", "index": "", "index_note": "", "orig_src": "新增"})
    items.append(m)
    print(code, m.get("year"), m.get("journal", "")[:30], "|", (m.get("title") or "")[:50])
    time.sleep(0.2)

json.dump(items, open(os.path.join(BASE, "_cand", "master.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("total", len(items))
