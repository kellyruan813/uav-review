# -*- coding: utf-8 -*-
import json, os
P = os.path.join(r"D:\study\无人机\农业作业类型文献_2026-11-30", "_cand", "fields.json")
data = json.load(open(P, encoding="utf-8"))


def put(code, **kw):
    data.setdefault(code, {}).update(kw)


put("01-03",
    cat="Material-delivery", sub="Spraying",
    mech="综述，无自研作业机构。系统梳理无人航空喷雾系统（液力式/离心式雾化）、下洗气流场、作业参数对喷施性能的影响，以及遥感、变量施药、飘移模型等配套技术",
    contact="非接触投送——文中把喷施定义为药液雾化后经气流输送沉降到靶标，不存在与作物的机械接触",
    payload="综述层面：无人直升机（如 Yamaha Rmax 系列）与多旋翼平台的药箱＋喷杆/喷头组合，未给出具体载荷参数",
    kinema="无（综述讨论作业参数与气流场，不涉及作业机构运动学）",
    control="涉及变量施药（VRT）、遥感处方图与飘移预测模型，属系统级技术路线而非控制器设计",
    exp="综述，无自有实验；汇总他人风洞与田间试验结果",
    limit="明确指出研究缺口：缺少帮助使用者配置具体机型的细节数据；雾滴粒径对沉积/飘移的作用、喷头布置与旋翼交互仍需研究",
    ev_loc="p1 Abstract；p9 §4.4 Drift reduction technologies",
    ev_quote="“detailed information is lacking to help the applicator configure specific UAVs”（p9）；“Additional research on the interactions of nozzle placement and spray deposition and drift in relation to the aircraft rotor(s) will provide valuable information”（p9）",
    mine="把“雾化—下洗气流—作业参数—飘移”串成完整链条，最大贡献是指出“喷头布置与旋翼交互”是空白；但全篇无定量设计准则，属于领域地图而非方法论文")

put("01-04",
    cat="Material-delivery", sub="Spraying",
    mech="综述，无自研机构。按减飘技术（DRTs）分类梳理：静电喷雾、喷雾助剂、气助式喷雾、减飘喷头、航空变量施药五条路线",
    contact="非接触投送；文中通过雾滴粒径与蒸发/悬浮时间来解释飘移机理（Table 1 给出 5–1000 μm 雾滴降落 3 m/s 的悬浮时间）",
    payload="综述层面：有人机与无人机喷施平台＋各类喷头/辅助气流装置，未涉及具体机型载荷",
    kinema="无",
    control="变量施药（VRT）作为减飘手段之一被讨论，未涉及控制器实现",
    exp="综述，汇总他人风洞与田间试验（如 Bird、Yates、Hewitt 等关于 VMD 与飘移倍数的对比数据）",
    limit="指出植保无人机减飘技术研究不足，建议加强 UAV 专用 DRTs 研究与合理选用",
    ev_loc="p1 Abstract；p3 Table 1 与雾滴粒径—飘移关系段",
    ev_quote="“DRTs in aerial spraying can effectively reduce the environmental pollution caused by pesticide drift by reducing the spraying amount of pesticides and improving the control effect of pesticides”（p1）；“some suggestions and countermeasures to reduce droplet drift of agricultural aviation spraying were put forward from the aspects of strengthening the research on DRTs for plant protection Unmanned Aerial Vehicle (UAV)”（p1）",
    mine="五类减飘技术的分类框架清晰，Table 1 的悬浮时间数据可直接用于粒径下限估算；但技术路线间缺少定量对比，无法判断哪条路线在无人机低量喷施下最划算")

put("01-05",
    cat="Material-delivery", sub="Spraying",
    mech="综述，无自研机构。梳理 UASS 喷雾系统特性与飘移机制，介绍华南农业大学 UASS 喷施试验台（可减少自然环境扰动）",
    contact="非接触投送；强调多旋翼下洗气流使雾滴输运更复杂，飘移距离可能大于背负式喷雾机",
    payload="综述指出 UASS 因载荷受限而采用低施液量（low application volume rates），这是其飘移率不显著低于地面机具的根因",
    kinema="无",
    control="讨论下洗气流调控、飘移模型与环境风险，未涉及闭环控制器",
    exp="综述；含华南农大 UASS 喷施试验台等实验平台介绍，汇总中欧美田间飘移试验",
    limit="明确指出已有结论都是特例——“依赖喷施系统、作物类型与作业场景”，不可直接外推",
    ev_loc="p7 “Potential environmental risks” 节",
    ev_quote="“The UASS uses low application volume rates for spraying because of the limited payload”（p7）；“the above conclusions are particular cases that depend on the spraying system, crop type and operation scenario”（p7）",
    mine="中法联合视角，最有价值的是把“载荷受限→低施液量→飘移率并不降低”这条因果链讲透；对做载荷—作业能力权衡的人直接可用，但仍是定性综述")

json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(data))
