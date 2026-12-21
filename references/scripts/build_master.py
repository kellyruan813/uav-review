# -*- coding: utf-8 -*-
"""references/ 构建脚本。

职责划分（重要）：
  master.csv          = 唯一真源，人工维护，**不会被本脚本自动覆盖**
  master.rebuilt.csv  = 从源数据（bib + 清单 + 章节清单）重建的版本，用于对比
  master.xlsx         = 由 master.csv 生成，供 Excel 阅读
  bib/references_master.bib = 由 master.csv 生成

用法：
  python references/scripts/build_master.py            # 重建对照 + 刷新 xlsx/bib
  python references/scripts/build_master.py --force    # 用重建结果覆盖 master.csv
  python references/scripts/build_master.py --diff     # 只打印两版差异
"""
import os, re, csv, sys, argparse, unicodedata

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
REF = os.path.join(ROOT, 'references')
MASTER = os.path.join(REF, 'master.csv')
REBUILT = os.path.join(REF, 'master.rebuilt.csv')

FIELDS = [
    'citekey', 'first_author', 'year', 'title', 'journal', 'vol_issue_pages',
    'doi', 'index_status', 'index_evidence', 'citation_ok',
    'chapters', 'claim_supported', 'evidence_location', 'data_points',
    'status', 'notes',
]

CH_FILES = [
    ('3', '论文/正文/十五周汇报/陈炯扬_提交/陈炯扬_提交/Chapter3_References_and_Claims.md'),
    ('4', '论文/正文/十五周汇报/罗权/AM-022R1F_提交/Chapter4_References_and_Claims.md'),
    ('5', '论文/正文/十五周汇报/罗权/AM-022R1F_提交/Chapter5_Control_Research_Gaps.md'),
]

# 依据 文献/整理与核查/引用资格核查_1至4句_2026-12-05.md 等记录，人工核定的结论
OVERRIDES = {
    'molina2017': dict(
        index_status='非 SCI / 非 EI / 非 Scopus',
        index_evidence='Scopus、EI 均无该刊记录；仅 PubMed/PMC (PMID 29170729) 与 DOAJ；Robotics and Biomimetics 2018-12-31 停刊',
        citation_ok='不合规（已剔除）',
        status='已剔除',
        chapters='',
        claim_supported='',
        notes=('场景为电力线树枝修剪，非农业；2026-12-21 全稿清理：第 2 章（图 2(e) 图源、§2.2 等 11 处）、'
               '第 3 章（§3.1–3.3、表 2/3/5/6/7 及表注）、第 4 章（图 5 题注、§4.3 等）、第 5 章（§5.3 等）'
               '及参考文献条目均已删除，chapters 置空；图 2(e) 改用 Li, L. et al. (2026) IJABE Fig. 1，'
               '复合交互案例改用 Omar and Mukras (2024)；清理后全稿复核 0 处 Molina。'
               'AM-023R3：同团队会议版 AIM 2017 (10.1109/AIM.2017.8014169)、RCAR 2017 (10.1109/RCAR.2017.8311847)、'
               'ICMRE 2017 (10.1145/3068796.3068802) 为同一研究的不同发表版本，不重复计为独立实验；团队确认前不恢复引用资格'),
    ),
    'bingham2026': dict(
        index_status='ESCI（非 SCIE）',
        index_evidence='AgriEngineering 2624-7402；JCR IF 3.1 / Q2；2026-11 才进 Ei Compendex，本文 2026-06 出版',
        citation_ok='暂缓（ESCI 不算 SCI/EI）'),
    'li2026': dict(
        index_status='SCIE',
        index_evidence='IJABE 1934-6344；2013 年起入 WoS 核心库；IF 3.1；JCR Q2 农业工程 7/22',
        citation_ok='合规'),
    'park2024': dict(
        index_status='SCIE + Ei Compendex + Scopus',
        index_evidence='Aerospace 2226-4310；IF 2.5；JCR Q2；中科院工程技术 3 区',
        citation_ok='合规（需限定验证性质）'),
    'taseer2024': dict(
        index_status='SCIE + EI',
        index_evidence='Comput. Electron. Agric. 0168-1699；IF 10.3；中科院农林 1 区 TOP',
        citation_ok='合规'),
    'kumar2024': dict(index_status='SCIE + EI', index_evidence='IEEE RA-L；SCIE + EI', citation_ok='合规'),
    'bonyankhamseh2018': dict(
        index_status='SCIE', index_evidence='Robotics and Autonomous Systems；SCIE', citation_ok='合规'),
}


def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r'[^a-z0-9]', '', s)


def parse_bib(path):
    text = open(path, encoding='utf-8').read()
    out = []
    for m in re.finditer(r'@(\w+)\{([^,]+),(.*?)\n\}', text, re.S):
        key, body = m.group(2).strip(), m.group(3)
        f = {}
        for fm in re.finditer(r'(\w+)\s*=\s*\{(.*?)\}\s*,?\s*(?:\n|$)', body, re.S):
            f[fm.group(1).lower()] = re.sub(r'\s+', ' ', fm.group(2)).strip()
        out.append((key, f))
    return out


def first_surname(a):
    return (a or '').split(' and ')[0].split(',')[0].strip()


def parse_checklist(path):
    info, cur = {}, None
    for line in open(path, encoding='utf-8'):
        h = re.match(r'^###\s*(\d\.\d)', line)
        if h:
            cur = h.group(1)
            continue
        if not cur or not line.startswith('|'):
            continue
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if len(c) < 5 or not re.match(r'^\d+$', c[0]):
            continue
        m = re.match(r'^(.*?)[,，]\s*(\d{4})', re.sub(r'[\*＊]', '', c[1]).strip())
        if not m:
            continue
        author = re.sub(r'\s+et al\.?$', '', m.group(1)).strip().split('&')[0].strip()
        d = info.setdefault(norm(author) + m.group(2),
                            {'sections': [], 'index': '', 'support': ''})
        if cur not in d['sections']:
            d['sections'].append(cur)
        if c[4] and not d['index']:
            d['index'] = c[4]
        if len(c) > 5 and c[5] and not d['support']:
            d['support'] = c[5]
    return info


def parse_chapters():
    refs, used_for = {}, {}
    for ch, rel in CH_FILES:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print('WARN 缺少章节文件:', rel)
            continue
        text = open(p, encoding='utf-8').read()
        for line in text.splitlines():
            m = re.match(r'^(?:-\s|\d+\.\s)([A-Z][^()]{2,200}?)\((\d{4})([a-z]?)\)\.\s*(.+)$', line.strip())
            if m:
                authors, year, rest = m.group(1), m.group(2), m.group(4)
                surname = authors.split(',')[0].strip()
                key = norm(surname) + year
                title = rest.split('*')[0].strip().rstrip('.')
                jm = re.search(r'\*([^*]+)\*', rest)
                journal = jm.group(1).strip() if jm else ''
                vip = ''
                if jm:
                    vip = rest[jm.end():].lstrip(' ,.').split('https')[0].strip().rstrip('.')
                dm = re.search(r'(10\.\d{4,9}/[^\s,;)]+)', rest)
                d = refs.setdefault(key, {'title': '', 'journal': '', 'vol_issue_pages': '',
                                          'doi': '', 'chapters': set(), 'surname': surname,
                                          'authors': authors})
                d['title'] = d['title'] or title
                d['journal'] = d['journal'] or journal
                d['vol_issue_pages'] = d['vol_issue_pages'] or vip
                d['doi'] = d['doi'] or (dm.group(1).rstrip('.') if dm else '')
                d['chapters'].add(ch)
            elif line.startswith('|'):
                c = [x.strip() for x in line.strip().strip('|').split('|')]
                if len(c) < 2 or 'Used' in c[0]:
                    continue
                mm = re.match(r'^([A-Z][A-Za-z\-]*(?:\s+[A-Z][a-z]+)?)(?:\s*(?:et al\.?|&|and)\s*[^,]*)?[,，]?\s*(\d{4})', c[0])
                if mm and len(c[1]) > 8:
                    used_for.setdefault(norm(mm.group(1)) + mm.group(2), c[1])
    return refs, used_for


def idx_short(raw):
    r = (raw or '').replace('／', '/').upper()
    if 'SCIE' in r and 'EI' in r:
        return 'SCIE + EI'
    for t in ('SCIE', 'ESCI', 'EI'):
        if t in r:
            return t
    return raw or ''


def build_rows():
    lib = parse_bib(os.path.join(ROOT, '文献/参考文献/references_1.1-1.4.bib'))
    pool = parse_bib(os.path.join(ROOT, '文献/参考文献/references_pool.bib'))
    chk = parse_checklist(os.path.join(ROOT, '文献/参考文献/参考文献清单_1.1-1.3.md'))
    ch_refs, used_for = parse_chapters()

    rows = {}
    for key, f, st in [(k, f, '在库') for k, f in lib] + [(k, f, '备选池') for k, f in pool]:
        surname, year = first_surname(f.get('author')), str(f.get('year', ''))
        vip = ''
        if f.get('volume'):
            vip = f['volume'] + ('(%s)' % f['number'] if f.get('number') else '')
            vip += (': %s' % f['pages'].replace('--', '–')) if f.get('pages') else ''
        elif f.get('pages'):
            vip = f['pages']
        info = chk.get(norm(surname) + year, {})
        rows[key] = {
            'citekey': key,
            'first_author': surname + (' et al.' if f.get('author', '').count(' and ') >= 2 else ''),
            'year': year,
            'title': (f.get('title') or '').replace('{', '').replace('}', ''),
            'journal': f.get('journal', ''),
            'vol_issue_pages': vip,
            'doi': f.get('doi', ''),
            'index_status': idx_short(info.get('index')),
            'index_evidence': '参考文献清单 1.1–1.3（Crossref 2026-12-01）' if info.get('index') else '',
            'citation_ok': '合规' if info.get('index') else '',
            'chapters': ';'.join(info.get('sections', [])),
            'claim_supported': info.get('support', ''),
            'evidence_location': '', 'data_points': '',
            'status': st, 'notes': '',
        }

    for key, d in ch_refs.items():
        if key in rows:
            r = rows[key]
            chs = [c for c in r['chapters'].split(';') if c]
            for c in d['chapters']:
                if c not in chs:
                    chs.append(c)
            r['chapters'] = ';'.join(sorted(chs))
            r['doi'] = r['doi'] or d['doi']
            r['vol_issue_pages'] = r['vol_issue_pages'] or d['vol_issue_pages']
        else:
            rows[key] = {
                'citekey': key,
                'first_author': d['surname'] + (' et al.' if d['authors'].count(',') > 2 else ''),
                'year': re.search(r'\d{4}', key).group(0),
                'title': d['title'], 'journal': d['journal'],
                'vol_issue_pages': d['vol_issue_pages'], 'doi': d['doi'],
                'index_status': '', 'index_evidence': '', 'citation_ok': '待核',
                'chapters': ';'.join(sorted(d['chapters'])),
                'claim_supported': used_for.get(key, ''),
                'evidence_location': '', 'data_points': '',
                'status': '章节独有（未入 bib）',
                'notes': '仅出现在章节引用清单，需补入统一 bib 并核收录' + ('' if d['doi'] else '；DOI 待补'),
            }

    for key, ov in OVERRIDES.items():
        if key not in rows:
            rows[key] = {f: '' for f in FIELDS}
            rows[key].update({'citekey': key, 'status': '章节独有（未入 bib）'})
        rows[key].update(ov)

    for key, txt in used_for.items():
        if key in rows and txt and not rows[key]['claim_supported']:
            rows[key]['claim_supported'] = txt

    return sorted(rows.values(), key=lambda r: (r['status'] != '在库', r.get('year') or '', r['citekey']))


def write_csv(path, rows):
    with open(path, 'w', encoding='utf-8', newline='') as fp:
        w = csv.DictWriter(fp, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in FIELDS})


def load_master():
    if not os.path.exists(MASTER):
        return []
    with open(MASTER, encoding='utf-8') as fp:
        return [{k: (r.get(k) or '') for k in FIELDS} for r in csv.DictReader(fp)]


def write_bib(rows):
    out_dir = os.path.join(REF, 'bib')
    os.makedirs(out_dir, exist_ok=True)
    header = ('% ============================================================\n'
              '% references_master.bib — 全稿统一参考文献库\n'
              '% 由 references/scripts/build_master.py 从 master.csv 生成，请勿手改。\n'
              '% ============================================================\n\n')
    body = []
    for r in rows:
        author = r['first_author'].replace(' et al.', ', et al.')
        body.append('@article{%s,\n  author  = {%s},\n  title   = {%s},\n  journal = {%s},\n'
                    '  volume  = {%s},\n  year    = {%s},\n  doi     = {%s}\n}'
                    % (r['citekey'], author, r['title'], r['journal'],
                       r['vol_issue_pages'], r['year'], r['doi']))
    with open(os.path.join(out_dir, 'references_master.bib'), 'w', encoding='utf-8') as fp:
        fp.write(header + '\n\n'.join(body) + '\n')
    print('bib: %d 条' % len(rows))


def write_xlsx(rows):
    try:
        import openpyxl
        from openpyxl.styles import Font, Alignment, PatternFill
        from openpyxl.utils import get_column_letter
    except ImportError:
        print('WARN 未安装 openpyxl，跳过 xlsx')
        return
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = '文献主表'
    ws.append(FIELDS)
    for r in rows:
        ws.append([r.get(k, '') for k in FIELDS])
    for i, wd in enumerate([18, 20, 7, 55, 26, 14, 30, 14, 40, 16, 10, 40, 24, 24, 16, 30], 1):
        ws.column_dimensions[get_column_letter(i)].width = wd
    for c in ws[1]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor='4472C4')
        c.alignment = Alignment(vertical='center', wrap_text=True)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(vertical='top', wrap_text=True)
    ws.freeze_panes = 'C2'
    ws.auto_filter.ref = ws.dimensions

    ws2 = wb.create_sheet('待补与不一致')
    ws2.append(['citekey', 'status', 'citation_ok', 'chapters', '问题'])
    for r in rows:
        probs = []
        if not r['doi']:
            probs.append('缺 DOI')
        if not r['index_status']:
            probs.append('缺收录状态')
        if not r['data_points']:
            probs.append('缺原文数据')
        if r['status'].startswith('章节独有'):
            probs.append('未入统一 bib')
        if r['chapters'] and ('不合规' in r['citation_ok'] or '暂缓' in r['citation_ok']):
            probs.append('判定「%s」但仍在章节 %s 引用' % (r['citation_ok'], r['chapters']))
        if probs:
            ws2.append([r['citekey'], r['status'], r['citation_ok'], r['chapters'], '；'.join(probs)])
    for i, wd in enumerate([18, 22, 22, 12, 55], 1):
        ws2.column_dimensions[get_column_letter(i)].width = wd
    wb.save(os.path.join(REF, 'master.xlsx'))
    print('master.xlsx 已刷新')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--force', action='store_true', help='用重建结果覆盖 master.csv')
    ap.add_argument('--diff', action='store_true', help='只打印差异，不写任何文件')
    a = ap.parse_args()

    new = build_rows()
    old = load_master()
    new_k = {r['citekey'] for r in new}
    old_k = {r['citekey'] for r in old}

    if a.diff:
        print('master.csv %d 条 / 重建 %d 条' % (len(old), len(new)))
        print('仅重建有：', ', '.join(sorted(new_k - old_k)) or '无')
        print('仅主表有：', ', '.join(sorted(old_k - new_k)) or '无')
        return

    write_csv(REBUILT, new)
    print('master.rebuilt.csv: %d 条（对照用，未覆盖主表）' % len(new))
    if a.force:
        write_csv(MASTER, new)
        print('已用重建结果覆盖 master.csv')
    else:
        if old_k - new_k:
            print('注意：主表有 %d 条不在重建结果中 —— %s（不会被删除）'
                  % (len(old_k - new_k), ', '.join(sorted(old_k - new_k))))
        if new_k - old_k:
            print('重建多出 %d 条 —— %s（如需入库请手工合并或 --force）'
                  % (len(new_k - old_k), ', '.join(sorted(new_k - old_k))))

    rows = load_master()
    if not rows:
        print('ERROR master.csv 为空，先运行 --force')
        sys.exit(1)
    write_bib(rows)
    write_xlsx(rows)


if __name__ == '__main__':
    main()
