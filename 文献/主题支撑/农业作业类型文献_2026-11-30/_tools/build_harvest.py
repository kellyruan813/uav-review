# -*- coding: utf-8 -*-
"""生成《采收类_逐篇精提与横向对比矩阵》"""

import math, os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.page import PageMargins
from openpyxl.worksheet.pagebreak import Break

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "采收类_逐篇精提与横向对比矩阵_2026-12-06.xlsx")

FONT = "微软雅黑"
DARK = "1F4E3D"      # 标题底
MID = "2E6B52"       # 表头底
GROUP = "1F6B45"     # 分组行底
LIGHT = "F2F5F3"     # 交替底
ADD = "FBF3E4"       # 增补行底
GREY = "555555"

thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)


def cn_len(s):
    return sum(2 if ord(ch) > 127 else 1 for ch in str(s))


def est_lines(s, width_chars):
    """按列宽（字符数）估算换行行数"""
    if not s:
        return 1
    total = 0
    for seg in str(s).split("\n"):
        total += max(1, math.ceil(cn_len(seg) / (width_chars * 1.25)))
    return total


# ---------------------------------------------------------------- 数据：9 维度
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

# 每篇：编号、题录、一句定位、9 维度内容（含原文位置与证据等级）
# 结构： (dim, 内容, 原文位置, 证据等级)
PAPERS = [
    dict(code="06-01",
         cite="Liu Z. et al. 2025, Advanced Robotics｜Vision-assisted Avocado Harvesting with Aerial Bimanual Manipulation",
         tag="双侧约束·复合｜双臂分工（固定果柄＋抓果施扭）｜室内飞行与果园静态验证",
         rows=[
             ("任务需求",
              "牛油果（avocado）高位果采摘。地面移动机器人受非结构化地面与种植排列限制无法到达，需空中平台自主完成「检测→位姿估计→双臂规划→采摘」。作业环境：真实果园（人工棚架旁）与室内；目标精度：肉眼可见的果柄抓取点按「果实上方 10 cm」固定假设，未做自适应。",
              "p1 Abstract; p2 §I; p10 §IV-B", "原文明确"),
             ("交互特征",
              "双侧约束式、复合（同一作业两处接触、分工不同）。接触顺序：① fixer 臂先夹持并固定果柄（约束枝条/果柄自由度）→ ② gripper 臂虹膜手指合拢包如果实 → ③ 腕关节旋转施加扭矩使果柄分离。属「多阶段接触」，不是单次抓取。",
              "p3 §II-B1/B2; Fig.3 三阶段", "原文明确"),
             ("构型设计",
              "平台：DJI Matrice 350 四旋翼（原厂构型，双电池）。机构：3D 打印双臂（PAHT-CF 关键件＋PLA 非关键件），经 3D 打印底座下挂。DOF：fixer 臂 4（不含末端）、gripper 臂 3（不含末端）；末端 gripper 2 DOF（虹膜式三指＋腕旋）、fixer 1 DOF（静件＋动件）。驱动：LX-16A 总线舵机（7 V 时 17 kg·cm），首关节双舵机并联分担载荷。整机 11.4 kg，双臂总成 5.63 kg。机载 Intel NUC i7-10710U＋RealSense D435i。",
              "p2 §II-A; p2–3 §II-B; Fig.1–2", "原文明确"),
             ("构型创新",
              "① 把「单臂抓果旋转」升级为「一臂固定果柄＋一臂抓果施扭」：前作实验发现果柄储存的弹性变形能会导致脱果失败，加 fixer 臂后把果柄先约束住，脱果力矩才有效。② 把腕旋自由度集成进末端（前作靠商用机械臂提供），同任务下末端更轻。③ 双臂下挂位置经配平，使整机 CoM 接近原机 CoM，减小附加稳定负担。",
              "p2 §I; p3 §II-B1/B2", "结构推得"),
             ("运动学建模",
              "对象：双臂（fixer 5 连杆、gripper 4 连杆）。方法：Denavit-Hartenberg 约定推正运动学（Table I/II 给 DH 参数），齐次变换得两末端位姿。输入关节角 θ1–θ3 / φ1–φ4（l=116.76 mm），输出末端位姿。约定：末端取「staging 点」，不含末端自身动作，以简化规划与控制。逆解未解析求解，交由 OMPL 规划器数值搜索。",
              "p4 §II-C; Tables I–II; 式(1)(2)", "原文明确"),
             ("动力学建模",
              "无。未建臂动力学、未建臂—机耦合、未建果柄分离的接触/断裂力学；平台沿用 M350 商用飞控，本文不做平台动力学推导。",
              "全文无对应章节", "未报告"),
             ("智能控制",
              "感知：YOLOv8n-seg 实例分割＋点云直方图滤波/聚类＋位姿估计（输出位置与欧拉角），整体 1 Hz（CPU 316 ms/帧，其中位姿估计 268 ms）。规划：OMPL/MoveIt 双臂运动规划，目标为两末端 staging 位姿；检测框最近的果实被选为目标。控制：UAV 为遥控定点（teleoperated），无视觉伺服闭环、无力控；双臂按预设时序动作（fixer 先夹，延时 0.2 s 后 gripper 合拢，再腕旋）。",
              "p4–9 §III; p9 Table V 运行时间", "原文明确"),
             ("验证方式",
              "① 仿真：数字孪生模型演示动作时序。② 室内台架：UAV 静止、仅双臂工作，人造牛油果（磁吸果柄），10 次试验——fixer 成功率 100%，gripper 80%（2 次因固定点不佳）。③ 真实果园：UAV 静止、仅双臂＋相机，真实牛油果完成检测—规划—采摘。④ 整机室内飞行：UAV 遥控悬停，人造果，完成全流程并回收双臂。均非「飞行中自主采摘」。",
              "p9–10 §IV-A/B/C; Table VI", "原文明确"),
             ("研究不足",
              "整机从未在飞行中自主采摘（飞行实验仍是遥控＋人造果）；gripper 成功率 80%；果柄抓取点用固定 10 cm 假设；感知仅 1 Hz，难以跟踪移动目标；无动力学与耦合模型，飞行扰动只能靠飞控吸收；果园整机、多果连续作业、损伤率均未验证。",
              "p10 §IV-C/V", "结构推得＋原文明确"),
         ]),
    dict(code="06-02",
         cite="González-Morgado A. et al. 2025, IEEE RA-L 10(8):8067｜How to Shake Trees With Aerial Manipulators?",
         tag="单侧接触·非夹持｜树干单点摇振｜理论＋室内动捕验证",
         rows=[
             ("任务需求",
              "树干摇振式采收（果树/橄榄类）。功能要求：在给定接触点使树产生足够频率或幅值的受迫振动；对象为「树干柔性＋枝条＋果实质点」的整树；环境：室内（人造竹树），真实果树需先辨识参数。目标不是「摘下某一果」，而是「把振动能量送进树体」。",
              "p1 Abstract; p6 §V-A", "原文明确"),
             ("交互特征",
              "单侧接触、非夹持、单点连续往复。两种策略：translation（在接触点推拉，力沿 x）与 rotation（偏航施加力矩 ψ）。接触点固定（真实树冠密集时可选点极少），策略成为唯一设计变量。不属复合，也无夹持/切割。",
              "p2 §I-A; Fig.1", "原文明确"),
             ("构型设计",
              "平台：全向微型飞行器 OMAV（m_AM=2.5 kg，I_zz=0.15 kg·m²）。机构：无关节臂，两种刚性工具（平移推拉工具、偏航夹持工具）安装在距机体 L=0.50 m 处。驱动：平台全向推力＋偏航力矩，工具被动。无末端执行器意义上的夹爪/切刀。",
              "p6 §V-A; Fig.2(a)", "原文明确"),
             ("构型创新",
              "不改机构、改「交互策略」：把平台质量与转动惯量写进策略选择判据 β=√((m_eq+I_zz/L²)/(m_eq+m_AM))，只用平台参数（m_AM、L、I_zz）即可判断「谁频率高、谁幅值大」，无需先知道树参数。由此给出频率与幅值不可兼得（ω_x/ω_ψ=β，X_x/X_ψ=1/β），采收要高频率、健康监测要大幅值，可据任务选策略。",
              "p6 §IV-F; 式(19)–(22); Table I", "原文明确"),
             ("运动学建模",
              "对象：树（连续体）＋平台。方法：Rayleigh-Ritz 把树降为 1-DOF 等效系统，并可计算树上任意点的位移、速度、加速度（树尖与果实分别取点）。平台按刚体六自由度描述。输入：接触点位置 z_c 与方向 δ；输出：树尖/果实的振动幅值、频率、速度、加速度。",
              "p3 §II-B1/B2", "原文明确"),
             ("动力学建模",
              "三块都建了：① 树＝1-DOF 质量-弹簧-阻尼（树干按柔性梁，密度 ρ_T、杨氏模量 E、截面惯性矩 I 积分得等效质量/刚度；枝条按刚体、果实按质点并入）；② 平台＝刚体动力学（重力 wrench＋接触外力 wrench）；③ 耦合＝接触力/力矩闭环，形成自激振动（relay feedback），而非单向「平台推树」。局限：不含果实—枝条相对动力学、不含风。",
              "p3 §II-A/B; p4–5 §III–IV", "原文明确"),
             ("智能控制",
              "控制对象是「接触力/力矩→树体振动」这一闭环，不是末端位姿。算法：自激振荡控制器（relay feedback，增益 k_c），分别以 x_B 位移或 ψ 偏航角为反馈量；由闭环传递函数解析出 ω、X、Ẋ、Ẍ 与 k_c 的关系（幅值/速度/加速度随 k_c 线性，频率与 k_c 无关）。无视觉感知、无学习。",
              "p4 §III; p5–6 §IV", "原文明确"),
             ("验证方式",
              "理论推导＋室内实验。平台 OMAV，人造竹树（1 干 2 枝，可动捕），4 个接触工况（A–D，z_c 与 δ 不同）×3 个增益×2 种策略；动捕测树尖与果实 1 的幅值/频率/速度/加速度。实测 β=0.94/0.97/0.59/0.72，与理论趋势一致。无真实果树、无脱果率、无收集。",
              "p6–7 §V-B/C; Fig.5–7", "原文明确"),
             ("研究不足",
              "树模型仅 1-DOF，枝条视为刚体、果实视为质点，无法描述果实—枝条相对运动与脱落判据；未含风扰；只验证「摇得动」，没验证「摇得下」（无脱果率、无采收效率）；真实树参数需另行辨识（文中指向形态辨识/力学性质数据库）；接触点假定可达。",
              "p3 §II-B; p6 §IV-F; p8 §VI", "结构推得"),
         ]),
    dict(code="06-03",
         cite="Omar H.M., Mukras S.M.S. 2024, Applied Sciences 14:10529｜Revolutionizing Palm Dates Harvesting with Multirotor Flying Vehicles",
         tag="双侧约束·复合｜绞盘悬索吊臂（夹持＋锯切）｜试验室台架",
         rows=[
             ("任务需求",
              "枣椰（date palm）高位枝切割。功能要求：切断挂果枝条且不伤主干；对象为直径较大的棕榈枝；环境：试验室（台架），枣园未验证。附带需求：切下的枝（可达 40 kg）后续需运输，本文未做。",
              "p4 §2; p13–14 §5–6", "原文明确"),
             ("交互特征",
              "双侧约束、复合（夹持＋切割两种动作叠加在同一接触点）。顺序：绞盘下放→视频对准→夹爪闭合固定枝条→直线执行器推进锯具切割→收回。属多阶段接触；夹爪先约束枝条，锯切时枝条不随锯摆动。",
              "p5 §2.1; p11 §3", "原文明确"),
             ("构型设计",
              "四旋翼（MRFV）＋腹部绞盘（winch）＋长索悬吊臂总成。臂总成（ABS 3D 打印 housing）内含：夹爪、10 cm 行程直线执行器、DC 电机驱动的锯片。DOF：绞盘 1（收放索）、夹爪 1（开合）、直线执行器 1（进给）、锯 1（旋转）；悬索—臂为欠驱动被动摆动，无关节伺服。机载 Raspberry Pi 伴飞计算机＋摄像头；遥控操作。",
              "p4–5 §2; p5 §2.1; Fig.4–5", "原文明确"),
             ("构型创新",
              "设计演进淘汰了两条路线：激光功率不足、需贴近枝条；多关节臂需大扭矩伺服＋长连杆、悬臂柔性大。最终用「长索悬挂＋重力自对中」把切割工具送到枝侧，用索长换工作空间，回避臂重与刚度问题；再用「先夹枝、后进给锯切」把枝条弯曲降到最低。",
              "p4 §2 三段方案比较", "原文明确"),
             ("运动学建模",
              "无。悬挂段是欠驱动摆动，未建运动学；只有机构几何尺寸（索长、10 cm 行程）与「绞盘转角—索长」的定性关系，无正/逆解、无工作空间分析。",
              "全文无对应章节", "未报告"),
             ("动力学建模",
              "无机构动力学、无接触/切割力模型、无臂—机耦合。仅有飞行日志（姿态角、横向/垂向速度曲线，Fig.12–15）作为「切割时平台受扰」的定性证据。",
              "p11–13 §4; Fig.12–15", "原文明确（仅日志）"),
             ("智能控制",
              "无智能控制。绞盘、夹爪、锯均由手机 App 滑块人工操作；UAV 姿态/高度由飞控自稳；摄像头仅用于目视对准，无视觉伺服、无状态机、无自主规划。",
              "p10–11 §3 Testing", "原文明确"),
             ("验证方式",
              "仅试验室台架：机体用单根钢丝悬挂，油门加至悬停状态，人工操作完成夹持与锯切；统计量只有姿态角/速度曲线，无切割成功率、无切割质量、无用时。深度相机用于「outdoor flights」属后续设想，本文未演示飞至枝条。",
              "p10–13 §3–4", "原文明确"),
             ("研究不足",
              "从未做导航飞行与自由飞行切割；无成功率、切割时间、枝条损伤等任何定量指标；不能运输（枝可达 40 kg，作者自认需重载平台）；无自主（作者列入 Recommendations：全自主与导航）。因此它证明的是「机构在悬停等效条件下能夹能锯」，不是「无人机能采枣椰」。",
              "p13–14 §5–6", "原文明确＋结构推得"),
         ]),
    dict(code="06-04",
         cite="Zhou Z. et al. 2025, AgriEngineering 7:100｜Aerodynamic Optimization and Wind Field Characterization of a Quadrotor Fruit-Picking Drone",
         tag="无机械接触（不适用）｜整机气动布局优化｜LBM-LES＋风场测试台",
         rows=[
             ("任务需求",
              "高位果树采摘无人机的气动稳定性。要求：采摘瞬间（重心偏移、下洗流场剧变）姿态可快速恢复；对象是「整机—树冠—流场」，不是果实；环境：果树冠层附近，含风扰。",
              "p1 Abstract", "原文明确"),
             ("交互特征",
              "无机械接触，按 00 表口径记「不适用（无机械接触）」。本文不涉及夹持、切割、施力；采摘机构不在研究范围，只研究平台靠近冠层时的气流相互作用。",
              "p1 Abstract; 全文", "结构推得"),
             ("构型设计",
              "四旋翼＋涵道（ducted rotor）采摘无人机。可调构型参数：转子间距（以 R 归一）、涵道进气比 β（进气口/涵道截面）。无机械臂、无末端执行器；载荷接口仅为后续加装采摘臂预留。",
              "p1 Abstract; p18 §4", "原文明确"),
             ("构型创新",
              "把「整机气动布局」当作构型设计变量：转子间距 2.8R 时前后旋翼尾流合并最快、瞬态扩散最小、周期升力系数显著提高；涵道进气比 β=1.20 时气流加速效应最强。优化后姿态响应上升时间快约 0.3 s、峰值时间快 0.35 s、调节时间快 0.4 s。",
              "p18 §4 Conclusions", "原文明确"),
             ("运动学建模",
              "无机构运动学。仅把整机当刚体，用姿态角阶跃响应的 tr/tp/ts 描述，不涉及关节或末端轨迹。",
              "p17–18 §3.x", "结构推得"),
             ("动力学建模",
              "气动为主：LBM-LES 解采摘过程瞬态流场，含旋翼尾流—树冠相互作用（树冠以叶密度参数化）；给出升力、流场分布、转速。无机构动力学、无接触力模型、无臂—机耦合。",
              "p1 Abstract; p18 §4", "原文明确"),
             ("智能控制",
              "仅姿态控制（PID 类），评估其抗重心突变能力；无感知、无规划、无视觉。所谓「优化」是结构参数离线寻优，不是在线控制。",
              "p17–18 §3.x", "结构推得"),
             ("验证方式",
              "LBM-LES 数值仿真＋自建「采摘无人机风场测试平台」实测（姿态响应、升力、流场分布、转速）互相校验；无田间采摘、无接触作业。结论含一条可操作阈值：旋翼距冠层 >30 cm 时干扰显著减弱。",
              "p18 §4", "原文明确"),
             ("研究不足",
              "不含采摘机构与接触过程，「采摘」只到平台靠近冠层为止；树冠用密度参数简化，未含枝条/果实的具体几何；未做田间；无成功率类指标。对构型章的用处是「平台侧约束」，不是「机构方案」。",
              "p18 §4; p19", "结构推得"),
         ]),
    dict(code="06-05",
         cite="Park H. et al. 2024, Aerospace 11:203｜A Fruit Harvesting Mechanism Capable of Multidimensional Movements",
         tag="双侧约束＋旋转脱果·多阶段｜单电机 Scotch yoke＋桶形凸轮｜台架＋飞行仿真",
         rows=[
             ("任务需求",
              "苹果采摘（富士，约 260.9 g）。要求：末端实现「拉、弯、扭」多维运动以脱果，同时把功耗与执行器数量压到最低；对象为果柄连接刚度随成熟度变化的果实；环境：试验室台架，未做果园。",
              "p2 §1; p3 §2.1", "原文明确"),
             ("交互特征",
              "双侧约束（夹爪包如果实）＋旋转脱果，多阶段。顺序四步：接近→夹持（曲柄正转，滑块直线合拢）→旋转采摘（桶形凸轮把直线转成旋转，施扭）→回收释放。夹持与施扭由同一电机在不同行程段完成，不是两套执行器。",
              "p3 §2.2 四阶段; p4 式(1)–(7)", "原文明确"),
             ("构型设计",
              "平台：WMD-1200 六旋翼（轴距 1200 mm，单电机 3 kg 拉力、总载荷约 18 kg，机架＋电池 11 kg，篮筐可装 20 果约 5.2 kg）。机构：单伺服电机＋Scotch yoke（曲柄滑块）＋桶形凸轮（长 80 mm、导程 2 转）；末端夹爪；机构总长 1060 mm（比轴距半径 600 mm 长 300 mm，避免桨叶/枝干干涉）；机构重 1.2 kg（含电机与控制）。DOF：夹爪开合 1＋凸轮旋转 1，均由单输入驱动。",
              "p3 §2.1; Fig.1", "原文明确"),
             ("构型创新",
              "用「一曲柄滑块＋一桶形凸轮」把单电机的连续转动拆成两个输出：先直线开合、后旋转施扭，替代常规「开合电机＋腕部电机」两套驱动，减重并降控制复杂度；机构做得比轴距半径长 300 mm，让夹爪在桨盘之外工作，避开下洗与枝叶干涉。",
              "p2 §1; p3 §2.1", "结构推得"),
             ("运动学建模",
              "解析运动学，逐级映射：曲柄角 θ1→滑块角 θ2（式1）→滑块角速度（式2）→滑块有效长度 l2（式3）→夹爪直线位移 y3（式4）→凸轮作用下的 x3/z3（式5–6）与转角 θ3 分段函数（式7，按 Δy3 分 0–0.05/0.05–0.13/0.13–0.3 m 三段）。输入电机转角，输出夹爪位移与旋转角。",
              "p4 §2.3; 式(1)–(7)", "原文明确"),
             ("动力学建模",
              "机构侧：拉格朗日法＋能量守恒求驱动扭矩 T_m，含三构件动能 K1–K3、势能 P1–P3、摩擦功 W_μ=f_μ·y3、脱果功 W_req=F_detach·δ（式8–17）。平台侧：6-SPS 并联台架实测三向力与三向力矩，作为飞行仿真输入；未建臂—机耦合解析模型。",
              "p5–6 §2.3–2.4; 式(8)–(17)", "原文明确"),
             ("智能控制",
              "机构为开环程序动作（电机按行程走完四阶段），无视觉、无反馈；平台为 PID 位置保持（仿真中整定，xy 偏差 <20 mm，z 因机构不对称下坠 0.05 m）。所谓「多维运动」来自机构运动学，不是控制策略。",
              "p8–9 §3.2; Table S1", "原文明确"),
             ("验证方式",
              "① 6-SPS 台架：测采摘反力/力矩（z 向基准 10.5 N 为机构自重，波动 ±3.5 N 来自夹爪动作与果实；y 向力矩 3.5→4 N·m）。② MATLAB 飞行仿真：3 m 悬停、17.7 s、PID 保持。无真实飞行、无采摘成功率、无多果连续。",
              "p8–9 §3.1–3.2; Fig.3–4", "原文明确"),
             ("研究不足",
              "从未装机飞行，只到「台架测力＋飞行仿真」；单果、单品种；无成功率与损伤率；机构超长（1060 mm）带来的碰撞风险只靠尺寸预留，未实测；未考虑风扰、多果、连续作业时的重心变化。",
              "p9 §4; p10 §4", "结构推得"),
         ]),
    dict(code="06-06",
         cite="Chen H. et al. 2019, Sensors 19:4253｜Aerial Grasping with a Lightweight Manipulator Based on Multi-Objective Optimization and Visual Compensation",
         tag="双侧约束·单次｜4-DoF 轻量臂＋4-DoF 八旋翼｜室内飞行抓取",
         rows=[
             ("任务需求",
              "苹果类目标自主抓取。要求：UAV 靠近目标后，机械臂在关节空间生成无碰撞轨迹并实时补偿，完成抓取；对象为静止果实（贴 Apriltag）；环境：室内采摘架＋动捕，非果园。",
              "p5 §3; p12 §7", "原文明确"),
             ("交互特征",
              "双侧约束、单次接触。夹爪包如果实即完成「抓取」，本文不涉及脱果（无旋转、无拉拔、无切割），也不涉及运输。因此严格说是「抓」不是「采」。",
              "p12 §7; p15 §8", "原文明确"),
             ("构型设计",
              "平台：4-DoF 八旋翼（轴距 55 cm，载荷 4 kg，最大推力约 9 kg，总重 5.45 kg）。机构：4-DoF 轻量臂（0.545 kg）＋夹爪（可换 SMA 夹爪），臂载荷约 0.2 kg。驱动：伺服舵机（关节）＋舵机夹爪。机载 Pixhawk 飞控、Intel NUC i7-5557U、640×480@60 Hz CMOS 相机。8 个自由度（机体 4＋臂 4）使末端可达 6-DoF 位姿并留出避碰冗余。",
              "p5 §3 与 Fig.1; p12 §7", "原文明确"),
             ("构型创新",
              "① 用「轻量臂（0.545 kg）＋低载荷（0.2 kg）」把机械臂对平台的动态干扰压到可控范围，从而可以用运动学模型而不是完整耦合动力学来做规划。② 把轨迹生成写成多目标优化（时间、能量、关节限位、关节速度、避碰），用 NSGA-II 求 Pareto 解，而不是手工调轨迹。③ 用视觉轨迹补偿代替动力学参数辨识/自适应控制，商用飞控即可落地。",
              "p5 §3; p7 §5; p15 §8", "原文明确"),
             ("运动学建模",
              "对象：八旋翼＋4-DoF 臂。方法：DH 参数（Table 1）建正运动学与视觉观测模型；末端位姿由机体位姿与关节角复合。逆解不解析求，改由优化在关节空间生成轨迹；跟踪用 100 Hz 关节角插值（式23，T1=0.2 s）。",
              "p5 §4; p12 §6; 式(23)", "原文明确"),
             ("动力学建模",
              "无完整耦合动力学——原文明确「based on kinematic model」，不辨识动态参数、不用自适应控制。气动扰动与臂—机耦合被当作外扰，由视觉补偿吸收。无接触力模型。",
              "p5 §3; p15 §8", "原文明确"),
             ("智能控制",
              "三段式：① NSGA-II 多目标轨迹优化（目标含时间/能量，约束含关节限位、关节速度、UAV 速度、避碰）；② 视觉轨迹补偿——单目相机跟踪 Apriltag（平均 23 Hz），以 T1=0.2 s 执行、T2=0.1 s 补偿形成滤波，抑制抓取时抖动；③ 关节插值跟踪（100 Hz）。UAV 位姿由动捕提供，不是机载 SLAM。",
              "p7 §5; p10–12 §6; p12 §7", "原文明确"),
             ("验证方式",
              "室内飞行抓取（动捕＋Apriltag）。成功率：2 果 100%、3 果 66%、6 果 80%、8 果 87%；单次 4–11 s；深度噪声 ±2–3 cm 会导致夹到支架。规划与补偿分别有单独验证实验。无田间、无脱果、无运输。",
              "p12–14 §7; p15 §8", "原文明确"),
             ("研究不足",
              "只抓不采（无脱果动作）、不运；依赖 Apriltag 与动捕，目标不是自然果实；无末端力控、无接触力感知；无动力学模型，扰动大时补偿能力未知；臂载荷仅 0.2 kg；成功率随目标数增加而下降（8 果 87%）。",
              "p15 §8", "原文明确"),
         ]),
    dict(code="07-08",
         cite="Bingham K.C., Deemyad T. 2026, AgriEngineering 8:233｜Lightweight Foldable Robotic Arm with Straight-Line Motion",
         tag="双侧约束＋拉拔脱果·单次｜十杆直线机构·单自由度｜5 次飞行 72%",
         rows=[
             ("任务需求",
              "樱桃采摘（小果、簇生）。要求：轻量、可折叠、单执行器、带储运，能一次飞行采多颗；对象为小粒径果实；环境：室内 proof-of-concept（5 次飞行），未入果园。",
              "p2 §1; p26 §5", "原文明确"),
             ("交互特征",
              "双侧约束、单次接触，脱果靠拉拔（无茎切割）。顺序：伸臂→软夹爪包果→回缩拉脱→收入网袋。无旋转、无切割，属「抓＋拉」。",
              "p26 §5; p22 §4", "原文明确"),
             ("构型设计",
              "平台：小型四旋翼（UAV 本体 0.544 kg，实测载荷上限 0.4185 kg）。机构：十杆 Kempe Kite Inversor II 直线机构（单 DOF 直线伸出，折叠后紧凑），臂 0.049 kg；顺应夹爪＋软末端 0.009 kg；配重 0.256 kg；起落架＋网袋 0.120 kg；直线执行器＋Scotch yoke 0.045 kg；控制模块＋电池 0.063 kg。总 0.318 kg，含 3 颗樱桃 0.351 kg。",
              "p22 §4.1 Table 6; p3 Table 1", "原文明确"),
             ("构型创新",
              "① 用十杆直线机构以「单自由度」产生精确直线伸出，兼顾折叠紧凑与结构刚度，回避多关节臂的质量与同步问题。② 同一根直线执行器经 Scotch yoke 同时驱动臂伸出与配重重心补偿：收拢时 CoM 偏后 0.039 m、伸出时仅 0.005 m，把配平从「控制问题」变成「机构问题」。③ 蜂窝＋增材制造做臂轻量化（49 g）。",
              "p22 §4.1–4.2", "原文明确"),
             ("运动学建模",
              "对象：十杆直线机构。方法：自由度分析（机构学）、正/逆运动学推导、奇异性条件求解，保证工作区间内连续稳定；输出为末端直线位移与执行器输入的对应。未做动力学。",
              "p3 §3.1; p26 §5", "原文明确"),
             ("动力学建模",
              "无。未建臂动力学、未建臂—机耦合；只做静力学质量预算与收/伸两态的 CoM 计算（含 UAV 后偏 0.011 m/0.0012 m）。",
              "p22 §4.1–4.2", "未报告"),
             ("智能控制",
              "无智能控制。继电器无线模块控制直线执行器伸缩与夹爪开合，开环、无视觉、无闭环、无状态机；采摘全程人工遥控。",
              "p22 §4; p26 §5", "原文明确"),
             ("验证方式",
              "部件级台架（机构、夹爪、配重、储运分别验证）＋整机 proof-of-concept：5 次飞行、18 次抓取、成功 13 次（72%），掉落 3、轻微损伤 2（Table 7）。无田间、无自主、样本小。",
              "p24–25 Table 7; p26 §5", "原文明确"),
             ("研究不足",
              "遥控开环、无视觉与闭环；成功率 72%（18 次）；无茎切割，靠拉拔易伤果（2 次轻微损伤）；储运中果间碰撞未解决；样本小（5 飞）；未入果园、未做风扰与连续作业。",
              "p26 §5 未来工作", "原文明确"),
         ]),
]

ADD_PAPER = dict(
    code="N03",
    cite="Kumar A., Behera L. 2024, IEEE RA-L 9(4):3538｜Design, Localization, Perception, and Control for GPS-Denied Autonomous Aerial Grasping",
    tag="双侧约束＋后退拉脱·单次｜无臂·偏置三指夹爪｜室内为主＋室外演示",
    rows=[
        ("任务需求",
         "苹果类果实偏置抓取（off-center grasping），GPS-denied 环境全自主。要求：机载完成定位、检测、视觉伺服、抓取、投送全流程；对象为球状果（半径 3–6 cm、≤2.5 kg）；环境：室内垂直农场架（高 1.5 m，采摘区 0.8 m 起、2.2×0.7 m），另有室外演示。",
         "p1 Abstract; p6 §V; Fig.1", "原文明确"),
        ("交互特征",
         "双侧约束、单次接触，脱果靠 UAV 后退拉拔（backward motion），无旋转、无切割。夹爪提前张开→视觉伺服到 ±2 cm→闭合→后退分离→返回投放。",
         "p6 §IV-E; p8 §VII", "原文明确"),
        ("构型设计",
         "平台：DJI Matrice 100 四旋翼（载荷 1.2 kg@70% 油门；机体 2.5 kg、带夹爪 3.4 kg）。机构：无臂，固定长度偏置三指夹爪（每指 2 铰链、三指耦合，开合 1 个可控自由度，可夹半径 3–6 cm、≤2.5 kg，夹爪约 0.9 kg）。机载：Jetson Xavier NX（约 10 W）、RealSense D435i、DJI OSDK、双 WiFi 天线。",
         "p3 §II; p1 Table I; p6 §V", "原文明确"),
        ("构型创新",
         "① 偏置抓取：把夹爪偏置安装、从水平方向接近果实，用「机体姿态＋固定臂长」代替多自由度臂，绕开臂—机耦合的稳定性难题，同时把质量压到 0.9 kg。② 把完整自主栈（自研 VIO/SLAM＋检测＋伺服＋状态机）跑在 10 W 的 Jetson NX 上，32% 算力余量，是「第 4 代空中操作」的算力论证。③ 3D instance mapping：目标位置不直接取跟踪器输出，而先写入三维实例地图再取值，跟踪短暂失败仍可继续。",
         "p6 §IV-D; p7–8 §VI; p8 §VII", "原文明确"),
        ("运动学建模",
         "无臂运动学（臂为固定长度、无关节）。只做抓取位姿合成与视觉伺服对准：由检测框＋深度得目标 6-DoF 位姿，控制量是机体的 x 速度、y/z 位置。",
         "p6 §IV-C/E", "原文明确"),
        ("动力学建模",
         "无。未建平台动力学、未建接触/拉拔力学、未建耦合；用推力控制与速度/位置模式补偿扰动，属「控制补偿」而非「建模前馈」。",
         "p6 §IV-C; 全文", "未报告"),
        ("智能控制",
         "感知：FFD 检测器（320×240，100 FPS）＋颜色跟踪＋深度；定位：自研 VIO/SLAM（60 FPS，KAIST-VIO 序列误差 0.014–0.12 m，优于 ORB-SLAM2 等）；控制：视觉伺服（x 速度模式、y/z 位置模式）＋9 阶段有限状态机（检测→逼近→对准→夹取→后退→投送→返回）；反馈量为图像目标中心＋深度＋机体位姿。",
         "p4 §IV; p5–6 §IV; Table II–V", "原文明确"),
        ("验证方式",
         "室内为主＋室外演示（Fig.9）。抓取成功率：2 果 100%、3 果 66%、6 果 80%、8 果 87%；平均抓取时间 4–11 s；视觉伺服误差 Δx/Δy/Δz=0.021/0.029/0.018 m、Δψ=2°；悬停 RMSE 0.02–0.03 m（对比 DA 0.15–0.16 m）；抗 15 N 外扰。室外只演示未统计。",
         "p6–7 §V; Tables II–V; Fig.11", "原文明确"),
        ("研究不足",
         "只演示抓取，投送仅「可编程到预设点」未系统验证；颜色跟踪在果实重叠时失效；目标为苹果类球状物，非簇生/异形果；深度噪声（±2 cm 级）仍是主要误差源；室外无统计；无末端力控，拉拔力靠机体后退的位移控制。",
         "p7 §VI; p8 §VII", "原文明确"),
    ])

# 横向矩阵：每篇一行
MATRIX_HEAD = ["编号", "文献（简）", "任务对象", "交互类型", "总体构型", "机构 DOF", "末端执行器",
               "驱动", "构型创新（解决什么）", "运动学建模", "动力学建模", "控制策略", "验证层级",
               "关键定量", "主要不足"]

MATRIX_ROWS = [
    ["06-01", "Liu 2025\nAdv. Robotics", "牛油果\n（高位果）", "双侧约束·复合\n夹柄＋抓果施扭", "M350 四旋翼＋3D 打印双臂（下挂配平）",
     "fixer 4＋gripper 3\n（末端 1＋2）", "虹膜三指软夹爪（2 DOF）＋单 DOF 果柄夹持器", "LX-16A 总线舵机 17 kg·cm\n首关节双舵机并联",
     "双臂分工：先约束果柄再施扭，解决果柄弹性储能导致脱果失败；腕旋集成进末端减重",
     "DH 正解（双臂，末端取 staging 点）；逆解交 OMPL", "无（未建臂动力学与耦合）",
     "YOLOv8n-seg＋点云聚类＋位姿（1 Hz）→OMPL 规划；UAV 遥控定点，无伺服闭环",
     "仿真＋室内台架（UAV 静止）＋果园静态＋整机室内遥控飞行",
     "10 次：fixer 100%、gripper 80%；整机 11.4 kg（双臂 5.63 kg）",
     "未在飞行中自主采摘；80%；抓取点固定假设；感知 1 Hz；无动力学"],

    ["06-02", "González-Morgado\n2025 RA-L", "果树整树\n（摇振）", "单侧接触·非夹持\n单点往复（推拉/偏航）", "全向微型飞行器 OMAV＋刚性工具（L=0.50 m）",
     "0（无关节臂）", "无夹爪：平移推拉工具／偏航夹持工具", "平台全向推力＋偏航力矩",
     "把「交互策略」而非机构当设计变量：β 判据只用平台参数决定频率/幅值取舍",
     "树 1-DOF 等效（Rayleigh-Ritz）可算任意点运动；平台刚体", "树质量-弹簧-阻尼＋平台刚体＋接触力闭环（自激振动）",
     "自激振荡控制（relay feedback，增益 k_c）；解析 ω/X/Ẋ/Ẍ 比较条件",
     "理论＋室内动捕（人造竹树，4 工况×3 增益×2 策略）",
     "m_AM 2.5 kg，I_zz 0.15；实测 β=0.59–0.97，与理论一致",
     "1-DOF 树模型；未含果实—枝条动力学与风；只摇不脱果；真实树需辨识"],

    ["06-03", "Omar 2024\nAppl. Sci.", "枣椰枝\n（高位切割）", "双侧约束·复合\n夹持＋锯切", "四旋翼＋绞盘＋长索悬吊臂（ABS 3D 打印）",
     "绞盘1＋夹爪1＋进给1＋锯1\n（悬索欠驱动）", "枝条夹爪＋10 cm 行程直线执行器＋DC 电机锯", "各 1 路直流/舵机，App 滑块人工操作",
     "长索悬挂＋重力自对中，回避多关节臂的重量与柔性；先夹枝后进给降低枝条弯曲",
     "无（欠驱动摆动未建模）", "无机构动力学；仅飞行姿态/速度日志",
     "人工遥控（App 滑块）；飞控自稳；无视觉伺服",
     "仅试验室单线悬挂台架（油门加至悬停）",
     "无成功率、无切割时间；姿态角与速度曲线",
     "从未导航飞行/自由飞行切割；无任何定量指标；不能运输 40 kg 枝；无自主"],

    ["06-04", "Zhou 2025\nAgriEngineering", "果树冠层\n（气动）", "不适用（无机械接触）", "四旋翼＋涵道；参数：转子间距、进气比 β",
     "0（无臂）", "无", "旋翼",
     "整机气动布局作为构型变量：间距 2.8R、β=1.20 使下洗最快稳定、升力系数提高",
     "无（刚体姿态响应 tr/tp/ts）", "LBM-LES 瞬态气动＋树冠密度参数化；无接触力",
     "姿态 PID（评估抗重心突变）；无感知/规划",
     "LBM-LES 仿真＋自建风场测试平台实测",
     "tr 快 0.3 s、tp 快 0.35 s、ts 快 0.4 s；>30 cm 干扰显著减弱",
     "无采摘机构与接触；树冠简化；未田间；无成功率"],

    ["06-05", "Park 2024\nAerospace", "苹果\n（260.9 g）", "双侧约束＋旋转脱果\n多阶段", "WMD-1200 六旋翼＋单电机机构（长 1060 mm）",
     "夹爪开合1＋凸轮旋转1\n（单输入）", "夹爪（直线开合＋桶形凸轮旋转）", "单伺服电机＋Scotch yoke＋桶形凸轮（80 mm，2 转）",
     "单电机拆出「开合＋旋转」两个输出，替代双驱动；机构超轴距半径 300 mm 避开桨盘",
     "解析式(1)–(7)：θ1→θ2→l2→y3→x3/z3/θ3 分段", "拉格朗日＋能量守恒求 T_m（含摩擦、脱果功）；6-SPS 台架测六维力；无耦合模型",
     "机构开环程序动作；平台 PID 位置保持（仿真整定）",
     "6-SPS 台架测反力/力矩＋MATLAB 飞行仿真（3 m 悬停）",
     "机构 1.2 kg；z 向 10.5 N 基准、±3.5 N 波动；xy 偏差 <20 mm",
     "无真实飞行；单果；无成功率；超长机构碰撞风险未实测"],

    ["06-06", "Chen 2019\nSensors", "苹果类\n（室内架）", "双侧约束·单次\n仅抓取不脱果", "4-DoF 八旋翼＋4-DoF 轻量臂（0.545 kg）",
     "臂 4＋夹爪 1", "夹爪（可换 SMA 夹爪）", "关节伺服舵机＋舵机夹爪",
     "轻量臂把动态干扰压到可用运动学建模；轨迹写成多目标优化（NSGA-II）；视觉补偿替代动力学辨识",
     "DH 正解＋视觉观测模型；逆解由优化生成；100 Hz 关节插值", "无完整耦合动力学（明确基于运动学）；外扰由视觉补偿吸收",
     "NSGA-II 多目标轨迹＋视觉补偿（Apriltag 23 Hz，T1 0.2 s/T2 0.1 s）＋100 Hz 跟踪；动捕定位",
     "室内飞行抓取（动捕＋Apriltag）",
     "成功率 100%/66%/80%/87%（2/3/6/8 果）；单次 4–11 s；臂载荷 0.2 kg",
     "只抓不采不运；依赖 Apriltag 与动捕；无力控/动力学；载荷 0.2 kg"],

    ["07-08", "Bingham 2026\nAgriEngineering", "樱桃\n（小果簇生）", "双侧约束＋拉拔\n单次", "小型四旋翼＋十杆直线臂＋配重＋网袋",
     "1（直线伸出）", "顺应夹爪＋软末端（0.009 kg）", "直线执行器＋Scotch yoke（单输入驱臂与配重）",
     "十杆 Kempe Kite Inversor II 单自由度精确直线；单输入同时配平，CoM 偏 0.039→0.005 m",
     "十杆机构自由度分析＋正逆解＋奇异性", "无（仅质量预算与 CoM）",
     "继电器无线开环；人工遥控；无视觉/闭环",
     "部件台架＋整机 5 次飞行",
     "18 抓 13 成＝72%；臂 49 g、总 0.318 kg（含果 0.351）；载荷上限 0.4185 kg",
     "遥控开环；72%；无茎切割易伤果；储运碰撞；样本小；未田间"],

    ["N03\n（增补）", "Kumar 2024\nRA-L", "苹果类球状果\n（3–6 cm）", "双侧约束＋后退拉脱\n单次", "DJI M100＋固定长度偏置三指夹爪（无臂）",
     "夹爪 1（三指耦合）", "偏置三指夹爪（0.9 kg，开口 3–6 cm，≤2.5 kg）", "舵机（型号未报告）",
     "偏置抓取用机体姿态代替臂自由度，绕开臂—机耦合；完整自主栈跑在 10 W Jetson NX",
     "无臂运动学；抓取位姿合成＋视觉伺服对准", "无（推力/速度补偿）",
     "自研 VIO/SLAM＋FFD 检测＋3D 实例地图＋视觉伺服＋9 阶段状态机",
     "室内为主＋室外演示（室外未统计）",
     "成功率 100%/66%/80%/87%；4–11 s；伺服误差 0.021/0.029/0.018 m、2°",
     "只抓不运；颜色跟踪重叠失效；仅球状果；深度噪声；室外无统计"],
]


CONCLUSIONS = [
    ("①", "交互类型与机构复杂度不同步。",
     "双侧约束的 5 篇（06-01、06-03、06-05、06-06、07-08、N03）里，DOF 从 0（N03 固定臂）到 8（06-06 臂 4＋机体 4）都有，说明「能不能采」不取决于自由度数量，而取决于接触是否被约束住、脱果动作是否与约束匹配。"),
    ("②", "动力学建模是明显缺口。",
     "8 篇中只有 06-02 同时建了对象（树）、平台与耦合；06-05 建机构动力学并用 6-SPS 测反力；其余 6 篇为「无」或「仅运动学」。因此「接触力如何传到平台」在采收类基本没有定量答案——这正是第二章可以立论的空隙。"),
    ("③", "验证层级普遍停在台架/室内。",
     "自由飞行且统计成功率的只有 06-01（遥控、人造果）、06-06（动捕）、N03（室内为主）、07-08（5 飞 72%）；06-03 仅悬挂台架、06-05 仅台架＋仿真、06-04 仅气动、06-02 仅摇振。田间飞行采摘为零。"),
    ("④", "构型创新集中在「少执行器＋约束优先」。",
     "06-05（单电机双输出）、07-08（单输入＋配重）、N03（无臂偏置）、06-03（长索替代关节臂）、06-01（双臂分工）都在减少执行器或自由度，用机构/约束换控制复杂度；尚未出现「靠控制能力换取机构简化」的路线。"),
]

def build():
    wb = openpyxl.Workbook()

    # ---------------- 00 说明 ----------------
    ws = wb.active
    ws.title = "00 说明"
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 6
    ws.column_dimensions["B"].width = 22
    ws.column_dimensions["C"].width = 78
    ws.column_dimensions["D"].width = 48
    ws.column_dimensions["E"].width = 26

    ws.merge_cells("A1:E1")
    c = ws["A1"]
    c.value = "采收类逐篇精提与横向对比矩阵｜第一类任务（基准 7 篇 ＋ 增补 N03）"
    c.font = Font(name=FONT, sz=14, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=DARK)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 30

    ws.merge_cells("A2:E2")
    c = ws["A2"]
    c.value = ("用途：把采收类的构型创新、建模方法与控制策略逐篇拆开，形成可核对的分析底稿，再据此写第二章与技术章节；"
               "本册不替代主表《任务交互与构型对比表》，编号、交互类型与证据等级均沿用主表口径。编制 2026-12-06。")
    c.font = Font(name=FONT, sz=8.5, color=GREY)
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
    ws.row_dimensions[2].height = 30

    # 九维度定义
    r = 4
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    c = ws.cell(r, 1, "一、九个分析维度的写法约定")
    c.font = Font(name=FONT, sz=9.5, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=MID)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[r].height = 20

    r += 1
    head = ["#", "维度", "要提炼的具体内容", "本册的落笔要求", "常见坑"]
    for j, v in enumerate(head, 1):
        c = ws.cell(r, j, v)
        c.font = Font(name=FONT, sz=8.5, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=GROUP)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    ws.row_dimensions[r].height = 22

    rules = [
        ("1", "任务需求", "作业对象、功能要求、目标精度、作业环境",
         "四件事分开写：对象（品种/部位/尺寸）、功能（抓/切/摇/送）、精度（定位/对位/力）、环境（台架/室内/果园）",
         "把「论文愿景」当需求；漏写精度与环境，后面无法判断验证层级"),
        ("2", "交互特征", "基本交互类型、接触顺序、是否复合",
         "先定单侧/双侧/无接触，再写接触点数量与顺序，最后判复合（同一作业多处接触或多种动作）",
         "把多阶段当多接触；把「夹持＋旋转」写成单侧"),
        ("3", "构型设计", "总体构型、机构组成、DOF、末端执行器、驱动方式",
         "平台、机构、DOF（分清臂 DOF 与末端 DOF）、末端形式、驱动器型号与数量、质量逐项列",
         "DOF 只写总数不分臂/末端；驱动只写「电机」不给型号与力矩"),
        ("4", "构型创新", "相比常规机构解决了什么问题",
         "必须写成「常规做法是什么→本文改了什么→因此解决了什么」，并注明是原文自述还是结构推得",
         "把「参数更大/更轻」当创新；不写对照基线"),
        ("5", "运动学建模", "建模对象、方法、输入输出关系",
         "对象（臂/整机/树/机构）、方法（DH/解析/几何）、输入（关节角/曲柄角）、输出（末端位姿/位移）、是否求逆",
         "把「有运动学」写成「有动力学」；把仿真软件当建模方法"),
        ("6", "动力学建模", "机构动力学、对象模型、平台动力学、耦合模型",
         "四格分别判有/无：机构、对象（果/枝/树）、平台、耦合。有则给方法（拉格朗日/能量/继电器闭环）",
         "用「有动力学」一句糊过去；把台架测力当耦合模型"),
        ("7", "智能控制", "感知、算法、反馈变量、控制对象",
         "五要素：传感器与频率、算法名、反馈量、控制对象（位姿/力/流量）、是否闭环",
         "把「PID 姿态保持」当智能控制；把开环程序动作写成自主"),
        ("8", "验证方式", "仿真、台架、室内飞行、田间飞行",
         "按四级标注并给样本量；区分「UAV 静止」「悬停等效」「自由飞行」「田间」",
         "把台架当飞行；把室内当田间；不写样本量"),
        ("9", "研究不足", "哪些问题尚未解决，证据是否充分",
         "分「作者自述」与「我们判断」两类；证据不足要指明缺哪类数据（成功率/力/损伤/田间）",
         "只抄作者 future work；把「没做」写成「做不到」"),
    ]
    for row in rules:
        r += 1
        for j, v in enumerate(row, 1):
            c = ws.cell(r, j, v)
            c.font = Font(name=FONT, sz=8.5)
            c.alignment = Alignment(horizontal="center" if j in (1, 2) else "left",
                                    vertical="center", wrap_text=True, indent=0 if j in (1, 2) else 1)
            c.border = BORDER
        ws.row_dimensions[r].height = max(30, est_lines(row[2], 78) * 12 + 8,
                                          est_lines(row[3], 40) * 12 + 8,
                                          est_lines(row[4], 26) * 12 + 8)

    # 文献清单
    r += 2
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    c = ws.cell(r, 1, "二、本组文献与分组")
    c.font = Font(name=FONT, sz=9.5, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=MID)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[r].height = 20

    r += 1
    for j, v in enumerate(["#", "编号", "文献", "一句话定位", "分组"], 1):
        c = ws.cell(r, j, v)
        c.font = Font(name=FONT, sz=8.5, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=GROUP)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER

    listing = [
        ("1", "06-01", "Liu 2025, Advanced Robotics", "双臂分工（固定果柄＋抓果施扭），室内飞行与果园静态", "基准"),
        ("2", "06-02", "González-Morgado 2025, RA-L", "树干单点摇振，理论＋室内动捕", "基准"),
        ("3", "06-03", "Omar 2024, Applied Sciences", "绞盘悬索吊臂夹持＋锯切，试验室台架", "基准"),
        ("4", "06-04", "Zhou 2025, AgriEngineering", "整机气动布局优化（无接触）", "基准"),
        ("5", "06-05", "Park 2024, Aerospace", "单电机多维运动机构，台架＋飞行仿真", "基准"),
        ("6", "06-06", "Chen 2019, Sensors", "4-DoF 轻量臂＋多目标轨迹优化，室内飞行", "基准"),
        ("7", "07-08", "Bingham 2026, AgriEngineering", "十杆直线臂＋配重，5 次飞行 72%", "基准"),
        ("8", "N03", "Kumar 2024, RA-L", "固定长度偏置三指夹爪，机载全自主", "增补（不计入基准 59/32）"),
    ]
    for row in listing:
        r += 1
        for j, v in enumerate(row, 1):
            c = ws.cell(r, j, v)
            c.font = Font(name=FONT, sz=8.5)
            c.alignment = Alignment(horizontal="center" if j in (1, 2, 5) else "left",
                                    vertical="center", wrap_text=True, indent=0 if j in (1, 2, 5) else 1)
            c.border = BORDER
            if row[4].startswith("增补"):
                c.fill = PatternFill("solid", fgColor=ADD)
        ws.row_dimensions[r].height = max(22, est_lines(row[3], 48) * 12 + 6)

    # 使用规则
    r += 2
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
    c = ws.cell(r, 1, "三、三条使用规则（写作时同样适用）")
    c.font = Font(name=FONT, sz=9.5, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor=MID)
    c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[r].height = 20

    notes = [
        ("①", "设计流程 ≠ 验证结论。", "机构图给出的完整作业过程只是设想；论文实际演示到哪一步，看「验证方式」一栏。只到台架/悬挂的，写作时必须写「台架条件下」。"),
        ("②", "模型值 ≠ 实测值。", "回归/优化给出的最优值（如 N04 的 99.1%）不能当实测；实测要引用试验表中同一条件的重复组。"),
        ("③", "「有建模」按对象分列。", "机构、对象、平台、耦合四格独立判断；只建其一不能写「建立了系统动力学模型」。"),
    ]
    for row in notes:
        r += 1
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
        c = ws.cell(r, 1, "%s %s%s" % (row[0], row[1], row[2]))
        c.font = Font(name=FONT, sz=8.5)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        c.border = BORDER
        ws.row_dimensions[r].height = 26

    # ---------------- 逐篇记录 ----------------
    def paper_sheet(title, papers, note):
        w = wb.create_sheet(title)
        w.sheet_view.showGridLines = False
        widths = {"A": 13, "B": 112, "C": 28, "D": 13}
        for k, v in widths.items():
            w.column_dimensions[k].width = v
        w.merge_cells("A1:D1")
        c = w["A1"]
        c.value = note
        c.font = Font(name=FONT, sz=13, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=DARK)
        c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        w.row_dimensions[1].height = 30

        r = 2
        for idx, p in enumerate(papers):
            if idx > 0 and idx % 2 == 0:
                # 每两篇一页：奇数篇起新页，避免篇目头落在页底
                w.row_breaks.append(Break(id=r - 1))
            # 篇目头
            w.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
            c = w.cell(r, 1, "%s｜%s\n%s" % (p["code"], p["cite"], p["tag"]))
            c.font = Font(name=FONT, sz=9, bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor=GROUP)
            c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
            c.border = BORDER
            w.row_dimensions[r].height = 40

            r += 1
            for j, v in enumerate(["维度", "提炼内容", "原文位置", "证据等级"], 1):
                c = w.cell(r, j, v)
                c.font = Font(name=FONT, sz=8.5, bold=True, color="FFFFFF")
                c.fill = PatternFill("solid", fgColor=MID)
                c.alignment = Alignment(horizontal="center", vertical="center")
                c.border = BORDER
            w.row_dimensions[r].height = 18

            for k, (dim, body, loc, lvl) in enumerate(p["rows"]):
                r += 1
                vals = [dim, body, loc, lvl]
                for j, v in enumerate(vals, 1):
                    c = w.cell(r, j, v)
                    c.font = Font(name=FONT, sz=8.5)
                    c.alignment = Alignment(horizontal="center" if j in (1, 4) else "left",
                                            vertical="top", wrap_text=True,
                                            indent=0 if j in (1, 4) else 1)
                    c.border = BORDER
                    if k % 2 == 1:
                        c.fill = PatternFill("solid", fgColor=LIGHT)
                lines = max(est_lines(body, widths["B"]), est_lines(loc, widths["C"]))
                w.row_dimensions[r].height = max(32, min(220, lines * 12 + 6))
            r += 1

        w.print_area = "A1:D%d" % (r - 1)
        w.page_setup.orientation = "landscape"
        w.page_setup.paperSize = 8
        w.page_setup.fitToWidth = 1
        w.page_setup.fitToHeight = 0
        w.sheet_properties.pageSetUpPr.fitToPage = True
        w.page_margins = PageMargins(left=0.4, right=0.4, top=0.5, bottom=0.5)

    paper_sheet("01 逐篇记录·基准7篇", PAPERS,
                "01 逐篇分析记录｜采收基准 7 篇（每篇 9 维度，含原文位置与证据等级）")
    paper_sheet("02 逐篇记录·增补N03", [ADD_PAPER],
                "02 逐篇分析记录｜增补 N03（单列，不计入基准 59 篇 / 32 篇原始研究口径）")

    # ---------------- 横向矩阵（A/B 两段，同编号对齐） ----------------
    head_a = ["编号", "文献（简）", "任务对象", "交互类型", "总体构型", "机构 DOF", "末端执行器", "驱动", "构型创新（解决什么）"]
    idx_a = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    width_a = [6, 21, 12, 17, 27, 18, 25, 21, 46]

    head_b = ["编号", "文献（简）", "运动学建模", "动力学建模", "控制策略", "验证层级", "关键定量", "主要不足"]
    idx_b = [0, 1, 9, 10, 11, 12, 13, 14]
    width_b = [6, 21, 31, 32, 32, 30, 27, 33]

    def matrix_sheet(title, sub, head, idxs, widths, conclusions=None, min_h=78, factor=11.5):
        w = wb.create_sheet(title)
        w.sheet_view.showGridLines = False
        for i, wd in enumerate(widths, 1):
            w.column_dimensions[get_column_letter(i)].width = wd
        n = len(head)

        w.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n)
        c = w["A1"]
        c.value = title
        c.font = Font(name=FONT, sz=14, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=DARK)
        c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        w.row_dimensions[1].height = 30

        w.merge_cells(start_row=2, start_column=1, end_row=2, end_column=n)
        c = w["A2"]
        c.value = sub
        c.font = Font(name=FONT, sz=8.5, color=GREY)
        c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
        w.row_dimensions[2].height = 28

        for j, v in enumerate(head, 1):
            c = w.cell(3, j, v)
            c.font = Font(name=FONT, sz=8.5, bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor=MID)
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = BORDER
        w.row_dimensions[3].height = 30

        r = 3
        for row in MATRIX_ROWS:
            r += 1
            is_add = row[0].startswith("N03")
            for j, k in enumerate(idxs, 1):
                c = w.cell(r, j, row[k])
                c.font = Font(name=FONT, sz=8, bold=(j == 1))
                c.alignment = Alignment(horizontal="center" if j <= 3 else "left",
                                        vertical="top", wrap_text=True,
                                        indent=0 if j <= 3 else 1)
                c.border = BORDER
                if is_add:
                    c.fill = PatternFill("solid", fgColor=ADD)
            lines = max(est_lines(row[k], widths[j - 1]) for j, k in enumerate(idxs, 1))
            w.row_dimensions[r].height = max(min_h, min(215, lines * factor + 10))

        if conclusions:
            r += 2
            w.merge_cells(start_row=r, start_column=1, end_row=r, end_column=n)
            c = w.cell(r, 1, "矩阵读出的四点（可直接进第二章的问题化表述）")
            c.font = Font(name=FONT, sz=9.5, bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor=MID)
            c.alignment = Alignment(horizontal="left", vertical="center", indent=1)
            w.row_dimensions[r].height = 20
            for tag, title, body in conclusions:
                r += 1
                w.merge_cells(start_row=r, start_column=1, end_row=r, end_column=n)
                c = w.cell(r, 1, "%s %s%s" % (tag, title, body))
                c.font = Font(name=FONT, sz=8.5)
                c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=1)
                c.border = BORDER
                w.row_dimensions[r].height = 34

        w.print_area = "A1:%s%d" % (get_column_letter(n), r)
        w.page_setup.orientation = "landscape"
        w.page_setup.paperSize = 8
        w.page_setup.fitToWidth = 1
        w.page_setup.fitToHeight = 0
        w.sheet_properties.pageSetUpPr.fitToPage = True
        w.page_margins = PageMargins(left=0.35, right=0.35, top=0.5, bottom=0.5)

    matrix_sheet("03 横向矩阵·A 构型与交互",
                 "03-A 横向对比矩阵（构型与交互）｜采收类 8 篇（基准 7 ＋ 增补 1）。与原 03 表同编号对齐；B 段见表「04 横向矩阵·B 建模控制与验证」。增补 N03 行以底色区分。",
                 head_a, idx_a, width_a)

    matrix_sheet("04 横向矩阵·B 建模控制与验证",
                 "03-B 横向对比矩阵（建模、控制与验证）｜与 A 段按编号对齐。读法：横向比较同一维度（「动力学建模」一列只有 06-02 建了对象＋平台＋耦合，06-05 只建机构＋台架测力，其余为无）。",
                 head_b, idx_b, width_b, CONCLUSIONS, min_h=62, factor=10.5)

    for s in wb.worksheets:
        s.oddFooter.center.text = "&P / &N"
        s.oddFooter.center.size = 8
        s.oddFooter.center.color = "808080"

    wb.save(OUT)
    print("saved", OUT)
    for s in wb.worksheets:
        print(" ", s.title, s.max_row, s.max_column, s.print_area)


if __name__ == "__main__":
    build()
