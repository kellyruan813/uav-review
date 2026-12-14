# -*- coding: utf-8 -*-
import json, os
P = os.path.join(r"D:\study\无人机\农业作业类型文献_2026-11-30", "_cand", "fields.json")
data = json.load(open(P, encoding="utf-8"))


def put(code, **kw):
    data.setdefault(code, {}).update(kw)


put("07-02",
    cat="Physical-interaction", sub="Canopy sampling",
    mech="DeLeaves 树冠采样器：吊挂于无人机下方的伸缩式采样工具，末端为“剪切＋夹持”复合机构，伸入树冠剪取枝条并夹住样本带回",
    contact="直接接触——末端剪切枝条并夹持样本，属“剪—夹”复合接触",
    payload="DeLeaves 采样工具（伸缩杆＋剪切/夹持末端）＋无人机挂载接口；设计目标是轻量化以便小型无人机携带",
    kinema="伸缩杆提供进入树冠的直线行程，末端需对准目标枝条并完成剪切动作；涉及末端定位与夹持时序配合",
    contact_note="",
    control="以人工遥控为主，末端动作与飞行位置配合完成采样；未见自主视觉伺服",
    exp="野外树冠采样试验（与生态监测机构合作），验证可高效获取冠层叶片样本用于叶分析",
    limit="采样高度与枝径受工具行程和剪切力限制；需要操作手精细对准，作业效率依赖飞手水平",
    ev_loc="p1 摘要页（稿件首页）与 p3 引言",
    ev_quote="“The DeLeaves: A UAV device for efficient tree canopy sampling”（p1 标题页）",
    mine="把“剪枝”做成可携带的工具而不是机械臂，是成本最低的树冠采样方案；但“人眼对准”这一环决定了它难以规模化，后续必然要补视觉")

put("07-03",
    cat="Physical-interaction", sub="Canopy / mistletoe management",
    mech="Druid Drone：便携式无人机＋多功能机械臂，可换装不同末端（剪切、抓取等）用于森林冠层与槲寄生的采样和管理",
    contact="直接接触——末端对枝条/槲寄生进行剪切、抓取等操作",
    payload="多功能机械臂＋可更换末端工具；整机强调便携性（可单人携带进入林区）",
    kinema="机械臂多关节，末端需到达冠层目标并完成操作；便携化限制了臂长与刚度",
    control="遥控操作，末端动作由操作手控制；未见自主规划",
    exp="野外林冠与槲寄生采样/清除的实践性验证（Practical Tools 类论文，侧重可用性）",
    limit="作为工具型论文，未做精度/效率的定量对比；臂载能力与抗风性受便携设计制约",
    ev_loc="p1 首页（Methods Ecol Evol 2023, 14:1416–1423）",
    ev_quote="“Druid Drone- A portable unmanned aerial vehicle with a multifunctional manipulator for forest canopy and mistletoe research and management”（p1 标题）",
    mine="“可换末端＋可单人携带”是它区别于实验室样机的关键，指向真实林业作业；但多功能往往意味着每项都不够专精，剪切力与定位精度是短板")

put("07-04",
    cat="Physical-interaction", sub="Vegetation sampling (branch cutting)",
    mech="空中作业系统（无人机＋采样机械臂）的解耦控制设计；机械臂末端执行剪枝采样任务，控制上把无人机与机械臂当作两个独立单元分别设计控制器",
    contact="直接接触——末端剪断枝条取样",
    payload="采样机械臂＋剪切末端；论文按全驱动与欠驱动两种平台情形讨论",
    kinema="机械臂关节运动与机体运动需协同到达枝条；论文关注两者间的非线性耦合而非具体自由度数量",
    control="提出两种鲁棒非线性控制：非线性扰动观测器控制（NDOBC）与自适应滑模控制（ASMC），均采用解耦架构，分别处理外部扰动、未知参数与机—臂耦合",
    exp="仿真对比（含全驱动/欠驱动情形）；未见实物剪枝试验",
    limit="仅仿真验证；解耦架构忽略的耦合项在强接触（剪切反力）下可能失效；未给出实际剪枝成功率",
    ev_loc="p1 Abstract",
    ev_quote="“two different potential control schemes are proposed: nonlinear disturbance observer-based control (NDOBC) and adaptive sliding mode control (ASMC)... employs a decoupled architecture that treats the unmanned aerial vehicle and the manipulator arm of the sampler payload as separate units”（p1）",
    mine="把“接触反力”当成可观测扰动来处理，是控制视角的正统解法；但解耦假设在剪切瞬间（冲击载荷）最不成立，恰恰是最需要验证的时刻")

put("07-05",
    cat="Physical-interaction", sub="Cliff plant sampling",
    mech="Mamba 系统：起重无人机用长缆悬吊一个“主动控制平台”，平台上装采样机械臂；双人操作（一人飞无人机、一人控平台），靠缆长把作业端送到悬崖壁面",
    contact="直接接触——机械臂末端抓取/切取崖壁植物样本",
    payload="起重无人机＋长缆＋主动控制平台＋采样机械臂；平台自带推进/稳定机构以抑制缆悬摆",
    kinema="缆悬系统带来大幅摆动，平台需主动补偿以保持末端位姿；机械臂在平台上完成接近与采样动作",
    control="平台主动稳定控制（抑制缆摆）＋人工协同操作；未见全自主",
    exp="夏威夷 Kauaʻi 岛首次野外试验，采集 5 种极危植物共 11 个样本，样本在苗圃存活",
    limit="需双人协同操作，作业效率与安全性依赖操作手；缆悬系统受风影响大，适用场景限于崖壁等无替代方案的地形",
    ev_loc="p1 Abstract",
    ev_quote="“This system is operated by two pilots and consists of an actively controlled platform suspended by a long cable under a lifting drone. Eleven otherwise inaccessible samples from five critically endangered species were collected during the first field trials on Kauaʻi Island”（p1）",
    mine="这是全表里唯一真正完成“不可达地形取样”闭环的系统，11 个样本存活是硬证据；但双人操作说明自主性还很低，本质是“把人的手延长到崖壁上”")

json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(data))
