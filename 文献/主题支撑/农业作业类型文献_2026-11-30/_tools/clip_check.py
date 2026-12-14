# -*- coding: utf-8 -*-
"""检测 PDF 中文字是否溢出单元格（行框），并报告溢出最严重的格子。"""
import os, sys
import pymupdf

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"


def check(pdf, tol=1.2, maxreport=12):
    d = pymupdf.open(pdf)
    total_bad = 0
    for pno in range(d.page_count):
        pg = d[pno]
        # 1) 收集横向线段（行框）
        hlines = []
        for dr in pg.get_drawings():
            for it in dr["items"]:
                if it[0] == "l":
                    p1, p2 = it[1], it[2]
                    if abs(p1.y - p2.y) < 0.6 and abs(p1.x - p2.x) > 4:
                        hlines.append((round(p1.y, 1), min(p1.x, p2.x), max(p1.x, p2.x)))
                elif it[0] == "re":
                    r = it[1]
                    hlines.append((round(r.y0, 1), r.x0, r.x1))
                    hlines.append((round(r.y1, 1), r.x0, r.x1))
        if not hlines:
            continue
        # 2) 逐 span 判断
        bad = []
        for blk in pg.get_text("dict")["blocks"]:
            if blk.get("type") != 0:
                continue
            for ln in blk["lines"]:
                for sp in ln["spans"]:
                    x0, y0, x1, y1 = sp["bbox"]
                    txt = sp["text"].strip()
                    if not txt:
                        continue
                    cx = (x0 + x1) / 2
                    # 该 span 所在列范围内的行框
                    ys = sorted({y for (y, a, b) in hlines if a - 2 <= cx <= b + 2})
                    if len(ys) < 2:
                        continue
                    above = [y for y in ys if y <= y0 + 1.0]
                    if not above:
                        continue
                    top = max(above)
                    nxt = [y for y in ys if y > top + 1.0]
                    if not nxt:
                        continue
                    if y1 > nxt[0] + tol:
                        bad.append((round(y1 - nxt[0], 1), txt[:24]))
        if bad:
            total_bad += len(bad)
            bad.sort(reverse=True)
            print("  p%-3d 溢出%d处  最严重: %s" % (pno + 1, len(bad),
                  "; ".join("+%.1fpt「%s」" % (b[0], b[1]) for b in bad[:maxreport])))
    return total_bad


if __name__ == "__main__":
    files = sys.argv[1:] or sorted(
        f for f in os.listdir(BASE) if f.startswith("_pv_") and f.endswith(".pdf"))
    for f in files:
        print(os.path.basename(f))
        n = check(os.path.join(BASE, f))
        print("  合计溢出 %d 处" % n)
