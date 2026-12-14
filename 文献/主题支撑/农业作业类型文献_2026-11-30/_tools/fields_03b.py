# -*- coding: utf-8 -*-
import json, os
P = os.path.join(r"D:\study\无人机\农业作业类型文献_2026-11-30", "_cand", "fields.json")
data = json.load(open(P, encoding="utf-8"))


def put(code, **kw):
    data.setdefault(code, {}).update(kw)


put("03-03",
    cat="Material-delivery", sub="Fertilization",
    mech="不设计新机构，而是建“作业参数→颗粒沉积分布”的预测模型：EDEM 仿真＋数据叠加法生成样本，遗传算法优化的广义回归神经网络（GA-GRNN）拟合，为变量施肥决策提供依据",
    contact="颗粒与撒肥盘机械接触后抛出；与作物无接触",
    payload="沿用既有离心撒肥装置（论文重点在沉积预测模型，未改型）",
    kinema="无作业机构自由度；输入为作业参数（如盘速、高度），输出为沉积分布",
    control="不涉及控制器；GA-GRNN 作为决策/预测层，供变量施肥模型调用",
    exp="EDEM 离散元仿真＋数据叠加＋台架验证；决定系数 R²=0.839，沉积曲线正态分布、横向误差约 3%",
    limit="验证限于台架；模型输入未纳入旋翼风场与颗粒粒径分布差异，多因素外推能力未验证",
    ev_loc="p1 Abstract",
    ev_quote="“a generalized regression neural network (GRNN) based on a genetic algorithm (GA) was used to establish the prediction model of particle deposition, which was validated by bench test”（p1）",
    mine="把“仿真数据叠加”当作样本扩容手段是巧劲，GA-GRNN 在 0.839 的 R² 上已可用于处方决策；但它预测的是静态沉积形状，飞行中的动态叠加仍需航线规划配合")

put("03-04",
    cat="Material-delivery", sub="Fertilization",
    mech="DJI T40 离心撒肥盘：先测排肥速率与控制参数的线性关系（R²>0.94），再用正交设计＋DEM 仿真＋田间试验考察飞行高度与盘速对单程/重叠作业撒布均匀性与有效幅宽的影响",
    contact="颗粒与撒肥盘机械接触后离心抛出；与作物无接触",
    payload="T40 料箱＋离心撒肥盘（盘速 1200 rpm 为最优）",
    kinema="两个可调量：撒肥盘转速 n 与飞行高度 H（最优 7 m）；单程沉积呈“M 形”双峰，不同粒径呈径向分布",
    control="无闭环控制；属作业参数优化与航线重叠规划",
    exp="正交设计＋DEM 仿真＋田间试验；最优 H=7 m、n=1200 rpm，有效幅宽 10 m、CV 13.79%",
    limit="明确指出：颗粒粒径一致性决定分布稳定性，飞行高度是关键质量因素，粒径差异是不稳定主因；沉积形态随高度与盘速非线性变化",
    ev_loc="p1 Abstract；p3 研究目标",
    ev_quote="“Particle size consistency is critical for distribution stability, with flight height being the key quality determinant and particle size variation the primary source of instability”（p1）",
    mine="“M 形双峰＋粒径径向分层”是对离心撒肥机理最直观的描述，解释了为什么单程 CV 降不下去、必须靠重叠；对航线重叠率设计有直接指导价值")

json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(data))
