# -*- coding: utf-8 -*-
"""把 44 条作业类型文献写入 Zotero（集合树 + 条目 + PDF 链接附件）
要求：Zotero 已退出（数据库独占锁定）
"""
import os, sys, json, sqlite3, shutil, random, datetime, unicodedata

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
DB = r"C:\Users\30394\Zotero\zotero.sqlite"
PARENT = "农业作业类型 · 七类作业（2026-11）"

rows = json.load(open(os.path.join(BASE, "_cand", "rows_final.json"), encoding="utf-8"))
TYPE_NAME = {"01": "01 植物保护", "02": "02 播种与种植", "03": "03 施肥", "04": "04 授粉",
             "05": "05 作物生长调控", "06": "06 采收", "07": "07 其他作业"}
PRIO = {"01": "高", "02": "中", "03": "高", "04": "中", "05": "中", "06": "高", "07": "补充"}

KEYCHARS = "23456789ABCDEFGHIJKLMNPQRSTUVWXYZ"


def newkey(used):
    while True:
        k = "".join(random.choice(KEYCHARS) for _ in range(8))
        if k not in used:
            used.add(k)
            return k


def norm(s):
    s = unicodedata.normalize("NFKD", str(s))
    return "".join(ch for ch in s if not unicodedata.combining(ch)).lower()


def main():
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    bak = os.path.join(os.path.dirname(DB), "backup-before-agtype-%s" % ts)
    os.makedirs(bak, exist_ok=True)
    for ext in ["", "-wal", "-shm"]:
        if os.path.exists(DB + ext):
            shutil.copy2(DB + ext, os.path.join(bak, os.path.basename(DB) + ext))
    print("[backup]", bak)

    con = sqlite3.connect(DB, timeout=30)
    con.execute("PRAGMA foreign_keys=ON")
    c = con.cursor()
    LIB = 1
    T_ART = c.execute("SELECT itemTypeID FROM itemTypes WHERE typeName='journalArticle'").fetchone()[0]
    T_ATT = c.execute("SELECT itemTypeID FROM itemTypes WHERE typeName='attachment'").fetchone()[0]
    CT_AUTHOR = c.execute("SELECT creatorTypeID FROM creatorTypes WHERE creatorType='author'").fetchone()[0]
    F = {n: c.execute("SELECT fieldID FROM fieldsCombined WHERE fieldName=?", (n,)).fetchone()[0]
         for n in ["title", "abstractNote", "publicationTitle", "volume", "issue", "pages",
                   "date", "DOI", "url", "extra", "language", "libraryCatalog"]}
    used = {r[0] for r in c.execute("SELECT key FROM items")} | \
           {r[0] for r in c.execute("SELECT key FROM collections")}

    def value_id(v):
        c.execute("INSERT OR IGNORE INTO itemDataValues (value, valueNormalized) VALUES (?,?)", (v, norm(v)))
        return c.execute("SELECT valueID FROM itemDataValues WHERE value=?", (v,)).fetchone()[0]

    def creator_id(name):
        p = name.split()
        first, last = ("", name) if len(p) == 1 else (" ".join(p[:-1]), p[-1])
        c.execute("INSERT OR IGNORE INTO creators (firstName,lastName,fieldMode,firstNameNormalized,lastNameNormalized)"
                  " VALUES (?,?,0,?,?)", (first, last, norm(first) or None, norm(last)))
        return c.execute("SELECT creatorID FROM creators WHERE lastName=? AND firstName=? AND fieldMode=0",
                         (last, first)).fetchone()[0]

    def tag_id(name):
        c.execute("INSERT OR IGNORE INTO tags (name, nameNormalized) VALUES (?,?)", (name, norm(name)))
        return c.execute("SELECT tagID FROM tags WHERE name=?", (name,)).fetchone()[0]

    def add_tag(iid, name):
        c.execute("INSERT OR IGNORE INTO itemTags (itemID, tagID, type) VALUES (?,?,0)", (iid, tag_id(name)))

    def add_field(iid, f, v):
        if v is None or str(v).strip() == "":
            return
        c.execute("INSERT OR REPLACE INTO itemData (itemID, fieldID, valueID) VALUES (?,?,?)",
                  (iid, F[f], value_id(str(v).strip())))

    def new_item(tid):
        now = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        c.execute("""INSERT INTO items (itemTypeID, dateAdded, dateModified, clientDateModified,
                     libraryID, key, version, clientVersion, synced)
                     VALUES (?,?,?,?,?,?,0,0,0)""", (tid, now, now, now, LIB, newkey(used)))
        return c.lastrowid

    def get_coll(name, parent=None):
        row = c.execute("SELECT collectionID FROM collections WHERE collectionName=? AND libraryID=?",
                        (name, LIB)).fetchone()
        if row:
            return row[0]
        c.execute("""INSERT INTO collections (collectionName, parentCollectionID, libraryID, key,
                     version, clientVersion, synced) VALUES (?,?,?,?,0,0,0)""",
                  (name, parent, LIB, newkey(used)))
        return c.lastrowid

    pid = get_coll(PARENT, None)
    cid = {}
    for tp, name in TYPE_NAME.items():
        cid[tp] = get_coll(name, pid)
    print("[collections] parent", pid)

    order, added, miss = {}, 0, []
    for r in rows:
        iid = new_item(T_ART)
        add_field(iid, "title", r["title"])
        add_field(iid, "publicationTitle", r["journal"])
        add_field(iid, "volume", r["vip"].split("(")[0].split(":")[0] if r["vip"] else "")
        add_field(iid, "date", r["year"])
        add_field(iid, "DOI", r["doi"])
        add_field(iid, "url", "https://doi.org/" + r["doi"] if r["doi"] else "")
        add_field(iid, "language", "en")
        add_field(iid, "libraryCatalog", "DOI.org (Crossref)")
        add_field(iid, "extra", "\n".join([
            "作业类型编号: " + r["code"],
            "原编号: " + r["orig"],
            "作业类型: " + TYPE_NAME[r["tp"]],
            "优先级: " + PRIO[r["tp"]],
            "收录: " + r["idx"] + "｜" + r["idx_note"],
            "作业对象: " + r["obj"],
            "平台构型: " + r["plat"],
            "作业机构: " + r["mech"],
            "物理交互: " + r["inter"],
            "证据级别: " + r["ev"],
            "局限性: " + r["lim"],
        ]))
        authors = [a for a in r["authors"].replace("; et al.", "").split("; ") if a.strip()]
        for i, a in enumerate(authors[:20]):
            c.execute("INSERT INTO itemCreators (itemID, creatorID, creatorTypeID, orderIndex) VALUES (?,?,?,?)",
                      (iid, creator_id(a), CT_AUTHOR, i))
        add_tag(iid, "农业作业类型")
        add_tag(iid, "作业类型:" + TYPE_NAME[r["tp"]])
        add_tag(iid, "优先级:" + PRIO[r["tp"]])
        add_tag(iid, "收录:" + r["idx"])
        g = cid[r["tp"]]
        idx = order.get(g, 0)
        order[g] = idx + 1
        c.execute("INSERT OR IGNORE INTO collectionItems (collectionID, itemID, orderIndex) VALUES (?,?,?)",
                  (g, iid, idx))
        added += 1

        pdf = r["pdf"]
        if pdf and os.path.exists(pdf) and os.path.getsize(pdf) > 50000:
            aid = new_item(T_ATT)
            add_field(aid, "title", "Full Text PDF")
            c.execute("""INSERT INTO itemAttachments (itemID, parentItemID, linkMode, contentType,
                         charsetID, path, syncState) VALUES (?,?,?,?,NULL,?,0)""",
                      (aid, iid, 2, "application/pdf", pdf))
        else:
            miss.append((r["code"], r["doi"]))

    con.commit()
    c.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    con.commit()
    n = c.execute("""SELECT COUNT(*) FROM collectionItems ci JOIN items i ON i.itemID=ci.itemID
                     WHERE ci.collectionID=? AND i.itemTypeID=?""", (pid, T_ART)).fetchone()[0]
    tot = 0
    for tp in cid:
        k = c.execute("""SELECT COUNT(*) FROM collectionItems ci JOIN items i ON i.itemID=ci.itemID
                         WHERE ci.collectionID=? AND i.itemTypeID=?""", (cid[tp], T_ART)).fetchone()[0]
        tot += k
        print(f"  {TYPE_NAME[tp]}: {k}")
    print("[total in parent]", n, "sub sum", tot, "缺PDF", len(miss))
    for m in miss:
        print("   ", m)
    con.close()


if __name__ == "__main__":
    try:
        test = sqlite3.connect(DB, timeout=4)
        test.execute("BEGIN IMMEDIATE")
        test.rollback()
        test.close()
    except Exception as e:
        print("!! Zotero 正在运行，数据库被锁定：", e)
        sys.exit(2)
    main()
