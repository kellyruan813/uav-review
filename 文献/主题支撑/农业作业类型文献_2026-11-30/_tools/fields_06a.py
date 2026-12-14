# -*- coding: utf-8 -*-
import json, os
P = os.path.join(r"D:\study\无人机\农业作业类型文献_2026-11-30", "_cand", "fields.json")
data = json.load(open(P, encoding="utf-8"))


def put(code, **kw):
    data.setdefault(code, {}).update(kw)


put("06-01",
    cat="Physical-interaction", sub="Harvesting",
    mech="双臂空中采摘系统：一条夹持臂（gripper）＋一条固定臂（fixer）。作业流程为“固定臂先压住果柄→夹持臂夹住果实→旋拧脱果”，用双臂协同解决单臂旋拧时果柄弹性储能导致摘不下来的问题",
    contact="直接接触且是双臂复合接触：固定臂压持果柄、夹持臂夹持果实并施加旋转，靠扭转剪断果柄",
    payload="双臂机构（夹持手爪＋固定臂）＋机载视觉；视觉用于检测牛油果并估计位姿，输出双臂操作的目标点",
    kinema="需要末端（手爪）对果柄的位置与姿态对准，并具备绕果柄轴线的旋转运动；双臂需协同保持相对位姿，涉及多自由度协调与工作空间重叠",
    control="视觉感知（检测＋6D 位姿估计）＋双臂操作规划器（bimanual manipulation planner）；含学习成分，端到端从感知到采摘动作",
    exp="分组件实验（感知、单臂、双臂）＋系统集成实验；在真实牛油果园/植株上验证检测—接近—采摘全流程",
    limit="原文指出果柄弹性储能是核心难点（固定臂即为解决此问题而加），双臂使载荷与复杂度上升；具体成功率与节拍需看集成实验数据",
    ev_loc="p1 Abstract；p5 Fig.4（两阶段固定果柄）",
    ev_quote="“once grasped, a rotational motion is the most efficient way to detach the avocado from the peduncle; however, the peduncle may store elastic energy preventing the avocado from being harvested. The fixer arm aims to stabilize the peduncle, allowing the gripper arm to harvest”（p1）",
    mine="把“果柄弹性”当成第一性问题并用第二条臂去压住，是采摘类里少见的从力学机理出发的机构设计；代价是双臂让载荷、碰撞风险与控制维度同时翻倍，工程上是否划算取决于单果价值")

put("06-02",
    cat="Physical-interaction", sub="Harvesting (tree shaking)",
    mech="全驱动空中平台＋机械臂末端与树干交互，通过“平移推拉（力）”或“旋转（力矩）”两种策略向树木注入受控振动，用于摇落果实/花",
    contact="直接接触——末端顶推或扭转树干，把振动能量传入柔性树体",
    payload="机械臂＋末端接触件；平台需具备全驱动能力以施加可控力/力矩",
    kinema="两种交互策略对应不同运动模式：平移（力激励）与旋转（力矩激励）；交互点在树干上的位置决定哪种策略更优",
    control="将两种交互策略与树木的 Rayleigh-Ritz 模型耦合，建立振动过程的闭环动力学，据平台质量与惯量判定哪种策略能获得更大振幅或频率",
    exp="理论推导＋自制竹树实验＋全驱动空中平台验证",
    limit="结论依赖平台质量/惯量特性与单一交互点；竹树为简化模型，真实果树的分枝结构与果实脱落力学未覆盖",
    ev_loc="p1 Abstract",
    ev_quote="“this decision depends only on the platform's physical characteristics, such as mass and inertia”（p1）",
    mine="把“摇树”从经验动作变成可判据的设计问题——选推力还是扭矩，取决于平台惯量，这个结论很硬；但真机上果实脱落阈值与枝条非线性都还没进模型")

put("06-03",
    cat="Physical-interaction", sub="Harvesting",
    mech="四旋翼＋绞盘（winch）＋悬挂式机械臂＋精密锯：无人机飞到目标枝条上方，靠绞盘下放悬挂臂，摄像头视频回传引导锯切，切断海枣果穗枝",
    contact="直接接触——锯片切入并切断枝条",
    payload="绞盘＋悬挂机械臂＋精密锯＋摄像图传；悬挂方式使机械臂与机体柔性连接",
    kinema="绞盘升降（垂直投放）＋机械臂定位＋锯切动作；悬挂带来摆动，属欠驱动/摆动抑制问题",
    control="手机 App 远程遥控＋实时视频反馈，人工在环；无自主闭环",
    exp="受控环境（非田间）测试系统可行性；未见大规模枣园作业数据",
    limit="原文承认仅在受控环境验证；悬挂摆动、风扰与枝条反作用力对定位精度的影响未量化；依赖人工遥控",
    ev_loc="p1 Abstract",
    ev_quote="“the proposed system integrates a quadrotor equipped with a winch and a suspended robotic arm with a precision saw... Extensive testing in a controlled environment demonstrates the system's potential”（p1）",
    mine="用绞盘把“接触”这件事从机体解耦出去，思路务实——锯切反力不直接冲击飞控；但悬挂摆角没有闭环，实际切割时锯片位置漂移是最大隐患")

json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(data))
