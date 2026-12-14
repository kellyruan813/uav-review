# -*- coding: utf-8 -*-
"""分类精提工作簿通用生成器：00 说明 / 01 逐篇记录 / 02 矩阵A / 03 矩阵B。

版式与《采收类_逐篇精提与横向对比矩阵》一致，仅按类别替换数据。
"""
import math
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.page import PageMargins
from openpyxl.worksheet.pagebreak import Break

FONT = "微软雅黑"
DARK = "1F4E3D"
MID = "2E6B52"
GROUP = "1F6B45"
LIGHT = "F2F5F3"
ADD = "FBF3E4"
GREY = "555555"

thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

DIMS = [
    ("任务需求", "作业对象、功能要求、目标精度、作业环境"),
    ("交互特征", "基本交互类型、接触顺序、是否复合"),
    ("构型设计", "总体构型、机构组成、DOF、末端执行器、驱动方式"),
    ("构型创新", "相比常规机构解决了什么问题"),
    ("运动学建模", "建模对象、方法、输入输出关系"),
    ("动力学建模", "机构动力学、对象模型、平台动力学、耦合模型"),
    ("智能控制", "感知、算法、反馈变量、控制对象"),
    ("验证方式", "仿真、台架、室内飞行、田间飞行"),
    ("研究不足", "哪些问题尚未解决，证据是否充分"),
]

RULES = [
    ("1", "任务需求", "作业对象、功能要求、目标精度、作业环境",
     "四要素分写：对象（作物/部位/状态）、功能（做什么）、精度（有数给数）、环境（台架/温室/田间）",
     "把「提高效率」当精度；把试验条件写成作业环境"),
    ("2", "交互特征", "基本交互类型、接触顺序、是否复合",
     "先判有无机械接触；有接触再写顺序（接近→接触→施力→脱离）与是否两处以上接触",
     "无接触任务硬写「连续接触」；把「气流吹动冠层」当机械接触"),
    ("3", "构型设计", "总体构型、机构组成、DOF、末端执行器、驱动方式",
     "平台与作业机构分开写；DOF 只计作业机构，末端单列；驱动写执行器类型与数量",
     "把平台自由度算进机构；把「多旋翼」当构型创新"),
    ("4", "构型创新", "相比常规机构解决了什么问题",
     "只写原文有对照或作者明确声称的创新；无对照写「无（沿用××）」",
     "把参数优化写成机构创新；把作者未声称的推论写成原文结论"),
    ("5", "运动学建模", "建模对象、方法、输入输出关系",
     "写对象（臂/机构/颗粒）、方法（DH/几何/数值）、输入输出；无则写「无（全文未见）」",
     "把「有运动要求」写成「有运动学模型」；把仿真软件当建模方法"),
    ("6", "动力学建模", "机构动力学、对象模型、平台动力学、耦合模型",
     "四格分别判有/无：机构、对象、平台、耦合；有则给方法（拉格朗日/能量/CFD-DEM）",
     "用「有动力学」一句糊过去；把台架测力当耦合模型"),
    ("7", "智能控制", "感知、算法、反馈变量、控制对象",
     "五要素：传感器与频率、算法名、反馈量、控制对象、是否闭环",
     "把「PID 姿态保持」当智能控制；把开环程序动作写成自主"),
    ("8", "验证方式", "仿真、台架、室内飞行、田间飞行",
     "按四级标注并给样本量；区分「台架」「悬停等效」「自由飞行」「田间」",
     "把台架当飞行；把室内当田间；不写样本量"),
    ("9", "研究不足", "哪些问题尚未解决，证据是否充分",
     "分「作者自述」与「本表判断」；证据不足要指明缺哪类数据",
     "只抄作者 future work；把「没做」写成「做不到」"),
]


def cn_len(s):
    return sum(2 if ord(ch) > 127 else 1 for ch in str(s))


def est_lines(s, width_chars, fac=1.25):
    if not s:
        return 1
    total = 0
    for seg in str(s).split("\n"):
        total += max(1, math.ceil(cn_len(seg) / (width_chars * fac)))
    return total


def _style(c, sz=8.5, bold=False, color="000000", fill=None):
    c.font = Font(name=FONT, sz=sz, bold=bold, color=color)
    if fill:
        c.fill = PatternFill("solid", fgColor=fill)


def build(cfg):
    """cfg: dict(out, title, subtitle, scope(list of (项,内容)), listing(list of 5-tuples),
    papers(list of dict(code,cite,tag,rows)), matrix(list of 15-tuples),
    conclusions(list of (tag,title,body)), per_page(int), matrix_a_width, matrix_b_width)"""
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    # ---------------- 00 说明 ----------------
    ws = wb.create_sheet("00 说明")
    ws.sheet_view.showGridLines = False
    widths = {"A": 11, "B": 54, "C": 40, "D": 46, "E": 20}
    for k, v in widths.items():
        ws.column_dimensions[k].width = v

    ws.merge_cells("A1:E1")
    c = ws["A1"]
    c.value = cfg["title"]
    _style(c, 15, True, "FFFFFF", DARK)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 34

    ws.merge_cells("A2:E2")
    c = ws["A2"]
    c.value = cfg["subtitle"]
    _style(c, 8.5, False, GREY)
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    ws.row_dimensions[2].height = 30

    heights = {}          # row -> height(pt)，用于按章节估算分页
    sec_start = {}        # 章节起始行

    r = 3
    sec_start["一"] = r
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    c = ws.cell(r, 1, "一、本类范围与口径")
    _style(c, 9.5, True, "FFFFFF", MID)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[r].height = 20

    for item, body in cfg["scope"]:
        r += 1
        c = ws.cell(r, 1, item)
        _style(c, 8.5, True)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
        c = ws.cell(r, 2, body)
        _style(c, 8.5)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        c.border = BORDER
        ws.row_dimensions[r].height = max(24, est_lines(body, 150) * 12 + 8)

    r += 2
    sec_start["二"] = r
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    c = ws.cell(r, 1, "二、九维度写法约定（所有类别同一套，不得新增维度或改词）")
    _style(c, 9.5, True, "FFFFFF", MID)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[r].height = 20

    r += 1
    for j, v in enumerate(["#", "维度", "本册的落笔要求", "常见坑"], 1):
        c = ws.cell(r, j, v)
        _style(c, 8.5, True, "FFFFFF", GROUP)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=4)
    ws.row_dimensions[r].height = 18

    for num, dim, _desc, req, pit in RULES:
        r += 1
        c = ws.cell(r, 1, num)
        _style(c, 8.5)
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = BORDER
        c = ws.cell(r, 2, dim)
        _style(c, 8.5, True)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=4)
        c = ws.cell(r, 3, req)
        _style(c, 8.5)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        c.border = BORDER
        c = ws.cell(r, 5, pit)
        _style(c, 8.5)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        c.border = BORDER
        ws.row_dimensions[r].height = max(26, est_lines(req, 84) * 12 + 8,
                                          est_lines(pit, 18, 1.0) * 12 + 10)

    r += 2
    sec_start["三"] = r
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    c = ws.cell(r, 1, "三、本类文献与分组")
    _style(c, 9.5, True, "FFFFFF", MID)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[r].height = 20

    r += 1
    for j, v in enumerate(["#", "编号", "文献", "一句话定位", "分组"], 1):
        c = ws.cell(r, j, v)
        _style(c, 8.5, True, "FFFFFF", GROUP)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    ws.row_dimensions[r].height = 18

    for row in cfg["listing"]:
        r += 1
        for j, v in enumerate(row, 1):
            c = ws.cell(r, j, v)
            _style(c, 8.5)
            c.alignment = Alignment(horizontal="center" if j in (1, 2, 5) else "left",
                                    vertical="center", wrap_text=True,
                                    indent=0 if j in (1, 2, 5) else 1)
            c.border = BORDER
            if len(row) > 4 and str(row[4]).startswith("增补"):
                c.fill = PatternFill("solid", fgColor=ADD)
        ws.row_dimensions[r].height = max(22,
                                          est_lines(row[3], 44) * 12 + 6,
                                          est_lines(row[4], 18, 1.0) * 12 + 8)

    r += 2
    sec_start["四"] = r
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    c = ws.cell(r, 1, "四、使用规则")
    _style(c, 9.5, True, "FFFFFF", MID)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[r].height = 20
    for tag, title, body in cfg["rules"]:
        r += 1
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
        c = ws.cell(r, 1, "%s %s%s" % (tag, title, body))
        _style(c, 8.5)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        c.border = BORDER
        ws.row_dimensions[r].height = max(24, est_lines(title + body, 150) * 12 + 6)

    ws.print_area = "A1:E%d" % r

    # 按章节自动分页：以 745pt 为一页可用高度，哪一节放不下就在节前断开，
    # 保证 一/二/三/四 各节永远完整落在同一页上（绝不出现被裁掉的行）。
    def _h(rw):
        d = ws.row_dimensions[rw]
        return d.height if d.height else 15.0

    order = ["一", "二", "三", "四"]
    bounds = []
    for i, k in enumerate(order):
        a = sec_start[k]
        b = (sec_start[order[i + 1]] - 1) if i + 1 < len(order) else r
        bounds.append((a, b))
    budget, acc = 745.0, 0.0

    blocks = []
    for i, (a, b) in enumerate(bounds):
        blocks.append((a, b, sum(_h(x) for x in range(a, b + 1))))

    # 贪心装箱 + 尾部平衡：避免出现只剩「四、使用规则」的孤页
    pages, cur, curh = [], [], 0.0
    for i, (_a, _b, h) in enumerate(blocks):
        if cur and curh + h > budget:
            pages.append(cur)
            cur, curh = [i], h
        else:
            cur.append(i)
            curh += h
    if cur:
        pages.append(cur)

    if len(pages) == 2 and len(pages[0]) > 1:
        last = sum(blocks[i][2] for i in pages[1])
        k = pages[0][-1]
        head = sum(blocks[i][2] for i in pages[0]) - blocks[k][2]
        # 仅当「上一页仍不至于过空」且「下一页装得下」时才平衡
        if (last < budget * 0.45 and last + blocks[k][2] <= budget
                and head >= budget * 0.45):
            pages[0].pop()
            pages[1].insert(0, k)

    for pg in pages[1:]:
        ws.row_breaks.append(Break(id=blocks[pg[0]][0] - 1))
    print("    00 分页:", ["+".join(order[i] for i in pg) +
                         "(%dpt)" % round(sum(blocks[i][2] for i in pg)) for pg in pages])

    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = 8
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0     # 只按宽度缩放，纵向自然分页，绝不裁行
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins = PageMargins(left=0.4, right=0.4, top=0.5, bottom=0.5)

    # ---------------- 01 逐篇记录 ----------------
    w = wb.create_sheet("01 逐篇记录")
    w.sheet_view.showGridLines = False
    for k, v in {"A": 13, "B": 112, "C": 28, "D": 13}.items():
        w.column_dimensions[k].width = v
    w.merge_cells("A1:D1")
    c = w["A1"]
    c.value = cfg["paper_note"]
    _style(c, 13, True, "FFFFFF", DARK)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    w.row_dimensions[1].height = 30

    r = 2
    per = cfg.get("per_page", 2)
    for idx, p in enumerate(cfg["papers"]):
        if idx > 0 and idx % per == 0:
            w.row_breaks.append(Break(id=r - 1))
        w.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
        c = w.cell(r, 1, "%s｜%s\n%s" % (p["code"], p["cite"], p["tag"]))
        _style(c, 9, True, "FFFFFF", GROUP)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        c.border = BORDER
        if p.get("add"):
            c.fill = PatternFill("solid", fgColor="8A6A2F")
        w.row_dimensions[r].height = 40

        r += 1
        for j, v in enumerate(["维度", "提炼内容", "原文位置", "证据等级"], 1):
            c = w.cell(r, j, v)
            _style(c, 8.5, True, "FFFFFF", MID)
            c.alignment = Alignment(horizontal="center", vertical="center")
            c.border = BORDER
        w.row_dimensions[r].height = 18

        for k, (dim, body, loc, lvl) in enumerate(p["rows"]):
            r += 1
            for j, v in enumerate([dim, body, loc, lvl], 1):
                c = w.cell(r, j, v)
                _style(c, 8.5)
                c.alignment = Alignment(horizontal="center" if j in (1, 4) else "left",
                                        vertical="top", wrap_text=True,
                                        indent=0 if j in (1, 4) else 1)
                c.border = BORDER
                if k % 2 == 1:
                    c.fill = PatternFill("solid", fgColor=LIGHT)
            lines = max(est_lines(body, 112), est_lines(loc, 28))
            w.row_dimensions[r].height = max(32, min(220, lines * 12 + 6))
        r += 1

    w.print_area = "A1:D%d" % (r - 1)
    w.page_setup.orientation = "landscape"
    w.page_setup.paperSize = 8
    w.page_setup.fitToWidth = 1
    w.page_setup.fitToHeight = 0
    w.sheet_properties.pageSetUpPr.fitToPage = True
    w.page_margins = PageMargins(left=0.4, right=0.4, top=0.5, bottom=0.5)

    # ---------------- 02/03 横向矩阵 ----------------
    def matrix_sheet(title, sub, head, idxs, widths, rows, conclusions=None, min_h=78, factor=11.5, fit_h=1):
        ws = wb.create_sheet(title)
        ws.sheet_view.showGridLines = False
        for i, wd in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = wd
        n = len(head)

        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n)
        c = ws["A1"]
        c.value = title
        _style(c, 14, True, "FFFFFF", DARK)
        c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[1].height = 30

        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n)
        c = ws["A2"]
        c.value = sub
        _style(c, 8.5, False, GREY)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        ws.row_dimensions[2].height = 28

        for j, v in enumerate(head, 1):
            c = ws.cell(3, j, v)
            _style(c, 8.5, True, "FFFFFF", MID)
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = BORDER
        ws.row_dimensions[3].height = 30

        r = 3
        for row in rows:
            r += 1
            for j, k in enumerate(idxs, 1):
                c = ws.cell(r, j, row[k])
                _style(c, 8, j == 1)
                c.alignment = Alignment(horizontal="center" if j <= 3 else "left",
                                        vertical="top", wrap_text=True,
                                        indent=0 if j <= 3 else 1)
                c.border = BORDER
                if row[0].startswith(("N0", "N1", "N2", "N3", "N4")):
                    c.fill = PatternFill("solid", fgColor=ADD)
            lines = max(est_lines(row[k], widths[j - 1]) for j, k in enumerate(idxs, 1))
            ws.row_dimensions[r].height = max(min_h, min(215, lines * factor + 10))

        if conclusions:
            r += 2
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=n)
            c = ws.cell(r, 1, "矩阵读出的判断（可直接进第二、三章的问题化表述）")
            _style(c, 9.5, True, "FFFFFF", MID)
            c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
            ws.row_dimensions[r].height = 20
            for tag, title2, body in conclusions:
                r += 1
                ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=n)
                c = ws.cell(r, 1, "%s %s%s" % (tag, title2, body))
                _style(c, 8.5)
                c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
                c.border = BORDER
                ws.row_dimensions[r].height = max(30, est_lines(title2 + body, 150) * 12 + 6)

        ws.print_area = "A1:%s%d" % (get_column_letter(n), r)
        ws.page_setup.orientation = "landscape"
        ws.page_setup.paperSize = 8
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = fit_h
        if fit_h != 1:
            ws.print_title_rows = "1:3"
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_margins = PageMargins(left=0.35, right=0.35, top=0.5, bottom=0.5)

    head_a = ["编号", "文献（简）", "任务对象", "交互类型", "总体构型", "机构 DOF", "末端执行器", "驱动方式", "构型创新（解决什么）"]
    idx_a = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    head_b = ["编号", "文献（简）", "运动学建模", "动力学建模", "控制策略", "验证层级", "关键定量", "主要不足"]
    idx_b = [0, 1, 9, 10, 11, 12, 13, 14]

    matrix_sheet("02 横向矩阵·A 构型与交互", cfg["a_note"],
                 head_a, idx_a, cfg.get("width_a", [6, 21, 12, 17, 27, 18, 25, 21, 46]),
                 cfg["matrix"], min_h=cfg.get("a_min", 78), factor=cfg.get("a_factor", 11.5),
                 fit_h=cfg.get("fit_h_a", 1))
    matrix_sheet("03 横向矩阵·B 建模控制与验证", cfg["b_note"],
                 head_b, idx_b, cfg.get("width_b", [6, 21, 31, 32, 32, 30, 27, 33]),
                 cfg["matrix"], cfg.get("conclusions"), min_h=cfg.get("b_min", 62),
                 factor=cfg.get("b_factor", 10.5), fit_h=cfg.get("fit_h_b", 1))

    for s in wb.worksheets:
        s.oddFooter.center.text = "&P / &N"
        s.oddFooter.center.size = 8
        s.oddFooter.center.color = "808080"

    wb.save(cfg["out"])
    print("saved", cfg["out"])
    for s in wb.worksheets:
        print("  ", s.title, s.max_row, s.max_column, s.print_area)
