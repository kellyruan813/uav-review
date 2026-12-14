# -*- coding: utf-8 -*-
import json, os
P = os.path.join(r"D:\study\无人机\农业作业类型文献_2026-11-30", "_cand", "fields.json")
data = json.load(open(P, encoding="utf-8"))


def put(code, **kw):
    data.setdefault(code, {}).update(kw)


put("02-01",
    cat="Material-delivery", sub="Seeding",
    mech="离心式水稻直播装置：种箱→供种单元→凹型多孔离心撒种盘（双圆弧推种叶片）→播种电机驱动抛撒，整体挂于无人机机腹（Fig.1 标注 Drone / Seed box / Seed supply device / Centrifugal seeding disc）",
    contact="种子在供种与推种环节与机具机械接触，但与作物/土壤无接触——属空中撒布式物料投送，落种后靠重力入土",
    payload="种箱＋供种装置＋离心撒种盘＋播种电机＋控制系统；撒种盘为凹型多孔盘配双圆弧叶片（Fig.2：挡板、电机座、撒种盘、播种电机）",
    kinema="单个旋转自由度：撒种盘转速决定种子离心加速与横向分布；结构参数为盘倾角 29.0°、叶片圆弧角 110°、叶片数 6",
    control="供种与撒种盘由协调控制系统＋电机转速调节播量，属开环播量匹配，无空间闭环",
    exp="EDEM 离散元仿真（单因素＋响应面寻优）＋样机台架试验；仿真横向 CV 18.22%，台架最小 CV 16.34%、平均 19.36%、总排种 CV 0.276%，亩播量 1.831 kg",
    limit="原文未设专门局限段；验证止于台架（拆下撒种盘单独测供种稳定性），未见田间作业数据，也未考虑旋翼风场对撒布的影响",
    ev_loc="p3 §2.1 总体结构与关键部件；p18 台架结果与 Table 6",
    ev_quote="“a centrifugal drone rice direct seeding device was developed with a concave perforated disc and double-arc seed-pushing blades to regulate seed motion and improve lateral distribution uniformity”（p1）；“the average lateral variation coefficient is 19.364%, which is much lower than the 45% technical requirement”（p18）",
    mine="把 DEM 用到撒种盘几何优化上是这篇的核心贡献，凹盘＋双圆弧叶片确实压低了横向 CV；但只做台架，旋翼下洗流对轻质稻种的横向扰动完全没验证，田间可用性仍待补")

put("02-02",
    cat="Material-delivery", sub="Seeding",
    mech="微型气力集中式排种系统：把地面播种机的气力集中排种器小型化，重设供种部件以解决小型化后回气严重与供种困难；种箱→排种器（齿轮盘）→气流输种→多口撒布，挂于多旋翼植保无人机",
    contact="种子在排种器内与齿轮盘、气流机械/气力接触；与作物无接触，属空中气力输送撒播",
    payload="种箱＋微型气力排种器（齿轮盘、供种部件）＋风机（工作气压 2450 Pa）＋输种管路；七个排种口",
    kinema="齿轮盘转动（最优 45 r/min）＋气流输送；无多自由度机构",
    control="以齿轮盘转速与气流压力的参数匹配控制总排种量与各口一致性，属开环参数寻优",
    exp="三组试验：正交试验优化供种参数（种层厚 45 mm、转速 45 r/min、气压 2450 Pa）＋静态台架＋田间试验；最大总排种效率 537.17 g/min，总排种量稳定性 CV 2.37%，口间一致性 CV 4.89%",
    limit="原文把田间试验作为可行性验证，未系统讨论风场、飞行速度对撒布均匀性的影响；参数寻优限于室内台架条件",
    ev_loc="p1 Abstract；结果见正交试验与台架/田间试验章节",
    ev_quote="“the proposed seed meter was a miniaturized version derived from the traditional air-feeding seed meter on ground planters... to overcome problems of serious air backflow to the seed box and difficult seed feeding after miniaturization”（p1）",
    mine="真正解决了“地面排种器搬上天”的两个工程痛点（回气、供种），七口一致性 CV 4.89% 在同类里算好；但气力输送对风机功率与能耗的代价没有交代")

put("02-03",
    cat="Material-delivery", sub="Seeding",
    mech="用商用 UAAS（T30）直接撒播油菜种子，通过改变飞行高度（FH）与飞行速度（FS）共 9 组参数组合，考察有效播幅（EBSW）与播量密度（BSD）",
    contact="种子自由落体撒布，与机具为料箱/出口接触，与作物无接触",
    payload="UAAS T30 料箱与撒播出口（商用整机，未改型）",
    kinema="无作业机构自由度；由飞行高度与速度决定撒布空间分布",
    control="不涉及闭环控制，属作业参数组合试验",
    exp="田间撒播试验 9 组参数；EBSW 最大 5.30 m（FH 2.0 m、FS 4.0 m/s）、最小 3.20 m（FH 4.0 m、FS 6.0 m/s）；BSD 最大 140.12 seeds/m²、最小 40.17 seeds/m²；33 天后观测出苗",
    limit="指出 UAAS 撒播与地面机播差异显著、播幅与密度对参数高度敏感（极差达 2.10 m / 近 100 seeds·m⁻²），参数不当即难以满足农艺要求",
    ev_loc="p10 §4 Conclusion and Discussion；Fig.9 出苗",
    ev_quote="“The maximum EBSW was 5.30 m when the FH was 2.0 m and the FS was 4.0 m/s, while the minimum was only 3.20 m when the FH was 4.0 m and the FS was 6.0 m/s”（p10）",
    mine="不造新机构、只标定商用机撒播参数，工程上最容易被推广；但结论是“参数极敏感”，说明商用撒播器本身缺乏针对油菜小粒种的计量能力，后续应回到排种器改型")

json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(data))
