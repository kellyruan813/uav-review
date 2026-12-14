# -*- coding: utf-8 -*-
"""逐批累积 10 字段精读记录 -> _cand/fields.json"""
import json, os, sys

P = os.path.join(r"D:\study\无人机\农业作业类型文献_2026-11-30", "_cand", "fields.json")
data = json.load(open(P, encoding="utf-8")) if os.path.exists(P) else {}


def put(code, **kw):
    rec = data.get(code, {})
    rec.update(kw)
    data[code] = rec


def save():
    json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("saved", len(data))


# ---------------- 01 植物保护 ----------------
put("01-01",
    cat="Material-delivery", sub="Spraying",
    mech="变量喷施系统：机腹横挂喷杆（多喷头、喷头间距可调）＋隔膜泵＋多传感器；按处方值与实时飞行/环境参数由 BP 神经网络预测沉积量，再 PWM 调节流量实现按需变量施药",
    contact="无直接机械接触。药液经喷头雾化后自上方沉降、附着于作物叶面，属非接触式物料投送",
    payload="铝合金型材机架的四/六/八旋翼平台；搭载药液箱、横挂喷杆、隔膜泵及温湿度/风速/飞行参数传感器；喷头下压安装",
    kinema="作业机构无自由度需求；关键是保持作业高度、飞行速度与喷头间距等参数稳定，使雾滴沉积分布可控",
    control="BP 神经网络（20 隐层神经元）预测沉积量 + 流量闭环（PWM 调节）；解决按处方值变量施药、沉积量匹配处方的问题",
    exp="风洞实验室采集样本数据（4/6/8 旋翼）训练模型 + 户外多航线（F1–F6）沉积试验；训练方差 0.003，预测与实测沉积量误差 <20%",
    limit="无（原文未设局限性讨论）；结论只给出误差与均匀性指标，未讨论飘移、冠层穿透与不同作物适用性",
    ev_loc="p1 Abstract；p20 §5 Conclusions",
    ev_quote="“the flow rate of the spray system is regulated according to the predicted deposition amount”（p1）；“The error between the predicted droplet deposition and actual droplet deposition is less than 20%”（p20）",
    mine="典型“感知—决策—执行”变量喷施闭环，但被控量是流量而非雾滴空间分布；验证止于沉积量误差，缺冠层内部穿透与飘移抑制的定量结果，工程上更像参数标定而非闭环作业控制")

put("01-02",
    cat="Material-delivery", sub="Spraying",
    mech="沿用 DJI MG-1S 多旋翼既有喷施系统，仅更换 4 种不同孔径的 TEEJET 喷头（T1–T4）改变雾滴粒径；喷头装于机腹喷杆，等流量条件下对比不同粒径的沉积与飘移",
    contact="无直接机械接触，雾滴沉降附着；论文关注的是雾滴与冠层/气流的物理过程而非机械接触",
    payload="MG-1S 平台 + 4 种孔径 TEEJET 喷头 + 药箱；喷头位于机腹下方，喷幅由喷头布置决定",
    kinema="无作业机构自由度；要求飞行高度与速度稳定以固定喷幅和沉积距离",
    control="不涉及闭环控制——喷施量恒定，仅把雾滴粒径作为自变量做对比试验",
    exp="水稻冠层田间试验，4 个粒径处理；指标为沉积量与累积飘移率（T1 73.87%、T2 50.26%、T3 35.91%、T4 23.06%）",
    limit="无专门局限性段落；结论给的是作业建议（避免 Dv0.5<160 μm、下风向设 ≥10 m 缓冲带）",
    ev_loc="p3 §1（试验设计）；p12 结果与 Fig.10、Fig.11",
    ev_quote="“an aerial spraying test with the same spraying rate and different sized droplets in rice canopy was carried out by using multi-rotor UAV (MG-1S, DJI) and four TEEJET nozzles with different orifice sizes”（p3）；“The cumulative drift rate of droplets of T1 (73.87%) was significantly higher than that of T2 (50.26%), T3 (35.91%), and T4 (23.06%)”（p12）",
    mine="用“换喷头”这一最轻的机械改动建立粒径—飘移定量关系，结论可直接转成作业参数规范；但喷头是静态更换，没有动态调节，也没覆盖不同冠层结构")

save()
