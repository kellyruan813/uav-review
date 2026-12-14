# -*- coding: utf-8 -*-
"""把 8 个分类册汇总成一本：
00 总说明 / 01 分类总览 / 02 全库构型与交互矩阵 / 03 全库建模控制与验证矩阵
04 交叉统计 / 05 跨类判断 / 06 文献索引
所有内容取自各分类册数据模块（含采收类 xlsx），不新增文献、不改专业词。
"""
import math
import os
import re
import sys

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.page import PageMargins
from openpyxl.worksheet.pagebreak import Break

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
from catlib import FONT, DARK, MID, GROUP, LIGHT, ADD, GREY, BORDER, RULES, est_lines, _style
import data_inter
import data_audit

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
OUT = os.path.join(BASE, "农业作业型无人机_六类任务逐篇精提与横向对比_汇总_2026-12-06.xlsx")

ORDER = [
    ("01 喷施", "spray"),
    ("02 播种", "seed"),
    ("03 施肥", "fert"),
    ("04 授粉", "poll"),
    ("05 修剪", "prune"),
    ("06 采收", "harvest"),
]


# ---------------------------------------------------------------- 数据装载
# 02 表「交互类型」列与 2.2 三类定义对齐：原采收册把 06-01 记为「双侧约束·复合」，
# 按 2.2（Composite 只认不同基本模式并存）改判为③「多对象协同约束」。
INTER_FIX = {
    "06-01": "双侧约束（多对象协同）\n夹柄＋抓果施扭",
}


def harvest_rows():
    """采收类只在 xlsx 里（用户已审阅版），按编号把 A/B 两表合回 15 字段。"""
    wb = openpyxl.load_workbook(os.path.join(BASE, "采收类_逐篇精提与横向对比矩阵_2026-12-06.xlsx"))
    a = wb["03 横向矩阵·A 构型与交互"]
    b = wb["04 横向矩阵·B 建模控制与验证"]

    def grab(ws, ncol):
        out = {}
        for r in range(4, ws.max_row + 1):
            code = ws.cell(r, 1).value
            if not code or str(code).strip() == "" or ws.cell(r, 2).value is None:
                continue
            out[str(code).strip()] = [ws.cell(r, j).value for j in range(2, ncol + 1)]
        return out

    A, B = grab(a, 9), grab(b, 8)
    rows = []
    for code, va in A.items():
        vb = B.get(code, [""] * 7)
        # va: 文献 任务对象 交互 总体构型 DOF 末端 驱动 创新
        rows.append([code, str(va[0]).replace("\n", " ").strip()] + va[1:] + vb[1:7])
    return rows


def harvest_meta():
    """从采收册 01 两张记录表取「证据等级」与页码覆盖。"""
    wb = openpyxl.load_workbook(os.path.join(BASE, "采收类_逐篇精提与横向对比矩阵_2026-12-06.xlsx"))
    lvl, pgs = {}, {}
    rank = {"原文明确": 3, "结构推得": 2, "摘要级": 1}
    for sn in ["01 逐篇记录·基准7篇", "02 逐篇记录·增补N03"]:
        ws = wb[sn]
        code = None
        for r in range(2, ws.max_row + 1):
            v = ws.cell(r, 1).value
            if isinstance(v, str) and "｜" in v:
                code = v.split("｜")[0].strip().replace("\n", "")
                lvl.setdefault(code, "未报告")
                pgs.setdefault(code, set())
                continue
            if not code:
                continue
            l = ws.cell(r, 4).value
            loc = str(ws.cell(r, 3).value or "")
            pgs[code] |= {"p" + x for x in re.findall(r"p(\d+)", loc)}
            if l in rank and rank[l] > rank.get(lvl[code], 0):
                lvl[code] = l
    return lvl, pgs


def sort_key(code):
    m = re.match(r"(\d+)-(\d+)", code)
    if m:
        return (0, int(m.group(1)), int(m.group(2)))
    m = re.match(r"N(\d+)", code)
    return (1, 0, int(m.group(1)) if m else 99)


def load_all():
    recs = []
    hlvl, hpgs = harvest_meta()
    for cat, mod in ORDER:
        if mod == "harvest":
            rows = harvest_rows()
            papers = []
            sub = "（含07-08、N03）"
            lvl = hlvl
            pgs = hpgs
        else:
            cfg = importlib.import_module("data_" + mod).CFG
            rows = [list(r) for r in cfg["matrix"]]
            papers = cfg["papers"]
            sub = ""
            lvl, pgs = {}, {}
            for p in papers:
                best, pages = "未报告", set()
                for _d, _t, loc, l in p["rows"]:
                    pages |= {"p" + x for x in re.findall(r"p(\d+)", str(loc))}
                    ordv = {"原文明确": 3, "结构推得": 2, "摘要级": 1}.get(str(l), 0)
                    if ordv > {"原文明确": 3, "结构推得": 2, "摘要级": 1}.get(best, 0):
                        best = str(l)
                lvl[p["code"]] = best
                pgs[p["code"]] = pages
        for r in rows:
            code = str(r[0]).split("\n")[0].strip()
            r[0] = code
            if code in INTER_FIX:            # 与 2.2 定义对齐（原表「复合」标记需改判）
                r[3] = INTER_FIX[code]
            recs.append({
                "code": code, "cat": cat + sub, "cat0": cat,
                "cite": str(r[1]).replace("\n", " ").strip(),
                "m": r, "lvl": lvl.get(code, ""), "pages": pgs.get(code, set()),
            })
    recs.sort(key=lambda x: sort_key(x["code"]))
    return recs


def dof_bucket(s):
    t = str(s).strip()
    if t in ("—", "-", "", "None"):
        return "不适用"
    if "未报" in t:
        return "未报告"
    m = re.search(r"(\d+)", t)
    if m:
        d = int(m.group(1))
        return "≥3" if d >= 3 else str(d)
    if t.startswith(("无", "不")):
        return "0"
    return "未报告"


def has_model(s):
    return model_state(s) == "有"


def model_state(s):
    t = str(s).strip()
    if "摘要" in t:
        return "摘要级"
    if re.match(r"^\s*[无未不]", t):
        return "无"
    return "有"


def pool(txt, kws):
    t = str(txt)
    return [k for k in kws if k in t]


# ---------------------------------------------------------------- 版式助手
def pageset(ws, fit_h=0, title_rows=None, margin=0.35):
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = 8
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = fit_h
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins = PageMargins(left=margin, right=margin, top=0.5, bottom=0.5)
    if title_rows:
        ws.print_title_rows = title_rows


def rh(ws, r, pairs, minh=24, pad=8, lh=12, cap=250):
    lines = max(est_lines(t, w, 1.0) for t, w in pairs) if pairs else 1
    ws.row_dimensions[r].height = max(minh, min(cap, lines * lh + pad))


def head_band(ws, r, ncol, text, size=9.5):
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=ncol)
    c = ws.cell(r, 1, text)
    _style(c, size, True, "FFFFFF", MID)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[r].height = 20


def title_block(ws, ncol, title, sub):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncol)
    c = ws.cell(1, 1, title)
    _style(c, 14, True, "FFFFFF", DARK)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 32
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncol)
    c = ws.cell(2, 1, sub)
    _style(c, 8.5, False, GREY)
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    ws.row_dimensions[2].height = 28


def table_head(ws, r, heads, widths, fill=MID):
    for j, v in enumerate(heads, 1):
        c = ws.cell(r, j, v)
        _style(c, 8.5, True, "FFFFFF", fill)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    ws.row_dimensions[r].height = 30


# ---------------------------------------------------------------- 00 总说明
INTER_FIELDS = [
    ("文献编号与任务", "保留原始编号与任务归属（不得重编号、不得改任务名）",
     "编号沿用 01 表；任务只写六类之一。原属他组者写「07-08｜采收（原 07 组）」，"
     "增补者写「N03｜采收（增补）」，使「编号前缀 ≠ 任务」的情形一眼可辨。"),
    ("作业目标", "枝条、果实、花朵、叶片等被作用的作物组织",
     "只写被作用的那种组织（果实／果柄／枝条／花朵／叶片／顶芽／冠层／种子／颗粒肥／土壤）；"
     "非作物对象如实写（输电线路走廊树木）；无靶标者写「无作物对象」。不得把平台或整机写进这一格。"),
    ("机构实际动作", "切割、夹持、拨动、振动、投送（释放）等",
     "按原文动词逐个写，复合动作不合并（「夹持→锯切」「夹持→旋拧→拉脱」要按顺序写）；"
     "只写机构做了什么，不写它由谁控制（遥控／自主另属控制实现）。"
     "注意「释放」只是动作名，不等于接触：种子、花粉、颗粒肥的释放属①。"),
    ("接触关系", "是否直接机械接触",
     "三档：有／无／不适用。间接作用（雾滴、颗粒、气流、静电场）记「无」，并在括号里注明作用方式；"
     "台架无作物、风洞无靶标者记「不适用」，不借「无」蒙混。"),
    ("约束关系", "是否主动建立相对抓持或约束",
     "三档：主动建立／不建立／无法判定。「主动建立」＝夹爪或夹具闭合形成对向约束；"
     "单侧顶推、碰触、刀锯切入、刀具几何自约束（星型刃口、锯缝）、机体自重压靠，均记「不建立」或另注。"),
    ("交互分类", "三类之一，或 Composite interaction",
     "写「① 无接触」「② 单侧作用式接触」「③ 双侧约束式接触」之一。② 须同时满足「直接接触＋传递作业相关"
     "机械作用」，物料释放（种子／花粉／颗粒肥／雾滴）不计；③ 须是机构主动闭合建立的对向约束"
     "（多对象上协同建立也记③）。只有不同基本模式并存才写 Composite（如「③＋②」），同型多处接触或"
     "单接触多段动作不写复合。综述与无自有机构者记「不适用（综述）」。② 的逐条复核见 09 表。"),
    ("证据等级", "原文明确、根据机构结构推断、信息不足",
     "本表三档，与原五档的对应：原文明确→原文明确；结构推得→根据机构结构推断；"
     "未报告／摘要级→信息不足。综述无自有机构者记「不适用（综述）」。三类都判不出时写「无法判定」，不猜。"),
    ("分类问题", "是否存在边界模糊，或现有定义无法覆盖",
     "有则写清「哪一条边界、换一种判法会变成哪一类、后果是什么」；确无问题写「无」。"
     "这一列是写论文时交代分类局限的原始依据，不得留空。"),
]

# 2.2 三类定义（判定用必要条件）；08 表逐篇判定与本表严格同源，不得另立口径。
INTER_DEFS = [
    ("① 无接触",
     "（Non-contact）作业部件与作物组织之间不直接机械接触，作用经介质传递：雾滴、颗粒、气流（下洗）、静电场。"
     "必要条件：① 无直接机械接触；② 作用路径须写明（否则「无接触」会被误读为「无作用」）。",
     "喷施：雾滴沉降＋下洗气流翻叶促沉积（01-01、01-10、01-13、01-16）、静电吸雾滴（01-08）；"
     "播种：种粒／气流投送，机构只与种子作用（02-01～02-03）；施肥：颗粒抛撒（03-01～03-04）；"
     "液体授粉（04-05）。｜排除：台架无作物、风洞无靶标 → 不适用。"),
    ("② 单侧作用式接触",
     "（One-sided contact）与作物组织有直接机械接触，且经该接触向组织传递与农业作业相关的机械作用（力／力矩／冲量：切割、"
     "触碰、拨动、振动），但不同时建立对向约束。"
     "必要条件：① 直接机械接触；② 接触确实传递作业相关机械作用——只用于定位、测距、视觉伺服的碰触不计。"
     "「释放」暂不列入本类：种子、花粉、颗粒肥、雾滴的释放未接触作物组织，归①；须先接触作物、再使组织脱离或位移者才记②。",
     "修剪：刀盘／锯片单侧切入（05-01、05-02、N04）、枝条拨动；授粉：授粉杆触碰花心（04-07，只证接触形态、"
     "未完成花粉转移，不作典型案例）；采收：单侧推果、拉拽（06-02）。｜排除：碰触仅用于定位者；力未测者仍可归②，但证据等级须降档。"),
    ("③ 双侧约束式接触",
     "（Two-sided constraint）机构主动闭合，对同一对象（或同一作业中的多个对象）建立对向约束，使对象相对机构保持确定位姿；"
     "约束来自夹爪／夹具闭合，不来自刀具几何、机体自重压靠或材料弹性。"
     "必要条件：① 机构主动闭合；② 形成对向约束（两侧受力）。",
     "采收：夹爪合拢包果后施扭／拉脱（06-05、06-06、07-08、N03）；"
     "06-01 固定臂约束果柄＋夹持臂约束果实，是同一基本模式作用于两个对象，记③「多对象协同约束」；"
     "修剪：05-04、06-03 的夹持段。｜排除：单侧顶推、刀锯切入、星型刃口自约束、自重压靠。"),
    ("Composite",
     "（Composite）同一作业流程中并存两种及以上不同基本交互模式，且辅助模式为直接作业模式创造或维持条件"
     "（如③夹持稳住枝条、②锯切完成切削）。判定条件：① 异型并存（同型多接触、单接触多段动作不算）；"
     "② 约束生效——辅助模式确有约束作用，须有观察或实测证据（枝条不随锯摆动、切口可控、载荷经夹持点传入）。"
     "不要求「缺一不可」：夹持只作辅助稳定、锯切承担直接作业也可记复合；只有动作顺序、无约束生效证据者不记。",
     "05-04：夹爪夹枝＋圆锯绕切，p5 实测 17 mm 以下枝被机重经夹爪压弯／折断，载荷确经夹持点传入；"
     "06-03：夹爪固定枝条＋推锯切割，p11 观察到枝条不随锯摆动。｜排除：06-01 两处③（改判③）、"
     "06-05 一处③多段动作（记③）、只夹不稳或夹持未参与作业者。"),
]


def sheet00(wb, recs):
    ws = wb.create_sheet("00 总说明")
    ws.sheet_view.showGridLines = False
    for k, v in {"A": 18, "B": 50, "C": 40, "D": 46, "E": 20}.items():
        ws.column_dimensions[k].width = v

    ws.merge_cells("A1:E1")
    c = ws["A1"]
    c.value = "农业作业型无人机｜六类任务逐篇精提与横向对比（汇总）"
    _style(c, 15, True, "FFFFFF", DARK)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 34

    ws.merge_cells("A2:E2")
    c = ws["A2"]
    c.value = ("汇总 6 个分类工作簿、共 %d 篇文献（六类任务：基准 51 篇＋增补 2 篇）。口径、九维度、"
              "证据等级与页码规则与各分类册完全一致；本册只做跨类汇总与统计，不新增文献、不改专业词，"
              "凡原文没有的一律写「无」。" % len(recs))
    _style(c, 8.5, False, GREY)
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    ws.row_dimensions[2].height = 30

    sec = {}
    r = 3
    sec["一"] = r
    head_band(ws, r, 5, "一、汇总口径")

    scope = [
        ("类目构成", "01 喷施 25 篇｜02 播种 3｜03 施肥 4｜04 授粉 8｜05 修剪 5（4 篇输电修枝作机理参照"
                    "＋增补 N04）｜06 采收 8（含 07-08 樱桃采摘、增补 N03）——合计 53 篇。"
                    "07 冠层采样 8 篇、N 接触作业原型 2 篇（N01、N02）不并入本册，不计入任何统计。"),
        ("基准与增补", "基准 51 篇＝喷施 25＋播种 3＋施肥 4＋授粉 8＋采收 7＋补充·输电修枝 4；"
                     "增补 2 篇＝N03（空中抓取）、N04（烟草打顶），不计入基准，表中以浅底色标出。"),
        ("编号规则", "编号沿用《农业作业型无人机_任务交互与构型对比表》原编号（01-xx～07-xx、N0x），"
                   "不重排、不改号；07-08 按其任务归入 06 采收，编号不动。"),
        ("证据等级", "五档：原文明确（原文给出数据/结论且可直接核对）／结构推得（由原文结构或图示可确定，"
                   "原文未直说）／未报告（原文未给，不等于「没有」）／不适用（该维度对本文不成立）／"
                   "摘要级（仅读到摘要，未获全文）。"),
        ("页码规则", "页码为 PDF 物理页（p1 为首面），与各分类册 01 逐篇记录的「原文位置」一致；"
                   "一条结论可对应多页；摘要级文献只写「仅摘要」，不补页码。"),
        ("层级与田间口径", "04 表 1 的验证层级为逐篇人工判读（依据 03 矩阵原文），不再用关键词匹配，一篇可计入多级；"
                       "摘要级与未交代场地者入「其它／未分级」。田间分两口径：「田间／野外验证」＝在户外做过试验（宽）；"
                       "「田间生产性作业验证」＝无人机＋作业机构＋真实农业场景＋作业结果评价四者齐全（严，见 04 表 6），"
                       "二者不得互换引用。"),
        ("比较边界", "类间只在「同一列、同一判据」下比较；摘要级文献（01-12、01-20、04-01、04-03、"
                   "04-04、04-06、05-03）不参与机构级比较，只作路线判断。"),
    ]
    for item, body in scope:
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
        rh(ws, r, [(body, 150), (item, 18)], 24, 8)

    r += 2
    sec["二"] = r
    head_band(ws, r, 5, "二、九维度写法约定（与各分类册同一套，不得新增维度或改词）")
    r += 1
    for j, v in enumerate(["#", "维度", "本册的落笔要求", "常见坑"], 1):
        c = ws.cell(r, j, v)
        _style(c, 8.5, True, "FFFFFF", GROUP)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=4)
    ws.row_dimensions[r].height = 18
    for num, dim, _d, req, pit in RULES:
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
        ws.row_dimensions[r].height = max(26, est_lines(req, 84) * 12 + 8, est_lines(pit, 18, 1.0) * 12 + 10)

    r += 2
    sec["三"] = r
    head_band(ws, r, 5, "三、本册九张表怎么用")
    uses = [
        ("01 分类总览", "6 类各一行：交互类型、构型主线、DOF、建模现状、控制层级、最高验证、锚点定量、最大空白。按任务立论时直接取用。"),
        ("02 全库构型与交互矩阵", "%d 篇全量：任务对象→构型→DOF→末端→驱动→构型创新。画构型演化主线、查「谁真改了机构」。" % len(recs)),
        ("03 全库建模控制验证矩阵", "%d 篇全量：运动学→动力学→控制→验证层级→关键定量→主要不足。查建模空白与验证断层。" % len(recs)),
        ("04 交叉统计", "7 张计数表（类×验证层级／运动学／动力学／DOF／证据等级／田间生产性／交互类型），每张注明计数规则，数字可由 02、03、08 表逐行复核。"),
        ("05 跨类判断", "8 条跨类判断，每条给支撑编号；只写能被 02、03 表复核的话。"),
        ("06 文献索引", "%d 篇编号—类目—全引—证据等级—页码覆盖，用于回头核对原文与写参考文献。" % len(recs)),
        ("07 待补清单", "把本册暴露出来的缺口按类列成清单，标明缺哪类数据、需补什么证据。"),
        ("08 交互判定复核表", "%d 篇逐篇八字段：编号与任务→作业目标→机构实际动作→接触关系→约束关系→交互分类→"
                         "证据等级→分类问题。分类严格按正文 2.2 的三类定义（判据见第五节）；"
                         "「分类问题」列就是分类体系的边界面，写论文时据此说明为何不能一概而论。" % len(recs)),
        ("09 ② 与 Composite 复核表", "只复核 08 表中 ② 6 篇、Composite 2 篇：逐条查「直接接触／传递的作业作用／异型并存／"
                              "约束生效证据」，另列被排除的候选 8 条。② 的农业实证为何只剩 2 篇、04-07 为何只入"
                              "形态计数，均在此表交代；写「接触式作业成熟度」时先看此表。"),
    ]
    for item, body in uses:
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
        rh(ws, r, [(body, 150), (item, 18)], 24, 8)

    r += 2
    sec["四"] = r
    head_band(ws, r, 5, "四、读表禁忌（越界即算编造）")
    bans = [
        ("① 台架当飞行", "凡写「飞行验证」必须能指到具体飞行试验；台架、悬停等效、动捕室内均不得写成田间或自由飞行。"),
        ("② 跨类比定量", "喷施的 CV 指沉积变异、播种的 CV 指排种/播幅变异，不同义，不得并列比较；量纲不同的数值不进同一张表。"),
        ("③ 无当有", "「未报告」不等于「没有」；写作时写「原文未报告」，不得写成「该文未做」。"),
        ("④ 摘要级越界", "摘要级文献只能支撑「存在这条路线」，不能支撑机构参数、DOF 与验证层级结论。"),
        ("⑤ 增补当基准", "N03（空中抓取，非农业环境）、N04（烟草打顶，台架＋盆栽）为增补文献，未计入基准，统计时单列；引用须交代「非农业环境」或「飞行中接触未明确」这一边界。"),
        ("⑥ 接触即约束", "有机械接触不等于主动建立约束：③要求对向抓持／夹持；把切割、顶推、触碰写成「夹持」即越界。"
                    "刀具几何自约束（N04 星型刃口、06-03／05-04 锯缝）与机体自重压靠也不计③，见 08 表分类问题列。"),
    ]
    for tag, body in bans:
        r += 1
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
        c = ws.cell(r, 1, "%s %s" % (tag, body))
        _style(c, 8.5)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        c.border = BORDER
        rh(ws, r, [(tag + body, 150)], 24, 8)

    r += 2
    sec["五"] = r
    head_band(ws, r, 5, "五、交互判定：三类定义（正文 2.2）与八字段判据")

    # （一）三类定义与 Composite 边界
    r += 1
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    c = ws.cell(r, 1, "（一）三类定义与 Composite 边界：先按此定判据，08 表逐篇据此填，不另立口径")
    _style(c, 8.5, True, "FFFFFF", MID)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    c.border = BORDER
    ws.row_dimensions[r].height = 17
    r += 1
    for a, b, v in ((1, 1, "类型"), (2, 3, "定义与必要条件"), (4, 5, "典型机构（本册编号）｜排除项")):
        c = ws.cell(r, a, v)
        _style(c, 8.5, True, "FFFFFF", GROUP)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
        if b > a:
            ws.merge_cells(start_row=r, start_column=a, end_row=r, end_column=b)
    ws.row_dimensions[r].height = 18
    for name, defi, inst in INTER_DEFS:
        r += 1
        c = ws.cell(r, 1, name)
        _style(c, 8, True)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        c = ws.cell(r, 2, defi)
        _style(c, 8)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        c.border = BORDER
        ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
        c = ws.cell(r, 4, inst)
        _style(c, 8)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        c.border = BORDER
        rh(ws, r, [(defi, 90), (inst, 66), (name, 9)], 30, 6)

    # （二）八字段怎么填
    r += 1
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    c = ws.cell(r, 1, "（二）八字段怎么填（08 表逐篇用；「交互分类」一栏须逐条对得上（一）的定义）")
    _style(c, 8.5, True, "FFFFFF", MID)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    c.border = BORDER
    ws.row_dimensions[r].height = 17
    r += 1
    for j, v in ((1, "字段"), (2, "审查内容"), (4, "本表怎么填")):
        c = ws.cell(r, j, v)
        _style(c, 8.5, True, "FFFFFF", GROUP)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
    ws.row_dimensions[r].height = 18
    for field, what, how in INTER_FIELDS:
        r += 1
        c = ws.cell(r, 1, field)
        _style(c, 8.5, True)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        c = ws.cell(r, 2, what)
        _style(c, 8.5)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        c.border = BORDER
        ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
        c = ws.cell(r, 4, how)
        _style(c, 8.5)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        c.border = BORDER
        rh(ws, r, [(what, 90), (how, 66)], 24, 6)

    r += 1
    sec["六"] = r
    head_band(ws, r, 5, "六、08 表的三个判读提示（写方法学时直接据此交代边界）")
    tips = [
        ("① 无接触 ≠ 无作用", "下洗气流可翻叶促沉积（01-10、01-13、01-16）、静电场可吸雾滴（01-08）；"
                        "三类按「有无机械接触」分，气动与电场作用记「无接触」但须注明作用路径，"
                        "否则「无接触」会被误读成「互不影响」。"),
        ("② 接触 ≠ 约束", "刀锯切入、末端顶推、授粉杆触碰、刀具几何自约束、机体自重压靠，均只到②或「不建立」；"
                     "③只认夹爪／夹具主动闭合（06-01、06-03、06-05、06-06、07-08、N03）。"
                     "把切割写成「夹持」是最常见的越界。另须注意 ② 只有 6 篇，其中农业对象仅 06-02（摇树）、"
                     "N04（打顶）两篇，04-07 只证接触形态、05-03 仅题名——② 不足以支撑「接触式作业已成熟」，"
                     "逐条见 09 表。"),
        ("③ 复合＝异型并存＋约束生效", "Composite 指同一流程中并存两种及以上不同基本模式（③＋②，如 05-04、06-03），"
                               "且辅助模式确有约束作用——05-04 靠 17 mm 枝径限值、06-03 靠「枝条不随锯摆动」证明；"
                               "不要求「缺一不可」，夹持只作辅助稳定亦算。同型多处接触（06-01）与单接触多段动作"
                               "（06-05）仍不构成复合。按接触点数或动作阶段判，会让 Composite 退化成「接触多」的同义词。"),
    ]
    for tag, body in tips:
        r += 1
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
        c = ws.cell(r, 1, "%s：%s" % (tag, body))
        _style(c, 8.5)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        c.border = BORDER
        rh(ws, r, [(tag + body, 150)], 24, 8)

    ws.print_area = "A1:E%d" % r

    # 按章节自动分页
    def seg_h(a, b):
        h = 0.0
        for x in range(a, b + 1):
            d = ws.row_dimensions[x]
            h += d.height if d.height else 15.0
        return h

    blocks = []
    keys = ["一", "二", "三", "四", "五", "六"]
    for i, k in enumerate(keys):
        a = sec[k]
        b = (sec[keys[i + 1]] - 1) if i + 1 < len(keys) else r
        blocks.append((a, b, seg_h(a, b)))

    # 第五节拆成「（一）三类定义」与「（二）八字段判据」两段，避免整节挤一页后溢出
    idx = keys.index("五")
    a5, b5, _h5 = blocks[idx]
    mid = next((x for x in range(a5, b5 + 1)
                if isinstance(ws.cell(x, 1).value, str) and ws.cell(x, 1).value.startswith("（二）")), None)
    if mid and mid > a5:
        blocks[idx:idx + 1] = [(a5, mid - 1, seg_h(a5, mid - 1)),
                               (mid, b5, seg_h(mid, b5))]
        keys[idx:idx + 1] = ["五(一)", "五(二)"]

    pages, cur, curh = [], [], 0.0
    for i, (_a, _b, h) in enumerate(blocks):
        if cur and curh + h > 776:
            pages.append(cur)
            cur, curh = [i], h
        else:
            cur.append(i)
            curh += h
    if cur:
        pages.append(cur)
    for pg in pages[1:]:
        ws.row_breaks.append(Break(id=blocks[pg[0]][0] - 1))
    pageset(ws, fit_h=0, margin=0.4)
    return ["+".join(keys[i] for i in pg) for pg in pages]


# ---------------------------------------------------------------- 01 分类总览
CATINFO = {
    "01 喷施": dict(
        n="25（基准 25）",
        inter="无接触（雾滴沉降）；仅 01-22、01-24 涉及喷头—喷杆本体",
        conf="喷头—旋翼相对位置与喷杆布局；机体与作业机构未改（01-24 改驱动时序）",
        model="运动学全类为零；动力学仅 01-11、01-14（平台气动 CFD）与 01-12（流场两相，摘要级）",
        ctrl="闭到流量／压力（01-01、01-21、01-22）；01-18 仅在仿真闭到沉积中心",
        val="田间／野外 10 篇（编号见 04 表 1）；其中无人机田间生产性 8 篇（01-01、01-02、01-10、01-13、01-16、01-19、01-21、01-23）；01-25 为地面机具、01-17 为无冠层场地，不计入生产性",
        anchor="01-02 累积飘移率 73.87／50.26／35.91／23.06%；01-21 流量偏差 1.34%–2.71%",
        gap="沉积分布的在线感知与闭环无人实现；下洗流场与沉积之间没有同一套实验打通"),
    "02 播种": dict(
        n="3（基准 3）",
        inter="无接触（种—盘／气流—地面），机构只与种子作用",
        conf="种箱—排种／撒种—自由落体或气力输送；凹盘＋双圆弧叶片（02-01）、7 口分配（02-02）",
        model="运动学、动力学全无；02-01 的 EDEM 是颗粒运动仿真，不是机构运动学",
        ctrl="全开环：供种速率＋盘转速标定表，无位置或流量闭环",
        val="田间 2 篇（02-02 田间可行性、02-03 商用机参数标定）；02-01 因泥泞稻田无法回收种子放弃田间，仅台架＋仿真",
        anchor="02-01 横向 CV 16.34%–19.36%；02-03 播幅 3.20–5.30 m、密度 40.17–140.12 粒/m²",
        gap="种子入土深度、覆土与出苗率未与撒布参数建立关系；「自研机构＋田间」在本类为空"),
    "03 施肥": dict(
        n="4（基准 4）",
        inter="无接触（颗粒肥），机构只与颗粒作用",
        conf="料箱—排肥—离心或气力抛撒；03-02 加导流板整流，03-01 控挡板开度与盘转速",
        model="无机构动力学、无平台动力学；03-02 的 CFD-DEM 只覆盖管内流场",
        ctrl="停在排肥量（03-01 闭挡板＋盘转速）；03-03 的 GA-GRNN 只作预测层",
        val="田间／野外 2 篇（03-01、03-04，均为无人机田间生产性作业）；台架／仿真 2 篇（03-02、03-03）",
        anchor="03-04 幅宽 10 m、CV 13.79%、H=7 m、n=1200 rpm；03-01 误差 7.30%",
        gap="沉积分布闭环为空；撒肥反力／反扭矩如何影响平台无定量答案"),
    "04 授粉": dict(
        n="8（基准 8，摘要级 4）",
        inter="以气流／液体载粉为主（物料投送）；04-07 为唯一机械触碰，且只证接触形态、作用未证实",
        conf="技术分野在花粉载体而非机构：液体载体（04-04、04-05）、气流载粉（04-02、04-03）、杆触碰（04-07）",
        model="全类无运动学、无动力学建模",
        ctrl="无闭环；04-07 自主触碰只闭到「碰到」",
        val="田间／野外 2 篇（04-05 梨园液体授粉为生产性作业；04-04 为田间但摘要级，不作机构级证据）；04-07 室内飞行触碰；04-01 实验室概念；04-02、04-06、04-08 无自有试验",
        anchor="04-05 高度 1.5 m、速度 2 m·s⁻¹、坐果率差异 p<0.01",
        gap="花粉沉积量—坐果率的转换关系未建立；接触式授粉的接触力与转移量未测"),
    "05 修剪": dict(
        n="5（补充 4＋增补 N04）",
        inter="接触式切割（枝条／茎秆）",
        conf="回避关节臂：可变形机体（05-01、05-02）、菱形伸缩调高（N04）、夹爪绕枝回转（05-04）",
        model="05-01 浮动基座动力学；N04 切割力静力学＋ADAMS；无「切割反力—机体」耦合模型",
        ctrl="05-01／05-02 为仿真（ADRC→ADMM-MPC）；N04 视觉识别＋伸缩闭环",
        val="05-04 户外真实树木（输电线路修枝，属户外机构验证，不得写成农业修剪田间验证）；N04 台架＋盆栽；05-01、05-02 纯仿真",
        anchor="05-04 最小安全枝径 17 mm；N04 台架 93.8%–96.5%（模型预测 99.1%）",
        gap="切割反力—机体耦合全类空白；农业作物修剪的真机接触试验为零"),
    "06 采收": dict(
        n="8（基准 7＋07-08＋增补 N03）",
        inter="接触式抓取／切割脱果；双侧约束基准 5 篇（06-01、06-03、06-05、06-06、07-08），另有增补 N03 1 篇作参照；06-03 为③＋②异型复合（锯切段为②），06-01 为两对象上协同建立对向约束（记③，不计复合）",
        conf="少执行器＋约束优先：单电机双输出（06-05）、单输入＋配重（07-08）、无臂偏置（N03）、长索代臂（06-03）",
        model="06-02 建树木等效模型＋平台刚体模型＋接触耦合模型；06-04 建 LBM-LES 瞬态气动模型（树冠密度参数化）；06-05 建采摘机构动力学并用 6-SPS 台架测反力；其余为「无」或「仅运动学」",
        ctrl="遥控／动捕为主（06-01、06-06）；06-01 靠摇振脱果，无闭环",
        val="06-01 含果园静态（遥控＋人造果）；06-06、N03 室内飞行；07-08 部件台架＋5 次飞行（场地未报告）；田间生产性采摘为零",
        anchor="07-08 5 次飞行成功率 72%；06-06 作业机构臂 4 DOF＋夹爪 1 DOF（平台 4 DOF 不计）",
        gap="接触力如何传到平台无定量答案；田间飞行采摘为零"),
    "07 冠层采样": dict(
        n="8（补充 8，摘要级 1）",
        inter="接触式剪切／夹持取样（非生产性）",
        conf="两条轻量化路线：伸缩杆换行程（07-02）、长缆换安全距离（07-05、07-06）；07-03 模块化换末端",
        model="07-06 用双摆描述传递路径但接触力未测；07-04、07-07 把接触归入集总扰动",
        ctrl="人工对准／双人协同为主；07-04、07-07 的自主控制停在仿真",
        val="野外实践 4 篇（07-02、07-03、07-05、07-06），均无成功率与定位精度",
        anchor="07-06 水平可达 8 m、28 种／55 份；07-05 5 种／11 份；07-02 10 m 以上难采",
        gap="真正自主完成采样的案例为零；剪切／夹持反力从未实测"),
    "N 接触作业原型": dict(
        n="2（增补 N01、N02）",
        inter="接触并施力（对象为环境表面，非作物）",
        conf="两条路线：改机构（N01 柔性夹爪把接触刚度压进稳定域）／改控制（N02 阻抗控制统一接触与非接触）",
        model="N01 给稳定域判据（接触刚度×位移×控制器带宽）；N02 给阻抗架构；两篇均无接触力数值",
        ctrl="N01 不改控制器、靠机构柔顺；N02 用阻抗控制显式管理接触力",
        val="N01 室内飞行＋仿真（4.3 kg 机体）；N02 实验室两类实验（1.8 kg 平台＋0.1 kg 臂）",
        anchor="N01 4.3 kg；N02 1.8 kg＋0.1 kg（反力只被观察、未测数值）",
        gap="只作机理参照，不能作为农业作业能力证据；接触力数值缺失使其只能支撑定性趋势"),
}


def dof_dist(rows):
    from collections import Counter
    cnt = Counter()
    for r in rows:
        cnt[dof_bucket(r[5])] += 1
    order = ["0", "1", "2", "≥3", "未报告", "不适用"]
    return "；".join("%s：%d 篇" % (k, cnt[k]) for k in order if cnt[k])


def sheet01(wb, recs):
    ws = wb.create_sheet("01 分类总览")
    ws.sheet_view.showGridLines = False
    widths = {"A": 11, "B": 12, "C": 20, "D": 32, "E": 14, "F": 25,
              "G": 22, "H": 25, "I": 23, "J": 27}
    for k, v in widths.items():
        ws.column_dimensions[k].width = v
    heads = ["类目", "篇数（基准／增补）", "交互类型主判", "构型主线", "作业机构 DOF 分布",
             "建模现状", "控制到哪一层", "最高验证层级", "锚点定量（可引用）", "本类最大空白"]
    title_block(ws, len(heads), "01 分类总览｜六类任务的任务、构型、建模、验证与空白",
                "每类一行，全部条目均来自对应分类册的口径与结论；括号内编号可回到各册 01 逐篇记录核对原文位置。"
                "「锚点定量」是可直接引用的数值，引用时必须同时给出编号与页码（页码见各分类册）。")
    table_head(ws, 3, heads, widths)

    r = 3
    for cat, _mod in ORDER:
        r += 1
        info = CATINFO[cat]
        rows = [x["m"] for x in recs if x["cat0"] == cat]
        vals = [cat, info["n"], info["inter"], info["conf"], dof_dist(rows),
                info["model"], info["ctrl"], info["val"], info["anchor"], info["gap"]]
        if cat.startswith("N"):
            fill = ADD
        else:
            fill = None
        for j, v in enumerate(vals, 1):
            c = ws.cell(r, j, v)
            _style(c, 8, j == 1)
            c.alignment = Alignment(horizontal="center" if j <= 2 else "left",
                                    vertical="top", wrap_text=True, indent=0 if j <= 2 else 1)
            c.border = BORDER
            if fill:
                c.fill = PatternFill("solid", fgColor=fill)
        rh(ws, r, [(v, widths[get_column_letter(j)]) for j, v in enumerate(vals, 1)],
           minh=60, pad=10, cap=200)

    r += 2
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=len(heads))
    c = ws.cell(r, 1, "读法：先看「交互类型主判」与「DOF 分布」判断这一类到底要不要机构；"
                      "再看「建模现状」「控制到哪一层」判断它卡在哪；最后用「最高验证层级」确认证据能撑到哪一步。")
    _style(c, 8.5)
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    c.border = BORDER
    rh(ws, r, [(c.value, 190)], 24, 8)

    ws.print_area = "A1:J%d" % r
    pageset(ws, fit_h=0, title_rows="1:3")
    return ws


# ---------------------------------------------------------------- 02/03 全库矩阵
def matrix_sheet(wb, name, title, sub, heads, widths, pick, recs, minh=26):
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    title_block(ws, len(heads), title, sub)
    table_head(ws, 3, heads, widths)

    r = 3
    for rec in recs:
        r += 1
        vals = pick(rec)
        add = rec["code"].startswith("N")
        for j, v in enumerate(vals, 1):
            c = ws.cell(r, j, v)
            _style(c, 8, j == 1)
            c.alignment = Alignment(horizontal="center" if j <= 3 else "left",
                                    vertical="top", wrap_text=True,
                                    indent=0 if j <= 3 else 1)
            c.border = BORDER
            if add:
                c.fill = PatternFill("solid", fgColor=ADD)
        rh(ws, r, [(v, widths[j - 1]) for j, v in enumerate(vals, 1)],
           minh=minh, pad=14, cap=240)
    ws.print_area = "A1:%s%d" % (get_column_letter(len(heads)), r)
    pageset(ws, fit_h=0, title_rows="1:3")
    return ws


def sheet02(wb, recs):
    heads = ["编号", "类目", "文献（简）", "任务对象", "交互类型", "总体构型",
             "机构 DOF", "末端执行器", "驱动方式", "构型创新（解决什么）"]
    widths = [7, 14, 20, 15, 20, 26, 11, 20, 14, 42]
    return matrix_sheet(
        wb, "02 全库构型与交互矩阵",
        "02 全库构型与交互矩阵｜%d 篇" % len(recs),
        "按编号升序（01→07→N）。同一列同一判据，可直接横向比较；摘要级文献的构型列可能为「仅摘要」，"
        "表示原文未获全文而非原文未做。浅底色为增补文献（N03、N04）。",
        heads, widths,
        lambda rec: [rec["code"], rec["cat"], rec["cite"]] + [rec["m"][k] for k in (2, 3, 4, 5, 6, 7, 8)],
        recs)


def sheet03(wb, recs):
    heads = ["编号", "类目", "文献（简）", "运动学建模", "动力学建模", "控制策略",
             "验证层级", "关键定量", "主要不足"]
    widths = [7, 14, 20, 25, 25, 25, 23, 25, 33]
    return matrix_sheet(
        wb, "03 全库建模控制与验证矩阵",
        "03 全库建模控制与验证矩阵｜%d 篇" % len(recs),
        "与 02 表按编号对齐。运动学、动力学凡以「无」开头即为原文未建（非「不必建」）；"
        "验证层级中的「台架／悬停等效／室内／田间」按原文试验条件标注，不做跨级换算。",
        heads, widths,
        lambda rec: [rec["code"], rec["cat"], rec["cite"]] + [rec["m"][k] for k in (9, 10, 11, 12, 13, 14)],
        recs)


# ---------------------------------------------------------------- 04 交叉统计
VALID = [
    ("仿真／数值", ["仿真", "CFD", "数值", "EDEM", "ADAMS", "DEM", "模拟"]),
    ("台架／风洞", ["台架", "风洞", "正交", "盆栽", "悬挂", "实验室"]),
    ("室内飞行／动捕", ["室内", "悬停", "动捕", "受控"]),
    ("田间／野外", ["田间", "野外", "果园", "园", "田", "林"]),
]


def clean_valid(s):
    t = str(s)
    for bad in ["无田间", "无飞行", "无成功率", "无定位", "无定量", "田间为后续",
                "未做田间", "无闭环", "无接触", "无单一阈值", "无实测"]:
        t = t.replace(bad, "")
    return t


def valid_flags(s):
    t = clean_valid(s)
    if any(k in str(s) for k in ["无自有", "综述", "观点", "Perspective", "无实验"]):
        return ["无自有试验／综述"]
    out = [name for name, kws in VALID if any(k in t for k in kws)]
    return out or ["未报告"]


VALSIM, VALBEN, VALIND, VALFLD, VALSELF, VALNA = "仿真／数值", "台架／风洞", "室内飞行／动捕", "田间／野外", "无自有试验／综述", "其它／未分级"

# 逐篇人工判定（不依赖关键词）：依据 03 矩阵「验证层级」列原文逐条判读。
# 判定要点：仿真=仅数值/CFD/DEM；台架=台架/风洞/系留悬停；室内=室内飞行或动捕；
# 田间=真实田间或户外环境（含果园、葡萄园、户外树木、无冠层野外场地）；
# 无自有=综述/观点/无自有试验；未分级=摘要级或原文未交代场地者。
VALLEVEL = {
    "01-01": [VALBEN, VALFLD], "01-02": [VALFLD], "01-03": [VALSELF], "01-04": [VALSELF],
    "01-05": [VALSELF], "01-06": [VALSELF], "01-07": [VALSELF], "01-08": [VALSELF],
    "01-09": [VALSELF], "01-10": [VALFLD], "01-11": [VALSIM, VALBEN], "01-12": [VALNA],
    "01-13": [VALFLD], "01-14": [VALSIM, VALBEN], "01-15": [VALBEN], "01-16": [VALFLD],
    "01-17": [VALFLD], "01-18": [VALSIM], "01-19": [VALSIM, VALFLD], "01-20": [VALNA],
    "01-21": [VALFLD], "01-22": [VALBEN], "01-23": [VALFLD], "01-24": [VALBEN],
    "01-25": [VALFLD],
    "02-01": [VALSIM, VALBEN], "02-02": [VALBEN, VALFLD], "02-03": [VALFLD],
    "03-01": [VALSIM, VALBEN, VALFLD], "03-02": [VALSIM, VALBEN], "03-03": [VALSIM, VALBEN],
    "03-04": [VALSIM, VALFLD],
    "04-01": [VALNA], "04-02": [VALSELF], "04-03": [VALNA], "04-04": [VALFLD],
    "04-05": [VALFLD], "04-06": [VALSELF], "04-07": [VALIND], "04-08": [VALSELF],
    "05-01": [VALSIM], "05-02": [VALSIM], "05-03": [VALNA], "05-04": [VALFLD],
    "N04": [VALBEN],
    "06-01": [VALSIM, VALBEN, VALIND, VALFLD], "06-02": [VALSIM, VALIND], "06-03": [VALBEN],
    "06-04": [VALSIM, VALBEN], "06-05": [VALSIM, VALBEN], "06-06": [VALIND],
    "07-08": [VALBEN, VALNA], "N03": [VALIND],
}

# 无人机田间生产性作业验证（严格口径）：UAV＋作业机构＋真实农业场景＋作业结果评价，四者齐全。
# 与「田间／野外验证」（只要在户外做试验）不是一回事：01-25 为地面机具、01-17 为无冠层野外场地、
# 05-04 为输电线路修枝、04-04 为摘要级，均不计入本表。
PROD = {
    "01 喷施": ["01-01", "01-02", "01-10", "01-13", "01-16", "01-19", "01-21", "01-23"],
    "02 播种": ["02-02", "02-03"],
    "03 施肥": ["03-01", "03-04"],
    "04 授粉": ["04-05"],
    "05 修剪": [],
    "06 采收": [],
}

def sheet04(wb, recs):
    ws = wb.create_sheet("04 交叉统计")
    ws.sheet_view.showGridLines = False
    widths = {"A": 26, "B": 21, "C": 21, "D": 21, "E": 21, "F": 22, "G": 22, "H": 22}
    for k, v in widths.items():
        ws.column_dimensions[k].width = v
    title_block(ws, 8, "04 交叉统计｜按统一判据对 %d 篇计数" % len(recs),
                "每张表都写明计数规则；数字可由 02、03 表逐行复核。可重复计数的表已注明，"
                "因此行合计不等于篇数。增补文献（N03、N04）计入本单位类篇数，并在 06 索引「增补」列单独标记，"
                "剔除后即为六类基准 51 篇。表 1、表 6 的验证层级为逐篇人工判定，不再用关键词自动匹配。")

    cats = [c for c, _ in ORDER]
    r = 3
    page_h = [0.0]

    def block(title, heads, rows, note, total=True, span=None):
        nonlocal r
        note_lines = est_lines("计数规则：" + note, 200, 1.0)
        h = 22 + 28 + (len(rows) + (1 if total else 0)) * 20 + max(22, note_lines * 12 + 6)
        if page_h[0] and page_h[0] + h > 745:      # 放不下就整表换页
            ws.row_breaks.append(Break(id=r))
            page_h[0] = 0.0
        page_h[0] += h
        r += 2
        head_band(ws, r, 8, title)
        r += 1
        for j, v in enumerate(heads, 1):
            c = ws.cell(r, j, v)
            _style(c, 8.5, True, "FFFFFF", GROUP)
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = BORDER
        if span:
            ws.merge_cells(start_row=r, start_column=span, end_row=r, end_column=8)
        ws.row_dimensions[r].height = 28
        for row in rows:
            r += 1
            for j, v in enumerate(row, 1):
                c = ws.cell(r, j, v)
                _style(c, 8, j == 1)
                c.alignment = Alignment(horizontal="left" if j == 1 else "center",
                                        vertical="center", wrap_text=True, indent=1 if j == 1 else 0)
                c.border = BORDER
            if span:
                ws.merge_cells(start_row=r, start_column=span, end_row=r, end_column=8)
            ws.row_dimensions[r].height = 20
        if total:
            r += 1
            for j, v in enumerate(["合计"], 1):
                c = ws.cell(r, j, v)
                _style(c, 8, True)
                c.alignment = Alignment(horizontal="center", vertical="center")
                c.border = BORDER
                c.fill = PatternFill("solid", fgColor=LIGHT)
            r_sub = r
            for j in range(2, len(heads) + 1):
                nums = [row[j - 1] for row in rows if isinstance(row[j - 1], (int, float))]
                c = ws.cell(r, j, sum(nums) if nums else "—")
                _style(c, 8, True)
                c.alignment = Alignment(horizontal="center", vertical="center")
                c.border = BORDER
                c.fill = PatternFill("solid", fgColor=LIGHT)
            if span:
                ws.merge_cells(start_row=r, start_column=span, end_row=r, end_column=8)
            ws.row_dimensions[r].height = 20
        r += 1
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
        c = ws.cell(r, 1, "计数规则：" + note)
        _style(c, 8, False, GREY)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        rh(ws, r, [(c.value, 200)], 22, 6)

    # T1 类目 × 验证层级（逐篇人工判定）
    buckets = [VALSIM, VALBEN, VALIND, VALFLD, VALSELF, VALNA]
    rows = []
    for cat in cats:
        sub = [x for x in recs if x["cat0"] == cat]
        cnt = {b: 0 for b in buckets}
        for x in sub:
            for v in VALLEVEL.get(x["code"], [VALNA]):
                cnt[v] += 1
        rows.append([cat, len(sub)] + [cnt[b] for b in buckets])
    block("表 1　类目 × 验证层级（逐篇人工判定，可重复计数）",
          ["类目", "篇数"] + buckets,
          rows, "本表不再用关键词匹配，按 03 矩阵「验证层级」列原文逐篇判读后汇总（判读口径见本表上方）。"
                "一篇可同时计入多级（如「仿真＋台架」「台架＋田间」）；「其它／未分级」为摘要级（01-12、01-20、"
                "04-01、04-03、05-03）与未交代场地者（07-08 的 5 次飞行）。"
                "注意：本表「田间／野外」是宽口径（在户外做过试验即计），不等于田间生产性作业，见 表 6。")

    # T2/T3 运动学、动力学
    for idx, name, note in [
        (9, "运动学建模", "字段不以「无／未／不」开头记「有」；含「摘要」二字（如「摘要未涉及」）单列为「摘要级」，"
                       "既不算有也不算无。"),
        (10, "动力学建模", "同上判据。「仅 CFD 管内流场」「仅颗粒接触参数标定」等仍按原文写法记「有」，"
                        "是否构成耦合模型见 03 表原句。")]:
        rows = []
        for cat in cats:
            sub = [x for x in recs if x["cat0"] == cat]
            st = [model_state(x["m"][idx]) for x in sub]
            rows.append([cat, len(sub), st.count("有"), st.count("无"), st.count("摘要级")])
        block("表 %d　类目 × %s" % (2 if idx == 9 else 3, name),
              ["类目", "篇数", "有", "无", "摘要级"],
              rows, note)

    # T4 DOF
    rows = []
    buckets4 = ["0", "1", "2", "≥3", "未报告", "不适用"]
    for cat in cats:
        sub = [x for x in recs if x["cat0"] == cat]
        from collections import Counter
        cnt = Counter()
        for x in sub:
            cnt[dof_bucket(x["m"][5])] += 1
        rows.append([cat, len(sub)] + [cnt[k] for k in buckets4])
    block("表 4　类目 × 作业机构自由度（DOF）",
          ["类目", "篇数"] + buckets4,
          rows, "只计作业机构自由度（不含平台）；取字段中首个数字，以「无」开头记 0，"
                "含「未报」记「未报告」，字段为「—」记「不适用」（综述／摘要未见）；"
                "「2＋臂 4」这类写法只记首个数字，故本表是保守下界。")

    # T5 证据等级
    rows = []
    for cat in cats:
        sub = [x for x in recs if x["cat0"] == cat]
        cnt = {}
        for x in sub:
            k = x["lvl"] or "未报告"
            cnt[k] = cnt.get(k, 0) + 1
        rows.append([cat, len(sub), cnt.get("原文明确", 0), cnt.get("结构推得", 0),
                     cnt.get("摘要级", 0), cnt.get("未报告", 0) + cnt.get("不适用", 0)])
    block("表 5　类目 × 逐篇记录的证据等级分布",
          ["类目", "篇数", "原文明确", "结构推得", "摘要级", "未报告／不适用"],
          rows, "取该类 01 逐篇记录中九行「证据等级」的最高档（原文明确＞结构推得＞摘要级）；"
                "摘要级文献同时计入「摘要级」列，故与其它列可能重叠。")

    # T6 无人机田间生产性作业验证（严格口径）
    rows = []
    for cat in cats:
        sub = [x["code"] for x in recs if x["cat0"] == cat]
        prod = [c for c in PROD[cat] if c in sub]
        rows.append([cat, len(sub), len(prod), "、".join(prod) if prod else "无"])
    block("表 6　类目 × 无人机田间生产性作业验证（严格口径）",
          ["类目", "篇数", "生产性篇数", "支撑编号"],
          rows, "四要素齐全才计入：①无人机搭载；②作业机构（喷头／排种器／撒肥盘／授粉装置／采剪机构）；"
                "③真实农业场景；④有作业结果评价（沉积、出苗、坐果、成功率等）。"
                "故排除：01-25（地面变量施药机具）、01-17（无冠层野外场地）、05-04（输电线路修枝，非农业修剪）、"
                "04-04（田间但摘要级、无机构级数据）、06-01（果园静态、人造果、遥控）。"
                "本表是「田间／野外」的严口径子集，两者不得互换引用。", span=4)

    # T7 类目 × 交互类型（互斥计数，以 08 表判定为准）
    ifb = ["① 无接触", "② 单侧接触", "③ 双侧约束", "Composite", "不适用"]
    rows = []
    for cat in cats:
        sub = [x["code"] for x in recs if x["cat0"] == cat]
        cnt = {b: 0 for b in ifb}
        for c in sub:
            cnt[INTER_MAP.get(c, "不适用")] += 1
        rows.append([cat, len(sub)] + [cnt[b] for b in ifb])
    block("表 7　类目 × 交互类型（互斥计数，以 08 表逐篇判定为准）",
          ["类目", "篇数"] + ifb,
          rows, "一篇只进一列，五列之和＝篇数。① 含摘要级 5 篇（01-12、01-20、04-01、04-03、04-04，"
                "仅按摘要判「非接触」路线），故与 03 表第二层「32 篇可判定」口径不同，两处不得混用；"
                "「不适用」12 篇＝综述 8（01-03～01-07、01-09、04-06、04-08）＋纯流场 2（01-11、01-14）"
                "＋无作物对象 1（01-15）＋无作业机构 1（06-04）；01-08 静电喷雾虽为综述，但静电属非接触力，"
                "按①计入。Composite 只剩 2 篇：05-04、06-03 为 ③＋②；06-01 按 2.2 定义改判③"
                "（多对象协同约束），不再计 Composite（见 08 表分类问题列）。② 列 6 篇＝有效 4"
                "（农业 2：06-02 摇树、N04 打顶；非农 2：05-01、05-02 线路树木）＋临界 1（04-07 作用未证实、"
                "未完成花粉转移）＋暂定 1（05-03 仅题名）；逐条复核见 09 表，② 不得用于支撑「接触式作业已成熟」。",
          span=7)

    # T8 分类分歧清单（由 08 表「分类问题」列归纳）
    rows = [
        ["物料接触算不算「接触」",
         "播种、施肥中种子／颗粒与排种盘、撒肥盘、管壁确有机械接触，但作物组织未被接触"
         "（02-01、02-02、03-01、03-02、03-04）",
         "若把物料计入接触对象，播种 3＋施肥 4 及部分台架研究要改判，「三类」会被投送类自己撑破",
         "以「作业部件—作物组织」为界，全记①；口径写进 00 第五节"],
        ["间接作用（气流／雾滴／静电）",
         "下洗气流可翻叶促沉积（01-10、01-13、01-16），静电场可提高叶背沉积（01-08），力真实存在但非机械接触",
         "按「是否施加力」判则这些篇无处可归；按「有无作用」判则①不再是「无作用」",
         "记①，作用方式写进「接触关系」括号；不新增第四类"],
        ["无靶标／纯流场研究",
         "01-11、01-14 未装喷施系统只测下洗；01-15 为风洞内无作物；01-12 仅摘要、同属流场",
         "强行判①会把「没有作业部件」与「有部件但不接触」混为一谈，交互类型计数失真",
         "记「不适用」，不进入 04 表 7 的①列"],
        ["触碰算不算单侧作用（② 的门槛）",
         "04-07 授粉杆触碰花心，但作者明言单纯触碰不诱导授粉、该杆不可能完成授粉，全文无花粉转移数据，"
         "接触力亦未测；N04 星型刃口只单侧切入、无夹持",
         "② 若只要求「有接触」，纯定位碰触也会混入；若要求「作用有效」，04-07 又要被剔除——"
         "交互模式判断被作业效果证据绑架",
         "分两层判：交互模式＝有直接接触且触碰为授粉动作终点，记②（只证形态）；作业效果＝原文明确否定有效授粉，"
         "不作效果证据。分类不因力学缺失而降级，但也不得反过来充作接触式授粉的成效证明；"
         "计数上 04-07 单列「作用未证实」，不入 ② 有效数（见 09 表）"],
        ["几何自约束／自重压靠算不算③",
         "N04 星型刃口「在旋转中约束茎秆」；05-04 枝径 17 mm 以下靠机体重量经夹爪压弯；"
         "06-03、05-04 的锯缝本身限制枝条",
         "若都算③，所有锯切都变成双侧，三类失去区分力；且「约束」可能来自刀具形状或平台质量，而非机构主动动作",
         "③只认夹爪／夹具主动闭合；此两类记「不建立」并注明来源"],
        ["复合的门槛：同型多接触／功能协同",
         "06-01 两处抓持（固定臂约束果柄＋夹持臂约束果实）同属③；06-05 一处接触、多段动作（夹持→施扭）；"
         "05-04、06-03 的夹持只作辅助稳定，锯切才承担直接作业",
         "若只认异型并要求「缺一不可」，05-04／06-03 会被降为②，夹持的稳定作用在分类中消失；"
         "若按接触点数或动作阶段判，Composite 又退化成「接触多」的同义词",
         "异型并存＋约束生效即算复合，不要求缺一不可：05-04 以 17 mm 枝径限值为证（实测／限值级）、"
         "06-03 以枝条不随锯摆动为证（观察级）；06-01 同型、06-05 单接触多段仍排除。"
         "两篇的约束来源均须注明：05-04 部分来自机体自重、06-03 未测力"],
        ["仅凭题名／摘要能否定类（暂定类）",
         "05-03 无全文，题名只到「修剪／切割」，机构形式、是否夹持、扰动来源均未报，现记②（暂定）",
         "若把暂定类当实证，② 的「刀锯单侧切入」特征等于由一篇没有机构描述的文献自证；"
         "若直接删掉，53 篇计数与 08 表又不完整",
         "保留记录并标「暂定（仅据题名）」，只入计数、不入机构特征论证；② 的典型机构特征改用 "
         "05-01、05-02、N04 支撑"],
    ]
    # T8 排版：A 分歧点 / B:C 判法冲突 / D:F 后果 / G:H 取法
    t8h = 22 + 28 + len(rows) * 46 + 40
    if page_h[0] and page_h[0] + t8h > 745:
        ws.row_breaks.append(Break(id=r))
        page_h[0] = 0.0
    page_h[0] += t8h
    r += 2
    head_band(ws, r, 8, "表 8　分类分歧清单（由 08 表「分类问题」列归纳，7 条）")
    r += 1
    for a, b, hd in ((1, 1, "分歧点"), (2, 3, "判法冲突（涉及编号）"),
                     (4, 6, "两种判法各自的后果"), (7, 8, "本表取法")):
        c = ws.cell(r, a, hd)
        _style(c, 8.5, True, "FFFFFF", GROUP)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
        if b > a:
            ws.merge_cells(start_row=r, start_column=a, end_row=r, end_column=b)
    ws.row_dimensions[r].height = 28
    for row in rows:
        r += 1
        for (a, b), v in zip(((1, 1), (2, 3), (4, 6), (7, 8)), row):
            c = ws.cell(r, a, v)
            _style(c, 8, a == 1)
            c.alignment = Alignment(horizontal="left" if a != 1 else "center",
                                    vertical="center", wrap_text=True,
                                    indent=0 if a == 1 else 1)
            c.border = BORDER
            if b > a:
                ws.merge_cells(start_row=r, start_column=a, end_row=r, end_column=b)
        rh(ws, r, [(row[0], 26), (row[1], 42), (row[2], 65), (row[3], 44)], minh=40, pad=10, cap=120)
    r += 1
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8)
    c = ws.cell(r, 1, "计数规则：第 5、6 条是 03 表与本表判定不一致的两处（05-04／06-03 的约束来源、"
                      "06-01 的复合标记），已在 08 表逐篇标注。另有两条边界未列入本表：06-02 的「移动接触点」"
                      "（柔性树体随施力位移，接触点并不固定）与 N03 的「自由度转移」"
                      "（零自由度臂靠机体姿态补偿）；现行三类均未描述，见 08 表对应行。")
    _style(c, 8, False, GREY)
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    rh(ws, r, [(c.value, 200)], 22, 6)

    ws.print_area = "A1:H%d" % r
    pageset(ws, fit_h=0)
    return ws


# ---------------------------------------------------------------- 05 跨类判断
JUDGE = [
    ("J1", "投送类（喷施／播种／施肥）的「构型创新」全部落在末端与撒布几何上，机体未变",
     "01-11、01-14、01-24、02-01、02-02、03-01、03-02",
     "写作时只能写「末端／喷杆／排种口／导流板改型」，不得写成「整机新构型」；三类的机体均为商用机型或未改型平台。"),
    ("J2", "接触类（采收／修剪）的构型创新集中在「少执行器＋约束优先」，不是自由度越多越能干",
     "06-01、06-03、06-05、06-06、07-08、N03、05-01、05-04、N04",
     "采收机构的运动自由度与驱动配置差异明显：从无关节臂的固定夹爪（N03）到多自由度机械臂＋独立夹爪（06-06）"
     "均有案例，说明作业能力并不取决于自由度数量，而取决于接触约束方式、脱果动作与机构—平台协调。"
     "（自由度一律只计作业机构、不含平台；06-06 为臂 4 DOF＋夹爪 1 DOF。）"),
    ("J3", "建模呈结构性错位：投送类建的是物料输运，接触类建的是机构运动，两者都缺「反力—机体」耦合",
     "01-11、01-14、03-02、06-02、06-05",
     "只有 06-02 同时建了对象（树）、平台与耦合；06-05 只测六维反力、未建耦合模型；"
     "53 篇里没有一篇给出「接触力—机体姿态」的传递函数。"),
    ("J4", "控制闭环的层级偏低：投送类闭到流量／排量，接触类闭到位置，无一闭到「作业质量」",
     "01-01、01-21、01-22、03-01、04-07、06-01",
     "沉积分布、坐果率、脱果成功率均无在线反馈，「作业质量闭环」在 53 篇里为零。"),
    ("J5", "验证断层：无人机田间生产性作业只出现在投送类，接触类为零",
     "01-01、01-02、01-10、01-13、01-16、01-19、01-21、01-23、02-02、02-03、03-01、03-04、04-05；"
     "对照 05-04（户外但为输电线路修枝）、06-01（果园静态＋人造果）、06-06（室内动捕）、N04（台架＋盆栽）",
     "「田间／野外验证」只要求户外试验环境，「田间生产性作业验证」要求无人机＋作业机构＋真实农业场景＋"
     "作业结果评价四者齐全（见 04 表 6），两者不得互换引用。故 01-25（地面变量施药机具）、01-17（无冠层野外场地）"
     "不作无人机田间证据；接触类四要素齐全者为零。"),
    ("J6", "证据缺口结构性集中在授粉与喷施，导致这两类只能做路线级比较",
     "04-01、04-03、04-04、04-06、01-12、01-20",
     "授粉 8 篇里 4 篇摘要级、2 篇综述；喷施 2 篇摘要级。摘要级只能支撑「存在这条路线」，不能支撑机构参数与验证层级。"),
    ("J7", "增补文献只能作机理与路线参照，不能当作农业作业能力证据",
     "N03、N04",
     "N03 的对象与场景非农业生产（空中抓取、以室内为主）；N04 为烟草打顶、台架＋盆栽验证，飞行中接触切割未明确。引用时必须交代这一边界。"),
    ("J8", "可立论的三个空隙（第二、三章的落点）",
     "跨类，支撑见 02、03 表；页码见各分类册 01 逐篇记录",
     "①接触反力—机体耦合模型：接触类全类空白；②作业质量闭环（沉积／坐果／脱果成功率）：53 篇为零；"
     "③田间生产性验证：接触类无一篇四要素齐全。"),
]


def sheet05(wb, recs):
    ws = wb.create_sheet("05 跨类判断")
    ws.sheet_view.showGridLines = False
    widths = {"A": 7, "B": 44, "C": 34, "D": 58}
    for k, v in widths.items():
        ws.column_dimensions[k].width = v
    title_block(ws, 4, "05 跨类判断｜8 条可写入论文的横向结论",
                "每条都给支撑编号；判断只写能被 02、03 表复核的话。带「不得写成」的句子是写作边界提示，"
                "不是结论本身。编号对应的页码见各分类册 01 逐篇记录「原文位置」。")
    table_head(ws, 3, ["#", "判断（一句）", "支撑编号", "边界与写法提示"], widths)
    r = 3
    for tag, claim, sup, note in JUDGE:
        r += 1
        for j, v in enumerate([tag, claim, sup, note], 1):
            c = ws.cell(r, j, v)
            _style(c, 8.5, j == 1)
            c.alignment = Alignment(horizontal="center" if j == 1 else "left",
                                    vertical="top", wrap_text=True, indent=0 if j == 1 else 1)
            c.border = BORDER
        rh(ws, r, [(claim, 44), (sup, 34), (note, 58)], minh=44, pad=10, cap=180)
    ws.print_area = "A1:D%d" % r
    pageset(ws, fit_h=0, title_rows="1:3")
    return ws


# ---------------------------------------------------------------- 06 索引 / 07 待补
def sheet06(wb, recs):
    ws = wb.create_sheet("06 文献索引")
    ws.sheet_view.showGridLines = False
    widths = {"A": 8, "B": 20, "C": 50, "D": 11, "E": 32, "F": 7}
    for k, v in widths.items():
        ws.column_dimensions[k].width = v
    title_block(ws, 6, "06 文献索引｜%d 篇" % len(recs),
                "证据等级取该类册 01 逐篇记录中九行的最高档；页码覆盖为该文献在 01 表中被引用到的物理页集合，"
                "用于快速定位原文。")
    table_head(ws, 3, ["编号", "类目", "文献（全引）", "证据等级", "页码覆盖", "增补"], widths)
    r = 3
    for rec in recs:
        r += 1
        pgs = sorted(rec["pages"], key=lambda s: int(s[1:])) if rec["pages"] else []
        pgtxt = "、".join(pgs[:18]) + ("…" if len(pgs) > 18 else "") if pgs else "仅摘要／无页码"
        vals = [rec["code"], rec["cat"], rec["cite"], rec["lvl"] or "未报告", pgtxt,
                "增补" if rec["code"].startswith("N") else ""]
        for j, v in enumerate(vals, 1):
            c = ws.cell(r, j, v)
            _style(c, 8, j == 1)
            c.alignment = Alignment(horizontal="center" if j in (1, 4, 6) else "left",
                                    vertical="top", wrap_text=True,
                                    indent=0 if j in (1, 4, 6) else 1)
            c.border = BORDER
            if rec["code"].startswith("N"):
                c.fill = PatternFill("solid", fgColor=ADD)
        rh(ws, r, [(vals[2], 52), (pgtxt, 34)], minh=24, pad=8, cap=120)
    ws.print_area = "A1:F%d" % r
    pageset(ws, fit_h=0, title_rows="1:3")
    return ws


TODO = [
    ("01 喷施", "沉积分布的在线感知与闭环；下洗流场—沉积的同一套实验",
     "9 篇田间只给「参数—沉积」统计关系（01-02、01-10、01-13、01-16、01-17、01-21、01-23、01-25）；"
     "流场研究 01-11、01-14 未与沉积同步测量；01-18 闭到沉积中心但为纯仿真",
     "同一试验内的下洗流场＋雾滴粒径谱＋沉积分布同步数据；在线沉积传感（叶面湿度/荧光示踪）的标定曲线"),
    ("02 播种", "种子落点—入土—覆土—出苗的完整链条",
     "02-01 只统计台架集种带横向 CV；02-02 只统计排种口一致性；02-03 只统计地表播幅与密度",
     "入土深度与覆土厚度的实测分布；出苗率—播量—深度三者的回归关系（含泥泞田块的回收法）"),
    ("03 施肥", "撒肥反力／反扭矩对平台姿态的影响；沉积分布闭环",
     "4 篇均无机构动力学与平台动力学；03-02 的 CFD-DEM 只覆盖管内流场；03-01 闭环对象是排肥量",
     "撒肥盘反扭矩的台架测力＋机体姿态响应；粒径分级下的抛撒轨迹实测；沉积分布反馈信号"),
    ("04 授粉", "花粉沉积量—柱头落粉数—坐果率的转换关系；接触式授粉的有效样本",
     "04-04、04-05 终点直接是坐果率与成本；04-07 成功判据只有「杆碰到花」，全文无花粉转移数据、"
     "作者明确否定该杆可授粉（p15 §4.4）——接触式授粉的有效样本为零",
     "柱头落粉计数（显微/荧光）与坐果率的配对数据；触碰力—落粉量—坐果率的三点标定；"
     "带携粉结构的末端（毛刷／振动杆）与固定杆的对照试验"),
    ("05 修剪", "切割反力—机体耦合；农业作物修剪的真机接触",
     "05-01 有浮动基座动力学、N04 有切割力静力学＋ADAMS，但无耦合模型；05-04 只给最小安全枝径 17 mm 单点阈值",
     "切割瞬间反力时程＋机体姿态响应的同步测量；不同枝径/含水率下的切割阻力曲线"),
    ("06 采收", "接触力到平台的传递；田间飞行采摘",
     "仅 06-02 建对象＋平台＋耦合；06-05 用 6-SPS 测反力；田间采摘为零（06-01 为人造果遥控、07-08 为 5 飞 72%）",
     "脱果瞬间六维力＋机体位姿的同步记录；真实果园的成功率—耗时—损伤率三指标"),
]


def sheet07(wb, recs):
    ws = wb.create_sheet("07 待补清单")
    ws.sheet_view.showGridLines = False
    widths = {"A": 14, "B": 36, "C": 58, "D": 52}
    for k, v in widths.items():
        ws.column_dimensions[k].width = v
    title_block(ws, 4, "07 待补清单｜按类列出「缺什么、为什么算缺、要补什么数据」",
                "本表只做归纳：每条「为什么算缺」都能在 03 表对应列复核。补数据建议以「能直接进图表」为准，"
                "不写无法验证的设想。")
    table_head(ws, 3, ["类目", "缺什么", "为什么算缺（证据现状）", "要补什么数据（可直接成图）"], widths)
    r = 3
    for cat, what, why, need in TODO:
        r += 1
        for j, v in enumerate([cat, what, why, need], 1):
            c = ws.cell(r, j, v)
            _style(c, 8.5, j == 1)
            c.alignment = Alignment(horizontal="center" if j == 1 else "left",
                                    vertical="top", wrap_text=True, indent=0 if j == 1 else 1)
            c.border = BORDER
        rh(ws, r, [(what, 36), (why, 58), (need, 52)], minh=46, pad=10, cap=170)
    ws.print_area = "A1:D%d" % r
    pageset(ws, fit_h=0, title_rows="1:3")
    return ws


def _build_inter_map():
    m = {}
    for row in data_inter.ROWS:
        code = row[0].split("｜")[0].strip()
        cls = row[5]
        if cls.startswith("①"):
            m[code] = "① 无接触"
        elif cls.startswith("②"):
            m[code] = "② 单侧接触"
        elif cls.startswith("③"):
            m[code] = "③ 双侧约束"
        elif cls.startswith("Composite"):
            m[code] = "Composite"
        else:
            m[code] = "不适用"
    return m


INTER_MAP = _build_inter_map()


def sheet08(wb, recs):
    ws = wb.create_sheet("08 交互判定复核表")
    ws.sheet_view.showGridLines = False
    widths = {"A": 15, "B": 22, "C": 24, "D": 20, "E": 22, "F": 24, "G": 14, "H": 21, "I": 36}
    for k, v in widths.items():
        ws.column_dimensions[k].width = v
    title_block(ws, 9, "08 交互判定复核表｜%d 篇逐篇八字段" % len(data_inter.ROWS),
                "字段判据见 00 表第五节，分类计数见 04 表 7。分类严格按正文 2.2：① 无接触＝不直接接触、作用经雾滴／"
                "颗粒／气流／静电传递；② 单侧作用式接触＝直接接触且经该接触传递作业相关机械作用，但不建立对向约束；"
                "③ 双侧约束式接触＝机构主动闭合建立对向约束（多对象上协同建立亦记③）；Composite＝不同基本模式并存，"
                "且辅助模式确有约束作用（不要求缺一不可），同型多接触与多段动作不计复合。")
    ws.row_dimensions[2].height = 46
    heads = ["编号与任务", "作业目标", "机构实际动作", "接触关系", "约束关系",
             "交互分类", "证据等级", "页码／依据", "分类问题"]
    table_head(ws, 3, heads, widths)
    r = 3
    for row in data_inter.ROWS:
        r += 1
        for j, v in enumerate(row, 1):
            c = ws.cell(r, j, v)
            _style(c, 8, j in (1, 6))
            c.alignment = Alignment(horizontal="center" if j in (1, 6, 7) else "left",
                                    vertical="top", wrap_text=True,
                                    indent=0 if j in (1, 6, 7) else 1)
            c.border = BORDER
        if row[5].startswith("Composite"):
            for j in range(1, 10):
                ws.cell(r, j).fill = PatternFill("solid", fgColor=ADD)
        rh(ws, r, [(row[1], 22), (row[2], 24), (row[3], 20), (row[4], 22),
                   (row[5], 24), (row[8], 36)], minh=26, pad=6, cap=150)
    ws.print_area = "A1:I%d" % r
    pageset(ws, fit_h=0, title_rows="1:3")
    return ws


# ---------------------------------------------------------------- 09 ②与 Composite 复核
def sheet09(wb, recs):
    ws = wb.create_sheet("09 ②与Composite复核")
    ws.sheet_view.showGridLines = False
    widths = {"A": 14, "B": 9, "C": 24, "D": 30, "E": 17,
              "F": 30, "G": 22, "H": 17, "I": 22}
    for k, v in widths.items():
        ws.column_dimensions[k].width = v
    title_block(ws, 9, "09 ② 与 Composite 复核表｜按新判据逐条复核 8 篇判定",
                "复核范围：08 表中判为 ② 的 6 篇与 Composite 的 2 篇（①③ 与「不适用」不在此重判；"
                "曾被考虑、最终排除的候选见表 2）。判据：② ＝ 直接机械接触＋经该接触传递作业相关机械作用"
                "（切割／触碰／拨动／振动，不含物料释放），且不建立对向约束；Composite ＝ 异型并存＋约束生效"
                "（须有观察或实测证据），不要求缺一不可。")
    ws.row_dimensions[2].height = 50

    heads = ["编号与任务", "原判", "直接接触（有据／无据）", "经接触传递的作业作用",
             "异型并存（仅 Composite）", "约束生效证据（仅 Composite）",
             "复核结论", "页码／依据", "对计数的影响"]
    table_head(ws, 3, heads, widths)
    r = 3
    for row in data_audit.AUDIT:
        r += 1
        for j, v in enumerate(row, 1):
            c = ws.cell(r, j, v)
            _style(c, 8, j in (1, 7))
            c.alignment = Alignment(horizontal="center" if j in (1, 2, 8) else "left",
                                    vertical="center", wrap_text=True,
                                    indent=0 if j in (1, 2, 8) else 1)
            c.border = BORDER
        if row[0].startswith(("04-07", "05-03")):
            for j in range(1, 10):
                ws.cell(r, j).fill = PatternFill("solid", fgColor=ADD)
        rh(ws, r, [(row[2], 24), (row[3], 30), (row[5], 30),
                   (row[6], 22), (row[8], 22)], minh=30, pad=8, cap=150)

    # 表 2 被排除的候选（另起一页：表 1 已占满首页，避免表 2 末行孤立到次页）
    r += 1
    ws.row_breaks.append(Break(id=r))
    r += 1
    head_band(ws, r, 9, "表 2　复核中被考虑、但按判据排除的候选（8 条，逐条给排除依据）")
    r += 1
    for a, b, hd in ((1, 1, "编号"), (2, 3, "为何被纳入复核"), (4, 7, "排除依据"), (8, 9, "页码")):
        c = ws.cell(r, a, hd)
        _style(c, 8.5, True, "FFFFFF", GROUP)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
        if b > a:
            ws.merge_cells(start_row=r, start_column=a, end_row=r, end_column=b)
    ws.row_dimensions[r].height = 24
    for code, why, how, page in data_audit.EXCL:
        r += 1
        for (a, b), v in zip(((1, 1), (2, 3), (4, 7), (8, 9)), (code, why, how, page)):
            c = ws.cell(r, a, v)
            _style(c, 8, a == 1)
            c.alignment = Alignment(horizontal="center" if a == 1 else "left",
                                    vertical="center", wrap_text=True, indent=0 if a == 1 else 1)
            c.border = BORDER
            if b > a:
                ws.merge_cells(start_row=r, start_column=a, end_row=r, end_column=b)
        rh(ws, r, [(why, 33), (how, 95), (page, 34)], minh=26, pad=8, cap=110)

    # 表 3 复核结论与计数
    r += 2
    head_band(ws, r, 9, "表 3　复核结论与写作口径（每条都可由表 1、表 2 与 08 表逐行复核）")
    r += 1
    for title, body in data_audit.NOTES:
        r += 1
        c = ws.cell(r, 1, title)
        _style(c, 8.5, True)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        c.border = BORDER
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        c = ws.cell(r, 3, body)
        _style(c, 8.5)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        c.border = BORDER
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=9)
        rh(ws, r, [(body, 155), (title, 21)], minh=28, pad=8, cap=110)

    r += 1
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=9)
    c = ws.cell(r, 1, "复核不改变既有分类体系：未新增类型、未改专业词。凡与 03 表判定不一致处"
                      "（06-01 的复合标记、05-04／06-03 的约束来源、04-07 的作用层）均在本表与 08 表"
                      "「分类问题」列明写分歧，不静默改数。")
    _style(c, 8, False, GREY)
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    rh(ws, r, [(c.value, 185)], 24, 6)

    ws.print_area = "A1:I%d" % r
    pageset(ws, fit_h=0)
    return ws


# ---------------------------------------------------------------- main
def main():
    recs = load_all()
    print("载入 %d 篇" % len(recs))
    from collections import Counter
    for k, v in Counter(x["cat"] for x in recs).items():
        print("   %-22s %d" % (k, v))
    codes = {x["code"] for x in recs}
    icodes = {r[0].split("｜")[0].strip() for r in data_inter.ROWS}
    print("08 交互表 %d 行；缺 %s；多 %s" % (len(icodes), sorted(codes - icodes), sorted(icodes - codes)))
    print("   交互类型分布：", Counter(INTER_MAP.values()))

    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    plan = sheet00(wb, recs)
    print("00 分页:", plan)
    sheet01(wb, recs)
    sheet02(wb, recs)
    sheet03(wb, recs)
    sheet04(wb, recs)
    sheet05(wb, recs)
    sheet06(wb, recs)
    sheet07(wb, recs)
    sheet08(wb, recs)
    sheet09(wb, recs)

    for s in wb.worksheets:
        s.oddFooter.center.text = "&P / &N"
        s.oddFooter.center.size = 8
        s.oddFooter.center.color = "808080"

    wb.save(OUT)
    print("saved", OUT)
    for s in wb.worksheets:
        print("   %-28s rows=%3d cols=%d area=%s" % (s.title, s.max_row, s.max_column, s.print_area))


if __name__ == "__main__":
    main()



