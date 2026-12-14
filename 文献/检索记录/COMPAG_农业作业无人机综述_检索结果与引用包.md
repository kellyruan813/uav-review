# COMPAG 农业作业型无人机综述：3 篇主推文献 + 综述框架 + 引用代码

> 检索/核验日期：2026-11-29。COMPAG = Elsevier *Computers and Electronics in Agriculture*（中科院农林科学一区 TOP，2025 IF 约 8.9）。
> 说明：以下 3 篇均为期刊正式综述/综述性论文，主题落在“会下田干活的无人机”（喷洒、施药、作物保护），不是只做航拍遥感的监测型无人机。

---

## 一、直接给结论：先看这 3 篇

| 优先级 | 论文题目（中译） | 第一作者 / 机构 | 期刊·年份·卷页 | 引用量¹ | 核心创新点 | DOI / 全文 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| ★★★ 作业控制 | Advancements in variable rate spraying for precise spray requirements in precision agriculture using Unmanned aerial spraying Systems: A review（精准农业中无人空中喷洒系统变量施药研究进展） | Abbas Taseer / 韩国江原大学农业与生命科学学院、智慧农业跨学科项目（通讯：Xiongzhe Han） | COMPAG 2024, 219: 108841 | **116**（Crossref 93；2024/13、2025/64、2026/39，FWCI 3.28，前 10%） | 系统梳理 UASS 变量施药（VRS）；多光谱/高光谱传感器如何优化处方与流量；归纳法规与技术挑战，指向 AI 流量优化 | [10.1016/j.compag.2024.108841](https://doi.org/10.1016/j.compag.2024.108841)；**作者接受稿 PDF 可免费下载**：https://www.sciencedirect.com/science/article/am/pii/S0168169924002321 |
| ★★★ 作物场景 | The application of UAV technology in maize crop protection strategies: A review（无人机技术在玉米作物保护策略中的应用综述） | Yongwei Yan / 吉林大学生物与农业工程学院、仿生工程教育部重点实验室（通讯：Jiyu Sun） | COMPAG 2025, 237: 110679 | **22**（2025/8、2026/14；OpenAlex 年份同领域 98.97 百分位） | 按玉米生育期梳理保护策略；汇总 UAV 在养分/健康/病害/杂草/估产中的作业优势；提出仿生扑翼飞行器等新形态方向 | [10.1016/j.compag.2025.110679](https://doi.org/10.1016/j.compag.2025.110679)；**闭源**，仅 DOI 落地页 |
| ★★★ 最新机理 | Wake-mediated spray transport and canopy delivery in agricultural UAV spraying: A mechanistic review（农业无人机喷洒中尾流介导的药液输送与冠层递送：机理综述） | Haochen Zhu / 吉林大学仿生工程教育部重点实验室（通讯：Jiyu Sun） | COMPAG 2026, 254: 112513 | **0**（2026-10 新上线，尚在引用积累期） | 把喷洒重新定义为“旋翼尾流—雾滴—冠层”耦合输运；论证峰值下洗流速与标称粒径不足以作为可迁移指标；提出“源—尾流—冠层兼容性”与证据覆盖框架 | [10.1016/j.compag.2026.112513](https://doi.org/10.1016/j.compag.2026.112513)；**闭源**，仅 DOI 落地页 |

¹ 引用量为 OpenAlex 2026-11-29 快照；Crossref 同日数值略低（93 / 17 / 0），差异源于索引口径。三篇在 OpenAlex 均标记 `is_retracted=false`，未检出撤稿或勘误关联。

**可选第 4 篇（领域地基，非作业核心）**：Rejeb A, Abdollahi A, Rejeb K, Treiblmaier H. *Drones in agriculture: A review and bibliometric analysis*. COMPAG 2022, 198: 107017. DOI [10.1016/j.compag.2022.107017](https://doi.org/10.1016/j.compag.2022.107017)。OpenAlex 引用 **919**（Crossref 693，前 1%）；**CC BY 4.0 全文直链**：https://www.sciencedirect.com/science/article/pii/S0168169922003349/pdf 。适合用来写“研究版图与术语边界”，但主体是文献计量与遥感主题，喷洒作业内容少。

---

## 二、三句话精华（按你写综述时可直接落笔的口径）

1. **Taseer 2024**：①针对农药过量施用造成的生态损害，梳理了无人空中喷洒系统（UASS）变量施药（VRS）的技术现状；②分析多光谱、高光谱等传感器在优化 UASS-VRS 任务中的作用；③总结从技术细节到法规监管的挑战，并把传感器技术与 AI 驱动流量优化列为未来突破口。*（依据：官方题名/摘要记录，仅摘要级）*
2. **Yan 2025**：①按玉米不同生育阶段梳理作物保护策略；②论证 UAV 在玉米养分评估、健康监测、病害检测、杂草防除和产量估计中的显著优势；③识别仿生技术在玉米植保中的应用空档并提出未来思路。*（依据：谷歌学术收录摘要，仅摘要级）*
3. **Zhu 2026**：①把无人机喷洒重构为旋翼尾流—雾滴—冠层耦合的输运链条；②证明峰值下洗速度与标称雾滴粒径不是充分描述量，必须考虑源状态、气流历史与冠层拦截/保留；③提出“源—尾流—冠层兼容性”作为可迁移设计原则，并用证据覆盖框架区分机理论断与观测阶段。*（依据：期刊中文二次摘录的亮点与章节摘要，仅摘要级；亮点写 148 项研究、引言写 156 项，引用数字请以原文为准）*

---

## 三、《学术研究前沿与文献图谱研判卡》

- **成熟度评级**：整体【稳步演进期】；“作业喷洒 + 尾流机理”分支【初兴爆发期】——2026 年仍在出现重新定义问题框架的机理综述。
- **核心基石文献**：①Rejeb 2022（领域版图，919 引）；②Xue Lan Sun 等 2016 *Develop an unmanned aerial vehicle based automatic aerial spraying system*（COMPAG，DOI 10.1016/j.compag.2016.07.022，Crossref 172 引，早期作业系统实证）；③Taseer 2024（变量施药控制体系化）。
- **近 12 个月 SOTA 对比**：Yan 2025（作物场景化+仿生形态）→ Zhu 2026（机理链与可迁移设计原则）→ 中国农科院 2026 可解释 AI 飘移决策研究论文（COMPAG，DOI 10.1016/j.compag.2026.112541，**研究论文非综述**，用作前沿佐证）。共同趋势：从“参数经验关联”转向“物理状态可迁移 + AI 决策可解释”。
- **开题创新点 3 个**：
  1. 把 Zhu 2026 的“源—尾流—冠层兼容性”从概念变成可测量指标体系，跨机型/冠层做可比性验证；
  2. 结合 Yan 2025 的仿生扑翼方向与 Zhu 2026 的下洗扰动结论，做低下洗、低飘移的授粉/喷洒新构型；
  3. 把 Taseer 2024 的 VRS 闭环与可解释 AI 飘移风险模型拼接，补“预测—决策—作业—实测”闭环验证这一空档。
- **合规提示**：期刊为 Elsevier 正规刊，非掠夺性期刊；4 篇均未检出撤稿。仅 Taseer 有作者接受稿、Rejeb 为 CC BY 4.0 可合法免费下载；Yan 与 Zhu 为闭源，请走机构订阅或向通讯作者索取，勿用非正规镜像。

---

## 四、综述框架（按本次检索归堆结果长出，可直接开写）

1. **一、领域全景与术语边界：农业无人机 ≠ 作业型无人机** —— 用 Rejeb 2022 划出遥感/监测与作业载荷的边界，避免把监测证据当作业证据。
2. **二、作业层核心：变量施药系统（UASS-VRS）** —— 用 Taseer 2024 搭“感知—决策—执行—法规”四段式。
3. **三、场景层落地：玉米植保中的监测与喷洒一体化** —— 用 Yan 2025 建立“生育期 × 作业任务”二维组织方式。
4. **四、机理层解释：尾流—雾滴—冠层耦合** —— 用 Zhu 2026 解释经验参数不可迁移的原因，收束到问题与展望。

**必须补过渡句的位置**：①→②（从版图转向“谁真正在田间执行动作”）；②→③（控制策略必须绑定作物生育期与冠层）；③→④（从“能做什么”转到“为什么同参数效果不同”）。

---

## 五、标准化参考文献导入代码包

### BibTeX（Overleaf / LaTeX）

```bibtex
@article{Taseer2024VariableSpraying,
  title   = {Advancements in variable rate spraying for precise spray requirements in precision agriculture using Unmanned aerial spraying Systems: A review},
  author  = {Taseer, Abbas and Han, Xiongzhe},
  journal = {Computers and Electronics in Agriculture},
  volume  = {219},
  pages   = {108841},
  year    = {2024},
  doi     = {10.1016/j.compag.2024.108841}
}

@article{Yan2025MaizeUAV,
  title   = {The application of UAV technology in maize crop protection strategies: A review},
  author  = {Yan, Yongwei and Song, Fa and Sun, Jiyu},
  journal = {Computers and Electronics in Agriculture},
  volume  = {237},
  pages   = {110679},
  year    = {2025},
  doi     = {10.1016/j.compag.2025.110679}
}

@article{Zhu2026WakeMediated,
  title   = {Wake-mediated spray transport and canopy delivery in agricultural UAV spraying: A mechanistic review},
  author  = {Zhu, Haochen and Zhang, Wantong and Sun, Jiyu},
  journal = {Computers and Electronics in Agriculture},
  volume  = {254},
  pages   = {112513},
  year    = {2026},
  doi     = {10.1016/j.compag.2026.112513}
}

@article{Rejeb2022Bibliometric,
  title   = {Drones in agriculture: A review and bibliometric analysis},
  author  = {Rejeb, Abderahman and Abdollahi, Alireza and Rejeb, Karim and Treiblmaier, Horst},
  journal = {Computers and Electronics in Agriculture},
  volume  = {198},
  pages   = {107017},
  year    = {2022},
  doi     = {10.1016/j.compag.2022.107017}
}
```

### GB/T 7714-2015（Word 中文论文）

```text
[1] TASEER A, HAN X. Advancements in variable rate spraying for precise spray requirements in precision agriculture using Unmanned aerial spraying Systems: A review[J]. Computers and Electronics in Agriculture, 2024, 219: 108841. DOI:10.1016/j.compag.2024.108841.

[2] YAN Y, SONG F, SUN J. The application of UAV technology in maize crop protection strategies: A review[J]. Computers and Electronics in Agriculture, 2025, 237: 110679. DOI:10.1016/j.compag.2025.110679.

[3] ZHU H, ZHANG W, SUN J. Wake-mediated spray transport and canopy delivery in agricultural UAV spraying: A mechanistic review[J]. Computers and Electronics in Agriculture, 2026, 254: 112513. DOI:10.1016/j.compag.2026.112513.

[4] REJEB A, ABDOLLAHI A, REJEB K, et al. Drones in agriculture: A review and bibliometric analysis[J]. Computers and Electronics in Agriculture, 2022, 198: 107017. DOI:10.1016/j.compag.2022.107017.
```

---

## 六、覆盖说明与门禁留痕

- **检索渠道**：Europe PMC（技能自带脚本，宽口径命中 30 条、窄口径命中 33 条，检索时间戳 2026-11-29 13:09）+ Crossref / OpenAlex 按 DOI 逐条核验元数据 + 谷歌学术摘要页补摘要。Semantic Scholar 本轮因 429 限流未取到结果，不写入覆盖声明。
- **读取级别**：本批 3 篇主推均为**仅摘要**级（Rejeb 2022 虽为 CC BY 4.0 有全文入口，本轮也未通读全文）。没有把摘要冒充全文。
- **追问轮次 0**；换词组数 0（只做了宽窄两档基础扫描，未另起换词）。
- **门禁**：`validate_framework.py --outputs framework_outputs.json --results lit_results_gate.json --max-age-days 30` → 首轮 FAIL=0 WARN=1（缺执行结论），回填后复跑 **FAIL=0 WARN=0，退出码 0**。
- **边界**：本交付只覆盖本次检索与 DOI 核验到的条目，不代表该研究方向文献全貌；Europe PMC 本轮未直接命中这 3 篇 COMPAG 文献，这一点如实说明。
