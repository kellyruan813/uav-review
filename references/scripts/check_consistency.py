# -*- coding: utf-8 -*-
"""校验 references/master.csv 的一致性，输出问题清单。

用法： python references/scripts/check_consistency.py
退出码：0 = 无硬错误；1 = 有硬错误（重复 DOI / citekey 不合规 / 合规性冲突）
"""
import os, re, csv, sys
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
MASTER = os.path.join(ROOT, 'references', 'master.csv')

rows = list(csv.DictReader(open(MASTER, encoding='utf-8')))
keys = {r['citekey'] for r in rows}
err, warn = [], []


def key_ok(r):
    """citekey = 首作者姓 + 年份（纯 ASCII 小写），如 liu2025、zhang2021"""
    return re.fullmatch(r'[a-z]+\d{4}[a-z]?', r['citekey'] or '') is not None


# 1. 重复 DOI
by_doi = defaultdict(list)
for r in rows:
    if r['doi']:
        by_doi[r['doi'].lower().strip()].append(r['citekey'])
for doi, ks in by_doi.items():
    if len(ks) > 1:
        err.append('重复 DOI %s：%s（同一文献应只有一个 citekey）' % (doi, ', '.join(ks)))

# 2. 重复 (首作者, 年) —— 需 a/b 后缀区分
by_ay = defaultdict(list)
for r in rows:
    m = re.sub(r'\s*et al\.', '', r['first_author']).strip()
    by_ay[(m.lower(), r['year'])].append(r['citekey'])
for (a, y), ks in by_ay.items():
    if len(ks) > 1:
        warn.append('同年同作者多条（%s %s）：%s —— 若为不同文献请加 a/b 后缀' % (a, y, ', '.join(ks)))

# 3. citekey 命名
for r in rows:
    if not key_ok(r):
        err.append('citekey 不合命名规则：%s' % r['citekey'])

# 4. 收录合规性冲突：判定不合规/暂缓 却仍写在章节里
for r in rows:
    ok = r['citation_ok'] or ''
    if '已剔除' in (r['status'] or ''):
        continue
    if r['chapters'] and ('不合规' in ok or '暂缓' in ok or '剔除' in ok):
        err.append('%s 判定为「%s」但仍在章节 %s 中被引用' % (r['citekey'], ok, r['chapters']))

# 5. 待办类
no_doi = [r['citekey'] for r in rows if not r['doi']]
no_idx = [r['citekey'] for r in rows if not r['index_status']]
no_ev = [r['citekey'] for r in rows if not r['data_points']]
ch_only = [r['citekey'] for r in rows if r['status'].startswith('章节独有')]
if no_doi:
    warn.append('缺 DOI（%d）：%s' % (len(no_doi), ', '.join(no_doi)))
if no_idx:
    warn.append('缺收录状态（%d）：%s' % (len(no_idx), ', '.join(no_idx)))
if ch_only:
    warn.append('章节独有、未入统一 bib（%d）：%s' % (len(ch_only), ', '.join(ch_only)))
if no_ev:
    warn.append('未填原文数据 data_points（%d 条）—— 需从原文页码/图表摘录关键数值' % len(no_ev))

# 6. 与统一 bib 对齐
bib_path = os.path.join(ROOT, 'references', 'bib', 'references_master.bib')
if os.path.exists(bib_path):
    bib_keys = set(re.findall(r'@\w+\{([^,]+),', open(bib_path, encoding='utf-8').read()))
    missing = bib_keys - keys
    extra = keys - bib_keys
    if missing:
        err.append('bib 有而 master 无：%s（重跑 build_master.py）' % ', '.join(sorted(missing)))
    if extra:
        err.append('master 有而 bib 无：%s（重跑 build_master.py）' % ', '.join(sorted(extra)))

print('== 主表 %d 条 ==' % len(rows))
print('硬错误 %d 项：' % len(err))
for e in err:
    print('  [ERR]', e)
print('待办/提示 %d 项：' % len(warn))
for w in warn:
    print('  [WARN]', w)
sys.exit(1 if err else 0)
