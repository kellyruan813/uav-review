# -*- coding: utf-8 -*-
import json, os
P = os.path.join(r"D:\study\无人机\农业作业类型文献_2026-11-30", "_cand", "fields.json")
data = json.load(open(P, encoding="utf-8"))


def put(code, **kw):
    data.setdefault(code, {}).update(kw)


put("03-01",
    cat="Material-delivery", sub="Fertilization",
    mech="变量撒肥系统：处方图取目标地块缺氮量→变量施肥算法算施肥量→单神经元自适应 PID 调节挡板开度与撒肥盘转速，颗粒肥经撒肥盘离心抛撒",
    contact="颗粒肥与挡板、撒肥盘机械接触后被抛出；与作物无接触，属撒施投送",
    payload="料箱＋可调挡板（开度 4% 为最优）＋撒肥盘（600 r/min）＋测速传感器＋控制器；挂于无人机机腹",
    kinema="两个执行自由度：挡板开度（调节落肥量）与撒肥盘转速（调节抛撒动能与幅宽）；作业高度 2 m 影响分布",
    control="加权系数学习修正的单神经元自适应 PID；解决变量施肥量的实时跟踪与撒肥量控制误差（7.30%）",
    exp="MATLAB 仿真（室内）＋集成撒肥系统实测＋三因素三水平正交田间试验；指标 Cv(a)=11.98%、相对误差 λ(b)=7.02%",
    limit="原文以参数寻优为主，未讨论风机/抛撒在不同粒径肥料与风场下的适应性；控制对象是排肥量而非田间空间分布",
    ev_loc="p1 Abstract",
    ev_quote="“weighted coefficient learning‐modified single‐neuron adaptive proportional-integral-differential (PID) control technology to study and design an aerial real‐time variable fertilizer application control system”（p1）",
    mine="把“处方图—算法—单神经元 PID—执行机构”串成完整闭环，是施肥类里控制链路最完整的一篇；但单神经元 PID 的在线学习在负载突变（料箱余量变化）时的鲁棒性没有单独验证")

put("03-02",
    cat="Material-delivery", sub="Fertilization",
    mech="多通道气力式颗粒肥撒施器（MPGFS）：轴流风机供气→收缩段→多通道分配→喷出；针对气流旋转导致各通道排肥不均，加装蜂窝整流器与格栅整流器",
    contact="颗粒在气流中输送、与通道壁碰撞；与作物无接触",
    payload="轴流风机＋料箱＋多通道分配器＋蜂窝/格栅整流器；整流器孔径与格栅尺寸为优化变量",
    kinema="无主动机构自由度；整流器为被动结构件，作用是消除气流周向旋转",
    control="不涉及闭环控制——纯被动整流（结构改型）改善均匀性",
    exp="CFD-DEM 耦合仿真（气流场＋颗粒运动）＋台架试验（各通道排肥一致性、撒布均匀性）；原机各通道排肥量 CV 20.16%，整流后下降",
    limit="原文聚焦气流整流，未涉及飞行风场与整机姿态对撒布的影响；台架结论未经田间验证",
    ev_loc="p1 Abstract",
    ev_quote="“the airflow field disorder of the existing MPGFS reduces the uniformity of spreading, the aim of this study was to further improve the performance of the MPGFS through rectification”（p1）",
    mine="用“加两块整流板”解决多通道分配不均，成本极低、思路干净，是典型的机构小改型解决大问题；但 CV 只报到台架层面，真实飞行下旋翼尾流会重新引入扰动")

json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(data))
