# -*- coding: utf-8 -*-
"""清空继承的沙箱代理后，单篇试探翻译后端是否可用"""
import glob, os, subprocess, sys, time

EXE = r"D:/zotero-pdf2zh/server/zotero-pdf2zh-next-venv/Scripts/pdf2zh.exe"
CFG = r"D:/zotero-pdf2zh/server/config/config.toml"
BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"

env = dict(os.environ)
for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy"):
    env.pop(k, None)

pdf = glob.glob(os.path.join(BASE, "05_生长调控", "*.pdf"))[0]
print("PDF:", os.path.basename(pdf), flush=True)

for backend in (["--siliconflowfree"], ["--bing"]):
    tag = backend[0].lstrip("-")
    outdir = os.path.join(BASE, "_probe", tag)
    os.makedirs(outdir, exist_ok=True)
    cmd = [EXE, pdf] + backend + ["--qps", "20", "--output", outdir,
                                  "--lang-in", "en", "--lang-out", "zh-CN",
                                  "--config-file", CFG,
                                  "--watermark-output-mode", "no_watermark",
                                  "--no-mono"]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="ignore", cwd=os.path.dirname(EXE),
                           env=env, timeout=200)
        rc, out, err = p.returncode, p.stdout or "", p.stderr or ""
    except subprocess.TimeoutExpired as e:
        rc, out, err = "TIMEOUT", (e.stdout or b"").decode("utf-8", "ignore") if isinstance(e.stdout, bytes) else (e.stdout or ""), ""
    outs = glob.glob(os.path.join(outdir, "*.pdf"))
    print(f"### {tag} rc={rc} {int(time.time()-t0)}s produced={len(outs)}", flush=True)
    print("   tail:", (out or "")[-400:].replace("\n", " "), flush=True)
    if outs:
        print("   files:", [os.path.basename(x) for x in outs], flush=True)
        break
