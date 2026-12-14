# -*- coding: utf-8 -*-
"""串行调用 pdf2zh 生成中英对照双栏 PDF（清空沙箱代理，单篇限时）"""
import glob, os, subprocess, sys, time

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
EXE = r"D:/zotero-pdf2zh/server/zotero-pdf2zh-next-venv/Scripts/pdf2zh.exe"
CFG = r"D:/zotero-pdf2zh/server/config/config.toml"
LOG = os.path.join(BASE, "_cand", "pdf2zh.log")
PER_FILE_TIMEOUT = 900

ENV = dict(os.environ)
for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy"):
    ENV.pop(k, None)


def dual_of(pdf):
    """已生成的 dual 文件（同目录 _zh 下、同名主干）"""
    outdir = os.path.join(os.path.dirname(pdf), "_zh")
    stem = os.path.splitext(os.path.basename(pdf))[0]
    hits = glob.glob(os.path.join(outdir, stem + "*.dual.pdf"))
    return hits


def pages(p):
    try:
        from pypdf import PdfReader
        return len(PdfReader(p).pages)
    except Exception:
        return -1


def run(pdf):
    outdir = os.path.join(os.path.dirname(pdf), "_zh")
    os.makedirs(outdir, exist_ok=True)
    cmd = [EXE, pdf, "--siliconflowfree", "--qps", "60", "--output", outdir,
           "--lang-in", "en", "--lang-out", "zh-CN", "--config-file", CFG,
           "--watermark-output-mode", "no_watermark", "--no-mono"]
    t0 = time.time()
    rc, tail = None, ""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="ignore", cwd=os.path.dirname(EXE), env=ENV,
                           timeout=PER_FILE_TIMEOUT)
        rc, tail = p.returncode, (p.stdout or "")[-1200:]
    except subprocess.TimeoutExpired:
        rc, tail = "TIMEOUT", ""
    outs = dual_of(pdf)
    with open(LOG, "a", encoding="utf-8") as lf:
        lf.write(f"\n=== {os.path.basename(pdf)} rc={rc} {int(time.time()-t0)}s "
                 f"out={[os.path.basename(o) for o in outs]}\n{tail}\n")
    return rc, outs, int(time.time() - t0)


if __name__ == "__main__":
    pdfs = []
    for tp in sorted(glob.glob(os.path.join(BASE, "0*_*"))):
        if not os.path.isdir(tp):
            continue
        pdfs += sorted(glob.glob(os.path.join(tp, "*.pdf")))
    print("total", len(pdfs), flush=True)
    fails = []
    for i, f in enumerate(pdfs, 1):
        if dual_of(f):
            print(f"[{i}/{len(pdfs)}] exists  {os.path.basename(f)}", flush=True)
            continue
        print(f"[{i}/{len(pdfs)}] translate {os.path.basename(f)}", flush=True)
        rc, outs, sec = run(f)
        if outs:
            src, dst = pages(f), pages(outs[0])
            flag = "OK" if dst == src else f"PAGE_MISMATCH {src}->{dst}"
            print(f"    {flag} {sec}s {os.path.basename(outs[0])}", flush=True)
        else:
            fails.append(os.path.basename(f))
            print(f"    FAIL rc={rc} {sec}s", flush=True)
    print("DONE fails=", len(fails), fails, flush=True)
