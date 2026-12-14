# -*- coding: utf-8 -*-
"""补充 15 篇：Crossref/OpenAlex 元数据 + OA PDF 下载"""
import json, os, re, subprocess, time

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
OUT = os.path.join(BASE, "08_喷施构型与控制补充")
os.makedirs(OUT, exist_ok=True)
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

# (编号, 方向, DOI)
PICKS = [
    ("01-11", "A", "10.25165/j.ijabe.20171004.3077"),   # 六旋翼下洗气流数值模拟
    ("01-12", "A", "10.1016/j.compag.2022.106807"),     # 四旋翼下洗对喷雾分布
    ("01-13", "A", "10.1371/journal.pone.0220024"),     # 多旋翼风场涡流沉积分布
    ("01-14", "A", "10.3389/fpls.2023.1184244"),        # 喷头布置角/距离/速度
    ("01-15", "A", "10.3390/agriculture13030628"),      # 喷头风洞飘移评估
    ("01-16", "B", "10.3389/fpls.2022.981494"),         # 飞行速度对沉积与飘移
    ("01-17", "B", "10.3390/drones3040083"),            # 作业高度与地速对喷幅
    ("01-18", "B", "10.3390/s20195473"),                # WSN 辅助轨迹调整抑飘
    ("01-19", "B", "10.3389/fpls.2023.1101828"),        # 果园多目标航点规划
    ("01-20", "B", "10.1016/j.scitotenv.2022.157292"),  # 葡萄园飞行模式与喷雾系统
    ("01-21", "C", "10.3390/app8122482"),               # PID+PWM 变量喷雾
    ("01-22", "C", "10.3390/s20102954"),                # 多传感器+混沌优化+模糊
    ("01-23", "C", "10.1371/journal.pone.0235700"),     # 实时变量喷施控制模型
    ("01-24", "C", "10.3390/agriculture14030465"),      # 交错相位喷雾控制
    ("01-25", "C", "10.1038/s41598-022-09607-w"),       # 实时精准喷洒减药
]
DIR_NAME = {"A": "A_喷头构型与旋翼下洗", "B": "B_飞行轨迹与喷洒控制", "C": "C_实时变量喷施闭环"}


def cj(url):
    for _ in range(3):
        r = subprocess.run(["curl", "-sS", "-L", "--max-time", "45", "-A", UA, url],
                           capture_output=True, text=True, encoding="utf-8", errors="ignore")
        try:
            return json.loads(r.stdout)
        except Exception:
            time.sleep(2)
    return None


def inv2abs(inv):
    if not inv:
        return ""
    pos = [(i, w) for w, idxs in inv.items() for i in idxs]
    return " ".join(w for _, w in sorted(pos))


def meta(doi):
    d = cj("https://api.crossref.org/works/" + doi)
    o = cj("https://api.openalex.org/works/doi:" + doi)
    out = {"doi": doi, "pdf_url": "", "oa": "", "cites": 0}
    if d:
        m = d["message"]
        out["title"] = (m.get("title") or [""])[0]
        out["year"] = str((m.get("issued", {}).get("date-parts") or [[""]])[0][0] or "")
        out["journal"] = (m.get("container-title") or [""])[0]
        out["volume"] = m.get("volume", "") or ""
        out["issue"] = m.get("issue", "") or ""
        out["page"] = (m.get("page", "") or "").replace("–", "-")
        out["authors"] = [((a.get("given") or "") + " " + (a.get("family") or "")).strip()
                          for a in (m.get("author") or [])]
        out["abstract"] = re.sub(r"<[^>]+>", " ", m.get("abstract", "") or "").strip()
    if o:
        out["cites"] = o.get("cited_by_count") or 0
        out["oa"] = (o.get("open_access") or {}).get("oa_status")
        out["abstract"] = out.get("abstract") or inv2abs(o.get("abstract_inverted_index"))
        locs = o.get("locations") or []
        best = (o.get("best_oa_location") or {})
        cand = best.get("pdf_url") or ""
        if not cand:
            for L in locs:
                if L.get("pdf_url"):
                    cand = L["pdf_url"]
                    break
        out["pdf_url"] = cand or ""
    return out


def download(url, path):
    r = subprocess.run(["curl", "-sS", "-L", "--max-time", "120",
                        "-A", UA, "-o", path, "-w", "%{http_code} %{size_download}", url],
                       capture_output=True, text=True, encoding="utf-8", errors="ignore")
    return r.stdout.strip()


items = []
for code, grp, doi in PICKS:
    m = meta(doi)
    m["code"] = code
    m["grp"] = grp
    m["dir"] = DIR_NAME[grp]
    print(code, m.get("year"), (m.get("journal") or "")[:34], "|", (m.get("title") or "")[:56], "|", m["pdf_url"][:60])
    items.append(m)
    time.sleep(0.2)

json.dump(items, open(os.path.join(BASE, "_cand", "supp_meta.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("total", len(items), "with pdf_url", sum(1 for x in items if x["pdf_url"]))
