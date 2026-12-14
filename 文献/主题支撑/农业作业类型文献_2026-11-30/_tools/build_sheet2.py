# -*- coding: utf-8 -*-
"""生成三期精读表：三机制分类 + 纳入定位 + 10 字段 + 证据溯源（v3 修订）"""
import json, os

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
rows = json.load(open(os.path.join(BASE, "_cand", "rows_final.json"), encoding="utf-8"))
F = json.load(open(os.path.join(BASE, "_cand", "fields.json"), encoding="utf-8"))

CAT_CN = {"Material-delivery": "① 物料投送 Material-delivery",
          "Physical-interaction": "② 物理接触 Physical-interaction",
          "Pollination": "③ 授粉 Pollination（特殊·可变实现）"}

DEF_MD = ("Material-delivery tasks: Agricultural materials are transported and released or distributed by "
          "UAV-mounted devices, without requiring direct mechanical manipulation of crops by the operation "
          "mechanism. ／ 通过无人机搭载的装置输送、释放或分配农业物料，作业机构不需要直接机械操作作物。")
DEF_PI = ("Physical-interaction tasks: The UAV-mounted operation mechanism must directly contact and exert "
          "force/torque on the crop (cutting, grasping, shaking, twisting). ／ 无人机搭载的作业机构必须与作物"
          "直接接触并施加力/力矩（切割、夹持、振动、扭转）。")
DEF_PO = ("Pollination: 实现方式可变（非接触投送 或 接触式），故单列为特殊类；其归属不改变前两类的判据。")


def norm_sub(cat, sub):
    s = sub.lower()
    if cat == "Pollination":
        if "direct contact" in s and "non-contact" in s:
            return "Non-contact & Direct contact（综述）"
        if "direct contact" in s or "pollinating rod" in s:
            return "Direct contact（接触式）"
        if "non-contact" in s:
            return "Non-contact delivery（非接触）"
        return "—（摘要级，未细分）"
    if cat == "Material-delivery":
        if "spray" in s:
            return "Spraying（喷施）"
        if "seed" in s:
            return "Seeding（播种）"
        if "fertil" in s:
            return "Fertilization（施肥）"
        return sub
    if "prun" in s:
        return "Pruning（修剪）"
    if "harvest" in s or "grasp" in s:
        return "Harvesting（采收/抓取）"
    return "Sampling / other interaction（采样等接触）"


HEADERS = ["编号", "原编号", "执行机制大类", "作业子类", "纳入定位", "原作业类型(01–07)", "具体作业对象",
           "论文标题", "第一作者", "年份", "期刊", "卷(期):页", "DOI", "收录", "收录/分区备注",
           "UAV 平台构型",
           "Operation mechanism｜具体执行方式",
           "Physical interaction｜是否与作物直接机械接触、如何接触",
           "Payload and structure｜作业装置及其结构特点",
           "Kinematic requirements｜需完成什么运动（自由度/工作空间/末端位姿）",
           "Control requirements｜控制方法及解决的控制问题",
           "Experimental validation｜仿真/室内/田间",
           "Limitations｜作者指出的局限或实验暴露的问题",
           "Evidence location｜原文页码/章节/图表",
           "Evidence quotation｜英文原文摘录",
           "My interpretation｜我的理解",
           "证据级别", "PDF"]
KEYS = ["code", "orig", "cat", "sub", "scope", "tpname", "obj", "title", "fa", "year", "journal", "vip",
        "doi", "idx", "idx_note", "plat", "mech", "contact", "payload", "kinema", "control",
        "exp", "limit", "ev_loc", "ev_quote", "mine", "ev", "pdf"]
WIDTHS = [8, 7, 15, 20, 22, 11, 24, 42, 10, 7, 24, 14, 26, 7, 22, 22,
          40, 34, 34, 34, 38, 36, 38, 22, 52, 40, 9, 40]
WRAP_FROM = 4
TYPE_NAME = {"01": "01 植物保护", "02": "02 播种与种植", "03": "03 施肥", "04": "04 授粉",
             "05": "05 作物生长调控", "06": "06 采收", "07": "07 其他作业"}


def stats(data):
    """按三机制与纳入定位统计"""
    s = {}
    s["n"] = len(data)
    s["md"] = sum(1 for d in data if d["cat"].startswith("①"))
    s["pi"] = sum(1 for d in data if d["cat"].startswith("②"))
    s["po"] = sum(1 for d in data if d["cat"].startswith("③"))
    s["spray"] = sum(1 for d in data if d["sub"].startswith("Spraying"))
    s["seed"] = sum(1 for d in data if d["sub"].startswith("Seeding"))
    s["fert"] = sum(1 for d in data if d["sub"].startswith("Fertilization"))
    s["harv"] = sum(1 for d in data if d["sub"].startswith("Harvesting"))
    s["prun"] = sum(1 for d in data if d["sub"].startswith("Pruning"))
    s["samp"] = sum(1 for d in data if d["sub"].startswith("Sampling"))
    s["core"] = sum(1 for d in data if d["scope"].startswith("核心"))
    s["supp"] = s["n"] - s["core"]
    s["ref"] = sum(1 for d in data if d["scope"].startswith("补充·非 UAV"))
    s["full"] = sum(1 for d in data if d["ev"] == "全文")
    s["abs"] = sum(1 for d in data if d["ev"] == "摘要级")
    s["bib"] = sum(1 for d in data if d["ev"] == "题录级")
    return s


def build():
    out = []
    for r in rows:
        c = r["code"]
        f = F.get(c, {})
        scope = f.get("scope", "核心·农业生产作业")
        note = f.get("scope_note", "")
        d = {
            "code": c, "orig": r["orig"], "tpname": TYPE_NAME.get(r["tp"], r["tp"]),
            "obj": r["obj"], "title": r["title"], "fa": r["fa"], "year": r["year"],
            "journal": r["journal"], "vip": r["vip"], "doi": r["doi"], "idx": r["idx"],
            "idx_note": r["idx_note"], "plat": r["plat"], "ev": r["ev"], "pdf": r["pdf"],
            "cat": CAT_CN.get(f.get("cat", ""), f.get("cat", "")),
            "sub": norm_sub(f.get("cat", ""), f.get("sub", "")),
            "scope": scope + (f"\n（{note}）" if note else ""),
        }
        for k in ("mech", "contact", "payload", "kinema", "control", "exp", "limit",
                  "ev_loc", "ev_quote", "mine"):
            d[k] = f.get(k, "无")
        out.append(d)
    out.sort(key=lambda x: x["code"])
    return out


def write_xlsx(data, path):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    S = stats(data)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "01 精读明细"
    N = len(HEADERS)

    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=N)
    c = ws.cell(row=1, column=1,
                value=f"农业作业型无人机·按执行机制重分类的精读表（{S['n']} 篇｜10 字段 + 证据溯源）v4")
    c.font = Font(name="微软雅黑", size=14, bold=True, color="1F4E3D")
    c.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 30

    sub = ("判据：作业机构是否需直接机械操作作物（而非“有无接触”）。"
           f"① 物料投送 {S['md']} 篇（喷施 {S['spray']} / 播种 {S['seed']} / 施肥 {S['fert']}）｜"
           f"② 物理接触 {S['pi']} 篇（采收 {S['harv']} / 修剪 {S['prun']} / 采样 {S['samp']}）｜③ 授粉 {S['po']} 篇。"
           f"纳入定位：核心农业作业 {S['core']} 篇 / 补充性文献 {S['supp']} 篇（编号单元格浅橙底），"
           f"后者含空中物理交互 12 篇、非 UAV 台架或地面机具 {S['ref']} 篇（01-22、01-24、01-25）。"
           f"证据级别：全文 {S['full']} / 摘要级 {S['abs']} / 题录级 {S['bib']}。\n"
           "v4（2026-12-03）：按 08_喷施构型与控制补充 新增 01-11～01-25 共 15 篇（喷头构型与旋翼下洗 5、"
           "飞行轨迹与喷洒控制 5、变量喷施闭环 5）。完整定义、补充性文献说明与证据口径见「03 字段说明」。")
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=6)
    c = ws.cell(row=2, column=1, value=sub)
    c.font = Font(name="微软雅黑", size=9, color="555555")
    c.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    ws.row_dimensions[2].height = 112

    hrow = 3
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for j, h in enumerate(HEADERS, 1):
        c = ws.cell(row=hrow, column=j, value=h)
        c.font = Font(name="微软雅黑", size=9, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F4E3D")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border
    ws.row_dimensions[hrow].height = 52

    band = {"Material-delivery": "EAF3EE", "Physical-interaction": "FDEFEF",
            "Pollination": "F7F0FA"}
    for i, r in enumerate(data, hrow + 1):
        key = r["cat"].split(" ")[1] if " " in r["cat"] else r["cat"]
        fill = PatternFill("solid", fgColor=band.get(key, "FFFFFF"))
        maxlines = 1
        for j, k in enumerate(KEYS, 1):
            v = r[k]
            if j == 3 and isinstance(v, str) and " " in v and any(k in v for k in ("Material", "Physical", "Pollination")):
                v = v.replace(" Material-delivery", "\nMaterial-delivery").replace(
                    " Physical-interaction", "\nPhysical-interaction").replace(
                    " Pollination", "\nPollination")
            cell = ws.cell(row=i, column=j, value=v)
            cell.font = Font(name="微软雅黑", size=9)
            cell.fill = fill
            cell.border = border
            if j >= WRAP_FROM:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                est = sum(max(1, int(len(x) / max(6, WIDTHS[j - 1] * 0.55)) + 1)
                          for x in str(v or "").split("\n"))
                maxlines = max(maxlines, est)
            else:
                cell.alignment = Alignment(vertical="center",
                                           horizontal="center" if j in (1, 2, 10, 14, 27) else "left",
                                           wrap_text=True)
        # 补充性文献：编号单元格加浅橙底以示区分
        if r["scope"].startswith("补充"):
            cell = ws.cell(row=i, column=1)
            cell.fill = PatternFill("solid", fgColor="FDE9D9")
        ws.row_dimensions[i].height = min(340, max(36, maxlines * 12.4))

    for j, w in enumerate(WIDTHS, 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = "G4"
    ws.auto_filter.ref = f"A{hrow}:{get_column_letter(N)}{hrow + len(data)}"
    ws.print_title_rows = "3:3"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = 8
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 3
    ws.page_setup.fitToHeight = 0

    # ---------------- 02 机制汇总 ----------------
    ws2 = wb.create_sheet("02 机制汇总")
    h2 = ["执行机制大类", "作业子类", "篇数", "其中核心农业作业", "其中补充性文献",
          "SCI", "EI/ESCI", "有全文", "代表条目（编号）", "该类的共同作业特征"]
    for j, h in enumerate(h2, 1):
        c = ws2.cell(row=1, column=j, value=h)
        c.font = Font(name="微软雅黑", size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F4E3D")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws2.row_dimensions[1].height = 42

    feat = {
        "Spraying（喷施）": "雾滴经喷头雾化后靠下洗气流与重力沉降附着靶标；机构不需机械操控作物，核心指标为沉积均匀性与飘移率",
        "Seeding（播种）": "种子由排种/撒种机构定量排出后自由落体入田；机构只与种子作用，不对作物施加机械操作",
        "Fertilization（施肥）": "颗粒肥经离心盘或气力通道抛出形成幅宽；均匀性受转速、高度与气流整流影响，机构不操控作物",
        "Pruning（修剪）": "末端切割工具（锯/剪）切断枝条并承受切削反力。本批 4 篇均为林木/输电走廊修枝，列为补充性空中接触作业",
        "Harvesting（采收/抓取）": "夹持—旋拧/拉脱/锯断果实或果穗；末端需对位姿并对果柄施加力/力矩",
        "Sampling / other interaction（采样等接触）": "末端伸入冠层/崖壁剪取或抓取样本，强调可达性与非结构化目标定位；均属补充性空中物理交互研究",
        "Non-contact delivery（非接触）": "花粉随液体雾滴或气流送抵柱头，机构不接触花器",
        "Direct contact（接触式）": "以授粉杆等末端主动触碰花朵完成授粉动作",
        "Non-contact & Direct contact（综述）": "综述类，同时覆盖非接触喷施与接触式授粉两条路线",
        "—（摘要级，未细分）": "仅摘要，综述未给出可判别的机构类型，暂不细分",
    }
    rr = 2
    tot = [0, 0, 0, 0, 0, 0]
    for cat in ("Material-delivery", "Physical-interaction", "Pollination"):
        subs = {}
        for d in data:
            if d["cat"].startswith(tuple("①②③")) and CAT_CN[cat] == d["cat"]:
                subs.setdefault(d["sub"], []).append(d)
        for s, items in subs.items():
            n = len(items)
            core = sum(1 for x in items if x["scope"].startswith("核心"))
            supp = n - core
            sci = sum(1 for x in items if x["idx"] == "SCI")
            ei = sum(1 for x in items if x["idx"] in ("EI", "ESCI"))
            full = sum(1 for x in items if x["ev"] == "全文")
            vals = [CAT_CN[cat], s, n, core, supp, sci, ei, full,
                    "、".join(x["code"] for x in items), feat.get(s, "")]
            for j, v in enumerate(vals, 1):
                c = ws2.cell(row=rr, column=j, value=v)
                c.font = Font(name="微软雅黑", size=10)
                c.alignment = Alignment(horizontal="center" if 3 <= j <= 8 else "left",
                                        vertical="center", wrap_text=True)
            tot[0] += n; tot[1] += core; tot[2] += supp; tot[3] += sci
            tot[4] += ei; tot[5] += full
            rr += 1
    vals = ["合计", "三类作业", tot[0], tot[1], tot[2], tot[3], tot[4], tot[5], "", ""]
    for j, v in enumerate(vals, 1):
        c = ws2.cell(row=rr, column=j, value=v)
        c.font = Font(name="微软雅黑", size=10, bold=True)
        c.fill = PatternFill("solid", fgColor="EAF3EE")
        c.alignment = Alignment(horizontal="center" if j != 2 else "left", vertical="center")

    # 备注（问题2 的核心处理）
    ref_ids = [d["code"] for d in data if d["scope"].startswith("补充·非 UAV")]
    supp_ids = [d["code"] for d in data if d["scope"].startswith("补充")]
    note_rows = [
        ("备注 1｜补充性文献定位",
         "Supplementary aerial physical-interaction studies, not directly classified as agricultural production "
         "operations. ／ 补充性空中物理交互文献，不直接归为农业生产作业。"),
        ("备注 2｜具体范围",
         "05-01–05-04（输电走廊/林木修枝，4 篇）、07-01–07-07 与 07-09（森林冠层采样、悬崖植物采样、"
         "冠层/槲寄生管理、系留平台，8 篇），合计 12 篇。保留这些文献的原因是其在机械臂运动学、接触力控制、"
         "平台稳定性与悬吊系统控制方面具有参考价值；但引用时应说明其用于技术支撑，而非直接证明农业作业需求。"),
        ("备注 3｜例外说明",
         "07-08（樱桃采摘，单自由度折展臂）虽原编号归入 07 组，但作业对象与动作属农业生产中的采收，"
         "故计入核心农业作业（② 物理接触 / Harvesting）。04-01 为林业种子园套袋注粉，作业逻辑与园艺授粉一致，计入核心。"),
        ("备注 4｜v4 增补批次的平台口径",
         "01-11～01-25 为「喷施构型与控制」定向增补：A 组喷头构型与旋翼下洗 5 篇、B 组飞行轨迹与喷洒控制 5 篇、"
         "C 组变量喷施闭环 5 篇。其中 " + "、".join(ref_ids) + " 为喷施台架或地面喷杆机具，"
         "不属无人机平台，仅作 PWM 阀门/流量闭环控制方法的参考，已单列为「补充·非 UAV 平台」，"
         "引用时不可作为 UAV 作业能力的证据。01-12、01-20 因出版商限制未获全文，仅摘要级。"),
    ]
    rr += 2
    for a, b in note_rows:
        ca = ws2.cell(row=rr, column=1, value=a)
        ca.font = Font(name="微软雅黑", size=9, bold=True, color="9C4A1A")
        ca.alignment = Alignment(vertical="top", wrap_text=True)
        ws2.merge_cells(start_row=rr, start_column=2, end_row=rr, end_column=10)
        cb = ws2.cell(row=rr, column=2, value=b)
        cb.font = Font(name="微软雅黑", size=9, color="7F3F0F")
        cb.alignment = Alignment(vertical="top", wrap_text=True)
        cb.fill = PatternFill("solid", fgColor="FDF2E3")
        ws2.row_dimensions[rr].height = 18 * (1 + len(b) // 90)
        rr += 1

    # 证据级别核对（问题3）
    rr += 1
    ca = ws2.cell(row=rr, column=1, value="证据级别核对")
    ca.font = Font(name="微软雅黑", size=10, bold=True, color="1F4E3D")
    rr += 1
    heads = [(1, 1, "证据级别"), (2, 3, "定义"), (4, 4, "篇数"), (5, 10, "条目编号 / 说明")]
    for cs, ce, h in heads:
        if ce > cs:
            ws2.merge_cells(start_row=rr, start_column=cs, end_row=rr, end_column=ce)
        c = ws2.cell(row=rr, column=cs, value=h)
        c.font = Font(name="微软雅黑", size=9, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="4F7A63")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    rr += 1
    full_ids = [d["code"] for d in data if d["ev"] == "全文"]
    abs_ids = [d["code"] for d in data if d["ev"] == "摘要级"]
    bib_ids = [d["code"] for d in data if d["ev"] == "题录级"]
    evrows = [
        ("全文", "获得 PDF 全文并据全文填写 10 字段，附页码与原句", len(full_ids),
         f"{len(full_ids)} 篇：01-01～01-25、02-01～07-09 中除下列 {len(abs_ids)} 篇"),
        ("摘要级", "仅摘要或部分信息，可支撑类别判断，不足以支撑全部机理性字段", len(abs_ids),
         "、".join(abs_ids)),
        ("题录级", "仅标题/作者/期刊等题录信息", len(bib_ids), "本批无"),
    ]
    def evrow(a, b, n, ids, bold=False):
        nonlocal rr
        ws2.merge_cells(start_row=rr, start_column=2, end_row=rr, end_column=3)
        ws2.merge_cells(start_row=rr, start_column=5, end_row=rr, end_column=10)
        for col, v in ((1, a), (2, b), (4, n), (5, ids)):
            c = ws2.cell(row=rr, column=col, value=v)
            c.font = Font(name="微软雅黑", size=9, bold=bold,
                          color="9C4A1A" if col == 5 and bold else None)
            c.alignment = Alignment(vertical="top", wrap_text=True,
                                    horizontal="center" if col == 4 else "left")
        for j in range(1, 11):
            ws2.cell(row=rr, column=j).border = Border(left=thin, right=thin, top=thin, bottom=thin)
        rr += 1

    for a, b, n, ids in evrows:
        evrow(a, b, n, ids)
    evrow("合计", "全文 + 摘要级 + 题录级", len(data),
          f"与「01 精读明细」证据级别列、本表“有全文”合计 {S['full']} 一致", bold=True)

    for j, w in enumerate([26, 30, 8, 14, 12, 7, 9, 9, 30, 46], 1):
        ws2.column_dimensions[get_column_letter(j)].width = w
    ws2.freeze_panes = "A2"
    ws2.page_setup.paperSize = 8
    ws2.page_setup.orientation = "landscape"
    ws2.sheet_properties.pageSetUpPr.fitToPage = True
    ws2.page_setup.fitToWidth = 1
    ws2.page_setup.fitToHeight = 0

    # ---------------- 03 字段说明 ----------------
    ws3 = wb.create_sheet("03 字段说明")
    ws3.column_dimensions["A"].width = 24
    ws3.column_dimensions["B"].width = 64
    lines = [
        ("表名", f"农业作业型无人机·按执行机制重分类的精读表（{S['n']} 篇）v4"),
        ("版本", "v4（2026-12-03）：在 v3 基础上新增 08_喷施构型与控制补充 15 篇（01-11～01-25），并新增「补充·非 UAV 平台」口径与增补批次的备注"),
        ("v3 修订留痕", "v3（2026-12-02）按评审意见改 4 处：物料投送定义收紧、07/05 类单列补充、证据级别三档纠错、My interpretation 降确定性"),
        ("与一期表的关系", "一期表（农业作业类型文献汇总表_SCI-EI_2026-11-30）按 01–07 作业类型编号；本表在同一批文献上换成三机制分类，并补 10 个精读字段"),
        ("分类判据（核心）", "判据是「无人机搭载的作业机构是否需要与作物发生直接机械接触」，而非「是否存在任何接触」。"
                          "喷洒雾滴附着叶面、种子/肥料落到土壤，均属物料输运的结果，不构成机械操控。"),
        ("① 物料投送 定义", DEF_MD),
        ("② 物理接触 定义", DEF_PI),
        ("③ 授粉 定义", DEF_PO),
        ("纳入定位｜分级", f"「核心·农业生产作业」（{S['core']} 篇）与「补充」（{S['supp']} 篇）两级；补充级又分「空中物理交互/接触」12 篇与「非 UAV 平台」{S['ref']} 篇。"
                        "补充类文献保留在表中，用于支撑机械臂运动学、接触力控制、平台稳定性与悬吊系统控制的论述，"
                        "但不作为农业作业需求的直接证据。"),
        ("纳入定位｜为何单列", "05-01–05-04 的对象是输电线路走廊/林木修枝，不是典型果园或农田修剪；"
                          "07-01–07-07、07-09 是森林冠层采样、悬崖植物采样、槲寄生管理与系留平台。"
                          "若直接并入核心分类，会使综述研究对象不断向通用空中操作偏移，故单列并加备注。"),
        ("纳入定位｜例外", "07-08（樱桃采摘）按作业对象与动作判为农业生产采收，计入核心；04-01（林业种子园套袋注粉）作业逻辑同园艺授粉，计入核心。"),
        ("Field 1 Operation mechanism", "作业机构的形式、安装位置与动作流程；综述类填“综述，无自研机构”并说明其梳理框架"),
        ("Field 2 Physical interaction", "按上述判据回答“是否需要直接机械操控作物”；需要则写清接触部位与施力方式（夹、拧、锯、剪、顶推）"),
        ("Field 3 Payload and structure", "搭载的作业装置及其结构特点、安装方式、关键结构参数（载荷量、喷头数、臂展等原文给出的数值）"),
        ("Field 4 Kinematic requirements", "需完成的运动类型、自由度数量、工作空间或末端位姿要求；无作业机构者明确写“无”"),
        ("Field 5 Control requirements", "控制方法（PID/MPC/滑模/视觉伺服等）及其解决的具体控制问题；纯开环参数寻优如实标注"),
        ("Field 6 Experimental validation", "区分仿真（DEM/CFD/数值）、室内台架、田间/现场，并给出原文报告的关键指标"),
        ("Field 7 Limitations", "只填作者明确指出的局限，或实验数据直接暴露的问题；作者未讨论则写“无（原文未设局限性讨论）”"),
        ("Field 8 Evidence location", "支撑判断的原文页码 + 章节/图表编号（页码为 PDF 物理页）"),
        ("Field 9 Evidence quotation", "能直接支撑判断的英文原句，逐字摘录并标页码；综述类摘其核心论断"),
        ("Field 10 My interpretation", "本人对这篇文献的判断。表述分层：原文明确指出的事实用陈述句；由机构设计推导的用"
                                      "“从该机构设计可以看出”；推测性影响用“这可能…”；研究建议用“这提示后续研究需要考虑…”。"
                                      "不把推测写成原文结论，也不使用“必然/彻底/完全/唯一”等绝对化措辞。"),
        ("证据级别｜三档", f"全文（{S['full']} 篇）＝获得 PDF 并据全文填写 10 字段；摘要级（{S['abs']} 篇：04-01、04-03、04-04、04-06、05-03、07-01、01-12、01-20）"
                       "＝仅摘要或部分信息；题录级＝仅标题/作者/期刊（本批无）。"
                       f"「02 机制汇总」的“有全文”列按本列判定，两表合计均为 {S['full']}，已核对一致。"),
        ("摘要级文献的处理", "04-01、04-04、01-12、01-20 依摘要填了可核实字段（未给页码，正文已注明“摘要未明确”）；"
                       "04-03、04-06、05-03、07-01 摘要信息不足以支撑机理性字段，10 字段一律填“无（无全文，仅摘要级，未通读原文）”，不作推断。"),
        ("v5 新增工作表", "「04 喷洒构型矩阵」把 01 类 25 篇按 6 个构型维度重组（旋翼—喷头相对位置、喷杆布局与喷头间距、"
                        "喷头类型与参数、旋翼气流影响、构型评价指标、证据局限与设计启示），并给页码定位；"
                        "「05 构型规律归纳」提炼 24 条规律并标证据强度；「06 矩阵口径说明」交代空白含义与边界。"
                        "04/05 只增不改，01–03 的内容与 v4 完全一致。"),
        ("v4 增补说明", "新增 01-11～01-25 共 15 篇，三方向各 5 篇：喷头构型与旋翼下洗（01-11～01-15）、飞行轨迹与喷洒控制（01-16～01-20）、变量喷施闭环（01-21～01-25）。其中 01-22、01-24 为喷施台架、01-25 为地面喷杆机具，平台不属 UAV，已标「补充·非 UAV 平台」，仅作控制方法参考。"),
        ("v3 修正记录", "① 01-07 原标“摘要级”，经核为 21 页完整 PDF，改为“全文”；② 06-02 原标“摘要级”，"
                    "经核为 8 页 RA-L 全文，改为“全文”；③ 05-03 原标“全文”但无 PDF，改为“摘要级”。"
                    "三项修正后全文 38 / 摘要级 6，与有 PDF 的 38 篇完全吻合。"),
        ("待人工复核", "① 04-04 摘要提到三品种田间对比，全文被 Cloudflare 拦截未获取；② 05-01/05-02 为仿真结论，无真机数据；"
                   "③ 06-02 字段证据主要来自摘要与引言，尚未逐节精读；④ 01-12（COMPAG）、01-20（STOTEN）为 Elsevier 混合 OA，直链与仓库镜像均返回 403，仅得摘要，需机构权限补全文；⑤ 01-17 为无冠层野外试验，冠层沉积结论需谨慎外推。"),
    ]
    for i, (a, b) in enumerate(lines, 1):
        ca = ws3.cell(row=i, column=1, value=a)
        ca.font = Font(name="微软雅黑", size=10, bold=True, color="1F4E3D")
        ca.alignment = Alignment(vertical="top", wrap_text=True)
        cb = ws3.cell(row=i, column=2, value=b)
        cb.font = Font(name="微软雅黑", size=10)
        cb.alignment = Alignment(vertical="top", wrap_text=True)
        vis = sum(2 if ord(ch) > 127 else 1 for ch in b)
        est = max(1, -(-vis // 60))
        ws3.row_dimensions[i].height = 14.5 * est + 5
    ws3.sheet_properties.pageSetUpPr.fitToPage = True
    ws3.page_setup.orientation = "portrait"
    ws3.page_setup.paperSize = 9
    ws3.page_setup.fitToWidth = 1
    ws3.page_setup.fitToHeight = 0
    ws3.print_area = f"A1:B{len(lines)}"
    ws3.page_margins.left = ws3.page_margins.right = 0.4
    ws3.page_margins.top = ws3.page_margins.bottom = 0.5

    from spray_matrix import add_sheets
    add_sheets(wb)
    wb.save(path)
    return path


if __name__ == "__main__":
    data = build()
    print("rows", len(data))
    out = os.path.join(BASE, "农业作业型无人机_执行机制重分类精读表_2026-12-02.xlsx")
    write_xlsx(data, out)
    json.dump(data, open(os.path.join(BASE, "_cand", "rows_v2.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("saved", out)
