# -*- coding: utf-8 -*-
"""生成《农业作业型无人机任务需求与技术特征精读表》"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.pagebreak import Break

from care_data_a import R05, R06
from care_data_b import R07, R04, RN

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "农业作业型无人机_任务需求与技术特征精读表_2026-12-03.xlsx")

DARK = "1F4030"
MID = "3C6E52"
LIGHT = "EAF1EC"
WARN = "FBF0DC"
GREY = "F4F4F4"

thin = Side(style="thin", color="B7B7B7")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)

FN = "微软雅黑"

# 字段： (表头, 列宽, 数据键)
C_CODE = ("编号", 7, "c")
C_INFO = ("01 基本信息\n（作者·年份｜期刊｜标题）", 27, "info")
C_BRIEF = ("01 基本信息\n（作者·年份）", 15, "brief")
C02 = ("02 作业任务", 17, "task")
C03 = ("03 作业机制", 25, "mech")
C04 = ("04 作业机构", 26, "dev")
C05 = ("05 载荷特征", 23, "load")
C06 = ("06 机构布局", 18, "layout")
C07 = ("07 运动学需求", 24, "kin")
C08 = ("08 定位与感知", 24, "sen")
C09 = ("09 交互特征", 26, "inter")
C10 = ("10 控制策略", 22, "ctl")
C11 = ("11 控制目标", 16, "goal")
C12 = ("12 实验验证", 20, "exp")
C13 = ("13 性能指标", 20, "perf")
C14 = ("14 研究局限", 26, "lim")
C15 = ("15 对综述的启示", 26, "ins")

GROUP_A = [C_CODE, C_INFO, C02, C03, C04, C05, C06, C07, C08]
GROUP_B = [C_CODE, C_BRIEF, C09, C10, C11, C12, C13, C14, C15]

SECTIONS = [
    ("第一优先级｜采收与修剪（10 篇：05-01～05-04 修剪、06-01～06-06 采收）", R05 + R06),
    ("第一优先级延伸｜冠层物理交互与采样（9 篇：07-01～07-09；07-01 摘要级、07-09 观点文章）", R07),
    ("第二优先级｜授粉（8 篇：04-01～04-08；04-03、04-06 摘要级）", R04),
    ("补充｜接触力学与稳定性的机理参照（2 篇，非农业场景，仅支撑 09 交互特征）", RN),
]


def brief(info):
    parts = info.split("｜")
    return "｜".join(parts[:2]) if len(parts) >= 2 else info


def fit_height(ws, row, widths, fs=8.5):
    ml = 1
    for idx, w in widths.items():
        v = ws.cell(row, idx).value
        if v is None:
            continue
        cap = max(5, int(w / 1.68))
        n = 0
        for seg in str(v).split("\n"):
            n += max(1, math.ceil(len(seg) / cap))
        ml = max(ml, n)
    ws.row_dimensions[row].height = min(409, max(18, ml * 11.9 + 8))


def page_setup(ws, ncol, nrow, paper=8, orient="landscape", scale=None):
    ws.page_setup.orientation = orient
    ws.page_setup.paperSize = paper
    if scale:
        ws.sheet_properties.pageSetUpPr.fitToPage = False
        ws.page_setup.scale = scale
    else:
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
    ws.page_margins.left = ws.page_margins.right = 0.25
    ws.page_margins.top = 0.9
    ws.page_margins.bottom = 0.45
    ws.page_margins.header = 0.3
    ws.page_margins.footer = 0.2
    ws.print_area = f"A1:{get_column_letter(ncol)}{nrow}"


def head_block(ws, ncol, title, note, header, widths):
    ws.sheet_view.showGridLines = False
    ws.oddHeader.center.text = title
    ws.oddHeader.center.size = 9
    ws.oddHeader.center.font = FN
    ws.oddFooter.right.text = "第 &P 页 / 共 &N 页"
    ws.oddFooter.right.size = 8
    ws.oddFooter.left.text = "农业作业型无人机任务需求与技术特征精读表｜2026-12-03"
    ws.oddFooter.left.size = 8
    for j, (h, w, _) in enumerate(header, start=1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncol)
    c = ws.cell(1, 1, title)
    c.font = Font(name=FN, size=12.5, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=DARK)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 26
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=ncol)
    c = ws.cell(2, 1, note)
    c.font = Font(name=FN, size=8, italic=True, color="444444")
    c.fill = PatternFill("solid", fgColor=LIGHT)
    c.alignment = Alignment(vertical="center", wrap_text=True, indent=1)
    ws.row_dimensions[2].height = 30
    for j, (h, w, _) in enumerate(header, start=1):
        c = ws.cell(3, j, h)
        c.font = Font(name=FN, size=8, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=MID)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BOX
    ws.row_dimensions[3].height = 30


def detail(ws, header, note, title):
    ncol = len(header)
    widths = {j: w for j, (_, w, _) in enumerate(header, start=1)}
    head_block(ws, ncol, title, note, header, widths)
    r = 4
    for sect, group in SECTIONS:
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=ncol)
        c = ws.cell(r, 1, sect)
        c.font = Font(name=FN, size=8.5, bold=True, color=DARK)
        c.fill = PatternFill("solid", fgColor=WARN)
        c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        for j in range(1, ncol + 1):
            ws.cell(r, j).border = BOX
        ws.row_dimensions[r].height = 19
        r += 1
        for row in group:
            for j, (h, w, key) in enumerate(header, start=1):
                v = brief(row["info"]) if key == "brief" else row.get(key, "未报告")
                c = ws.cell(r, j, v)
                c.border = BOX
                c.font = Font(name=FN, size=8.5, bold=(j == 1))
                c.alignment = Alignment(horizontal="center" if j == 1 else "left",
                                        vertical="center" if j == 1 else "top",
                                        wrap_text=True, indent=0 if j == 1 else 1)
            fit_height(ws, r, widths)
            r += 1
    ws.freeze_panes = "C4"
    ws.print_title_rows = "1:3"
    page_setup(ws, ncol, r - 1)
    return r - 1


def plain_sheet(name, title, note, header, rows, widths_list, fs=8.5):
    s = wb.create_sheet(name)
    s.sheet_view.showGridLines = False
    s.oddHeader.center.text = title
    s.oddHeader.center.size = 9
    s.oddHeader.center.font = FN
    s.oddFooter.right.text = "第 &P 页 / 共 &N 页"
    s.oddFooter.right.size = 8
    s.oddFooter.left.text = "农业作业型无人机任务需求与技术特征精读表｜2026-12-03"
    s.oddFooter.left.size = 8
    n = len(header)
    for j, w in enumerate(widths_list, start=1):
        s.column_dimensions[get_column_letter(j)].width = w
    s.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n)
    c = s.cell(1, 1, title)
    c.font = Font(name=FN, size=12.5, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=DARK)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    s.row_dimensions[1].height = 26
    s.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n)
    c = s.cell(2, 1, note)
    c.font = Font(name=FN, size=8, italic=True, color="444444")
    c.fill = PatternFill("solid", fgColor=LIGHT)
    c.alignment = Alignment(vertical="center", wrap_text=True, indent=1)
    s.row_dimensions[2].height = 30
    for j, h in enumerate(header, start=1):
        c = s.cell(3, j, h)
        c.font = Font(name=FN, size=8.5, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=MID)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BOX
    s.row_dimensions[3].height = 26
    for i, row in enumerate(rows, start=4):
        for j, v in enumerate(row, start=1):
            c = s.cell(i, j, v)
            c.font = Font(name=FN, size=fs, bold=(j == 1))
            c.alignment = Alignment(horizontal="center" if j == 1 else "left",
                                    vertical="center" if j == 1 else "top",
                                    wrap_text=True, indent=0 if j == 1 else 1)
            c.border = BOX
            if i % 2 == 1:
                c.fill = PatternFill("solid", fgColor=GREY)
        fit_height(s, i, {j: widths_list[j - 1] for j in range(1, n + 1)}, fs=fs)
    s.freeze_panes = "A4"
    s.print_title_rows = "1:3"
    page_setup(s, n, 3 + len(rows))
    return s


wb = Workbook()

# ---------------- 00 使用说明 ----------------
ws0 = wb.active
ws0.title = "00 使用说明"
ws0.sheet_view.showGridLines = False
ws0.oddHeader.center.text = "农业作业型无人机任务需求与技术特征精读表｜使用说明与字段定义"
ws0.oddHeader.center.size = 9
ws0.oddHeader.center.font = FN

rows0 = [
    ("表名", "农业作业型无人机任务需求与技术特征精读表（15 字段·v1）"),
    ("编制日期", "2026-12-03"),
    ("覆盖范围", "第一优先级：采收与修剪 10 篇（05-01～05-04、06-01～06-06）；"
                 "第一优先级延伸：冠层物理交互与采样 9 篇（07-01～07-09）；"
                 "第二优先级：授粉 8 篇（04-01～04-08）；补充：接触力学与稳定性机理 2 篇（N01、N02，非农业场景）。共 29 篇。"),
    ("与旧表的关系", "本表独立于《执行机制重分类精读表》（59 篇）。旧表按作业类型与执行机制分类；"
                     "本表按「任务—机构—运动学—感知—交互—控制—验证」的技术特征重排。两表文献编号一致，可交叉检索。"),
    ("证据级别", "全文：已获 PDF 并通读；摘要级：仅获题录与摘要，机构与数值不可核实，表内逐格标注；"
                 "补充·非农业场景：不属农业作业，仅用于接触力与稳定性的机理参照。"),
    ("「未报告」约定", "凡原文未给出、或本表未能在原文中核实的，一律写「未报告」，不据题名或常识补写。"
                       "例：文献研究机械臂，但原文未给质量，则 05 载荷特征写「未报告」，不推断其质量与工作空间。"),
    ("作者结论 vs 本表判断", "「14 研究局限」中，冠以「作者：」者为原文自述，冠以「本表：」者为编表者分析判断，两者不混写。"),
    ("仿真 vs 实验", "「12 实验验证」严格按原文写：仿真、台架、室内、温室、田间。仅做仿真的研究，"
                      "本表不出现「验证」「试验证明」等表述。"),
    ("数值引用", "「13 性能指标」只抄原文数值并尽量标页码；原文仅定性描述的，写「未报告数值（仅定性）」。"),
    ("来源可追溯", "每条「15 对综述的启示」必须能回溯到本行前面的字段，不出现本行证据之外的新结论。"),
    ("版面说明", "01 表列数多，按字段拆为上下两半（1/2：01～08 字段；2/2：09～15 字段），两半均带编号与作者年份，可对照阅读。"),
]

ws0["A1"] = "农业作业型无人机任务需求与技术特征精读表"
ws0["A1"].font = Font(name=FN, size=16, bold=True, color="FFFFFF")
ws0["A1"].fill = PatternFill("solid", fgColor=DARK)
ws0["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws0.merge_cells("A1:C1")
ws0.row_dimensions[1].height = 34

ws0["A2"] = "说明：本表为 15 字段技术特征表，与 59 篇执行机制表并行使用；文献编号一致。"
ws0["A2"].font = Font(name=FN, size=9, italic=True, color="555555")
ws0["A2"].alignment = Alignment(vertical="center", indent=1)
ws0.merge_cells("A2:C2")
ws0.row_dimensions[2].height = 20

r = 4
for k, v in rows0:
    c = ws0.cell(r, 1, k)
    c.font = Font(name=FN, size=9, bold=True)
    c.fill = PatternFill("solid", fgColor=LIGHT)
    c.alignment = Alignment(vertical="center", wrap_text=True)
    c.border = BOX
    c2 = ws0.cell(r, 2, v)
    c2.font = Font(name=FN, size=9)
    c2.alignment = Alignment(vertical="center", wrap_text=True, indent=1)
    c2.border = BOX
    ws0.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    ml = max(1, math.ceil(len(v) / 58))
    ws0.row_dimensions[r].height = max(20, ml * 13 + 8)
    r += 1

ws0.column_dimensions["A"].width = 14
ws0.column_dimensions["B"].width = 50
ws0.column_dimensions["C"].width = 34
ws0.column_dimensions["D"].width = 30

start = r + 1
ws0.row_breaks.append(Break(id=start - 1))
hdr = ["序号", "信息类别", "需要记录的内容", "填写要求（本表执行口径）"]
defs = [
    ("01", "基本信息", "文献编号、标题、年份、期刊", "保留原文信息；编号与 59 篇表一致"),
    ("02", "作业任务", "修剪、采收、授粉、采样等", "写具体作业对象（树种/果种/器官），不写「农业作业」"),
    ("03", "作业机制", "切割、夹持、抓取、振动、花粉释放等", "描述实际执行过程：动作顺序与力的传递方式"),
    ("04", "作业机构", "机械臂、夹爪、剪刀、锯、喷头、授粉器等", "记录具体结构（关节数、传动、末端形式）；原文未给则写未报告"),
    ("05", "载荷特征", "药箱、种箱、机械臂、执行器质量", "有数值就记数值并标页；无则写未报告，不估算"),
    ("06", "机构布局", "机腹、机身侧面、悬挂、前置等", "记录相对机体的位置与相对旋翼的偏置"),
    ("07", "运动学需求", "航迹、末端运动、工作空间、相对定位", "记录作者实际研究的运动关系，不补写未讨论的自由度"),
    ("08", "定位与感知", "GPS/RTK、视觉、深度相机、力传感器", "区分「目标识别」与「位置反馈」两类用途"),
    ("09", "交互特征", "是否接触、是否施力、有无反作用力", "注明实测/建模/未报告；反力数值只在原文给出时记录"),
    ("10", "控制策略", "PID、视觉伺服、力控、轨迹规划", "记具体控制对象（姿态/末端/流量），不只写算法名"),
    ("11", "控制目标", "飞行稳定、末端定位、抓取/切割/投送精度", "用目标而非算法描述"),
    ("12", "实验验证", "仿真、台架、室内、温室、田间", "按原文实际情况，仿真不得写成验证"),
    ("13", "性能指标", "定位误差、成功率、沉积均匀性等", "尽可能抄原始数值＋页码"),
    ("14", "研究局限", "作者指出的不足＋实验未覆盖内容", "「作者：」与「本表：」分开写"),
    ("15", "对综述的启示", "对构型、运动学、智能控制的启发", "必须能追溯到前面的证据，不得另起结论"),
]
for j, h in enumerate(hdr, start=1):
    c = ws0.cell(start, j, h)
    c.font = Font(name=FN, size=9, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=MID)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c.border = BOX
ws0.row_dimensions[start].height = 22

for i, d in enumerate(defs, start=start + 1):
    for j, v in enumerate(d, start=1):
        c = ws0.cell(i, j, v)
        c.font = Font(name=FN, size=9, bold=(j == 1))
        c.alignment = Alignment(horizontal="center" if j == 1 else "left",
                                vertical="center", wrap_text=True, indent=0 if j == 1 else 1)
        c.border = BOX
        if (i - start) % 2 == 0:
            c.fill = PatternFill("solid", fgColor=GREY)
    _w = {1: 14, 2: 50, 3: 34, 4: 30}
    _ml = 1
    for _j, _v in enumerate(d, start=1):
        _cap = max(4, int(_w[_j] / 1.9))
        _n = sum(max(1, math.ceil(len(seg) / _cap)) for seg in str(_v).split("\n"))
        _ml = max(_ml, _n)
    ws0.row_dimensions[i].height = _ml * 12.8 + 6.5

last = start + len(defs)
ws0.cell(last + 1, 1,
         "配套工作表：01 精读表A、01 精读表B｜02 结论—证据索引｜03 物料投送缺口核查｜04 检索与筛选记录").font = \
    Font(name=FN, size=9, italic=True, color="666666")
ws0.merge_cells(start_row=last + 1, start_column=1, end_row=last + 1, end_column=4)
ws0.row_dimensions[last + 1].height = 18
page_setup(ws0, 4, last + 1, paper=9, orient="landscape", scale=100)

# ---------------- 01 精读表（两半） ----------------
NOTE_A = ("口径：无数据一律写「未报告」，不据题名或常识补写；「作者：」为原文自述、「本表：」为编表者判断；"
          "仅做仿真的研究不得写成「验证」。共收录 29 篇：全文 25 篇（含 2 篇非农业场景机理参照）、摘要级 4 篇（05-03、07-01、04-03、04-06）。"
          "本页为前半：01～08 字段。")
NOTE_B = ("本页为后半：09～15 字段。编号与「作者·年份」用于与前半对齐；「14 研究局限」中「作者：」为原文自述，"
          "「本表：」为编表者判断。")

ws1 = wb.create_sheet("01 精读表A")
detail(ws1, GROUP_A, NOTE_A, "01 精读明细（1／2）｜01～08 字段：基本信息、任务、机制、机构、载荷、布局、运动学、感知")
ws2 = wb.create_sheet("01 精读表B")
detail(ws2, GROUP_B, NOTE_B, "01 精读明细（2／2）｜09～15 字段：交互、控制、目标、验证、性能、局限、启示")

# ---------------- 02 结论—证据索引 ----------------
C02ROWS = [
    ("1", "接触式作业的载荷能力被限制在「单果/单枝」量级：现有实测对象为 300 g 单果、人造牛油果、0.351 kg 机械臂，未见 >1 kg 的采收/修枝实测",
     "06-05、06-01、07-08", "实测（台架/静止机体）", "中",
     "三篇均为台架或机体静止条件；不能外推到成串果穗或粗枝"),
    ("2", "抓取式采收的失败主因是果柄/果枝力学，而非视觉识别：果柄弹性储能导致旋拧打滑，需增设固定臂",
     "06-01、06-02、06-05", "实测＋理论", "中",
     "均为特定果种（牛油果/竹/苹果）；果柄力学参数未通用化"),
    ("3", "非抓取式振动采收是可行替代路线：以力或力矩注入使树体振动，避免抓取与脱果动作",
     "06-02", "理论＋台架", "弱",
     "单一交互点、竹竿简化对象；缺脱果率这一终点指标"),
    ("4", "接触反力会引起机体姿态变化，须由控制器或机体倾斜主动补偿；稳定与否取决于接触刚度、位移与控制器带宽的匹配，而非仅反力大小",
     "N01、N02、06-05", "飞行实测＋机理建模", "强（机理）／弱（农业场景）",
     "N01/N02 为非农业场景（直升机、四旋翼推压表面）；农业切割反力从未实测"),
    ("5", "修枝类研究的切割反力尚未进入任何控制模型：三篇修枝控制论文全部为仿真，唯一把反力当扰动的 07-04 也未做实测",
     "05-01、05-02、05-03、07-04", "本表文本核查", "强（缺口判断）",
     "05-03 仅摘要级；不排除原文有未在摘要中体现的力模型"),
    ("6", "接触式修枝的可行域由机体质量与枝径共同决定：机体经夹爪把重量传到枝条，枝径过细即被压弯或折断，实测最小安全枝径 17 mm",
     "05-04", "真实环境实测", "中",
     "单机型、单枝条样本；不同树种木质强度未比较"),
    ("7", "末端定位精度与采收成功率从未在同一实验中同时量化：有成功率的无定位误差，有跟踪精度的无成功率",
     "06-01、06-06、07-02、07-05", "本表统计", "强（缺口判断）",
     "限本批 29 篇；摘要级文献不可核实"),
    ("8", "长臂/缆悬可显著扩大可达范围，但以精度与自主性为代价：缆悬段出现摆动、需双人协同，8 m 可达却无末端视觉",
     "06-03、07-05、07-06", "野外实测", "中",
     "无定位误差数据；风扰影响仅定性"),
    ("9", "轻量化路线以「单电机定轨迹＋被动柔顺」换取低反力与低质量：整机 0.351 kg、较承载上限留 16% 裕度，但工作空间退化为一维",
     "07-08、06-05", "台架实测", "中",
     "两篇均为单自由度/单轨迹机构，适应性未验证"),
    ("10", "感知配置普遍弱于机构配置：29 篇中把力/力矩传感用于作业闭环的为 0 篇；仅 06-02 用动捕测树体响应、06-05 在台架测扭矩",
     "全表统计（力相关测量仅 06-02、06-05）", "本表统计", "强（本表统计）",
     "4 篇摘要级不可核实，可能低估"),
    ("11", "授粉正从「撒粉」转向「定点定量投送」，但终点指标仍是坐果率而非机构精度",
     "04-01、04-04、04-05", "实验室＋田间", "中",
     "04-01 仅实验室；04-04 为摘要级，数值未核实"),
    ("12", "接触式授粉的瓶颈在感知对准而非机构：微型机以视觉伺服把授粉杆送到花前，但未评估授粉效果",
     "04-07", "室内实验", "弱",
     "单篇、单一花种（向日葵为主）；未测坐果率或花粉转移量"),
]
plain_sheet("02 结论—证据索引",
            "02 结论—证据索引｜每条综合结论的文献支撑与强度",
            "用法：正文中每条综合结论须在此登记。「强度」按本批证据计，不以文献篇数计——同一原始研究的多次转述只算一次，两篇独立实测才算强。",
            ["序号", "综合结论（可直接引用的表述）", "支撑文献", "证据类型", "强度", "适用边界与反例"],
            C02ROWS, [6, 54, 24, 18, 14, 40])

# ---------------- 03 物料投送缺口核查 ----------------
C03ROWS = [
    ("A1", "载荷变化：药液消耗引起的质量/重心连续变化",
     "01-01（变量喷施系统，含药箱与泵，未讨论质量时变）、01-21～01-25（变量喷施闭环，均以流量为被控量）",
     "间接", "缺口：喷施矩阵 25 篇无一篇把「药液减少→质量/重心变化→姿态与喷头离地高度变化」纳入模型或试验",
     "补 1 篇：续航段内质量递减对沉积分布的影响（先建模，再台架验证）"),
    ("A2", "载荷变化：作业瞬间的重心突变（接触式）",
     "06-04（采摘瞬间重心转移作为气动扰动，LBM-LES＋风场台架）、06-05（低反力机构为设计目标）",
     "实测/仿真", "半缺口：接触式已讨论「重心突变」，但物料投送侧未借用该视角",
     "把 06-04 的瞬态气动方法迁移到喷施：满载/空载两态的喷头离地高度与雾滴贯穿差异"),
    ("B1", "物料输送控制：流量闭环",
     "01-01（BP 网络预测沉积＋PWM 调流，误差 <20%）、01-22（流量/压力双闭环，台架）、01-23（单位面积施药量恒定）",
     "实测", "已较充分；但被控量是流量而非雾滴空间分布",
     "不必重复检索；综述可直接引 01-01、01-22、01-23 作为「流量级闭环」证据"),
    ("B2", "物料输送与飞行运动的协调（流量随速/随高）",
     "01-16（飞行速度对沉积/飘移）、01-17（高度/地速对喷幅与雾滴谱）、01-18（风扰下航迹调整）",
     "实测", "缺口：速度与高度作为自变量被单独研究，「流量—地速」联合闭环未见",
     "补 1 篇：以 GPS 地速前馈的流量补偿（PWM 占空比随速变化），可对标 01-22 的台架方案"),
    ("C1", "喷头布局与飞行运动的协调（喷幅重叠/航线间距）",
     "01-13（600 mm 等间距，CV 87.14%）、01-21（喷幅 ≥500 mm 与航线匹配）",
     "实测", "缺口：布局参数与航线参数分属两批文献，无联合优化；间距最优值从未被扫描",
     "补 1 篇：同一机型下「间距×航线间距」两因素试验（至少 3×3 水平）"),
    ("D1", "沉积均匀性评价口径",
     "01-13（均值＋CV 双指标）、01-24（低频 PWM 的沉积不均，台架）",
     "实测", "已有反例支撑「只报均值会误判」；但 CV/DU 等指标在不同文献间不统一",
     "综述中统一换算口径，或在表中并列原始指标与换算值"),
    ("E1", "播种/施肥的物料投送（排种/排肥与地速同步）",
     "02-01（离心撒播排种）、02-02（气力集中排种）、02-03（播幅/密度/均匀性参数优化）、03-01～03-04（撒肥均匀性与预测模型）",
     "实测", "半缺口：播种/施肥有排量—地速匹配试验，但未与喷施侧控制方法互通",
     "可直接引 02-03、03-04 的「排量—地速」匹配结论，作为喷施流量前馈的旁证"),
    ("F1", "授粉的物料投送（花粉流量与花期匹配）",
     "04-04（液体授粉三品种田间对比）、04-05（高度 1.5 m、速度 2 m·s⁻¹，坐果率受花期×次数显著影响 p<0.01）、04-01（袋内定量注入）",
     "实测/实验室", "缺口：花粉流量无在线感知，投送量与柱头接受量之间的关系未建立",
     "补 1 篇：花粉流量计量＋沉积量标定（可借用 01-01 的沉积预测思路）"),
]
plain_sheet("03 物料投送缺口核查",
            "03 物料投送证据缺口核查｜对照既有 25 篇喷施矩阵，不重复检索",
            "目的：按「载荷变化／物料输送控制／喷头布局与飞行运动协调」三条线判断现有证据是否够用，并给出最小补充量。文献编号与前表一致。",
            ["编号", "核查维度", "已有证据（文献＋要点）", "证据类型", "缺口判断", "建议补充方向"],
            C03ROWS, [6, 26, 50, 12, 44, 36])

# ---------------- 04 检索与筛选记录 ----------------
C04ROWS = [
    ("1", "第一优先级：空中修枝", "OpenAlex：title.search:\"aerial pruning\"（按被引排序）", "命中 6 条",
     "纳入 1 篇（Molina & Hirai 2017, Robot. Biomim.，已为 05-04）；其余为同题会议版（RCAR 2017、AIM 2017、ICMRE 2017）与线锯悬挂版（IROS 2022），无 OA 全文"),
    ("2", "第一优先级：空中采收", "OpenAlex：title.search:\"aerial harvesting\"", "命中 2 条",
     "0 篇新增：一条为书章（Cable and Aerial Harvesting Systems），一条为稻田遥感，均无实验数据"),
    ("3", "第一优先级：空中机械臂（接触/反力/稳定性）", "OpenAlex：title.search:\"aerial manipulator\"（556 条，取高被引前 10）", "命中 556／取 10",
     "纳入 2 篇作机理参照：Pounds & Dollar 2014（T-RO）、Fumagalli 等 2014（RAM）；其余为工业接触（阀门、NDT）场景，与农业任务距离过远"),
    ("4", "第一优先级：剪切机构与末端运动学", "Crossref：aerial pruning robot branches power line；aerial manipulator contact force stability UAV", "各 10 条",
     "无可获全文的新增文献；该方向集中于 2014–2022 会议论文，OA 率低"),
    ("5", "第二优先级：授粉装置", "Crossref：drone pollination device pollen dispenser；OpenAlex：title.search:\"pollen\" AND \"unmanned\"", "0 条有效",
     "0 篇新增：装置类研究集中在 04-01（种子园控制授粉载荷）与 04-07（微型触碰式），其余为农艺效果试验"),
    ("6", "第三优先级：物料投送", "不检索，直接对照既有 25 篇喷施矩阵", "—",
     "产出 03 表：确认「载荷时变」「流量—地速联合闭环」「间距×航线联合优化」三处缺口"),
    ("7", "下载与全文获取", "SpringerOpen、MDPI、IEEE 机构库、Utwente/ris 机构库", "成功 3／尝试 5",
     "成功：Molina 2017、Pounds 2014、Fumagalli 2014；失败：Bartelds 2016（HTTP 403）、IMAVS 2024（无文本层且非农业）"),
    ("8", "筛选原则", "—", "—",
     "① 有 PDF 且能核到机构/数值者标「全文」；② 仅有题录摘要者标「摘要级」，机构字段写未报告；③ 非农业场景只收「接触力—稳定性」机理文献并单独分组"),
    ("9", "覆盖度自评", "—", "—",
     "第一优先级 19 篇（含采样延伸 9 篇）、第二优先级 8 篇、机理补充 2 篇。仍缺：真实果园采收成功率、修枝切割反力实测、定位误差与成功率的同实验数据"),
]
plain_sheet("04 检索与筛选记录",
            "04 检索与筛选记录｜检索式、命中量与纳入/排除理由",
            "记录目的：使「为什么只有这些文献」可复核。检索时间 2026-12-03；检索源为 OpenAlex、Crossref 与出版商/机构库页面。",
            ["序号", "检索方向/问题", "检索式与来源", "命中/筛选", "处理结果与理由"],
            C04ROWS, [6, 28, 46, 14, 64])

wb.save(OUT)
print("saved", OUT, wb.sheetnames)
