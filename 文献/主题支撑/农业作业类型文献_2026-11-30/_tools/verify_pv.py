# -*- coding: utf-8 -*-
"""校验导出 PDF 的内容完整性：使用规则、全部分类编号、结论段是否都在。"""
import importlib, os, re, sys
import pymupdf

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
CATS = ["seed", "fert", "spray", "poll", "prune", "canopy", "contact"]

for name in CATS:
    mod = importlib.import_module("data_" + name)
    out = os.path.join(BASE, mod.CFG["out"].replace(".xlsx", ".pdf"))
    out = os.path.join(BASE, "_pv_" + os.path.basename(out))
    d = pymupdf.open(out)
    txt = "\n".join(d[p].get_text() for p in range(d.page_count))
    flat = re.sub(r"\s+", "", txt)

    need = ["一、本类范围与口径", "二、九维度写法约定", "三、本类文献与分组", "四、使用规则"]
    need += [p["code"] for p in mod.CFG["papers"]]
    need += [c[1][:8] for c in mod.CFG["conclusions"]][:2]
    miss = [n for n in need if re.sub(r"\s+", "", n) not in flat]
    print("%-8s pages=%d 缺失=%s" % (name, d.page_count, miss or "无"))

    # 每页归属（按段落标题定位）
    for i in range(d.page_count):
        t = re.sub(r"\s+", "", d[i].get_text())
        tag = []
        for k in ["一、本类", "二、九维", "三、本类", "四、使用", "02横向矩阵", "03横向矩阵"]:
            if k in t:
                tag.append(k)
        print("   p%-2d %-40s %s" % (i + 1, "|".join(tag) or "-", t[:0]))
