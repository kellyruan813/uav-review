# -*- coding: utf-8 -*-
import json, os
P = os.path.join(r"D:\study\无人机\农业作业类型文献_2026-11-30", "_cand", "fields.json")
data = json.load(open(P, encoding="utf-8"))


def put(code, **kw):
    data.setdefault(code, {}).update(kw)


put("01-09",
    cat="Material-delivery", sub="Spraying",
    mech="综述，无自研机构。归纳 UAV 变量喷施的硬件架构：微控制器＋传感器＋泵＋喷头；并以 DJI Agras MG-1 为例说明四喷头置于主旋翼轴下方的布置（Fig.3）",
    contact="非接触投送",
    payload="药箱＋泵＋喷头组＋控制器与传感器；喷头与旋翼的相对位置（under the rotor）被视为影响沉积的关键结构参数",
    kinema="无作业机构自由度；但讨论了喷头位置相对旋翼下洗流的空间布置",
    control="“独立控制”思路：机载高精度 GPS 实时定位→与航线图单元坐标比对→取该单元处方值→送变量喷施控制器执行；属半自动/自主控制层级",
    exp="综述；汇总两类沉积数据获取法——真实田间（自动气象站）与人工气候模拟器（风发生器、轨道、离地高度调节器）；WSP 采集后用 DropletScan 等图像软件换算覆盖率/粒径/密度",
    limit="指出严格限制施药量的法规使“精准变量”难以完全达成；硬件与控制方案横向对比多、纵向验证少",
    ev_loc="p7 §2.4–2.5（喷头布置与沉积采集）；p17 处方图三层结构与 GPS 匹配流程",
    ev_quote="“the crop protection drone's onboard high-precision GPS sends real-time data to the controller and compares it to the unit area's coordinates on the drone's work route map to determine the UAV's present location”（p17）",
    mine="把“处方图—定位匹配—变量执行”的控制链路讲得最完整的一篇，适合作为变量喷施系统架构的引用源；但它是硬件与方法的横向盘点，没有给出任何一套系统的实测性能对比")

put("01-10",
    cat="Material-delivery", sub="Spraying",
    mech="商用多旋翼 UASS，喷头组置于旋翼下方机腹；以飞行高度（2 / 2.5 m）、速度（1 / 1.5 m·s⁻¹）、相对冠层位置（冠上 / 行间）三因素做全因子田间对比，WSP 采样评估",
    contact="非接触；雾滴靠重力与旋翼下洗穿透冠层，属气力—重力输运",
    payload="UASS 药箱＋旋翼下方喷头组；文中明确指出喷头数量、型号、位置与角度是影响结果的结构因素",
    kinema="无作业机构自由度；核心是飞行高度与“冠上/行间”空间位姿对冠层覆盖与穿透的影响",
    control="不涉及闭环控制，属作业参数寻优（高度—速度—位置组合）",
    exp="葡萄园田间试验；MATLAB 脚本处理 WSP 图像，指标为覆盖率、雾滴密度、数量中值直径（NMD）；最优组合 2 m + 1.5 m·s⁻¹ + 行间",
    limit="明确列出：结果绑定该 UASS 机型与葡萄园特征；所用喷头为草本作物通用型（喷雾角大），乔木专用小角度喷头可能更优；行株距影响结果；湍流为未知因素，建议冠层内外与行间布传感器",
    ev_loc="p27 “Final considerations and future perspectives”",
    ev_quote="“These findings must be traced back to the specific diameter of the UASS (which in the presented trials helped reach both rows simultaneously in IR treatments), the number, model, position, and angle orientation of the nozzles under the propellers, generally used for herbaceous crops in this configuration”（p27）",
    mine="难得把“行间飞行优于冠上”用数据说清楚的葡萄园试验，且主动交代了喷头是草本通用件这一关键混杂因素；对果园场景的作业参数选择可直接参考，但单机型单园区的结论外推要谨慎")

json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(data), "codes:", sorted(data))
