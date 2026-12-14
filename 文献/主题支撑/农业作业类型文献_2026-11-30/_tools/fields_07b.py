# -*- coding: utf-8 -*-
import json, os
P = os.path.join(r"D:\study\无人机\农业作业类型文献_2026-11-30", "_cand", "fields.json")
data = json.load(open(P, encoding="utf-8"))


def put(code, **kw):
    data.setdefault(code, {}).update(kw)


NOPDF = "无（无全文，仅题录/摘要级，未通读原文）"

put("07-01",
    cat="Physical-interaction", sub="Canopy sampling",
    mech=NOPDF, contact=NOPDF, payload=NOPDF, kinema=NOPDF, control=NOPDF, exp=NOPDF,
    limit=NOPDF, ev_loc=NOPDF, ev_quote=NOPDF,
    mine="仅题录可见：空中机械臂与树木交互以实现树冠采样（IEEE/ASME T-Mech 2018）。IEEE 闭源，无 OA 版本，Crossref/OpenAlex 均无摘要，故不作内容判断")

put("07-06",
    cat="Physical-interaction", sub="Cliff plant sampling",
    mech="Mamba：无人机下方用缆绳悬吊一个可主动控制的采样机械臂，水平可达 8 m，使机体与崖壁保持安全距离；控制完全基于机载 IMU 的模型法（避免额外传感器与算力，减轻质量）",
    contact="直接接触——机械臂末端抓取崖壁植物样本",
    payload="缆绳＋悬挂机械臂（含末端采样器）＋IMU；系统设计的核心是“减传感器、减算力、减质量”",
    kinema="缆—臂构成双摆系统：需建立双摆动力学并在摆动中精确控制末端位姿；水平伸展 8 m 是核心指标",
    control="基于双摆模型的精确控制，仅用 IMU 反馈（model-based control relying solely on an IMU）；解决缆悬摆动下的末端定位",
    exp="室内＋室外试验；累计采集 28 个物种、55 份样本",
    limit="仅用 IMU 意味着无末端视觉反馈，采样点选择仍依赖操作者；缆悬系统受风影响，有效载荷与抗扰能力受限",
    ev_loc="p1 Abstract",
    ev_quote="“the Mamba provides a horizontal reach up to 8 m to approach cliffs while keeping the drone at a safe distance... The system includes a model-based control system relying solely on an inertial measurement unit (IMU), reducing sensor requirements and computing power to minimize overall system mass”（p1）",
    mine="与 07-05 同源但更成熟：把 8 m 水平臂展＋纯 IMU 控制组合起来，说明它已把“传感器越少越可靠”作为设计哲学；55 份样本是这批文献里最实的野外数据")

put("07-07",
    cat="Physical-interaction", sub="Canopy sampling",
    mech="仿生空中机械臂用于冠层采样；论文聚焦控制，未改机构，把整机建模为无根（rootless）系统并分别分析运动学与动力学",
    contact="直接接触——机械臂末端在冠层内采样（接触枝叶）",
    payload="仿生多关节机械臂（具体构型见原文）；控制侧关注关节输入饱和",
    kinema="关节空间轨迹跟踪是核心任务；机械臂相对机体运动带来基座浮动，需按无根系统处理运动学耦合",
    control="自适应神经障碍函数快速终端滑模（BFASMC-NN）：FNTSMC 保证有限时间收敛，RBF 神经网络逼近集总扰动，障碍函数（BF）处理关节输入饱和；Lyapunov 证明闭环稳定",
    exp="两组仿真验证（对比扰动抑制与收敛速度）；未见实物实验",
    limit="仅仿真验证；RBF-NN 的在线学习在真实接触冲击下的稳定性未验证；障碍函数参数整定依赖模型",
    ev_loc="p1 Abstract",
    ev_quote="“an adaptive neural barrier function-based fast terminal sliding mode control (BFASMC-NN) scheme is developed to address the joint-space trajectory tracking problem”（p1）",
    mine="把“关节饱和”用障碍函数显式约束，比事后限幅更优雅，这是它对同类滑模工作的真正增量；但纯仿真、且未考虑末端接触力，离冠层实际采样还隔一层")

put("07-08",
    cat="Physical-interaction", sub="Harvesting (cherry) / manipulation",
    mech="基于十杆 Kempe Kite Inversor II 连杆的轻量折展机械臂：单自由度即可产生精确直线运动；配被动柔顺夹爪、配重机构、机载收纳网与起落架",
    contact="直接接触——被动柔顺夹爪夹取樱桃果实",
    payload="十杆直线机构＋被动柔顺夹爪＋配重＋收纳网＋起落架；增材制造＋蜂窝结构减重，整机作业状态 0.351 kg，比实验确定的无人机承载上限低约 16%",
    kinema="单自由度直线伸缩，末端最大可达约 0.42 m；折展机构使臂在非作业时收拢，减小气动与碰撞风险",
    control="未采用复杂闭环，靠机构学保证直线轨迹＋被动柔顺适应果实位置误差",
    exp="运动学建模与仿真＋樱桃采摘场景的集成试验（含承载上限实测）",
    limit="单自由度只能直线伸缩，作业空间是一维的；0.42 m 臂展限制了可达范围；被动柔顺对果柄姿态偏差的容忍度有限",
    ev_loc="p1 Abstract",
    ev_quote="“The final integrated system weighs 0.351 kg during operation, remaining approximately 16% below the experimentally determined UAV payload capacity”（p1）",
    mine="用“连杆机构换自由度”的思路与 06-05 同源，但更彻底——单自由度做直线采摘，把控制难题转成机构设计题，0.351 kg 的轻量化是硬指标；代价是作业空间退化成一维")

put("07-09",
    cat="Physical-interaction", sub="Tethered forest robotics（Perspective）",
    mech="观点/展望类论文（Perspective），提出系留式机器人在森林环境中的演化设计路径：从单株树到冠层整体的系留机器人形态演进",
    contact="概念层面涉及与树体/冠层的物理接触，未给出具体接触机构",
    payload="概念层面：系留平台＋攀爬/悬吊机构（未定型）",
    kinema="讨论系留机器人在树干—冠层间的运动方式演进，未给出具体自由度设计",
    control="未展开控制方法（展望性质）",
    exp="无实验（Perspective 类型）",
    limit="作为观点文章，无实验数据支撑；所提演化路径尚未验证",
    ev_loc="p1 首页（Front. Robot. AI 2026, 13:1859773）",
    ev_quote="“From one tree to the canopy: an evolutionary design trajectory for tethered robotics in forest environments”（p1 标题）",
    mine="价值在于提出“系留”这一被忽视的形态谱系（缆、绳、攀爬），把续航与载荷矛盾转成结构问题；但没有数据，只能当研究议程读")

json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(data))
