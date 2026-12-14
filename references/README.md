# references — 全稿统一文献库

解决两个问题：**各章节引用同一篇文献时数据打架**、**老师指出的"核心文献不一致"**。
所有章节的引用都从这里取，`master.csv` 是唯一真源。

## 结构

```
references/
├── master.csv        唯一真源（UTF-8，逗号分隔，可直接 diff）
├── master.xlsx       自动生成：文献主表 + 待补与不一致
├── candidates.csv    候选池（汇总表 148 条文献/专利，尚未进入正文）
├── bib/
│   └── references_master.bib   合并后的统一 BibTeX（自动生成）
└── scripts/
    ├── build_master.py         bib/清单/章节清单 → master.csv、master.xlsx、bib
    └── check_consistency.py    一致性校验，提交前必跑
```

> 生成文件（`master.csv`、`master.xlsx`、`references_master.bib`）不要手改：
> 改源数据后重跑 `python references/scripts/build_master.py`。

## 字段

| 字段 | 含义 | 填写规则 |
|---|---|---|
| `citekey` | 唯一主键 | 首作者姓 + 年份，纯小写 ASCII，如 `liu2025`；同作者同年用 `liu2025a`/`liu2025b` |
| `first_author` | 首作者 | `Liu et al.` / `Kumar & Behera` |
| `year` | 出版年 | 4 位 |
| `title` | 标题 | 原题，句首大写 |
| `journal` | 期刊 | 全称或 ISO 缩写，全稿统一 |
| `vol_issue_pages` | 卷(期): 页/文章号 | `227: 109630`、`15(16): 1782` |
| `doi` | DOI | 不带 `https://doi.org/`，空着等于待补 |
| `index_status` | 收录情况 | `SCIE` / `SCIE + EI` / `EI` / `ESCI` / `非 SCI-EI`；**必须能说出依据** |
| `index_evidence` | 收录依据 | 期刊 ISSN + 分区/IF + 核验来源与日期，例：`0168-1699；IF 10.3；中科院农林 1 区；LetPub 2026-12-05` |
| `citation_ok` | 引用资格 | `合规` / `合规（需限定验证性质）` / `暂缓` / `不合规` / `待核` |
| `chapters` | 对应章节 | 分号分隔：`1.1;1.3;3;4`；章节指 `1.1`–`1.4`、`3`、`4`、`5` |
| `claim_supported` | 支撑的论点 | 一句话，写"用来证明什么"，不是摘要 |
| `evidence_location` | 证据位置 | `原文 p.5 表 2`、`Fig. 3b`、`§2.2.4`；供复核直接翻页 |
| `data_points` | 原文数据 | 关键数值 + 测试条件，例：`59.26%/32 s → 75%/18 s；<30 N 夹持；遥控操作` |
| `status` | 库内状态 | `在库` / `备选池` / `章节独有（未入 bib）` / `已剔除` |
| `notes` | 备注 | 争议、替换关系、限制条件 |

## 当前状态（自动生成，跑 check 更新）

- 主表 **89 条**：在库 61、章节独有 22、备选池 6
- 硬错误 1 项：`bingham2026` 为 ESCI（不算 SCI/EI）但正文第 3、4 章仍在引用
- 待补：6 条缺 DOI、20 条缺收录状态、22 条章节独有未入统一 bib、原文数据待摘录

## 工作流

**新增一篇文献**
1. 先在 `master.csv` 末尾加一行（或改源 bib 后重跑脚本）
2. 填 `doi` → `index_status` + `index_evidence`（去 WoS Master Journal List / LetPub / 期刊官网核实，写清日期）
3. 填 `chapters`、`claim_supported`、`evidence_location`、`data_points`
4. 跑 `python references/scripts/build_master.py` 重新生成 xlsx 与 bib
5. 跑 `python references/scripts/check_consistency.py`，硬错误必须为 0

**改稿引用文献时**
- 只引用 `citation_ok` 为 `合规` 的条目；`暂缓`/`不合规` 的出现在章节里会被脚本报错
- 同一篇文献在 3 个章节里出现的数值必须来自 `data_points` 同一处，不要各章各抄一遍

**提交前**
```bash
python references/scripts/build_master.py && python references/scripts/check_consistency.py
```

## 收录判定口径

- **SCI/SCIE**：以 WoS 核心库为准；ESCI **不算**（如 `bingham2026`）
- **EI**：Ei Compendex；期刊"进入 EI 的年份"必须早于文献出版年
- **预警名单**：中科院《国际期刊预警名单》内不引用
- **停刊刊源**：历史收录无效（如 `molina2017`，Robotics and Biomimetics 2018-12 停刊）
- 判定结论写进 `citation_ok`，依据写进 `index_evidence`，两者都要能复查
