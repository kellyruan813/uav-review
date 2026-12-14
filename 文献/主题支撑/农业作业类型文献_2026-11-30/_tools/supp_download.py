# -*- coding: utf-8 -*-
"""下载补充 15 篇 PDF，校验文件头与页数"""
import json, os, re, subprocess

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
OUT = os.path.join(BASE, "08_喷施构型与控制补充")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
items = json.load(open(os.path.join(BASE, "_cand", "supp_meta.json"), encoding="utf-8"))

ABBR = {"International Journal of Agricultural and Biological Engineering": "IJABE",
        "Computers and Electronics in Agriculture": "COMPAG",
        "PLOS ONE": "PLoSONE", "Frontiers in Plant Science": "FrontPlantSci",
        "Agriculture": "Agriculture", "Drones": "Drones", "Sensors": "Sensors",
        "Science of The Total Environment": "STOTEN", "Applied Sciences": "ApplSci",
        "Scientific Reports": "SciRep"}


def safe(s):
    return re.sub(r"[^\w\u4e00-\u9fa5-]+", "", s.replace(" ", "-"))[:40]


for it in items:
    d = os.path.join(OUT, it["dir"])
    os.makedirs(d, exist_ok=True)
    fa = (it.get("authors") or ["Unknown"])[0].split()[-1]
    abbr = ABBR.get(it.get("journal", ""), "J")
    kw = safe(it["title"].split(":")[0])[:34]
    fn = f"{it['code']}_{fa}{it.get('year','')}_{abbr}_{kw}.pdf"
    path = os.path.join(d, fn)
    if os.path.exists(path) and os.path.getsize(path) > 60000:
        it["pdf"] = path
        print("skip", it["code"], os.path.getsize(path))
        continue
    url = it["pdf_url"]
    r = subprocess.run(["curl", "-sS", "-L", "--max-time", "150",
                        "-A", UA, "-e", "https://www.google.com/",
                        "-o", path, "-w", "%{http_code} %{size_download}", url],
                       capture_output=True, text=True, encoding="utf-8", errors="ignore")
    code = r.stdout.strip()
    ok = False
    if os.path.exists(path):
        with open(path, "rb") as f:
            head = f.read(5)
        ok = head == b"%PDF-" and os.path.getsize(path) > 60000
    if not ok and os.path.exists(path):
        os.remove(path)
    it["pdf"] = path if ok else ""
    print(it["code"], code, "OK" if ok else "FAIL")

json.dump(items, open(os.path.join(BASE, "_cand", "supp_meta.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("downloaded", sum(1 for x in items if x.get("pdf")))
