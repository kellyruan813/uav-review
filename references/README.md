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

> 三者关系：`master.csv` 是**唯一真源，手改安全**；`master.xlsx`、`references_master.bib`
> 由它生成，别手改；`master.rebuilt.csv` 是从源 bib/清单重建的对照文件，用来发现"源数据落后于主表"。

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

## 怎么改（三条路，任选）

**① 网页直接改单行（最快，适合改错别字/补 DOI）**
`github.com/kellyruan813/uav-review/blob/main/references/master.csv` → 铅笔图标 → 改 → Commit。
改完 xlsx/bib 不会自动更新，谁方便谁跑一次脚本。

**② 本地改（推荐，改多行）**
用 Excel 或 VSCode 打开 `references/master.csv` 直接编辑（注意保持 UTF-8、逗号分隔、
每行字段数与表头一致），然后：
```bash
cd D:/study/无人机
python references/scripts/build_master.py     # 刷新 xlsx + bib
python references/scripts/check_consistency.py
git add -A && git commit -m "refs: 更新 xxx" && git push
```
批量改字段可以用脚本：
```python
import csv
rows = list(csv.DictReader(open('references/master.csv', encoding='utf-8')))
for r in rows:
    if r['citekey'] == 'bingham2026':
        r['citation_ok'] = '合规（ESCI 已确认计入）'
with open('references/master.csv', 'w', encoding='utf-8', newline='') as fp:
    w = csv.DictWriter(fp, fieldnames=rows[0].keys())
    w.writeheader(); w.writerows(rows)
```

**③ 腾讯文档协作填（多人并行）**
导出 CSV → 覆盖 `references/master.csv` → 跑同样两条脚本 → push。
注意：导出后**列名不能改**，`citekey` 只能新增不能改名。

### 脚本的三种用法

| 命令 | 作用 |
|---|---|
| `build_master.py` | 从源 bib/清单重建到 `master.rebuilt.csv`（对照用），并刷新 xlsx + bib。**不动 master.csv** |
| `build_master.py --diff` | 只打印"主表 vs 重建"差哪些 citekey |
| `build_master.py --force` | 用重建结果**覆盖** master.csv。改了 `references_1.1-1.4.bib` / 清单 / 章节清单后才用，会丢掉手改内容 |

`candidates.csv` 是一次性导入的候选池（汇总表 148 条），脚本不再重建，手改即可。

## 收录判定口径

- **SCI/SCIE**：以 WoS 核心库为准；ESCI **不算**（如 `bingham2026`）
- **EI**：Ei Compendex；期刊"进入 EI 的年份"必须早于文献出版年
- **预警名单**：中科院《国际期刊预警名单》内不引用
- **停刊刊源**：历史收录无效（如 `molina2017`，Robotics and Biomimetics 2018-12 停刊）
- 判定结论写进 `citation_ok`，依据写进 `index_evidence`，两者都要能复查
