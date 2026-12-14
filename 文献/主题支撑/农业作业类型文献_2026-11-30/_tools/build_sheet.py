# -*- coding: utf-8 -*-
"""生成作业类型总表：xlsx（明细+汇总+说明）+ docx"""
import json, os, re, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
PAPER = r"D:\study\无人机\论文"
AG = os.path.join(PAPER, "作业型机器人的作业场景和任务需求")

TYPE_NAME = {
    "01": "植物保护", "02": "播种与种植", "03": "施肥", "04": "授粉",
    "05": "作物生长调控", "06": "采收", "07": "其他作业",
}
TYPE_KW = {
    "01": "Pesticide spraying UAV", "02": "Aerial seeding UAV",
    "03": "Fertilizer application UAV", "04": "UAV artificial pollination",
    "05": "Aerial robotic pruning / thinning", "06": "Aerial robotic harvesting",
    "07": "Agricultural aerial manipulation",
}

# 编号 -> (原编号, 作业类型)
CODE_MAP = [
    ("01-01", "A-05", "01"), ("01-02", "A-06", "01"), ("01-03", "A-07", "01"),
    ("01-04", "A-08", "01"), ("01-05", "A-09", "01"), ("01-06", "A-10", "01"),
    ("01-07", "A-11", "01"), ("01-08", "B-02", "01"),
    ("01-09", "新增", "01"), ("01-10", "新增", "01"),
    ("02-01", "新增", "02"), ("02-02", "新增", "02"), ("02-03", "新增", "02"),
    ("03-01", "新增", "03"), ("03-02", "新增", "03"), ("03-03", "新增", "03"),
    ("03-04", "新增", "03"),
    ("04-01", "G06", "04"), ("04-02", "G07", "04"), ("04-03", "G22", "04"),
    ("04-04", "G23", "04"), ("04-05", "G24", "04"), ("04-06", "G25", "04"),
    ("04-07", "新增", "04"), ("04-08", "新增", "04"),
    ("05-01", "G15", "05"), ("05-02", "G16", "05"), ("05-03", "G17", "05"),
    ("05-04", "新增", "05"),
    ("06-01", "G01", "06"), ("06-02", "G02", "06"), ("06-03", "G03", "06"),
    ("06-04", "G04", "06"), ("06-05", "G05", "06"), ("06-06", "新增", "06"),
    ("07-01", "G08", "07"), ("07-02", "G09", "07"), ("07-03", "G10", "07"),
    ("07-04", "G11", "07"), ("07-05", "G12", "07"), ("07-06", "G13", "07"),
    ("07-07", "G14", "07"), ("07-08", "G18", "07"), ("07-09", "G21", "07"),
]

DOI = {
    "01-09": "10.3390/drones6120383", "01-10": "10.1007/s11119-024-10155-8",
    "02-01": "10.3390/agriculture16050584", "02-02": "10.3390/app10248854",
    "02-03": "10.3390/drones6100303",
    "03-01": "10.3390/agriculture12071019", "03-02": "10.3390/agronomy13102661",
    "03-03": "10.3390/drones9010016", "03-04": "10.3390/agronomy16060662",
    "04-07": "10.3390/machines10050364", "04-08": "10.3390/agronomy13051351",
    "05-04": "10.1186/s40638-017-0073-3", "06-06": "10.3390/s19194253",
}

# 新增条目的收录判定
INDEX_NEW = {
    "01-09": ("SCI", "JCR Q2（Drones, MDPI, IF≈4.4）"),
    "01-10": ("SCI", "JCR Q1（Precision Agriculture, Springer, IF≈6.4）"),
    "02-01": ("SCI", "JCR Q2（Agriculture, MDPI, IF≈3.3）"),
    "02-02": ("SCI", "JCR Q2（Applied Sciences, MDPI, IF≈2.5）"),
    "02-03": ("SCI", "JCR Q2（Drones, MDPI, IF≈4.4）"),
    "03-01": ("SCI", "JCR Q2（Agriculture, MDPI, IF≈3.3）"),
    "03-02": ("SCI", "JCR Q1（Agronomy, MDPI, IF≈3.7）"),
    "03-03": ("SCI", "JCR Q2（Drones, MDPI, IF≈4.4）"),
    "03-04": ("SCI", "JCR Q1（Agronomy, MDPI, IF≈3.7）"),
    "04-07": ("SCI", "JCR Q3（Machines, MDPI, IF≈2.1）"),
    "04-08": ("SCI", "JCR Q1（Agronomy, MDPI, IF≈3.7）"),
    "05-04": ("ESCI", "ESCI（Robotics and Biomimetics / Springer Open，非 SCI 核心）"),
    "06-06": ("SCI", "JCR Q2（Sensors, MDPI, IF≈3.4）"),
}

PDF_EXIST = {
    "01-01": r"28_Wen2019_Sensors_Design-Plant-Protection-UAV-Variable-Spray-System-Neural-Networks.pdf",
    "01-02": r"26_Chen2020_Agronomy_Droplet-Size-Parameters-Deposition-Drift-Plant-Protection-UAV.pdf",
    "01-03": r"22_Chen2021_IJABE_Review-Agricultural-Spraying-Technologies-Plant-Protection-UAV.pdf",
    "01-04": r"25_Chen2021_IJABE_Research-Advances-Drift-Reducing-Technologies-Agricultural-Aviation-Spraying.pdf",
    "01-05": r"08_Chen2022_FPLS_Unmanned-Aerial-Spraying-Systems-and-Spray-Drift-Review.pdf",
    "01-06": r"23_Wang2022_Agriculture_Progress-Agricultural-UAVs-China-Prospects-Poland.pdf",
    "01-07": r"09_Taseer2024_CEA_Variable-Rate-Spraying-UAS-Review.pdf",
    "01-08": r"24_Zhang2021_AppSci_Development-Prospect-UAV-Aerial-Electrostatic-Spray-Technology-China.pdf",
}
PDF_G = {
    "04-01": ("01_采摘采收", None),  # 占位，下面单独处理
}


def find_pdf(code, orig):
    # 新增：按编号前缀找目录
    tp = code.split("-")[0]
    for d in glob.glob(os.path.join(BASE, tp + "_*")):
        for f in glob.glob(os.path.join(d, code + "_*.pdf")):
            return f
    if code in PDF_EXIST:
        p = os.path.join(AG, PDF_EXIST[code])
        return p if os.path.exists(p) else ""
    g = orig if orig.startswith("G") else ""
    if not g:
        return ""
    for f in glob.glob(os.path.join(AG, "农业接触作业补检", "**", g + "_*.pdf"), recursive=True):
        return f
    return ""


def load_master():
    m = json.load(open(os.path.join(BASE, "_cand", "master.json"), encoding="utf-8"))
    by = {}
    for x in m:
        by[x["code"]] = x
    return by


def build_rows():
    by = load_master()
    rows = []
    for code, orig, tp in CODE_MAP:
        key = code if orig == "新增" else orig
        m = by.get(key)
        if not m:
            print("!! missing meta", code, orig, tp)
            continue
        rows.append({"code": code, "orig": orig, "tp": tp, "m": m})
    return rows


def split_obj(obj):
    if "—" in obj:
        a, b = obj.split("—", 1)
        return a.strip(), b.strip()
    return "", obj


def fmt_authors(auth, n=3):
    if not auth:
        return ""
    if len(auth) <= n:
        return "; ".join(auth)
    return "; ".join(auth[:n]) + "; et al."


def first_author(auth):
    if not auth:
        return ""
    a = auth[0]
    parts = a.split()
    return parts[-1] if parts else a


def collect():
    td = {}
    for mod in ("table_data_1", "table_data_2"):
        __import__(mod)
        td.update(sys.modules[mod].D)
    out = []
    for r in build_rows():
        code, orig, tp, m = r["code"], r["orig"], r["tp"], r["m"]
        d = td.get(code)
        if not d:
            print("!! no content", code)
            continue
        _, obj = split_obj(d["obj"])
        if code in INDEX_NEW:
            idx, note = INDEX_NEW[code]
        else:
            idx, note = str(m.get("index") or ""), str(m.get("index_note") or "")
        vol = m.get("volume") or ""
        iss = m.get("issue") or ""
        pg = (m.get("page") or "").replace("-", "–")
        vip = f"{vol}({iss}): {pg}" if vol and iss else (f"{vol}: {pg}" if vol else pg)
        pdf = find_pdf(code, orig)
        out.append({
            "code": code, "orig": orig, "tp": tp, "tpname": TYPE_NAME[tp],
            "obj": obj,
            "title": (m.get("title") or "").strip(),
            "fa": first_author(m.get("authors") or []),
            "authors": fmt_authors(m.get("authors") or []),
            "year": m.get("year") or "",
            "journal": (m.get("journal") or "").strip(),
            "vip": vip,
            "doi": (m.get("doi") or DOI.get(code, "")).lower(),
            "idx": idx, "idx_note": note,
            "plat": d["plat"], "mech": d["mech"], "load": d["load"],
            "inter": d["inter"], "model": d["model"], "ctrl": d["ctrl"],
            "exp": d["exp"], "lim": d["lim"], "ev": d["ev"],
            "pdf": pdf, "cites": m.get("cites") or 0,
        })
    out.sort(key=lambda x: x["code"])
    return out


HEADERS = ["编号", "原编号", "作业类型", "具体作业对象", "论文标题", "第一作者", "作者",
           "年份", "期刊", "卷(期):页", "DOI", "收录", "收录/分区备注",
           "无人机平台构型", "作业机构及安装方式", "载荷特征与作业空间", "物理交互",
           "运动学/动力学建模方法与目的", "控制策略及解决的问题",
           "实验环境与作业性能指标", "论文指出的局限性", "证据级别", "PDF"]
KEYS = ["code", "orig", "tpname", "obj", "title", "fa", "authors", "year", "journal", "vip",
        "doi", "idx", "idx_note", "plat", "mech", "load", "inter", "model", "ctrl",
        "exp", "lim", "ev", "pdf"]
WIDTHS = [8, 7, 13, 26, 44, 10, 22, 7, 26, 15, 26, 7, 24,
          24, 30, 24, 14, 34, 38, 38, 34, 8, 40]
WRAP_FROM = 3


def write_xlsx(rows, path):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "01 明细"

    title = "农业作业型无人机·七类作业类型文献汇总表（SCI/EI，44 篇）"
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(HEADERS))
    c = ws.cell(row=1, column=1, value=title)
    c.font = Font(name="微软雅黑", size=14, bold=True, color="1F4E3D")
    c.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 30

    sub = ("口径：01 高 / 03 高 / 06 高 为主推；02 中 / 04 中 / 05 中；07 补充。"
           "编号=作业类型-流水号；原编号对应原《SCI 与 EI 论文分级汇总表》。"
           "「证据级别」=全文（通读 PDF）/ 摘要级（仅摘要与题录）。")
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(HEADERS))
    c = ws.cell(row=2, column=1, value=sub)
    c.font = Font(name="微软雅黑", size=9, color="555555")
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[2].height = 28

    hrow = 3
    fill_h = PatternFill("solid", fgColor="1F4E3D")
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for j, h in enumerate(HEADERS, 1):
        c = ws.cell(row=hrow, column=j, value=h)
        c.font = Font(name="微软雅黑", size=9, bold=True, color="FFFFFF")
        c.fill = fill_h
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border
    ws.row_dimensions[hrow].height = 40

    band = {"01": "EAF3EE", "02": "F2F7FB", "03": "FFF7E8", "04": "F7F0FA",
            "05": "EEF6F8", "06": "FDEFEF", "07": "F4F4F4"}
    for i, r in enumerate(rows, hrow + 1):
        f = PatternFill("solid", fgColor=band.get(r["tp"], "FFFFFF"))
        maxlines = 1
        for j, k in enumerate(KEYS, 1):
            v = r[k]
            cell = ws.cell(row=i, column=j, value=v)
            cell.font = Font(name="微软雅黑", size=9)
            cell.fill = f
            cell.border = border
            if j >= WRAP_FROM:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                txt = str(v or "")
                est = sum(max(1, int(len(x) / max(6, WIDTHS[j - 1] * 0.62)) + 1)
                          for x in txt.split("\n"))
                maxlines = max(maxlines, est)
            else:
                cell.alignment = Alignment(vertical="center", horizontal="center"
                                           if j in (1, 2, 8, 12, 22) else "left",
                                           wrap_text=True)
        ws.row_dimensions[i].height = min(300, max(34, maxlines * 12.2))
        if r["tp"] in ("01", "03", "06"):
            ws.cell(row=i, column=3).font = Font(name="微软雅黑", size=9, bold=True, color="B32D2D")

    for j, w in enumerate(WIDTHS, 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = "E4"
    ws.print_title_rows = "3:3"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = 8  # A3
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 3
    ws.page_setup.fitToHeight = 0
    ws.auto_filter.ref = f"A{hrow}:{get_column_letter(len(HEADERS))}{hrow + len(rows)}"

    # ---- 汇总 ----
    ws2 = wb.create_sheet("02 汇总")
    h2 = ["编号", "作业类型", "英文检索关键词", "优先级", "篇数", "SCI", "EI/ESCI",
          "有 PDF", "缺 PDF", "平均被引", "高被引代表"]
    for j, h in enumerate(h2, 1):
        c = ws2.cell(row=1, column=j, value=h)
        c.font = Font(name="微软雅黑", size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F4E3D")
        c.alignment = Alignment(horizontal="center", vertical="center")
    prio = {"01": "高", "02": "中", "03": "高", "04": "中", "05": "中", "06": "高", "07": "补充"}
    rr = 2
    tot = [0, 0, 0, 0, 0]
    for tp in sorted(TYPE_NAME):
        sub_rows = [x for x in rows if x["tp"] == tp]
        n = len(sub_rows)
        sci = sum(1 for x in sub_rows if x["idx"] == "SCI")
        ei = sum(1 for x in sub_rows if x["idx"] in ("EI", "ESCI"))
        pdf = sum(1 for x in sub_rows if x["pdf"])
        avg = round(sum((x["cites"] or 0) for x in sub_rows) / n, 1) if n else 0
        top = max(sub_rows, key=lambda x: x["cites"] or 0) if sub_rows else None
        vals = [tp, TYPE_NAME[tp], TYPE_KW[tp], prio[tp], n, sci, ei, pdf, n - pdf, avg,
                (f"{top['fa']} {top['year']}（{top['cites']}）" if top else "")]
        for j, v in enumerate(vals, 1):
            c = ws2.cell(row=rr, column=j, value=v)
            c.font = Font(name="微软雅黑", size=10)
            c.alignment = Alignment(horizontal="center" if j not in (2, 3, 11) else "left",
                                    vertical="center")
        tot[0] += n; tot[1] += sci; tot[2] += ei; tot[3] += pdf; tot[4] += n - pdf
        rr += 1
    vals = ["合计", "七类作业", "—", "—", tot[0], tot[1], tot[2], tot[3], tot[4],
            round(sum((x["cites"] or 0) for x in rows) / len(rows), 1), ""]
    for j, v in enumerate(vals, 1):
        c = ws2.cell(row=rr, column=j, value=v)
        c.font = Font(name="微软雅黑", size=10, bold=True)
        c.fill = PatternFill("solid", fgColor="EAF3EE")
        c.alignment = Alignment(horizontal="center" if j != 2 else "left", vertical="center")
    for j, w in enumerate([8, 16, 34, 8, 8, 8, 10, 9, 9, 10, 26], 1):
        ws2.column_dimensions[get_column_letter(j)].width = w
    ws2.freeze_panes = "A2"
    ws2.print_title_rows = "1:1"
    ws2.page_setup.orientation = "landscape"
    ws2.page_setup.paperSize = 8
    ws2.sheet_properties.pageSetUpPr.fitToPage = True
    ws2.page_setup.fitToWidth = 1
    ws2.page_setup.fitToHeight = 0

    # ---- 说明 ----
    ws3 = wb.create_sheet("03 检索与说明")
    ws3.column_dimensions["A"].width = 26
    ws3.column_dimensions["B"].width = 110
    lines = [
        ("表名", "农业作业型无人机·七类作业类型文献汇总表（SCI/EI）"),
        ("生成日期", "2026-11-30"),
        ("编号规则", "「作业类型-流水号」；01 植保 / 02 播种 / 03 施肥 / 04 授粉 / 05 生长调控 / 06 采收 / 07 其他"),
        ("收录口径", "SCI 含 SCIE；EI 指期刊被 EI Compendex 收录；ESCI 单列，不计入 SCI 核心"),
        ("检索库", "Crossref（query.bibliographic 相关性检索）+ OpenAlex（OA 全文链接、被引、撤稿标记）"),
        ("检索词", "；".join(f"{k} {v}" for k, v in TYPE_KW.items())),
        ("筛选条件", "2014 年以后；type=journal-article；必须是「会下田执行动作」的作业型无人机，剔除纯遥感监测/地面机械"),
        ("优先级处理", "01/03/06（高）补检到 3–10 篇；02/04/05（中）补到 3–8 篇；07（补充）保留原接触作业 9 篇"),
        ("证据级别", "全文＝已通读 PDF 正文并核过方法/实验段；摘要级＝仅摘要+题录（多为闭源或缺全文）"),
        ("缺 PDF 条目", "；".join(f"{x['code']} {x['fa']}{x['year']}" for x in rows if not x["pdf"])),
        ("待人工复核", "① 期刊分区与 IF 以最新 JCR 为准；② 摘要级条目的平台/载荷细节需查原文；③ 05 生长调控类文献总量偏少，建议补检「aerial topping / de-tasseling」"),
        ("配套文件", "PDF 原文见同名目录 01_植物保护 … 07_其他作业；Zotero 集合「农业作业类型（2026-11）」；双语版见各目录 _zh 子目录"),
    ]
    for i, (a, b) in enumerate(lines, 1):
        ca = ws3.cell(row=i, column=1, value=a)
        ca.font = Font(name="微软雅黑", size=10, bold=True, color="1F4E3D")
        ca.alignment = Alignment(vertical="top")
        cb = ws3.cell(row=i, column=2, value=b)
        cb.font = Font(name="微软雅黑", size=10)
        cb.alignment = Alignment(vertical="top", wrap_text=True)
        ws3.row_dimensions[i].height = max(20, 15 * (1 + len(b) // 60))

    ws3.page_setup.orientation = "portrait"
    ws3.sheet_properties.pageSetUpPr.fitToPage = True
    ws3.page_setup.fitToWidth = 1
    ws3.page_setup.fitToHeight = 0

    wb.save(path)
    return path


def write_docx(rows, path):
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.section import WD_ORIENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    doc = Document()
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = Cm(42.0), Cm(29.7)   # A3 横向，容纳 11 列
    sec.left_margin = sec.right_margin = Cm(1.2)
    sec.top_margin = sec.bottom_margin = Cm(1.2)

    st = doc.styles["Normal"]
    st.font.name = "微软雅黑"
    st.font.size = Pt(8)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

    p = doc.add_paragraph()
    r = p.add_run("农业作业型无人机·七类作业类型文献汇总表（SCI/EI，44 篇）")
    r.bold = True
    r.font.size = Pt(16)
    r.font.color.rgb = RGBColor(0x1F, 0x4E, 0x3D)
    p2 = doc.add_paragraph()
    r2 = p2.add_run("单篇论文阅读记录清单：①题录 ②作业类型/对象 ③平台构型 ④作业机构及安装 ⑤载荷与作业空间 "
                    "⑥物理交互 ⑦建模方法及目的 ⑧控制策略及问题 ⑨实验与指标 ⑩局限性")
    r2.font.size = Pt(9)
    r2.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    heads = ["编号", "作业类型 / 具体对象", "题录（标题·作者·年·期刊·DOI）",
             "平台构型", "作业机构及安装方式", "载荷特征与作业空间", "物理交互",
             "建模方法与目的", "控制策略及解决的问题", "实验环境与性能指标", "局限性"]
    widths = [Cm(1.5), Cm(3.6), Cm(6.4), Cm(3.2), Cm(3.4), Cm(3.0), Cm(2.0),
              Cm(4.2), Cm(4.4), Cm(4.2), Cm(3.8)]

    def shade(cell, color):
        tcPr = cell._tc.get_or_add_tcPr()
        el = OxmlElement("w:shd")
        el.set(qn("w:fill"), color)
        tcPr.append(el)

    for tp in sorted(TYPE_NAME):
        sub = [x for x in rows if x["tp"] == tp]
        if not sub:
            continue
        h = doc.add_paragraph()
        hr = h.add_run(f"{tp}　{TYPE_NAME[tp]}（{len(sub)} 篇）　检索词：{TYPE_KW[tp]}")
        hr.bold = True
        hr.font.size = Pt(11)
        hr.font.color.rgb = RGBColor(0x1F, 0x4E, 0x3D)

        t = doc.add_table(rows=1, cols=len(heads))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        for j, (hd, w) in enumerate(zip(heads, widths)):
            cell = t.rows[0].cells[j]
            cell.width = w
            cell.text = ""
            pr = cell.paragraphs[0]
            run = pr.add_run(hd)
            run.bold = True
            run.font.size = Pt(8)
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
            shade(cell, "1F4E3D")

        for x in sub:
            cells = t.add_row().cells
            cite = (f"{x['title']}\n{x['authors']}\n{x['journal']}, {x['year']}, {x['vip']}\n"
                    f"DOI: {x['doi']}\n收录：{x['idx']}")
            vals = [x["code"], f"{TYPE_NAME[x['tp']]}—{x['obj']}", cite, x["plat"], x["mech"],
                    x["load"], x["inter"], x["model"], x["ctrl"], x["exp"], x["lim"]]
            for j, (v, w) in enumerate(zip(vals, widths)):
                cell = cells[j]
                cell.width = w
                cell.text = ""
                pr = cell.paragraphs[0]
                run = pr.add_run(str(v))
                run.font.size = Pt(7.5)
        if tp in ("01", "03", "06"):
            pass

    doc.save(path)
    return path


if __name__ == "__main__":
    rows = collect()
    print("rows", len(rows), "with pdf", sum(1 for r in rows if r["pdf"]))
    for r in rows:
        if not r["pdf"]:
            print("  no pdf:", r["code"], r["fa"], r["year"])
    xlsx = os.path.join(BASE, "农业作业类型文献汇总表_SCI-EI_2026-11-30.xlsx")
    docx = os.path.join(BASE, "农业作业类型文献汇总表_SCI-EI_2026-11-30.docx")
    write_xlsx(rows, xlsx)
    write_docx(rows, docx)
    json.dump(rows, open(os.path.join(BASE, "_cand", "rows_final.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("saved", xlsx, docx)
