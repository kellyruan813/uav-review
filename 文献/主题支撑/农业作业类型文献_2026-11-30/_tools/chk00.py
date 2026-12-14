# -*- coding: utf-8 -*-
"""检查各分类工作簿 00 页的行高累计与分页断点。"""
import os, sys, openpyxl

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
FILES = sys.argv[1:] or [
    "播种类_逐篇精提与横向对比矩阵_2026-12-06.xlsx",
    "施肥类_逐篇精提与横向对比矩阵_2026-12-06.xlsx",
    "喷施类_逐篇精提与横向对比矩阵_2026-12-06.xlsx",
    "授粉类_逐篇精提与横向对比矩阵_2026-12-06.xlsx",
    "修剪类_逐篇精提与横向对比矩阵_2026-12-06.xlsx",
    "冠层采样类_逐篇精提与横向对比矩阵_2026-12-06.xlsx",
    "接触作业原型类_逐篇精提与横向对比矩阵_2026-12-06.xlsx",
]
for f in FILES:
    p = os.path.join(BASE, f)
    if not os.path.exists(p):
        print("MISS", f)
        continue
    wb = openpyxl.load_workbook(p)
    ws = wb["00 说明"]
    tot = 0.0
    secs = []
    for r in range(1, ws.max_row + 1):
        d = ws.row_dimensions[r]
        tot += d.height if d.height else 15.0
        v = ws.cell(r, 1).value
        if isinstance(v, str) and v[:2] in ("一、", "二、", "三、", "四、"):
            secs.append((v[:4], r, round(tot)))
    brks = [b.id for b in ws.row_breaks.brk]
    print("%-28s rows=%d  totalH=%dpt  breaks=%s" % (f.split("_")[0], ws.max_row, round(tot), brks))
    print("     sec:", secs)
