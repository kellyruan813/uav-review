# -*- coding: utf-8 -*-
"""新增文献下载：MDPI 走 mdpi-res，其余走 OA 直链"""
import json, os, re, subprocess, time

BASE = os.environ.get("AGBASE", r"D:\study\无人机\农业作业类型文献_2026-11-30")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

MDPI = {"2077-0472": "agriculture", "2073-4395": "agronomy", "2504-446X": "drones",
        "2075-1702": "machines", "1424-8220": "sensors", "2311-7524": "horticulturae",
        "2076-3417": "applsci", "2079-9292": "electronics", "2073-4395": "agronomy",
        "2073-4395 ": "agronomy"}

def mdpi_res(url):
    m = re.search(r"mdpi\.com/(\d{4}-\d{3}[\dX])/(\d+)/(\d+)/(\d+)/pdf", url)
    if not m:
        return None
    issn, vol, iss, art = m.groups()
    slug = MDPI.get(issn)
    if not slug:
        return None
    v2 = vol.zfill(2)
    a5 = art.zfill(5)
    stem = f"{slug}-{v2}-{a5}"
    return f"https://mdpi-res.com/d_attachment/{slug}/{stem}/article_deploy/{stem}.pdf"

def try_dl(url, path):
    r = subprocess.run(["curl", "-sS", "-L", "--max-time", "150", "-A", UA,
                        "-H", "Accept: application/pdf,*/*", "-o", path, "-w", "%{http_code}", url],
                       capture_output=True, text=True)
    code = r.stdout.strip()
    size = os.path.getsize(path) if os.path.exists(path) else 0
    ok = False
    if size > 20000:
        with open(path, "rb") as f:
            ok = f.read(5) == b"%PDF-"
    return ok, code, size

def pages(path):
    try:
        from pypdf import PdfReader
        return len(PdfReader(path).pages)
    except Exception:
        return -1

def run(spec):
    tdir = os.path.join(BASE, spec["type"])
    os.makedirs(tdir, exist_ok=True)
    path = os.path.join(tdir, spec["file"])
    if os.path.exists(path) and pages(path) > 0:
        print("  skip exists", spec["file"], pages(path)); return True
    urls = []
    for u in spec["urls"]:
        urls.append(u)
        mr = mdpi_res(u)
        if mr:
            urls.insert(0, mr)
    for u in urls:
        ok, code, size = try_dl(u, path)
        if ok:
            n = pages(path)
            if n > 0:
                print(f"  OK {spec['file']} {n}p {size//1024}KB  <- {u[:80]}")
                return True
        if os.path.exists(path):
            os.remove(path)
        print(f"  x {code} {u[:90]}")
        time.sleep(0.5)
    return False

if __name__ == "__main__":
    spec = json.load(open(os.path.join(BASE, "_cand", "new_spec.json"), encoding="utf-8"))
    bad = []
    for s in spec:
        print(s["type"], s["file"])
        if not run(s):
            bad.append(s["file"])
    print("FAILED:", bad)
