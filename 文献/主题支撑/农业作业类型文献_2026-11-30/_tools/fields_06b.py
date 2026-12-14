# -*- coding: utf-8 -*-
import json, os
P = os.path.join(r"D:\study\无人机\农业作业类型文献_2026-11-30", "_cand", "fields.json")
data = json.load(open(P, encoding="utf-8"))


def put(code, **kw):
    data.setdefault(code, {}).update(kw)


put("06-04",
    cat="Physical-interaction", sub="Harvesting",
    mech="涵道旋翼采摘平台：以改变旋翼间距与涵道进气比来优化气动结构，配合采摘机械臂在采摘瞬间重心突变时保持气动稳定",
    contact="采摘机械臂与果实直接接触（本文重点在气动，未展开末端结构）",
    payload="涵道旋翼＋采摘机械臂；旋翼间距 2.8R、涵道比 1.20 为最优组合",
    kinema="本文不讨论作业机构运动学；关注的是采摘瞬间重心转移引起的气动/姿态变化",
    control="姿态控制：原文指出风场剧变与采摘瞬时重心偏移导致气动稳定性差、姿态控制难以优化，结构优化后响应加快（上升时间 −0.3 s、峰值时间 −0.35 s、调节时间 −0.4 s）",
    exp="LBM-LES（格子玻尔兹曼＋大涡模拟）求解瞬态气流场＋无人机风场试验平台实测；最优结构升力系数提升 11%",
    limit="以气动仿真与台架为主，未见真实果园采摘作业；机械臂反作用力对气动场的耦合未纳入仿真",
    ev_loc="p1 Abstract",
    ev_quote="“When the rotor spacing is 2.8R and the duct ratio is 1.20, the lift coefficient is increased by 11% compared to the original structure”（p1）",
    mine="少见地把“采摘瞬间重心突变”当作气动问题来解，涵道＋间距优化确实改善了响应；但采摘的核心难点是末端接触与脱果，气动只解决了“站稳”这一半")

put("06-05",
    cat="Physical-interaction", sub="Harvesting",
    mech="单电机驱动的多维采摘机构：把直线运动转换为旋转运动实现往复，末端由此获得双轴摆动＋旋转的多维轨迹，完成“伸入—夹取—拉回—脱果”",
    contact="直接接触——夹爪夹持果实并从枝条上拉脱",
    payload="单伺服电机＋凸轮/连杆机构＋夹爪，装于六旋翼；设计目标是在末端产生足够扭矩的同时最小化传给机体的反作用力与力矩",
    kinema="单输入驱动多输出：末端具备双轴＋旋转共多维运动，且与电机位置同步；机构设计需兼顾末端可达轨迹与对机体的扰动",
    control="电机位置同步控制＋机构动态分析；用虚拟环境飞行仿真评估对六旋翼姿态的影响",
    exp="六球面-移动-球面（6-SPS）并联结构试验台＋虚拟飞行仿真；成功采摘约 300 g 富士苹果，未观察到对六旋翼运行的明显不利影响",
    limit="初步研究（preliminary）：仅摘单果、单一品种；机构为单电机定轨迹，缺乏对不同果径/果柄的适应；未做整机田间作业",
    ev_loc="p1 Abstract",
    ev_quote="“a critical consideration in designing this fruit harvesting mechanism is to generate the necessary torque at the end-effector while minimizing reaction forces and torque that could destabilize the UAV during flight”（p1）",
    mine="“单电机换多维轨迹”是很聪明的降重思路，用机构学替代多个执行器；但代价是轨迹固定、无法按果实位姿自适应，只能算原理验证")

put("06-06",
    cat="Physical-interaction", sub="Harvesting / Grasping",
    mech="轻量机械臂＋X8 同轴八旋翼＋机载视觉跟踪；通过“轨迹规划—视觉跟踪—运动学补偿”三级实现自主抓取",
    contact="直接接触——机械臂末端夹爪抓取目标物",
    payload="轻量机械臂＋机载相机（视觉跟踪）；强调轻量化以减小对旋翼平台的耦合扰动",
    kinema="旋翼—机械臂耦合系统的运动学/动力学约束复杂；轨迹规划需满足运动约束与避碰，末端需到达目标位姿",
    control="①多目标优化轨迹规划（遗传算法求解）；②基于运动学补偿的视觉轨迹跟踪——用补偿替代复杂的动力学参数标定，抑制机械臂与八旋翼的耦合影响",
    exp="多组抓取实验验证（含视觉跟踪与补偿效果对比）",
    limit="以轻量臂换取载荷与刚度，抓取负载受限；运动学补偿回避了动力学标定，但在强扰动/快速机动下的补偿精度未单独讨论",
    ev_loc="p1 Abstract；p3 引言（对比末端相机视觉伺服丢视野问题）",
    ev_quote="“A kinematic compensation-based visual trajectory tracking is introduced to address the coupled affection between the manipulator and octocopter, with the advantage of discarding the complex dynamic parameter calibration”（p1）",
    mine="用“运动学补偿”绕开动力学标定，是工程上很实用的一招——把耦合扰动当成可观测偏差去补；但这也意味着它只在中低速、小扰动下成立")

json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(data))
