# uav-review

作业型无人机 / 农业作业无人机综述项目的资料仓库，按 **文献 / 图表 / 论文** 三部分组织。

## 目录结构

```
参考文献库/  → references/   全稿统一文献主表（master.csv 唯一真源、统一 bib、一致性校验）
文献/
├── 检索记录/        数据库检索原始结果、检索策略与引用包
├── 参考文献/        BibTeX 库、编号化参考文献清单
├── 主题支撑/        各章节主题的支撑文献清单与分类说明
└── 整理与核查/      汇总表、对比矩阵、精读报告、引用资格与 DOI 核查记录

图表/
├── Fig 1 发展与分类框架    png / svg（v1、v2）
├── Table R16 综述对比矩阵  xlsx / png / svg / pdf
└── build_*.py              图表生成脚本（可复现）

论文/
└── 正文/            Abstract、Introduction、Full Manuscript 各版本稿件
```

## 说明

- **不含 PDF 原文**。参考文献 PDF 体积过大（约 1.8 GB）且涉版权，仅保留清单、BibTeX 与核查记录，原文按 DOI 自行检索。
- 图表统一同时提供 `svg`（矢量，投稿用）与 `png`（预览用）；`build_*.py` 为生成脚本，改数据后可重跑。
- 稿件版本命名规则：`*.bak*.docx` 为历史备份，仓库只收录可交付版本。

## 更新流程

```bash
git add -A
git commit -m "update: <说明>"
git push
```
