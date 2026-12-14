# -*- coding: utf-8 -*-
"""下载新增候选 PDF，校验 %PDF 与页数"""
import json, os, re, subprocess

BASE = os.environ.get("AGBASE", r"D:\study\无人机\农业作业类型文献_2026-11-30")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

def dl(url, path):
    r = subprocess.run(["curl", "-sS", "-L", "--max-time", "120", "-A", UA,
                        "-H", "Accept: application/pdf,*/*", "-o", path, "-w", "%{http_code}"],
                       capture_output=True, text=True)
    code = r.stdout.strip()
    ok = False
    if os.path.exists(path) and os.path.getsize(path) > 20000:
        with open(path, "rb") as f:
            ok = f.read(5) == b"%PDF-"
    return ok, code, os.path.getsize(path) if os.path.exists(path) else 0

def pages(path):
    try:
        from pypdf import PdfReader
        return len(PdfReader(path).pages)
    except Exception as e:
        return -1

if __name__ == "__main__":
    items = json.load(open(os.path.join(BASE, "_cand", "resolved.json"), encoding="utf-8"))
    print(len(items), "items")
