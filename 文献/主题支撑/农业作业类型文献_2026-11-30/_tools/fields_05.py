# -*- coding: utf-8 -*-
import json, os
P = os.path.join(r"D:\study\无人机\农业作业类型文献_2026-11-30", "_cand", "fields.json")
data = json.load(open(P, encoding="utf-8"))


def put(code, **kw):
    data.setdefault(code, {}).update(kw)


NOPDF = "无（无全文，仅题录/摘要级，未通读原文）"

put("05-01",
    cat="Physical-interaction", sub="Pruning",
    mech="可变形空中作业机器人：多旋翼（推力涵道桨）＋可变形机臂（多臂同步变形）＋无关节机械臂＋末端切割作业装置；作业对象是输电线路走廊内威胁供电的树枝",
    contact="直接接触——末端切割装置接触并切断树枝；作业时机器人需贴近枝条",
    payload="多旋翼平台＋可变形臂架＋无关节机械臂＋切割装置（具体锯型摘要未展开）",
    kinema="6 自由度浮动基座（elevation、sway、surge、roll、pitch、yaw）；变形通过多臂同步动作改变几何构型以适配狭窄空间，变形前后需保持重心与惯量张量基本不变",
    control="自抗扰控制（ADRC）：抑制变形过程中的姿态扰动，使姿态受变形影响小、误差快速收敛；仿真验证轨迹跟踪与变形过程",
    exp="以仿真为主（变形过程、轨迹跟踪、姿态收敛）；未见真机田间/线路现场试验数据",
    limit="变形机构的控制效果靠仿真验证，未报告真机变形下的气动干扰与执行器饱和；机械臂无关节，末端可达姿态受限",
    ev_loc="p9 结论（ADRC 效果与变形对重心/惯量的影响）",
    ev_quote="“Its attitude is less affected by deformation and the error convergence quickly under the action of the ADRC controller”（p9）",
    mine="“变形保重心”这个设计约束抓得准——多臂同步变形不改变重心与惯量，等于把变形对控制的扰动从源头消掉；但全篇停在仿真，真机变形时的桨叶干扰流没有数据")

put("05-02",
    cat="Physical-interaction", sub="Pruning",
    mech="同一空中修剪平台的建模与控制升级：3 个模块（推力涵道多旋翼＋无关节机械臂＋作业装置），沿用前作的浮动基座建模方法",
    contact="直接接触（末端切割树枝）——本文侧重控制，未重复机构细节",
    payload="多旋翼＋无关节机械臂＋作业装置（与 05-01 同平台）",
    kinema="6 自由度浮动基座（elevation、sway、surge、roll、pitch、yaw）；机械臂当前无关节，末端位姿主要靠机体运动实现",
    control="基于交替方向乘子法（ADMM）的模型预测控制（MPC）：把优化问题拆分求解以满足实时性，处理姿态跟踪与外部扰动；并加大转动惯量检验算法鲁棒性",
    exp="数值仿真：给定正弦参考姿态轨迹（φ、θ、ψ），比较跟踪性能与优化求解表现；未见实物实验",
    limit="仅仿真验证；ADMM 的收敛速度与实际机载算力匹配性未讨论；机械臂无关节导致末端作业空间受限",
    ev_loc="p3 §2 Problem Description（6 DoF 与三模块）；p7 仿真与结论",
    ev_quote="“A floating base robot with 6DoF (degrees of freedom), has 3 main modules which are multi-rotor aircraft with thrust-ducted propellers, a robot arm (no joints for now) and operation devices”（p3）",
    mine="把 MPC 的在线优化用 ADMM 拆开解，是机载算力受限下的合理选择；但机械臂“no joints for now”一句暴露了本质短板——末端没有独立自由度，所谓“修剪”仍靠整机位姿凑")

put("05-03",
    cat="Physical-interaction", sub="Pruning",
    mech=NOPDF, contact=NOPDF, payload=NOPDF, kinema=NOPDF, control=NOPDF, exp=NOPDF,
    limit=NOPDF, ev_loc=NOPDF, ev_quote=NOPDF,
    mine="仅题录可见：空中树木修剪机器人的姿态控制器设计（Int. J. Advanced Robotic Systems 2019，非奇异终端滑模方向）。SAGE 全文未获取（直连超时、代理 502），不作内容判断")

put("05-04",
    cat="Physical-interaction", sub="Pruning",
    mech="空中修剪机构：直升机/多旋翼平台下挂“斜口夹爪（skew-gripper）＋圆锯”组合——夹爪先抓住枝条，圆锯绕枝旋转切割；配 XBee 无线通信做状态监测、高扭矩舵机驱动夹爪与旋转动作",
    contact="直接接触且是“抓—锯”复合接触：夹爪夹持枝条提供支点，圆锯切入选材，属典型的接触式作业",
    payload="斜口夹爪＋圆锯（锯片直径按枝径选配，Table 1）＋HITEC 高扭矩舵机＋Futaba 遥控/接收＋7.4 V LiPo（舵机与接收专供）",
    kinema="夹爪开合＋绕枝旋转两个动作自由度（舵机驱动）；整机吊挂于枝条下方，靠机体悬停定位",
    control="遥控开环操作（Futaba 14SG 手动控制）＋圆锯转速调节；无自主闭环",
    exp="真实环境试验：两片 XBee 模块通信测试＋圆锯调速与切割试验；实测可安全夹持的最小枝径 a=17 mm（低于此值枝条会被机体重量压弯甚至折断）",
    limit="明确暴露的限制：机体重量限制可剪枝径上限，枝径过小则枝条承不住机体；仍为人工遥控，无自主定位与切割力控制",
    ev_loc="p5 “Controlling the rotational motion” 与 Table 1",
    ev_quote="“if the branch is too small, the total weight of the aerial pruning robot may bend it resulting in an inappropriate grasping or even the tree branch cannot support the weight of the helicopter... the minimum diameter, a, was determined experimentally in several branches resulting in a = 17 mm”（p5）",
    mine="把“抓—锯—转”的机械闭环做出来了，而且老老实实报告了 17 mm 的枝径下限——这是空中接触作业最本质的物理约束：机体重量必须由枝条承担。后续所有空中修剪设计都绕不开这条")

json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(data))
