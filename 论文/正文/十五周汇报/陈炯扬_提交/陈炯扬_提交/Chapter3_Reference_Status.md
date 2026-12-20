# Chapter 3 — reference status against `references/master.csv`

Checked against the repo copy of `references/master.csv` (100 rows, 2026-12-20). All 19 references cited in Chapter 3 exist in the master table; this file records their screening status and the two rows that need a master-table edit.

## 1. Status of the 19 references

| citekey | Year | index_status in master | citation_ok in master | Master status | Use in Chapter 3 |
|---|---|---|---|---|---|
| lan2017 | 2017 | SCIE | 合规 | 在库 | 3.1 spraying; Table 3-1 |
| chen2021 | 2021 | field corrupted, reads `1.4-1` | 合规 | 在库 | 3.1 nozzle types; Table 3-1 |
| wang2021 | 2021 | SCIE | 合规 | 在库 | 3.1 downwash; Table 3-3 |
| zahid2021 | 2021 | SCIE | 合规 | 在库 | 3.2 pruning; Table 3-1/3-2 |
| rejeb2022 | 2022 | SCIE | 合规 | 在库 | Introduction context |
| chen2020 | 2020 | empty | 待核 | 章节独有 | 3.1 droplet size; Table 3-1 |
| huang2020 | 2020 | SCIE + Ei Compendex | 合规 | 章节独有 | 3.1 seeding data; Table 3-1 |
| su2022 | 2022 | SCIE | 合规 | 章节独有 | 3.1 fertilization data; Table 3-1 |
| jin2024 | 2024 | empty | 待核 | 章节独有 | 3.1/3.2 pollination; Table 3-1/3-2 |
| liu2024a | 2024 | SCIE + EI | 合规 | 备选池 | Introduction; 3.1; Table 3-1 |
| park2024 | 2024 | SCIE + Ei Compendex + Scopus | 合规（需限定验证性质） | 章节独有 | 3.3 hexacopter; Table 3-2/3-3 |
| chen2025 | 2025 | SCIE + EI | 合规 | 章节独有 | 3.3 longan approach; Table 3-2 |
| liu2025 | 2025 | SCIE | 合规 | 章节独有 | 3.1 LiDAR spraying; Table 3-1 |
| peng2025 | 2025 | empty | 待核 | 章节独有 | 3.3 continuum arm; Table 3-2 |
| zhang2025 | 2025 | empty | 待核 | 章节独有 | 3.3 ground benchmark; Table 3-2; Fig. 3-1c |
| bingham2026 | 2026 | ESCI（非 SCIE） | 暂缓（ESCI 不算 SCI/EI） | 章节独有 | Supplementary background only |
| romanello2026 | 2026 | empty | 待核 | 章节独有 | 3.3 TreeSpider; Table 3-2 |
| yu2026 | 2026 | ESCI（非 SCIE） | 暂缓（ESCI 不算 SCI/EI） | 章节独有 | 3.3 aerial pear; Table 3-2; Fig. 3-1c |
| liu2026 | 2026 | empty | 待核 | 章节独有 | 3.3 bimanual harvesting; Table 3-2 |

## 2. What changed in Chapter 3 because of this check

1. **molina2017 removed.** The master table marks it `不合规（已剔除）` because Robotics and Biomimetics stopped publishing in December 2018 and the article is not indexed in SCI/EI/Scopus. Chapter 3 had it in the reference list although no sentence cited it inline; the entry is deleted, so the chapter now has 19 references and no non-compliant source.
2. **yu2026 and bingham2026 labelled.** Both are ESCI, which the group screening rule does not count as SCI/EI. The Table 3-2 note now states that the pear and cherry entries are used as technical validation references, not as core SCI/EI evidence and not for performance ranking. Bingham is additionally called out in 3.3 as supplementary background and is no longer used in the 3.4 coupling argument.
3. **No new reference was added.** Every value quoted in Chapter 3 traces to a row already present in `master.csv`.

## 3. Two master-table edits for the reference owner

`references/master.csv` is the single source of truth and is edited by its owner; the two changes below should be applied there.

| citekey | Field | Current | Should be | Reason |
|---|---|---|---|---|
| molina2017 | `chapters` | `1.1;1.2;1.3;3;…` | `1.1;1.2;1.3;…` (drop `3`) | Chapter 3 no longer cites it; it is already excluded by the screening rule |
| liu2024a | `chapters` | `1.1;1.3` | `1.1;1.3;3` | Chapter 3 cites this field-robot review in the introduction and 3.1 |
| liu2024a | `status` | `备选池` | `在库` | It is now cited in a chapter body, not held in the candidate pool |

## 4. Data problems found while checking

| citekey | Problem | Suggested action |
|---|---|---|
| chen2021 | `index_status` reads `1.4-1`, which is a chapter label, not an index status | Re-enter as `SCIE` after confirming the journal record |
| chen2020, jin2024, peng2025, zhang2025, romanello2026, liu2026 | `index_status` empty, `citation_ok = 待核` | Fill `index_status` and `index_evidence` before submission. The chapter uses them, so an empty status is a merge-blocking gap |
| yu2026, bingham2026 | `暂缓` but cited in the merged draft | Decide at group level: keep as labelled technical validation references (current Chapter 3 treatment) or drop them from the performance comparison |

## 5. If Yu et al. (2026) is dropped at merge

The aerial side of Table 3-2 and Figure 3-1c would lose its only measured pear data. In that case the aerial block should keep the laboratory bimanual result (liu2026) and the bench-level hexacopter reaction (park2024), and Section 3.5 must state that no field-measured aerial harvesting success rate meets the screening rule. That wording change is not applied now because the group has not yet decided the status of yu2026.
