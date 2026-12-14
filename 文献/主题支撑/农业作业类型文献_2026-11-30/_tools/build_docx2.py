# -*- coding: utf-8 -*-
"""三期精读表 Word 版：每篇一张卡片，10 字段纵向展开（v3 修订）"""
import json, os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.oxml import OxmlElement

BASE = r"D:\study\无人机\农业作业类型文献_2026-11-30"
data = json.load(open(os.path.join(BASE, "_cand", "rows_v2.json"), encoding="utf-8"))

FIELDS = [
    ("Operation mechanism｜具体执行方式", "mech"),
    ("Physical interaction｜是否与作物直接机械接触、如何接触", "contact"),
    ("Payload and structure｜作业装置及其结构特点", "payload"),
    ("Kinematic requirements｜运动需求（自由度/工作空间/末端位姿）", "kinema"),
    ("Control requirements｜控制方法及解决的控制问题", "control"),
    ("Experimental validation｜仿真/室内/田间", "exp"),
    ("Limitations｜作者指出的局限或实验暴露的问题", "limit"),
    ("Evidence location｜原文页码/章节/图表", "ev_loc"),
    ("Evidence quotation｜英文原文摘录", "ev_quote"),
    ("My interpretation｜我的理解", "mine"),
]

GREEN = RGBColor(0x1F, 0x4E, 0x3D)
GREY = RGBColor(0x55, 0x55, 0x55)
ORANGE = RGBColor(0x9C, 0x4A, 0x1A)


def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    el = OxmlElement("w:shd")
    el.set(qn("w:fill"), color)
    tcPr.append(el)


def set_cell(cell, text, size=8.5, bold=False, color=None, align=None):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.bold = bold
    run.font.name = "微软雅黑"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    if color:
        run.font.color.rgb = color
    if align:
        p.alignment = align


def para(text, size=9, bold=False, color=None, before=0, after=3, indent=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.15
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold
    r.font.name = "微软雅黑"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    if color:
        r.font.color.rgb = color
    return p


def bullet(text, size=8.5, color=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.line_spacing = 1.12
    r = p.add_run("· " + text)
    r.font.size = Pt(size)
    r.font.name = "微软雅黑"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    if color:
        r.font.color.rgb = color
    return p


doc = Document()
sec = doc.sections[0]
sec.orientation = WD_ORIENT.PORTRAIT
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(1.6)
sec.top_margin = sec.bottom_margin = Cm(1.5)

st = doc.styles["Normal"]
st.font.name = "微软雅黑"
st.font.size = Pt(9)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

# ---------------- 封面 ----------------
p = doc.add_paragraph()
r = p.add_run("农业作业型无人机 · 按执行机制重分类的精读表")
r.bold = True
r.font.size = Pt(18)
r.font.color.rgb = GREEN
r.font.name = "微软雅黑"
r._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

N_ALL = len(data)
N_CORE = sum(1 for x in data if x["scope"].startswith("核心"))
N_REF = sum(1 for x in data if x["scope"].startswith("补充·非 UAV"))
N_FULL = sum(1 for x in data if x["ev"] == "全文")
N_ABS = sum(1 for x in data if x["ev"] == "摘要级")
para(f"v5 ｜ {N_ALL} 篇 ｜ ① 物料投送（喷施/播种/施肥）· ② 物理接触（修剪/采收/采样）· ③ 授粉（非接触投送/接触式）", 10, color=GREY)
para("每篇 10 字段：执行方式 · 物理接触 · 载荷结构 · 运动需求 · 控制需求 · 实验验证 · 局限性 · 证据位置 · 英文原句 · 我的理解",
     8.5, color=RGBColor(0x66, 0x66, 0x66))

# ---------------- 修订说明 ----------------
para("一、分类判据（v3 修订，v4 沿用）", 11, bold=True, color=GREEN, before=12, after=4)
para("判据不是「是否存在任何接触」，而是「无人机搭载的作业机构是否需要与作物发生直接机械接触」。"
     "喷洒时雾滴附着叶面、播种施肥时种子肥料落到土壤，都属于物料输运的结果，不构成对作物的机械操控，"
     "因此仍归入物料投送。", 9, indent=True)
para("Material-delivery tasks: Agricultural materials are transported and released or distributed by UAV-mounted "
     "devices, without requiring direct mechanical manipulation of crops by the operation mechanism.", 8.5, color=GREY, indent=True)
para("Physical-interaction tasks: The UAV-mounted operation mechanism must directly contact and exert force/torque "
     "on the crop (cutting, grasping, shaking, twisting).", 8.5, color=GREY, indent=True)

para("二、纳入定位：核心农业作业 / 补充性空中物理交互", 11, bold=True, color=GREEN, before=10, after=4)
para(f"{N_ALL} 篇中 {N_CORE} 篇为核心农业生产作业，{N_ALL - N_CORE} 篇为补充性文献"
     f"（空中物理交互 12 篇、非 UAV 台架或地面机具 {N_REF} 篇）。补充类保留在表中，用于支撑机械臂运动学、"
     "接触力控制、平台稳定性与悬吊系统控制的论述，但不作为农业作业需求的直接证据。", 9, indent=True)
bullet("05-01–05-04：输电线路走廊/林木修枝，非典型果园或农田修剪任务")
bullet("07-01、07-02、07-04、07-07：森林冠层采样")
bullet("07-03：森林冠层/槲寄生管理（林业有害生物防治）")
bullet("07-05、07-06：悬崖植物采样")
bullet("07-09：系留式森林机器人（视角/框架论文，无实体作业验证）")
bullet("例外：07-08 樱桃采摘按对象与动作计入核心采收；04-01 林业种子园套袋注粉作业逻辑同园艺授粉，计入核心")
bullet("非 UAV 平台：01-22、01-24 为喷施台架，01-25 为地面自走式喷杆机，仅作 PWM 阀门/流量闭环的控制方法参考")
para("Supplementary aerial physical-interaction studies, not directly classified as agricultural production operations.",
     8.5, color=ORANGE, indent=True)

para("三、证据级别（三档，两表已核对一致）", 11, bold=True, color=GREEN, before=10, after=4)
bullet(f"全文 {N_FULL} 篇：获得 PDF 并据全文填写 10 字段，附页码与英文原句")
bullet(f"摘要级 {N_ABS} 篇：04-01、04-03、04-04、04-06、05-03、07-01、01-12、01-20；仅摘要或部分信息，不足以支撑全部机理性字段")
bullet("题录级 0 篇：本批无")
para(f"修正后全文 {N_FULL} 篇 = 有 PDF 的 {N_FULL} 篇；v3 曾纠 3 处误标（01-07、06-02 摘要级→全文，05-03 全文→摘要级）。", 8.5, color=ORANGE, indent=True)

para("四、v4 增补批次（2026-12-03）", 11, bold=True, color=GREEN, before=10, after=4)
para("按「喷施构型与控制」三个方向各补 5 篇，共 15 篇：", 9, indent=True)
bullet("A 喷头构型与旋翼下洗：01-11 六旋翼悬停下洗 CFD · 01-12 四旋翼下洗对沉积的影响 · 01-13 水稻田下洗涡旋与沉积 · 01-14 单旋翼直升机下洗分布 · 01-15 风洞喷头飘移")
bullet("B 飞行轨迹与喷洒控制：01-16 桃园飞行速度 · 01-17 高度/地速与喷幅 · 01-18 WSN 辅助航迹调飘移 · 01-19 果园航点规划 · 01-20 葡萄园 12 种配置")
bullet("C 变量喷施闭环：01-21 处方图+PID/PWM · 01-22 双闭环模糊 PID 台架 · 01-23 单位面积施药量恒定 · 01-24 错相 PWM 台架 · 01-25 地面机具 site-specific 施药")
para("新增文献统一按原 10 字段填写，页码为 PDF 物理页；01-12、01-20 因 Elsevier 混合 OA 直链与镜像均 403，仅摘要级。", 8.5, color=ORANGE, indent=True)

para("五、My interpretation 的表述规范", 11, bold=True, color=GREEN, before=10, after=4)
para("原文事实用陈述句；由机构设计推导的写「从该机构设计可以看出」；推测性影响写「这可能…」；"
     "研究建议写「这提示后续研究需要考虑…」。不使用「必然/彻底/完全/唯一」等绝对化措辞，"
     "不把个人推测写成文献结论。", 9, indent=True)

para("六、喷洒构型设计规律（01 类 25 篇，六维矩阵见 xlsx「04／05」表）", 11, bold=True, color=GREEN, before=10, after=4)
para("把 25 篇喷施文献按「旋翼—喷头相对位置 / 喷杆布局与间距 / 喷头类型与参数 / 旋翼气流 / 评价指标 / "
     "证据局限与启示」六维重排。同一事实与「01 精读明细」一致，未新增未经核实的结论；"
     "「无」表示该文献不涉及此维度，不等于该维度不重要。", 9, indent=True)

_t = doc.add_table(rows=1, cols=3)
_t.style = "Table Grid"
_h = ["维度", "有证据支撑的结论", "证据强度 / 缺口"]
for j, h in enumerate(_h):
    set_cell(_t.rows[0].cells[j], h, size=8, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
    shade(_t.rows[0].cells[j], "1F4E3D")
_rows = [
    ("D1 位置",
     "喷头越靠近翼尖（喷杆两端），被翼尖涡卷吸的雾滴越多、飘移越大；机身正下方喷头受机体遮挡、雾滴分散加剧；"
     "「正下方／正下方外延／旋翼内侧／喷杆分离」四种布局仅为概念分类，无同一机型内的四类定量对比",
     "中·两篇综述转述且可能同源；优劣属缺口"),
    ("D2 布局",
     "喷杆长度不应大于旋翼直径（综述转述）；本批间距参数多分布在 450–600 mm 附近（600 设计值／≥500 喷幅下限／500 台架／450–550 样本区间），"
     "性质不一且无间距优化试验；等间距不等于均匀沉积——四旋翼＋600 mm 等间距下 CV 仍达 87.14%",
     "中低·规则可能同源；L7 为强反例"),
    ("D3 喷头",
     "粒径是飘移主控：VMD 95.21→185.09 μm，累积飘移率 73.87%→23.06%；风洞内相近 DV50 时离心喷头飘移高于液压（无下洗、无冠层）；"
     "110° 扇形为小型机主流；静电可提升附着但重量与电导率未解",
     "强（01-02）／中（01-15，限风洞）"),
    ("D4 气流",
     "六旋翼悬停下洗可用 CFD 预测，z 向速度误差 <12%，呈收缩＋双峰；不同涡旋状态下沉积量相差约 7 倍（OV/SV/NV），"
     "提示气流状态是重要因素。但涡态由航拍图像判定、流场未测，且与飞行高度共变；25 篇仅 4 篇涉气流，仅 1 篇（摘要级）做两相耦合",
     "强（流场）／中（涡态—沉积）／缺口（两相耦合）"),
    ("D5 指标",
     "口径不统一：沉积量、覆盖率、CV、飘移率、喷幅、NMD/VMD 混用；CV≤25% 被用作有效喷幅判据；"
     "同一构型下均值与变异可给出相反结论（01-24 均值 +4.87%、变异率 −20.87%）",
     "强·多篇并用"),
    ("D6 局限",
     "25 篇中真正做构型对比的只有 5 篇（位置 01-17、粒径 01-02、喷头类型 01-15、喷头×模式 01-20、相位 01-24）；"
     "无一篇系统扫描「间距×横向偏移」，故仅能给出部分设计参考，不能确定普适最优构型",
     "强·本表统计"),
]
for a, b, c in _rows:
    cells = _t.add_row().cells
    set_cell(cells[0], a, size=8, bold=True)
    shade(cells[0], "EAF3EE")
    set_cell(cells[1], b, size=8)
    set_cell(cells[2], c, size=8)
    for cc in cells:
        tcPr = cc._tc.get_or_add_tcPr()
        tcPr.append(OxmlElement("w:cantSplit"))

for row in _t.rows:
    row.cells[0].width = Cm(2.6)
    row.cells[1].width = Cm(10.6)
    row.cells[2].width = Cm(4.6)

para("", 4, after=2)
para("可引用的三条设计参考（性质不同，引用时须注明条件）：", 9, bold=True, color=GREEN, before=6, after=3)
bullet("几何布局：喷杆长度 ≤ 旋翼直径，喷头避开翼尖涡区与机身正下方遮挡区（01-03 p3、01-05 p8；均为综述转述，且 01-05 明示转述 Wang 2017，两篇可能同源，本批无独立实测）")
bullet("喷头参数：水稻冠层条件下取 Dv0.5 ≥ 160 μm，并保留下风向 ≥ 10 m 缓冲带（01-02 p6–8，单作物单机型单气象窗口的田间实测）；这是喷头选型建议，不宜作为其他作物或机型的通用构型约束")
bullet("评价方法：构型评价同时报「均值＋变异」：只报沉积量会把 CV 87% 的处理误判为优（01-13 p7、01-24 p5–9）")
para("完整的 25 篇×6 维矩阵（含每格页码定位）、24 条规律及其证据强度分级，见 xlsx「04 喷洒构型矩阵」「05 构型规律归纳」；"
     "空值与边界说明见「06 矩阵口径说明」。", 8.5, color=ORANGE, indent=True)

# ---------------- 卡片 ----------------
order = {"Material-delivery": 0, "Physical-interaction": 1, "Pollination": 2}
data.sort(key=lambda x: (order.get(x["cat"].split(" ")[1] if " " in x["cat"] else "", 9), x["code"]))

cur_cat = None
for d in data:
    cat = d["cat"]
    if cat != cur_cat:
        cur_cat = cat
        h = doc.add_paragraph()
        hr = h.add_run(cat)
        hr.bold = True
        hr.font.size = Pt(13)
        hr.font.color.rgb = GREEN
        hr.font.name = "微软雅黑"
        hr._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
        h.paragraph_format.space_before = Pt(16)
        h.paragraph_format.space_after = Pt(4)

    supp = d["scope"].startswith("补充")
    hp = doc.add_paragraph()
    hp.paragraph_format.space_before = Pt(9)
    hp.paragraph_format.space_after = Pt(2)
    head = f"{d['code']}　{d['sub']}"
    hr = hp.add_run(head)
    hr.bold = True
    hr.font.size = Pt(10)
    hr.font.color.rgb = ORANGE if supp else GREEN
    hr.font.name = "微软雅黑"
    hr._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    if d["scope"].startswith("补充·非 UAV"):
        tag = "　［补充·非 UAV 平台］"
    elif supp:
        tag = "　［补充·非直接农业作业］"
    else:
        tag = ""
    if tag:
        rt0 = hp.add_run(tag)
        rt0.bold = True
        rt0.font.size = Pt(8.5)
        rt0.font.color.rgb = ORANGE
        rt0.font.name = "微软雅黑"
        rt0._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

    ht = doc.add_paragraph()
    ht.paragraph_format.space_after = Pt(2)
    rt = ht.add_run(d["title"])
    rt.bold = True
    rt.font.size = Pt(9.5)
    rt.font.name = "微软雅黑"
    rt._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

    cite = (f"{d['fa']} et al., {d['journal']} {d['year']}, {d['vip']}｜DOI: {d['doi']}｜"
            f"收录：{d['idx']}｜原编号 {d['orig']}｜对象：{d['obj']}｜证据：{d['ev']}")
    hc = doc.add_paragraph()
    hc.paragraph_format.space_after = Pt(1)
    rc = hc.add_run(cite)
    rc.font.size = Pt(8)
    rc.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    rc.font.name = "微软雅黑"
    rc._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

    hs = doc.add_paragraph()
    hs.paragraph_format.space_after = Pt(3)
    rs = hs.add_run("纳入定位：" + d["scope"].replace("\n", " "))
    rs.font.size = Pt(8)
    rs.font.color.rgb = ORANGE if supp else RGBColor(0x33, 0x66, 0x4D)
    rs.font.name = "微软雅黑"
    rs._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")

    t = doc.add_table(rows=0, cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for label, key in FIELDS:
        cells = t.add_row().cells
        cells[0].width = Cm(4.6)
        cells[1].width = Cm(13.2)
        set_cell(cells[0], label, size=7.5, bold=True)
        shade(cells[0], "FDE9D9" if supp else "EAF3EE")
        set_cell(cells[1], str(d.get(key, "") or "无"), size=8)
        # 禁止单行跨页断开（避免一个字段被切成两页）
        trPr = t.rows[-1]._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)

# ---------------- 统计核对页 ----------------
doc.add_page_break()
para("附：统计核对", 12, bold=True, color=GREEN, before=4, after=6)

from collections import Counter
cnt_ev = Counter(d["ev"] for d in data)
cnt_cat = Counter(d["cat"].split(" ")[1] if " " in d["cat"] else d["cat"] for d in data)
cnt_scope = Counter("补充" if d["scope"].startswith("补充") else "核心" for d in data)

t = doc.add_table(rows=1, cols=4)
t.style = "Table Grid"
t.autofit = False
hdr = ["证据级别", "篇数", "纳入定位", "篇数"]
for j, h in enumerate(hdr):
    set_cell(t.rows[0].cells[j], h, size=9, bold=True)
    shade(t.rows[0].cells[j], "1F4E3D")
    t.rows[0].cells[j].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
rows = [("全文", cnt_ev["全文"], "核心农业作业", cnt_scope["核心"]),
        ("摘要级", cnt_ev["摘要级"], "补充性文献（含非 UAV 台架）", cnt_scope["补充"]),
        ("题录级", cnt_ev["题录级"], "", ""),
        ("合计", sum(cnt_ev.values()), "合计", sum(cnt_scope.values()))]
for a, b, c_, d_ in rows:
    cells = t.add_row().cells
    for j, v in enumerate([a, str(b), c_, str(d_) if d_ != "" else ""]):
        set_cell(cells[j], v, size=8.5, bold=(a == "合计"))
        cells[j].width = Cm(3.2) if j % 2 == 0 else Cm(4.4)

para("", 6, after=4)
para("三机制分布：" + "｜".join(f"{k} {v} 篇" for k, v in cnt_cat.items())
     + f"。全文 {N_FULL} 篇与「有 PDF」一致；摘要级 {N_ABS} 篇为 04-01、04-03、04-04、04-06、05-03、07-01、01-12、01-20。",
     8.5, color=GREY)

doc.save(os.path.join(BASE, "农业作业型无人机_执行机制重分类精读表_2026-12-02.docx"))
print("ok")
