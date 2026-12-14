# -*- coding: utf-8 -*-
import json, os
P = os.path.join(r"D:\study\无人机\农业作业类型文献_2026-11-30", "_cand", "fields.json")
data = json.load(open(P, encoding="utf-8"))


def put(code, **kw):
    data.setdefault(code, {}).update(kw)


NOPDF = "无（无全文，仅题录/摘要级，未通读原文）"

put("04-01",
    cat="Pollination", sub="Non-contact delivery (targeted pollen injection)",
    mech="专用机器人授粉载荷：在火炬松种子园中定位套袋雌球花（paper exclusion bags），向袋内注入已知来源花粉，实现控制授粉；属首例面向控制杂交的机载授粉载荷",
    contact="非接触式投送——花粉以注入方式送入隔离纸袋，不直接接触花器；载荷与纸袋之间可能存在操作接触（摘要未明确）",
    payload="授粉载荷（花粉容器＋注入机构）＋与 UAS 集成的概念架构；实验室验证注入量是否充足",
    kinema="需要对准纸袋开口的位姿，具体自由度与工作空间摘要未给出",
    control="摘要未说明控制方法",
    exp="实验室实验验证花粉注入充足性；未做田间/种子园试验（摘要层面）",
    limit="处于概念架构与实验室验证阶段；种子园内纸袋定位、风扰下的注入可靠性未验证",
    ev_loc="无全文，仅摘要（Applied Engineering in Agriculture 2024）",
    ev_quote="“First-of-its-kind payload engineered for performing controlled pollinations in Loblolly pine orchards... Payload performance verified in laboratory experiments to ensure sufficient pollen injection”（摘要）",
    mine="思路与所有大田喷粉不同：不是撒粉而是“定点往袋里注粉”，精度要求高一个量级；但只到实验室，纸袋这种柔性目标的自主任定位是最大未解难题")

put("04-03",
    cat="Pollination", sub="Non-contact delivery",
    mech=NOPDF, contact=NOPDF, payload=NOPDF, kinema=NOPDF, control=NOPDF, exp=NOPDF,
    limit=NOPDF,
    ev_loc=NOPDF, ev_quote=NOPDF,
    mine="仅题录可见：核桃树气力式授粉系统的设计与分析（Biosystems Engineering 2023）。Elsevier 闭源且无 OA 版本，Crossref/OpenAlex 均未提供摘要，故不作内容判断")

put("04-04",
    cat="Pollination", sub="Non-contact delivery (liquid spray)",
    mech="平台搭载式机器人（drone）＋水悬浮花粉喷施：把花粉悬浮于水中经喷施系统喷出，替代传统人工授粉",
    contact="非接触——花粉随水雾沉降到花序",
    payload="无人机平台＋花粉悬浮液喷施系统（具体结构摘要未展开）",
    kinema="摘要未给出",
    control="摘要未给出",
    exp="海枣三品种（Barhi、Lulu、Khesab）田间对比：传统手授粉（HP）、喷施授粉（HS）、无人机授粉（DS）；指标为坐果率 FS%、授粉效率 PE、坐果保持、总产与果实品质",
    limit="摘要未列局限；以“减少花粉用量与人工成本”为目标",
    ev_loc="无全文，仅摘要（HortScience 2022）",
    ev_quote="“pollinated using traditional hand pollination (HP), spray pollination (HS), and drone pollination (DS)”（摘要）",
    mine="三处理对照（手授/喷施/无人机）设计干净，是授粉类里少见的含产量与品质指标的试验；但全文被 Cloudflare 拦下未获取，喷施系统细节无法核实")

put("04-06",
    cat="Pollination", sub="None（综述，具体分类待全文核实）",
    mech=NOPDF, contact=NOPDF, payload=NOPDF, kinema=NOPDF, control=NOPDF, exp=NOPDF,
    limit=NOPDF,
    ev_loc=NOPDF, ev_quote=NOPDF,
    mine="仅题录可见：自主花卉授粉技术的综述（COMPAG 2025）。Elsevier 闭源，Crossref/OpenAlex 均无摘要，故不填内容，避免臆测")

json.dump(data, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", len(data))
