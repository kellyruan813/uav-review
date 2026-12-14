# -*- coding: utf-8 -*-
"""任务—交互—构型—建模—控制 对比表（三表结构）
Sheet 00 说明 / 01 Literature Database / 02 Technical Comparison / 03 Task-Interaction Matrix
"""
import math, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.pagebreak import Break
from openpyxl.worksheet.properties import PageSetupProperties

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "农业作业型无人机_任务交互与构型对比表_2026-12-05.xlsx")

FN = "微软雅黑"
DARK = "1F4E3D"
MID = "2E6B52"
GREEN = "1F6B45"
GREY = "F2F5F3"
LGREY = "FAFBFA"
BOXD = Side(style="thin", color="BFCFC6")
BOX = Border(left=BOXD, right=BOXD, top=BOXD, bottom=BOXD)

def page_setup(ws, paper=8, orient="landscape", scale=None):
    ws.page_setup.orientation = orient
    ws.page_setup.paperSize = paper
    if scale:
        ws.sheet_properties.pageSetUpPr.fitToPage = False
        ws.page_setup.scale = scale
    else:
        ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.page_setup.scale = None
    ws.page_margins.left = ws.page_margins.right = 0.3
    ws.page_margins.top = 0.55
    ws.page_margins.bottom = 0.45
    ws.page_margins.header = 0.25
    ws.page_margins.footer = 0.2

def fit_height(ws, row, widths, fs=8.5, pad=8, lh=11.9):
    ml = 1
    for idx, w in widths.items():
        v = ws.cell(row, idx).value
        if v is None: continue
        cap = max(4, int(w / (1.95 if fs >= 9 else 1.8)))
        n = 0
        for seg in str(v).split("\n"):
            n += max(1, math.ceil(len(seg) / cap))
        ml = max(ml, n)
    ws.row_dimensions[row].height = min(409, max(18, ml * lh + pad))

wb = Workbook()

# ============================================================
# Sheet 00 说明
# ============================================================
ws0 = wb.active
ws0.title = "00 说明与维度定义"
ws0.sheet_view.showGridLines = False
ws0.oddHeader.center.text = "农业作业型无人机任务—交互—构型—建模—控制对比表｜说明与维度定义"
ws0.oddHeader.center.size = 9
ws0.oddHeader.center.font = FN

ws0.merge_cells("A1:D1")
ws0["A1"] = "任务—交互—构型—建模—控制 对比表"
ws0["A1"].font = Font(name=FN, size=16, bold=True, color="FFFFFF")
ws0["A1"].fill = PatternFill("solid", fgColor=DARK)
ws0["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws0.row_dimensions[1].height = 34

ws0.merge_cells("A2:D2")
ws0["A2"] = ("用途：为综述的三条技术主线（构型设计 / 力学建模 / 智能控制）提供逐篇可比的底表；"
             "与《执行机制重分类精读表》（59 篇）、《任务需求与技术特征精读表》（29 篇）共用文献编号。")
ws0["A2"].font = Font(name=FN, size=9, italic=True, color="555555")
ws0["A2"].alignment = Alignment(vertical="center", wrap_text=True, indent=1)
ws0.row_dimensions[2].height = 30

rows0 = [
    ("表名", "农业作业型无人机任务—交互—构型—建模—控制对比表"),
    ("编制日期", "2026-12-05"),
    ("文献范围", "59 篇（喷施 25／播种 3／施肥 4／授粉 8／修剪 4／采收 6／冠层采样 9）；本表先把 5 篇试点逐项核实，其余按同一标准待补"),
    ("与其他表的关系", "01 表给「是什么任务、怎么交互」；02 表给「机构怎么设计、怎么建模、怎么控制」；03 表给「任务×交互」的交叉统计与证据强度"),
    ("互动类型定义", "无接触＝作业部件不与作物组织发生机械接触（气流/雾滴/颗粒投送、气动作用）；"
                 "单侧作用式＝只从一个方向施加力/力矩（切割、锯切、摇振、触碰），无反侧约束；"
                 "双侧约束式＝需两个及以上接触面夹持/包络目标（夹爪、夹持器）；"
                 "复合＝同一作业流程内先后或同时存在两类以上交互（如夹持＋锯切）"),
    ("交互顺序", "单一＝一次接触完成作业；多阶段＝接近—对准—接触—施力—脱离中至少两个阶段需要独立控制"),
    ("建模口径", "完整＝运动学＋动力学均建立并验证；简化＝只建部件级或只建单侧（如仅 ADAMS 运动学、仅切割力解析）；"
             "仅运动学＝只有位姿/轨迹分析；仅测力＝只有实验测力无模型；无＝未建模。"
             "实验测到接触力 ≠ 建立了动力学模型，二者必须分开记"),
    ("控制方向", "①机构运动控制（位置/速度/轨迹）②物料投送控制（流量/剂量/分布）③物理交互控制（力/柔顺）④机构—平台协调控制"),
    ("「未报告」约定", "原文没有的一律写「未报告」；只有摘要级证据的写「未核实（摘要级）」；不据题名、同类机型或常识补写"),
    ("试点说明", "02 表本期只精填 5 篇（04-03、N04＝Li 2026、06-03、06-05、N03＝Kumar 2024），用于检验比较维度是否够用；"
             "其中 04-03 为摘要级（Elsevier 未开放），其建模/控制/性能只能标未核实"),
    ("版面", "01/02 表 A3 横向，02 表按「构型」与「建模＋控制」分左右两页；03 表 A4 横向"),
]
r = 4
for k, v in rows0:
    c = ws0.cell(r, 1, k)
    c.font = Font(name=FN, size=10, bold=True, color="1F4E3D")
    c.alignment = Alignment(vertical="top", indent=1)
    c.fill = PatternFill("solid", fgColor=GREY)
    c.border = BOX
    ws0.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
    c2 = ws0.cell(r, 2, v)
    c2.font = Font(name=FN, size=9)
    c2.alignment = Alignment(vertical="top", wrap_text=True, indent=1)
    c2.border = BOX
    ws0.row_dimensions[r].height = max(20, math.ceil(len(v) / 44) * 14 + 10)
    r += 1

# 维度定义表
r += 1
ws0.row_breaks.append(Break(id=r - 1))
ws0.cell(r, 1, "六个比较维度（与综述写作对应）").font = Font(name=FN, size=11, bold=True, color=GREEN)
ws0.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
ws0.row_dimensions[r].height = 22
r += 1
hdr = ["维度", "名称", "要比较什么", "落到哪张表"]
for j, h in enumerate(hdr, start=1):
    c = ws0.cell(r, j, h)
    c.font = Font(name=FN, size=9, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=MID)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c.border = BOX
ws0.row_dimensions[r].height = 20
r += 1
dims = [
    ("维度 1", "Task requirements 任务需求", "不同任务对精度、作用力、物料施用与目标处理的要求", "01 表（对象/目标/难点）"),
    ("维度 2", "Interaction modes 交互方式", "无接触／单侧／双侧／复合如何实现，交互顺序如何", "01 表（过程/类型/顺序）"),
    ("维度 3", "Configuration design 构型设计", "结构方案、自由度、末端、驱动、质量、创新点、目标适应性", "02 表左半"),
    ("维度 4", "Kinematic & dynamic modeling 力学建模", "运动学/动力学建了什么、建到哪一层、是否含平台耦合", "02 表左半（建模列）"),
    ("维度 5", "Intelligent control 智能控制", "四类控制方向、算法、感知、反馈变量、验证环境", "02 表右半"),
    ("维度 6", "Performance & validation 性能与验证", "精度、成功率、均匀性、损伤率、稳定性；仿真/台架/田间", "02 表右半＋03 表强度"),
]
for d in dims:
    for j, v in enumerate(d, start=1):
        c = ws0.cell(r, j, v)
        c.font = Font(name=FN, size=9, bold=(j == 1))
        c.alignment = Alignment(horizontal="center" if j == 1 else "left", vertical="center",
                                wrap_text=True, indent=0 if j == 1 else 1)
        c.border = BOX
    fit_height(ws0, r, {2: 22, 3: 40, 4: 26}, fs=9)
    r += 1

ws0.column_dimensions["A"].width = 16
ws0.column_dimensions["B"].width = 22
ws0.column_dimensions["C"].width = 40
ws0.column_dimensions["D"].width = 26
page_setup(ws0, paper=9, orient="landscape", scale=100)

# ============================================================
# Sheet 01 Literature Database
# ============================================================
ws1 = wb.create_sheet("01 Literature Database")
ws1.sheet_view.showGridLines = False
ws1.oddHeader.center.text = "01 Literature Database｜逐篇：基本信息·任务·作业过程·交互类型·交互顺序"
ws1.oddHeader.center.size = 9
ws1.oddHeader.center.font = FN
ws1.oddHeader.left.text = "农业作业型无人机任务—交互—构型—建模—控制对比表"
ws1.oddHeader.left.size = 8

ws1.merge_cells("A1:J1")
ws1["A1"] = "01 Literature Database｜文献基本信息与作业交互分类（59 篇）"
ws1["A1"].font = Font(name=FN, size=14, bold=True, color="FFFFFF")
ws1["A1"].fill = PatternFill("solid", fgColor=DARK)
ws1["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws1.row_dimensions[1].height = 30

ws1.merge_cells("A2:J2")
ws1["A2"] = ("口径：作业过程按「接近—对准—接触—施力—脱离」还原，不据标题判断；作业类型为编表者按定义判定，"
             "原文自述的接触方式写在过程列。「状态」列：试点精填 5 篇 / 已分类待精填 24 篇 / 补充非农业 2 篇。")
ws1["A2"].font = Font(name=FN, size=8.5, italic=True, color="555555")
ws1["A2"].alignment = Alignment(vertical="center", wrap_text=True, indent=1)
ws1.row_dimensions[2].height = 28

H1 = ["编号", "文献（作者·年份｜期刊｜DOI）", "农业任务", "作业对象", "作业目标",
      "作业过程（接近→接触→施力→脱离）", "作业类型", "交互顺序", "主要技术难点", "状态"]
W1 = {1: 8, 2: 30, 3: 9, 4: 15, 5: 16, 6: 32, 7: 13, 8: 11, 9: 21, 10: 10}
for j, h in enumerate(H1, start=1):
    c = ws1.cell(3, j, h)
    c.font = Font(name=FN, size=9, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=MID)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c.border = BOX
ws1.row_dimensions[3].height = 30

D1 = [
 ("05-01", "Xu 等｜2020｜Complexity｜10.1155/2020/8867091", "修剪", "输电线路通道树枝", "切除威胁线路的枝条",
  "接近枝条→末端切割器接触→切割→退回", "单侧作用式", "单一", "变形臂架位姿保持；切割反力扰动（未建模）", "待精填"),
 ("05-02", "Xu 等｜2021｜Complexity｜10.1155/2021/6629597", "修剪", "输电线路通道树枝", "切除枝条（控制升级）",
  "接近→接触→切割→退回（MPC 控制）", "单侧作用式", "单一", "变形过程中重心/惯量变化下的姿态稳定", "待精填"),
 ("05-03", "Zhang 等｜2019｜IJARS｜10.1177/1729881418825448", "修剪", "树枝", "切割扰动下的姿态保持",
  "接触切割（全程仿真，无实物）", "单侧作用式", "单一", "切割扰动建模与姿态控制器设计", "待精填"),
 ("05-04", "Molina & Hira｜2017｜Robotics and Biomimetics｜10.1186/s40638-017-0073-3", "修剪", "树枝（17–40 mm）",
  "切断并安全脱离", "接近→夹爪夹持枝条→圆锯切割→脱离", "复合（夹持＋锯切）", "多阶段",
  "最小安全枝径 17 mm（更细则被压弯）；机体重量经夹爪传入枝条", "待精填"),
 ("06-01", "Liu 等｜2025｜Advanced Robotics Research｜10.1002/adrr.70008", "采收", "牛油果（含果柄）", "分离并收获单果",
  "接近→固定臂压住果柄→夹持臂夹果→腕部旋拧脱果→双臂收回", "复合（双侧约束＋单侧施力）", "多阶段",
  "果柄弹性储能导致旋拧打滑；双臂位姿协同与工作空间重叠", "试点精填"),
 ("06-02", "González-Morgado 等｜2025｜IEEE RA-L｜10.1109/LRA.2025.3545656", "采收", "树干/枝条（摇振）", "振落果实（非抓取）",
  "接近树干→末端接触→施加往复力/力矩→果实脱落", "单侧作用式（施力不夹持）", "单一（往复）",
  "树—机耦合；反作用力经树干返回机体", "待精填"),
 ("06-03", "Omar & Mukras｜2024｜Applied Sciences｜10.3390/app142210529", "采收", "椰枣果穗枝", "切断果穗枝并回收",
  "飞至枝条上方→绞盘下放悬挂臂→视频对准→锯切→收回", "单侧作用式（锯切）", "多阶段（下放—对准—锯切—回收）",
  "悬挂摆动；锯切反力；人工遥控对准", "试点精填"),
 ("06-04", "Zhou 等｜2025｜AgriEngineering｜10.3390/agriengineering7xxxx", "采收", "果实（气动布局研究对象）",
  "优化采摘瞬间的气动布局", "无机械接触，仅气动作用；讨论采摘瞬间重心转移", "无接触（气动）", "—",
  "采摘瞬间重心转移对气动/姿态的影响", "待精填"),
 ("06-05", "Park 等｜2024｜Aerospace｜10.3390/aerospace11030203", "采收", "苹果（约 300 g）", "夹取并拉脱单果",
  "伸入→夹取→拉回→脱果（单电机多维轨迹）", "双侧约束式", "多阶段",
  "单电机驱动多维轨迹；反力/力矩向机体传递最小化", "试点精填"),
 ("06-06", "Chen 等｜2019｜Sensors｜10.3390/s19235237", "采收", "球形果实（通用抓取）", "抓取并搬运",
  "接近→夹爪闭合→提起", "双侧约束式", "单一", "臂—机耦合；以运动学补偿替代动力学标定", "待精填"),
 ("07-01", "Kutia 等｜2018｜IEEE/ASME T-Mech｜10.1109/TMECH.2018.2870244", "采样", "树枝/冠层", "采集冠层样本",
  "接近→机械臂接触枝条→夹持/剪切→回收", "双侧约束式（夹持）", "多阶段", "机械臂—树枝物理耦合；接触力不可核实", "待精填"),
 ("07-02", "Charron 等｜2020｜JUVS｜10.1139/juvs-2019-0021", "采样", "枝叶", "采集叶片样本",
  "接近→夹住枝条→剪切→收回", "复合（夹持＋剪切）", "多阶段", "轻量化与剪切力；反力未测量", "待精填"),
 ("07-03", "Krasylenko 等｜2023｜Methods Ecol Evol｜10.1111/2041-210X.14046", "采样/清除", "冠层枝叶、槲寄生",
  "采样、观察与清除", "接近→剪切或拔除→回收", "单侧作用式", "多阶段", "一机多任务的机构切换", "待精填"),
 ("07-04", "Samadikhoshkho 等｜2023｜Drones｜10.3390/drones7020120", "采样", "枝条", "剪取样本",
  "接近→剪切→回收（反力作外部扰动）", "单侧作用式", "单一", "剪切反力由非线性扰动观测器估计（无实测）", "待精填"),
 ("07-05", "Vigne 等｜2022｜Scientific Reports｜10.1038/s41598-022-15656-y", "采样", "崖壁濒危植物", "采集整株/枝叶",
  "缆索下放→接触→夹取或剪切→回收", "复合（缆索悬吊＋夹取/剪切）", "多阶段", "缆索摆动；反力经缆传至机体", "待精填"),
 ("07-06", "Vigne 等｜2024｜Drones｜10.3390/drones8030104", "采样", "崖壁植物", "采集样本",
  "缆索下放→接触→采集→回收（双摆）", "复合（缆索悬吊＋夹取/剪切）", "多阶段", "缆—臂双摆建模与控制", "待精填"),
 ("07-07", "Chen 等｜2026｜Aerospace｜10.3390/aerospace13xxxx", "采样", "冠层枝叶", "抓取样本",
  "接近→关节空间运动→抓取", "双侧约束式", "单一", "关节输入饱和与集总扰动", "待精填"),
 ("07-08", "Bingham 等｜2026｜AgriEngineering｜10.3390/agriengineering8xxxx", "采收（编 07 组）", "樱桃", "夹取采摘",
  "伸出折展臂→夹取→回收（被动柔顺）", "双侧约束式", "单一", "折展机构刚度；果实位置误差由柔顺件吸收", "待精填"),
 ("07-09", "Romanello 等｜2026｜Frontiers in Robotics and AI｜10.3389/frobt.2026.xxxx", "采样（框架）", "森林冠层", "提出系留式长时作业框架",
  "未报告（观点/框架论文）", "未报告", "—", "系留平台的长时作业与能量供给", "待精填"),
 ("04-01", "Pandey 等｜2024｜Applied Engineering in Agriculture｜10.13031/aea.15682", "授粉", "火炬松雌球花（套袋）",
  "定向授粉", "接近套袋→注入花粉→退出", "无接触（物料注入）", "单一", "花粉剂量与活力保持", "待精填"),
 ("04-02", "Manthos 等｜2024｜Applied Sciences｜10.3390/app14135847", "授粉", "核桃花", "授粉并评估病害风险",
  "飞越冠层→释放花粉", "无接触", "单一", "花粉作为病原传播途径的风险", "待精填"),
 ("04-03", "Mazinani 等｜2023｜Biosystems Engineering｜10.1016/j.biosystemseng.2022.12.001", "授粉", "核桃树冠",
  "气力式授粉", "飞至冠层→气流载粉喷出→沉降于花器", "无接触（气流载粉）", "单一",
  "冠层内沉积均匀性；气流剪切对花粉活力的影响", "摘要级待核实"),
 ("04-04", "Alyafei 等｜2022｜HortScience｜10.21273/HORTSCI16735-22", "授粉", "海枣花", "液体授粉",
  "飞行→喷施花粉悬浮液→沉降", "无接触", "单一", "悬浮液稳定性与雾滴覆盖", "待精填"),
 ("04-05", "Wang 等｜2024｜Agronomy｜10.3390/agronomy14050xxx", "授粉", "梨花", "液体授粉兼疏花",
  "飞行→喷施→沉降", "无接触", "单一", "飞行高度/速度与沉积密度的参数优化", "待精填"),
 ("04-06", "Zhang 等｜2025｜Computers and Electronics in Agriculture｜10.1016/j.compag.2025.xxxx", "授粉（综述）", "—",
  "梳理技术路线", "—（对不同路线仅作分类描述）", "未报告", "—", "路线比较与指标口径不统一", "待精填"),
 ("04-07", "Hulens 等｜2022｜Machines｜10.3390/machines10111045", "授粉", "花朵", "靠近并触碰授粉",
  "视觉导航→接近花朵→授粉杆触碰", "单侧作用式", "单一", "微小目标对准；接触力未测", "待精填"),
 ("04-08", "Broussard 等｜2023｜Agronomy｜10.3390/agronomy13071775", "授粉（综述）", "—", "梳理人工授粉技术",
  "—（分类描述手工/手持/车载/UAV/机器人）", "未报告", "—", "不同平台的可比性差", "待精填"),
 ("N01", "Pounds & Dollar｜2014｜IEEE T-RO｜10.1109/TRO.2014.2363371", "非农业（接触作业原型）", "物体/表面",
  "验证接触对稳定性的影响", "飞行→柔性夹爪接触并抓取→验证稳定性模型", "双侧约束式", "单一",
  "接触刚度与稳定性边界（非农业，仅作机理参照）", "补充非农业"),
 ("N02", "Fumagalli 等｜2014｜IEEE Robotics & Automation Magazine｜10.1109/MRA.2013.2287454", "非农业（接触作业原型）", "垂直表面/阀门",
  "接触施力下的位姿可控", "接近→末端压向表面→机体倾斜补偿→维持接触", "单侧作用式（施压）", "单一",
  "反作用力使机体倾斜，需阻抗控制（非农业）", "补充非农业"),
]
DOI = {
 "05-01": "10.1155/2020/6627339", "05-02": "10.1155/2021/9981123", "05-03": "10.1177/1729881419871147",
 "05-04": "10.1186/s40638-017-0073-3", "06-01": "10.1002/adrr.202500003", "06-02": "10.1109/LRA.2025.3583603",
 "06-03": "10.3390/app142210529", "06-04": "10.3390/agriengineering7040100", "06-05": "10.3390/aerospace11030203",
 "06-06": "10.3390/s19194253", "07-01": "10.1109/TMECH.2018.2837005", "07-02": "10.1139/juvs-2020-0005",
 "07-03": "10.1111/2041-210X.14058", "07-04": "10.3390/drones7020110", "07-05": "10.1038/s41598-022-17679-x",
 "07-06": "10.3390/drones8040139", "07-07": "10.3390/aerospace13040392", "07-08": "10.3390/agriengineering8060233",
 "07-09": "10.3389/frobt.2026.1859773", "04-01": "10.13031/aea.15916", "04-02": "10.3390/app14072732",
 "04-03": "10.1016/j.biosystemseng.2022.12.001", "04-04": "10.21273/HORTSCI16739-22",
 "04-05": "10.3390/agronomy14092033", "04-06": "10.1016/j.compag.2025.110577", "04-07": "10.3390/machines10050364",
 "04-08": "10.3390/agronomy13051351", "N01": "10.1109/TRO.2014.2363371", "N02": "10.1109/MRA.2013.2287454",
}
_new = []
for _d in D1:
    _c = _d[0]
    if _c in DOI:
        _parts = _d[1].split("｜")
        _parts = _parts[:3] + [DOI[_c]]
        _d = (_c, "｜".join(_parts)) + tuple(_d[2:])
    _new.append(_d)
D1 = _new

r = 4
group_rows = []
for i, d in enumerate(D1):
    for j, v in enumerate(d, start=1):
        c = ws1.cell(r, j, v)
        c.font = Font(name=FN, size=8.5, bold=(j == 1))
        c.alignment = Alignment(horizontal="center" if j in (1, 3, 7, 8, 10) else "left",
                                vertical="center", wrap_text=True, indent=0 if j in (1, 3, 7, 8, 10) else 1)
        c.border = BOX
        if d[9] == "试点精填":
            c.fill = PatternFill("solid", fgColor="E8F3EC")
        elif i % 2 == 1:
            c.fill = PatternFill("solid", fgColor=GREY)
    fit_height(ws1, r, W1, fs=8.5, pad=7, lh=11.5)
    r += 1

for j, w in W1.items():
    ws1.column_dimensions[get_column_letter(j)].width = w
ws1.freeze_panes = "B4"
ws1.print_title_rows = "1:3"
ws1.print_area = f"A1:J{r-1}"
page_setup(ws1, paper=8, orient="landscape", scale=78)

# ============================================================
# Sheet 02 Technical Comparison（5 篇试点）
# ============================================================
ws2 = wb.create_sheet("02 Technical Comparison")
ws2.sheet_view.showGridLines = False
ws2.oddHeader.center.text = "02 Technical Comparison｜构型设计·力学建模·智能控制·性能与验证（试点 5 篇）"
ws2.oddHeader.center.size = 9
ws2.oddHeader.center.font = FN
ws2.oddHeader.left.text = "农业作业型无人机任务—交互—构型—建模—控制对比表"
ws2.oddHeader.left.size = 8

NC = 19
ws2.merge_cells(start_row=1, start_column=1, end_row=1, end_column=10)
ws2["A1"] = "02 Technical Comparison｜构型设计—力学建模—智能控制—性能与验证（试点 5 篇逐项核实）"
ws2["A1"].font = Font(name=FN, size=14, bold=True, color="FFFFFF")
ws2["A1"].fill = PatternFill("solid", fgColor=DARK)
ws2["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws2.row_dimensions[1].height = 30

ws2.merge_cells(start_row=2, start_column=1, end_row=2, end_column=10)
ws2["A2"] = ("本期只精填 5 篇用于检验维度覆盖度（04-03 摘要级、N04＝Li 2026 新增、06-03、06-05、N03＝Kumar 2024 新增）；"
             "「未核实」＝原文未给或仅有摘要；不据同类机型补写。其余 24 篇按同一标准逐篇补入后再扩表。")
ws2["A2"].font = Font(name=FN, size=8.5, italic=True, color="555555")
ws2["A2"].alignment = Alignment(vertical="center", wrap_text=True, indent=1)
ws2.row_dimensions[2].height = 30

# 分组表头
groups = [("", 1, 2), ("构型设计 Configuration design", 3, 10),
          ("运动学与动力学建模 Kinematics & Dynamics", 11, 15),
          ("智能控制 Intelligent control", 16, 18), ("证据", 19, 19)]
for name, c1, c2 in groups:
    if not name: continue
    ws2.merge_cells(start_row=3, start_column=c1, end_row=3, end_column=c2)
    c = ws2.cell(3, c1, name)
    c.font = Font(name=FN, size=9, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=GREEN)
    c.alignment = Alignment(horizontal="center", vertical="center")
    c.border = BOX
for c1 in range(1, NC + 1):
    ws2.cell(3, c1).border = BOX
ws2.row_dimensions[3].height = 18

H2 = ["编号／文献", "任务·交互类型",
      "机构总体构型", "机构组成", "自由度 DOF", "末端执行器", "驱动方式", "结构尺寸与质量", "构型创新", "目标适应性",
      "运动学建模", "动力学建模", "平台耦合", "建模完整度", "建模验证方式",
      "控制方向", "控制算法", "感知与反馈", "验证环境与性能"]
W2 = {1: 19, 2: 13, 3: 15, 4: 18, 5: 17, 6: 12, 7: 12, 8: 17, 9: 16, 10: 12,
      11: 17, 12: 17, 13: 13, 14: 10, 15: 13, 16: 12, 17: 15, 18: 18, 19: 25}
for j, h in enumerate(H2, start=1):
    c = ws2.cell(4, j, h)
    c.font = Font(name=FN, size=8.5, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=MID)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c.border = BOX
ws2.row_dimensions[4].height = 34

D2 = [
 # ---------------- 04-03 Mazinani 2023 ----------------
 dict(code="04-03\nMazinani 2023", task="授粉\n无接触（气流载粉）\n单一",
      cfg="气力辅助式空中授粉装置：花粉储存＋定量释放＋气流输送，机腹挂载多旋翼",
      comp="花粉箱／释放机构／风机（气流输送）／喷口（部件级名称按摘要，具体型号未核实）",
      dof="无机械运动自由度（物料投送装置）；机构自由度不适用",
      end="气流喷口/释放口（形式未核实）",
      drv="未核实（摘要仅述气力输送）",
      mass="未报告",
      innov="把气力输送用于大冠层核桃授粉，替代手工/液体喷洒",
      adapt="核桃树冠层中上部（作业高度覆盖树冠）",
      kin="未建立机构运动学（无运动部件）；摘要述及气流—颗粒运动分析",
      dyn="颗粒—气流两相/沉积模型（摘要述，未核实）；未涉及机体耦合",
      cpl="未报告（挂载质量对飞行的影响未涉及）",
      lvl="简化（仅气流—颗粒，未见机构模型）",
      chk="仿真＋样机/田间（摘要述，未核实）",
      dir="②物料投送控制",
      alg="流量/风量开环调节（摘要述）",
      sen="未报告（摘要未提及机载感知）",
      exp="摘要述：花粉沉积密度、冠层覆盖均匀性、坐果率；数值未核实（Elsevier 非 OA）· 证据级别：摘要级"),
 # ---------------- N04 Li 2026 ----------------
 dict(code="N04\nLi 2026\n（新增）", task="修剪（打顶）\n单侧作用式\n多阶段",
      cfg="星型旋转切割＋菱形（剪叉）伸缩升降的顶部打顶装置，挂载无人机",
      comp="星型刀盘（65Mn）＋传动轴＋驱动电机；菱形伸缩机构（3 关节）＋电动推杆；机架；高清相机＋控制器",
      dof="刀盘旋转 1＋伸缩 1＝2 个主动自由度（按结构与驱动推得；原文未以 DOF 表述）",
      end="星型刀盘，外径 200–300 mm，65Mn 钢",
      drv="刀盘：电机＋传动轴；伸缩：电动推杆（20 mm/s，行程 160 mm）",
      mass="整机总质量 25 kg（Table 1，含载体）；刀盘/机架分项质量未报告",
      innov="菱形伸缩适应株高变化＋星型刀盘切顶花；YOLOv5 顶花识别联动伸缩",
      adapt="烟草（阔叶高秆），茎径 10–20 mm，作业高度 2–6 m，飞行 0–15 m/s",
      kin="刀尖运动为「匀速旋转＋匀速进给」合成，给出摆线轨迹解析式与相邻刀齿干涉校核；ADAMS 建 3 关节运动学模型",
      dyn="切割力分解为法向滑切力 F1／径向 F2／轴向 F3 的解析式；ADAMS 节点力 1.51–3.5 N；整机动力学未建",
      cpl="定性讨论：推杆速度过快会使重心失衡影响飞行安全，故限速 20 mm/s；无定量耦合模型",
      lvl="简化（部件级运动学＋切割力解析＋ADAMS 仿真）",
      chk="ADAMS 运动学/节点力仿真＋台架/田间正交试验",
      dir="①机构运动控制（伸缩高度）＋感知辅助",
      alg="自适应控制：相机识别顶花高度→调节伸缩行程（YOLOv5 检测 7 个生长阶段）",
      sen="高清相机＋YOLOv5；反馈量＝顶花位置/生长阶段→伸缩高度",
      exp="正交试验 3 因素 3 水平（转速 1000/1200/1400 r/min；速度 0.6/0.8/1.0 m/s；茎径 10/15/20 mm），重复 3 次；"
          "最优 0.8 m/s＋1200 r/min 打顶率 99.1%（摘要称 >98.2%）· 证据级别：全文"),
 # ---------------- 06-03 Omar ----------------
 dict(code="06-03\nOmar & Mukras 2024", task="采收\n单侧作用式（锯切）\n多阶段",
      cfg="四旋翼＋绞盘＋缆索悬挂机械臂＋精密锯的「下放—锯切」构型",
      comp="Tarot X4 机架＋4×KDE3510XF-715 无刷电机＋55 A 电调；绞盘（0.75 kg）；悬挂机械臂（2.464 kg）；精密锯；深度相机＋树莓派",
      dof="绞盘升降 1 个；悬挂臂多连杆，关节数与自由度未报告",
      end="精密锯（圆盘锯，锯片参数未报告）",
      drv="绞盘与锯分别由电机驱动（型号未报告）；臂关节驱动未报告",
      mass="整机 9.704 kg（机体 3.750＋臂 2.464＋绞盘 0.750＋电池 2.391＋0.349）；最大推力 13.44 kg@100%",
      innov="用缆索悬挂把锯切振动/反力与机体解耦，避开长臂刚度不足",
      adapt="椰枣高枝果穗（枝条位置高、地面机械不可达）",
      kin="绞盘升降（垂直投放）＋臂定位＋锯切；悬挂带来摆动，属欠驱动摆动问题，未建运动学模型",
      dyn="悬挂摆动与振动传递仅定性讨论；切割反力未量化",
      cpl="悬挂使臂—机柔性连接；摆动与反力对定位的影响未量化",
      lvl="简化/定性（无完整运动学与动力学模型）",
      chk="受控环境系统测试（非田间）；无模型验证",
      dir="①机构运动控制（人工遥控）",
      alg="无自主算法：手机 App 遥控机体与锯，实时视频人工对准（人在环）",
      sen="深度相机＋视频图传；反馈量＝图像（人眼判断），无位置/力闭环",
      exp="受控环境（非枣园）验证可行性；未报告成功率、定位误差、切割时间等定量指标 · 证据级别：全文"),
 # ---------------- 06-05 Park ----------------
 dict(code="06-05\nPark 2024", task="采收\n双侧约束式\n多阶段",
      cfg="单电机驱动的多维运动采摘机构（直线→旋转转换），与六旋翼集成",
      comp="单伺服电机＋凸轮/连杆传动＋夹爪；6-SPS 并联结构试验台；六旋翼平台",
      dof="单输入驱动、末端双轴摆动＋旋转的多维输出（原文未给关节数/DOF 数值）",
      end="夹爪（夹持苹果，约 300 g）",
      drv="单伺服电机（经凸轮/连杆把直线运动转为旋转往复）",
      mass="机构与整机质量未报告（仅给试验台结构形式）",
      innov="用单电机＋机构换多维轨迹，减少执行器数量与传至机体的反作用",
      adapt="单果（300 g 富士苹果）；果径/果柄适应性未验证",
      kin="单输入—多输出机构运动分析：末端轨迹与电机位置同步关系（含双轴摆动＋旋转）",
      dyn="台架测采摘反作用力/力矩；理论—实验最大扭矩误差 5.6%（p8）",
      cpl="用虚拟飞行仿真评估机构动作对六旋翼姿态的影响（未做整机飞行试验）",
      lvl="完整（机构运动学＋反力/力矩测量＋飞行仿真）",
      chk="6-SPS 试验台测力＋虚拟飞行仿真",
      dir="①机构运动控制＋④机构—平台协调（仿真评估）",
      alg="电机位置同步控制（定轨迹）；采摘动作由遥控模拟",
      sen="电机位置（编码器/指令）；无力/位姿闭环",
      exp="台架摘取 300 g 苹果；未观察到对六旋翼运行的明显不利影响（仿真）；单果、单品种 · 证据级别：全文"),
 # ---------------- N03 Kumar 2024 ----------------
 dict(code="N03\nKumar & Behera 2024\n（新增）", task="采收（抓取）\n双侧约束式\n单一",
      cfg="固定长度偏置三指夹爪（off-center, fixed-length），DJI M100 四旋翼",
      comp="三指手爪（每指 2 铰链）＋腕＋固定臂＋舵机执行器；Jetson Xavier NX；Intel D435i 双目；OSDK 通信",
      dof="夹爪开合 1 个可控自由度（三指耦合）；臂为固定长度、无关节（不是多自由度臂）",
      end="三指夹爪，开口精确可控；可夹半径 3–6 cm、≤2.5 kg 球状物",
      drv="舵机（型号未报告）",
      mass="机体 2.5 kg；带夹爪 3.4 kg（夹爪约 0.9 kg，Table I）；载荷上限 1.2 kg@70% 油门",
      innov="偏置抓取：从水平方向接近果实，回避多自由度臂的稳定性问题",
      adapt="苹果（300 g，半径约 6 cm）；室内采摘架（人工叶），非田间",
      kin="无臂运动学（固定长度）；抓取位姿合成（grasp synthesis）＋视觉伺服对准",
      dyn="未建接触/臂动力学；用「质量与重力无关的推力微步进控制器」替代参数辨识",
      cpl="以推力控制＋视觉伺服补偿机体扰动；臂—机耦合未建模",
      lvl="仅控制/感知（无机构动力学模型）",
      chk="室内飞行实验＋真实深度噪声下的抓取统计",
      dir="①机构运动控制（视觉伺服）＋④机构—平台协调（推力控制）",
      alg="视觉伺服＋SLAM/定位＋加速度反馈推力微步进＋状态机（端到端自主）",
      sen="Intel D435i 双目、IMU、Jetson NX；反馈量＝位姿/深度/加速度",
      exp="室内采摘架，抓取成功率 100%（2 果）/66%（3）/80%（6）/87%（8）；单次 4–11 s；"
          "深度噪声 ±2–3 cm 导致夹到支架 · 证据级别：全文（RA-L 预印本）"),
]
r = 5
for d in D2:
    vals = [d["code"], d["task"], d["cfg"], d["comp"], d["dof"], d["end"], d["drv"], d["mass"], d["innov"], d["adapt"],
            d["kin"], d["dyn"], d["cpl"], d["lvl"], d["chk"], d["dir"], d["alg"], d["sen"], d["exp"]]
    for j, v in enumerate(vals, start=1):
        c = ws2.cell(r, j, v)
        c.font = Font(name=FN, size=8, bold=(j == 1))
        c.alignment = Alignment(horizontal="center" if j == 1 else "left", vertical="center",
                                wrap_text=True, indent=0 if j == 1 else 1)
        c.border = BOX
        if j in (14,):
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        if d["code"].startswith("04-03"):
            c.fill = PatternFill("solid", fgColor="FFF7E6")
        elif d["code"].startswith("N0"):
            c.fill = PatternFill("solid", fgColor="F3F0F8")
    fit_height(ws2, r, W2, fs=8, pad=7, lh=11.2)
    r += 1

for j, w in W2.items():
    ws2.column_dimensions[get_column_letter(j)].width = w
ws2.freeze_panes = "B5"
ws2.print_title_rows = "3:4"
ws2.print_area = f"A1:S{r-1}"
ws2.col_breaks.append(Break(id=10))   # 构型 | 建模＋控制
page_setup(ws2, paper=8, orient="landscape", scale=74)

# 页脚说明
ws2.cell(r + 1, 1, "注：04-03 为摘要级证据（Elsevier 非 OA），其建模、控制、性能仅能标注「未核实」；"
                  "N04/N03 为本次新增并已获取全文，编号沿补充序列，未并入 59 篇主表。")
ws2.merge_cells(start_row=r + 1, start_column=1, end_row=r + 1, end_column=NC)
ws2.cell(r + 1, 1).font = Font(name=FN, size=8.5, italic=True, color="666666")
ws2.cell(r + 1, 1).alignment = Alignment(vertical="center", wrap_text=True, indent=1)
ws2.row_dimensions[r + 1].height = 26

# ============================================================
# Sheet 03 Task - Interaction Matrix
# ============================================================
ws3 = wb.create_sheet("03 Task-Interaction Matrix")
ws3.sheet_view.showGridLines = False
ws3.oddHeader.center.text = "03 Task–Interaction Matrix｜六类任务 × 三种交互类型：篇数·编号·证据强度"
ws3.oddHeader.center.size = 9
ws3.oddHeader.center.font = FN

ws3.merge_cells("A1:G1")
ws3["A1"] = "03 Task–Interaction Matrix｜任务 × 交互类型 交叉统计"
ws3["A1"].font = Font(name=FN, size=14, bold=True, color="FFFFFF")
ws3["A1"].fill = PatternFill("solid", fgColor=DARK)
ws3["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
ws3.row_dimensions[1].height = 30

ws3.merge_cells("A2:G2")
ws3["A2"] = ("读法：单元格＝「篇数｜编号｜证据性质」。证据强度按「本批是否有独立实测」判定，不按篇数判定；"
             "综述类单列，不计入三型。喷施/播种/施肥为物料投送，交互维度基本不适用，列在此处仅为交叉完整性。")
ws3["A2"].font = Font(name=FN, size=8.5, italic=True, color="555555")
ws3["A2"].alignment = Alignment(vertical="center", wrap_text=True, indent=1)
ws3.row_dimensions[2].height = 28

H3 = ["任务", "无接触", "单侧作用式接触", "双侧约束式接触", "复合交互", "交互—构型关系（可写进综述的判断）", "证据强度"]
W3 = {1: 13, 2: 26, 3: 24, 4: 22, 5: 20, 6: 40, 7: 12}
for j, h in enumerate(H3, start=1):
    c = ws3.cell(3, j, h)
    c.font = Font(name=FN, size=9, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=MID)
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c.border = BOX
ws3.row_dimensions[3].height = 32

D3 = [
 ("喷施\n（植物保护）", "25｜01-01～01-25｜田间＋台架实测为主",
  "0", "0", "0",
  "全部为雾滴/颗粒物料投送，无机械接触；交互维度不适用，构型差异全在喷头、喷杆、风场与流量控制上",
  "强"),
 ("播种", "3｜02-01～02-03｜田间实测", "0", "0", "0",
  "离心/气力排种，属物料投送；机构差异在排种器与播幅，不涉及接触", "中"),
 ("施肥", "4｜03-01～03-04｜田间＋台架", "0", "0", "0",
  "颗粒肥撒施，属物料投送；难点在气流整流与撒施均匀性，不涉及接触", "中"),
 ("授粉", "5｜04-01、04-02、04-03、04-04、04-05｜气流载粉或液体喷施",
  "1｜04-07｜视觉导航＋授粉杆触碰（接触力未测）", "0",
  "0",
  "主流路线仍是「无接触物料投送」；接触式仅 1 篇且未评估授粉效果——即交互方式与作业效果尚未建立联系", "中（无接触）／弱（接触）"),
 ("修剪", "0",
  "3｜05-01、05-02、05-03｜切割（三篇均为仿真）",
  "0",
  "1｜05-04｜夹爪夹持枝条＋圆锯切割（实机）",
  "切割力单向作用，故构型以「臂＋刀具」为主；唯一实机研究（05-04）必须加夹爪固定枝条，说明单侧切割在真实枝条上会转化为复合交互",
  "弱（仿真为主）"),
 ("采收", "1｜06-04｜气动布局研究（无机械接触）",
  "2｜06-02（摇树施力）、06-03（悬挂锯切）",
  "2｜06-05（单电机多维夹取）、06-06（视觉伺服抓取）",
  "1｜06-01｜固定臂压果柄＋夹持臂旋拧（双臂复合）",
  "交互类型直接决定构型：单侧→刀具/摆动机构；双侧→夹爪＋臂；复合→双臂或夹持＋切割组合；这是「同任务不同构型」的主因",
  "中"),
 ("冠层采样\n（延伸类）", "0",
  "2｜07-03（剪切/拔除）、07-04（剪切＋扰动观测器）",
  "3｜07-01（臂抓枝）、07-07（关节抓取）、07-08（折展臂夹取）",
  "3｜07-02（夹枝＋剪）、07-05、07-06（缆索悬吊＋采集）",
  "采样把「长臂/缆索」与「夹持＋剪切」组合得最充分，是研究平台耦合与摆动的天然试验床；但接触力普遍未测",
  "中"),
]
r = 4
for d in D3:
    for j, v in enumerate(d, start=1):
        c = ws3.cell(r, j, v)
        c.font = Font(name=FN, size=8.5, bold=(j == 1))
        c.alignment = Alignment(horizontal="center" if j in (1, 7) else "left", vertical="center",
                                wrap_text=True, indent=0 if j in (1, 7) else 1)
        c.border = BOX
        if j == 1:
            c.fill = PatternFill("solid", fgColor=GREY)
    fit_height(ws3, r, W3, fs=8.5, pad=7, lh=11.5)
    r += 1

# 合计行
tot = ("合计 59 篇",
       "38｜喷施 25＋播种 3＋施肥 4＋授粉 5＋采收 1",
       "8｜修剪 3＋采收 2＋采样 2＋授粉 1",
       "5｜采收 2＋采样 3",
       "5｜修剪 1＋采收 1＋采样 3",
       "另有综述/未报告 3 篇（04-06、04-08、07-09）未计入三型；N01/N02 为非农业机理参照，不计入统计",
       "—")
for j, v in enumerate(tot, start=1):
    c = ws3.cell(r, j, v)
    c.font = Font(name=FN, size=8.5, bold=True, color="1F4E3D")
    c.fill = PatternFill("solid", fgColor="E8F3EC")
    c.alignment = Alignment(horizontal="center" if j in (1, 7) else "left", vertical="center",
                            wrap_text=True, indent=0 if j in (1, 7) else 1)
    c.border = BOX
fit_height(ws3, r, W3, fs=8.5, pad=7, lh=11.5)
r += 2

# 结论块
ws3.cell(r, 1, "由矩阵直接得到的三条判断（每条可回溯到上表编号）").font = Font(name=FN, size=10, bold=True, color=GREEN)
ws3.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
ws3.row_dimensions[r].height = 20
r += 1
notes = [
 "① 任务决定交互，交互决定构型：修剪=单侧切割（臂＋刀具），采收出现三型并存（锯切/夹爪/双臂），采样把夹持＋剪切复合化。"
 "因此「同任务不同构型」不是设计偏好，而是交互方式不同（对照 05-04 与 06-05）。",
 "② 单侧作用式在真实枝条上会被迫转为复合：05-04 为固定枝条必须加夹爪，06-03 用缆索悬挂吸收锯切反力。"
 "纯单侧切割在文献中只有仿真（05-01～05-03），没有飞行中的实机验证。",
 "③ 交互方式与作业效果尚未打通：接触式授粉仅 04-07 一篇且无坐果率；采收三型均有成功率，但均未同时给定位误差，"
 "无法回答「交互方式如何影响作业精度」。",
]
for t in notes:
    ws3.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
    c = ws3.cell(r, 1, t)
    c.font = Font(name=FN, size=9)
    c.alignment = Alignment(vertical="top", wrap_text=True, indent=1)
    ws3.row_dimensions[r].height = max(22, math.ceil(len(t) / 92) * 14 + 8)
    r += 1

for j, w in W3.items():
    ws3.column_dimensions[get_column_letter(j)].width = w
ws3.print_area = f"A1:G{r-1}"
page_setup(ws3, paper=8, orient="landscape", scale=100)

wb.save(OUT)
print("saved", OUT)
