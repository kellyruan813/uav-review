# -*- coding: utf-8 -*-
import json, os
P = os.path.join(r"D:\study\无人机\农业作业类型文献_2026-11-30", "_cand", "fields.json")
data = json.load(open(P, encoding="utf-8"))


def put(code, **kw):
    data.setdefault(code, {}).update(kw)


put("04-05",
    cat="Pollination", sub="Non-contact delivery (liquid spray)",
    mech="无人机喷施液体授粉：花粉配成悬浮液，经喷头雾化后随雾滴沉降到梨花柱头；以飞行高度、速度、花期、喷施次数为调节量",
    contact="非接触——花粉随液体雾滴沉降附着柱头，机具不接触花朵",
    payload="药箱＋喷头（液体授粉专用），挂于多旋翼平台",
    kinema="无作业机构自由度；关键是飞行高度（1.5 m）与速度（2 m·s⁻¹）保证雾滴在冠层的均匀沉积",
    control="无闭环控制，属作业参数寻优",
    exp="梨园田间试验；以雾滴密度（number·cm⁻²）、面积覆盖率（%）、沉积率（μL·cm⁻²）评估沉积，双因素方差分析花期×喷施次数对坐果率的影响（p<0.01）",
    limit="原文以参数优化为主，未讨论花粉活力在液体中的衰减、不同品种柱头可授期的差异；坐果率提升与疏果成本的权衡只有定性讨论",
    ev_loc="p1 Abstract",
    ev_quote="“optimal droplet density (number·cm−2), area coverage (%), and deposition rate (µL·cm−2) were achieved at a flight height (FH) of 1.5 m and a flight speed (FS) of 2 m·s−1”（p1）",
    mine="把“授粉”直接转成“喷施”来处理，工程量产最容易；但液体授粉的核心风险是花粉在溶液中失活，这篇没有给出活力随时间/浓度变化的实测，只能算参数标定")

put("04-07",
    cat="Pollination", sub="Direct contact (pollinating rod)",
    mech="10 cm 级微型无人机＋机载彩色相机＋单个 ToF 测距＋Maix Bit 处理板＋授粉杆；两阶段视觉伺服：①CNN 目标检测定位花朵并飞近；②直接视觉转向 CNN 引导末端授粉杆触碰花朵",
    contact="直接接触——末端授粉杆主动触碰花朵完成授粉动作，是三类作业里少见的“接触式授粉”",
    payload="彩色相机＋ToF 传感器＋Maix Bit 计算板＋授粉杆；整机约 10 cm，全部算法机载运行",
    kinema="需要末端（授粉杆）对花朵的位置与朝向对准，涉及位置伺服与航向调整；单机无机械臂自由度，靠机体运动实现末端位姿",
    control="两阶段视觉伺服：检测阶段用高优化目标检测 CNN；接近阶段用直接视觉转向 CNN；全过程机载推理，无外部定位",
    exp="以真实花朵、人造花、渲染花混合构建人工数据集训练；实验证明可自主完成“检测—接近—触碰”，训练以向日葵为主",
    limit="验证停在“能触碰”，未评估实际授粉效果（坐果率/花粉转移量）；数据集以向日葵为主，跨花种需重训；10 cm 级平台载荷与续航受限",
    ev_loc="p1 Abstract",
    ev_quote="“This enables the drone to detect any flower in the neighborhood, steer the drone towards the flower and make the drone's pollinating rod touch the flower”（p1）",
    mine="把“授粉”做成末端的接触动作而不是喷洒，是路径上最像“作业机器人”的一篇；但“碰到花”≠“授上粉”，缺花粉转移与坐果的闭环验证，目前只能算导航能力演示")

put("04-08",
    cat="Pollination", sub="Non-contact & Direct contact（综述，两类均覆盖）",
    mech="综述，无自研机构。把人工授粉技术分为：手工授粉、手持/背负设备、车载设备、无人机（UAV）、机器人与自主授粉器五类，并分别梳理采粉与应用两条技术链",
    contact="两类都涉及：喷洒/喷粉属非接触投送；毛刷、振动、接触式授粉器属直接接触",
    payload="综述层面：从手持喷粉器到车载/机载喷洒系统与机器人末端，未给统一载荷",
    kinema="无（对机器人/自主授粉器只做分类描述）",
    control="涉及机器人/自主授粉器的自主作业，但未展开控制方法",
    exp="综述，无自有实验；汇总猕猴桃、橄榄、海枣、核桃、番茄、玉米制种等作物的应用效果",
    limit="指出核心经济性悖论（鸡生蛋）：没有花粉则系统不经济，没有系统推广则采粉不经济；除杏仁、玉米外，多数作物仍缺机械采粉装备",
    ev_loc="p1 Abstract",
    ev_quote="“These systems often treat pollen as a system input, creating a chicken and egg problem in which the system is not economical without pollen and the pollen is not economical to collect without wide uptake of the system”（p1）",
    mine="这份综述最大的价值不是技术罗列，而是点破“花粉供应链”才是人工授粉商业化的瓶颈；做无人机授粉的如果只盯喷施机构，会低估采粉环节的制约")

json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(data))
