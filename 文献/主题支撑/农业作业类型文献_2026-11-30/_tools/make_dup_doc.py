# -*- coding: utf-8 -*-
import json

dup = json.load(open("_cand/dup_dois.json", encoding="utf-8"))

head = """# Zotero 重复条目清单（2026-11-30 导入后）

本次导入的 44 篇里，有 27 篇此前已存在于你的文库（11-03、11-19 两批），因此全库现在出现 27 组「同一 DOI、两条记录」。

- **新条目**：挂在集合「农业作业类型 · 七类作业（2026-11）」下，字段、编号标签、PDF 附件、摘要齐全。
- **旧条目**：仍在原有集合（农业-01…05、喷洒作业、总览等）里，组织方式是你之前定的。

## 建议处理（约 1 分钟）

1. Zotero 左侧「我的文库」→ 右侧列表上方点 **重复条目 / Duplicate Items**
2. 把这些成对记录全选 → 点 **合并 N 个条目**
3. 合并时把**本次新建的条目**定为主条目（它带编号/收录标签、PDF 附件、摘要），旧条目所属的集合会自动并过来

> 我没有直接在数据库里删旧条目：它们还挂在你的「农业-01…05」「喷洒作业（含华农团队）」「总览」等原有集合里，擅自删除会打乱旧结构。

## 明细

| DOI | 旧条目 ID | 旧条目所在集合 | 新条目 ID | 新条目有 PDF |
| --- | --- | --- | --- | --- |
"""

rows = []
for doi, info in dup:
    news = [x for x in info if x[1] == "2026-11-30"]
    olds = [x for x in info if x[1] != "2026-11-30"]
    if not news:
        continue
    o = olds[0] if olds else None
    n = news[0]
    rows.append("| %s | %s | %s | %s | %s |" % (
        doi, o[0] if o else "", (o[5][0] if o and o[5] else ""), n[0], "有" if n[4] else "无"))

open("Zotero重复条目清单.md", "w", encoding="utf-8").write(head + "\n".join(rows) + "\n")
print("ok", len(rows))
