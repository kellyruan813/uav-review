# -*- coding: utf-8 -*-
import json, os
P = os.path.join(r"D:\study\无人机\农业作业类型文献_2026-11-30", "_cand", "fields.json")
data = json.load(open(P, encoding="utf-8"))


def put(code, **kw):
    data.setdefault(code, {}).update(kw)


put("01-06",
    cat="Material-delivery", sub="Spraying",
    mech="国别产业综述，无自研机构。梳理中国植保无人机机型谱系与作物应用（棉花、柑橘、水稻、林业），并讨论对波兰的移植路径",
    contact="非接触喷施；文中对比 UAV 与地面机具作业状态（Fig.6），强调 UAV 可越过沟渠田埂进入地块",
    payload="综述层面：中国在售植保无人机 170 余种、保有量 5.5 万架以上，未给统一载荷参数",
    kinema="无",
    control="涉及北斗导航定位、无人机遥感识别病虫害与处方变量施药，属应用层面",
    exp="综述，引用各国（含美国德州棉区）田间试验数据，无自有实验",
    limit="无（产业综述未讨论自身局限）；对波兰的适用性判断建立在“分散小规模生产”类比上，缺本地验证",
    ev_loc="p1 Abstract；p12 §3.2 Applications",
    ev_quote="“production of various kinds of plant-protection UAV consisted of more than 170 varieties, with more than 55,000 in possession, and the operating area exceeded 56.67 million hm2”（p12）",
    mine="产业数据（机型数、保有量、作业面积）比技术内容更有引用价值；技术论证基本是二手汇总，作为“中国经验输出”的政策型综述读，不宜当作方法学参考")

put("01-07",
    cat="Material-delivery", sub="Spraying",
    mech="综述，无自研机构。把 UASS 变量施药（VRS）拆成三级：处方图/遥感感知 → 决策（含 AI 流量优化）→ 执行（泵与阀调节流量）；并专节讨论闭环动态调节系统",
    contact="非接触投送；文中未涉及与作物的机械接触",
    payload="综述层面：UASS 载荷为药箱＋泵＋喷头＋多光谱/高光谱等感知载荷，强调载荷与续航的制约",
    kinema="无（讨论飞行导航与流量调节，不涉及作业机构运动学）",
    control="闭环保流量控制为核心：控制器＋执行器实时调整流量，自适应算法应对田间时变；另涉及与无人机导航的耦合",
    exp="综述，无自有实验；汇总马铃薯、果园等场景的 VRS 应用案例",
    limit="明确列出三类挑战：技术复杂性、农药施用法规合规、数据隐私与安全",
    ev_loc="p7 §3.3.4 Closed-Loop control systems for dynamic adjustments；p16 §6.2 挑战",
    ev_quote="“Closed-loop control systems integrate hardware and software for real-time dynamic adjustments to the flow rate”（p7）",
    mine="把“变量施药”从处方图时代推进到闭环实时调节，是这份综述最有价值的框架；但它把控制问题简化为流量环，没有触及雾滴粒径/空间分布这类更难控的量")

put("01-08",
    cat="Material-delivery", sub="Spraying",
    mech="综述，无自研机构。梳理航空静电喷雾：静电喷头（充电电极）＋高压静电发生器＋药路，整体挂载于植保无人机；按喷头改型、可行性、影响因素、田间效果四条线展开",
    contact="非接触；靠静电吸附提高雾滴在叶背与靶标上的沉积，属电场辅助而非机械接触",
    payload="静电喷头＋高压静电发生器＋药箱，挂在植保无人机机腹；综述提到系统构建与重量控制研究缺乏连续性",
    kinema="无",
    control="调节充电电压、系统压力、飞行速度与高度等参数，属开环参数匹配，非闭环控制器",
    exp="综述，汇总中国机构的风洞与田间试验；指出与常规喷雾对比验证电荷雾滴效果",
    limit="给出 5 条明确局限：①系统构建与重量控制研究不连续；②与高压线等周边设施、与高精度自驾飞控的兼容性未知；③实际应用仅限水及水基药液，缺乏专用静电制剂与电导率研究；④充电电压、压力、飞行参数与环境因素交互影响未系统研究；⑤商业化机型趋向喷/播/撒多功能集成，专用性被稀释",
    ev_loc="p13 结论段（局限 1–5）",
    ev_quote="“the practical application of aerial electrostatic spray system in the field is limited to spraying water and water-based pesticides, and there is a lack of in-depth discussion on the research of the special electrostatic liquid pesticides and the electrical conductivity of pesticides for aerial spraying application”（p13）",
    mine="少见的把“静电喷雾为什么还没落地”讲清楚的中文团队综述，5 条局限可直接当作该方向的研究议程；但全篇无定量对比，静电增益到底多少仍模糊")

json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(data))
