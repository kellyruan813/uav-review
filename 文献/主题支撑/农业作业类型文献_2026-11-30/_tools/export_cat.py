# -*- coding: utf-8 -*-
"""批量导出分类工作簿为 PDF 并报告页数。"""
import os, shutil, sys
import pymupdf
from comtypes.client import CreateObject

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
FILES = [
    "播种类_逐篇精提与横向对比矩阵_2026-12-06.xlsx",
    "施肥类_逐篇精提与横向对比矩阵_2026-12-06.xlsx",
    "喷施类_逐篇精提与横向对比矩阵_2026-12-06.xlsx",
    "授粉类_逐篇精提与横向对比矩阵_2026-12-06.xlsx",
    "修剪类_逐篇精提与横向对比矩阵_2026-12-06.xlsx",
    "冠层采样类_逐篇精提与横向对比矩阵_2026-12-06.xlsx",
    "接触作业原型类_逐篇精提与横向对比矩阵_2026-12-06.xlsx",
]

taskkill = os.system("taskkill /F /IM EXCEL.EXE >nul 2>&1")
app = CreateObject("Excel.Application", dynamic=True)
app.Visible = False
app.DisplayAlerts = False
for i, f in enumerate(FILES):
    src = os.path.join(BASE, f)
    cpy = os.path.join(BASE, "_t%d.xlsx" % i)
    shutil.copy(src, cpy)
    out = os.path.join(BASE, "_pv_" + f.replace(".xlsx", ".pdf"))
    if os.path.exists(out):
        os.remove(out)
    wb = app.Workbooks.Open(cpy)
    wb.ExportAsFixedFormat(0, out)
    wb.Close(False)
    os.remove(cpy)
    d = pymupdf.open(out)
    print(f, "pages", d.page_count)
    print("   first-line per page:", [d[p].get_text().strip().split("\n")[0][:12] for p in range(d.page_count)])
app.Quit()
