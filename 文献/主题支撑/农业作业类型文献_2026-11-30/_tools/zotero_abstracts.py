# -*- coding: utf-8 -*-
"""给本次写入的 44 条 Zotero 条目补 abstractNote（按 DOI 匹配）"""
import json, os, re, shutil, sqlite3, datetime

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
DB = r"C:\Users\30394\Zotero\zotero.sqlite"

rows = json.load(open(os.path.join(BASE, "_cand", "rows_final.json"), encoding="utf-8"))
master = json.load(open(os.path.join(BASE, "_cand", "master.json"), encoding="utf-8"))

abs_by_doi = {}
for m in master:
    a = re.sub(r"\s+", " ", (m.get("abstract") or "")).strip()
    a = re.sub(r"<[^>]+>", "", a)
    if len(a) >= 80:
        abs_by_doi[m["doi"].lower()] = a
print("可补摘要的 DOI 数:", len(abs_by_doi))

shutil.copy2(DB, DB + ".bak-20261130-abstract")
print("已备份:", DB + ".bak-20261130-abstract")

con = sqlite3.connect(DB, timeout=20)
con.execute("PRAGMA journal_mode=WAL")
cur = con.cursor()

fid = cur.execute("select fieldID from fieldsCombined where fieldName='abstractNote'").fetchone()[0]
now = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

# DOI -> itemID
items = {}
for iid, val in cur.execute(
        """select d.itemID, v.value from itemData d
           join itemDataValues v on v.valueID=d.valueID
           join fieldsCombined f on f.fieldID=d.fieldID
           join items i on i.itemID=d.itemID
           where f.fieldName='DOI' and i.dateAdded>='2026-11-30'"""):
    items[str(val).lower().strip()] = iid
print("库中今日条目(带 DOI):", len(items))

added = skipped = 0
cur.execute("BEGIN IMMEDIATE")
for r in rows:
    doi = (r.get("doi") or "").lower().strip()
    iid = items.get(doi)
    ab = abs_by_doi.get(doi)
    if not iid or not ab:
        skipped += 1
        continue
    if cur.execute("select 1 from itemData where itemID=? and fieldID=?", (iid, fid)).fetchone():
        skipped += 1
        continue
    got = cur.execute("select valueID from itemDataValues where value=?", (ab,)).fetchone()
    vid = got[0] if got else cur.execute(
        "insert into itemDataValues(value) values(?)", (ab,)).lastrowid
    cur.execute("insert into itemData(itemID, fieldID, valueID) values(?,?,?)", (iid, fid, vid))
    cur.execute("update items set synced=0, clientDateModified=? where itemID=?", (now, iid))
    added += 1
con.commit()

n = cur.execute(
    """select count(*) from itemData d join fieldsCombined f on f.fieldID=d.fieldID
       join items i on i.itemID=d.itemID
       where f.fieldName='abstractNote' and i.dateAdded>='2026-11-30'""").fetchone()[0]
print("新增摘要:", added, "跳过:", skipped, "| 现在有摘要:", n, "/44")
print("quick_check:", cur.execute("PRAGMA quick_check").fetchone())
con.close()
