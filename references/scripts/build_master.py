# -*- coding: utf-8 -*-
"""
构建 references/ 主表。

数据来源（仓库内相对路径）：
  文献/参考文献/references_1.1-1.4.bib        → 在库文献（1.1–1.4）
  文献/参考文献/references_pool.bib            → 备选池
  文献/参考文献/参考文献清单_1.1-1.3.md        → 章节归属、索引、支撑分句
  论文/正文/十五周汇报/*/Chapter{3,4,5}_*.md   → 章节引用清单 / Used-for
  文献/整理与核查/作业型飞行机器人_文献专利汇总表.xlsx → 候选池

输出：
  references/master.csv         唯一真源
  references/master.xlsx        自动生成（供 Excel 阅读）
  references/candidates.csv     候选池（148 条）
  references/bib/references_master.bib  合并后的统一 BibTeX
"""
import os, re, csv, json, glob, unicodedata

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
REF = os.path.join(ROOT, 'references')

FIELDS = [
    'citekey', 'first_author', 'year', 'title', 'journal', 'vol_issue_pages',
    'doi', 'index_status', 'index_evidence', 'citation_ok',
    'chapters', 'claim_supported', 'evidence_location', 'data_points',
    'status', 'notes',
]


def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    return re.sub(r'[^a-z0-9]', '', s)


# ---------------------------------------------------------------- bib 解析
def parse_bib(path):
    """返回 [(key, raw_block, fields_dict)]，保留原始文本以便原样输出。"""
    text = open(path, encoding='utf-8').read()
    out = []
    for m in re.finditer(r'@(\w+)\{([^,]+),(.*?)\n\}', text, re.S):
        typ, key, body = m.group(1), m.group(2).strip(), m.group(3)
        f = {}
        for fm in re.finditer(r'(\w+)\s*=\s*\{(.*?)\}\s*,?\s*(?:\n|$)', body, re.S):
            f[fm.group(1).lower()] = re.sub(r'\s+', ' ', fm.group(2)).strip()
        out.append((key, m.group(0), f))
    return out


def first_surname(author_field):
    if not author_field:
        return ''
    first = author_field.split(' and ')[0]
    return first.split(',')[0].strip()


# ---------------------------------------------------------------- 清单解析
def parse_checklist(path):
    """→ {norm_surname+year: {'sections':[…], 'index':…, 'support':…}}"""
    text = open(path, encoding='utf-8').read()
    cur = None
    info = {}
    for line in text.splitlines():
        h = re.match(r'^###\s*(\d\.\d)', line)
        if h:
            cur = h.group(1).strip()
            continue
        if not cur or not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 5 or not re.match(r'^\d+$', cells[0]):
            continue
        cite = re.sub(r'[\*＊]', '', cells[1]).strip()
        m = re.match(r'^(.*?)[,，]\s*(\d{4})', cite)
        if not m:
            continue
        author = re.sub(r'\s+et al\.?$', '', m.group(1)).strip()
        author = author.split('&')[0].strip()
        year = m.group(2)
        idx = cells[4] if len(cells) > 4 else ''
        support = cells[5] if len(cells) > 5 else ''
        k = norm(author) + year
        d = info.setdefault(k, {'sections': [], 'index': '', 'support': ''})
        if cur not in d['sections']:
            d['sections'].append(cur)
        if idx and not d['index']:
            d['index'] = idx
        if support and not d['support']:
            d['support'] = support
    return info


# ---------------------------------------------------------------- 章节清单解析
CH_FILES = [
    ('3', '论文/正文/十五周汇报/陈炯扬_提交/陈炯扬_提交/Chapter3_References_and_Claims.md'),
    ('4', '论文/正文/十五周汇报/罗权/AM-022R1F_提交/Chapter4_References_and_Claims.md'),
    ('5', '论文/正文/十五周汇报/罗权/AM-022R1F_提交/Chapter5_Control_Research_Gaps.md'),
]


def parse_chapter_refs():
    """→ (refs, used_for)
    refs: {key: {title, journal, vol_issue_pages, doi, chapter:set}}
    used_for: {key: text}
    """
    refs, used_for = {}, {}
    for ch, rel in CH_FILES:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print('WARN 缺少章节文件:', rel)
            continue
        text = open(p, encoding='utf-8').read()

        # 1) 参考文献条目：  - Author, A., & Author, B. (2024). Title. *Journal, 12*(3), 45. https://doi.org/...
        for line in text.splitlines():
            m = re.match(r'^(?:-\s|\d+\.\s)([A-Z][^()]{2,200}?)\((\d{4})([a-z]?)\)\.\s*(.+)$', line.strip())
            if not m:
                continue
            authors, year, suffix, rest = m.groups()
            surname = authors.split(',')[0].strip()
            key = norm(surname) + year
            title = rest.split('*')[0].strip().rstrip('.')
            jm = re.search(r'\*([^*]+)\*', rest)
            journal = jm.group(1).strip() if jm else ''
            vm = re.search(r'\*\s*([\d]+)\s*(?:\(([^)]+)\))?\s*,?\s*([^*.]+)?', rest)
            vip = ''
            if jm:
                tail = rest[jm.end():]
                vip = tail.lstrip(' ,.').split('https')[0].strip().rstrip('.')
            doi = ''
            dm = re.search(r'(10\.\d{4,9}/[^\s,;)]+)', rest)
            if dm:
                doi = dm.group(1).rstrip('.')
            d = refs.setdefault(key, {'title': '', 'journal': '', 'vol_issue_pages': '',
                                      'doi': '', 'chapters': set(),
                                      'surname': surname, 'authors': authors})
            d['title'] = d['title'] or title
            d['journal'] = d['journal'] or journal
            d['vol_issue_pages'] = d['vol_issue_pages'] or vip
            d['doi'] = d['doi'] or doi
            d['chapters'].add(ch)

        # 2) Used-for / Claim 表：  | Liu et al. 2024 | ... |
        for line in text.splitlines():
            if not line.startswith('|'):
                continue
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if len(cells) < 2:
                continue
            m = re.match(r'^([A-Z][A-Za-z\-]*(?:\s+[A-Z][a-z]+)?)(?:\s*(?:et al\.?|&|and)\s*[^,]*)?[,，]?\s*(\d{4})', cells[0])
            if not m:
                continue
            key = norm(m.group(1)) + m.group(2)
            txt = cells[1]
            if len(txt) > 8 and 'Used' not in cells[0]:
                used_for.setdefault(key, txt)
    return refs, used_for


# ---------------------------------------------------------------- 人工核验覆盖
# 依据 文献/整理与核查/引用资格核查_1至4句_2026-12-05.md 与 定稿前核查
OVERRIDES = {
    'molina2017': dict(
        index_status='非 SCI / 非 EI / 非 Scopus',
        index_evidence='证书检索：Scopus、EI 均无该刊记录；仅 PubMed/PMC (PMID 29170729) 与 DOAJ',
        citation_ok='不合规（已剔除）',
        status='已剔除',
        notes='Robotics and Biomimetics 2018-12-31 停刊；场景为电力线树枝修剪，非农业。'
              '已核对 Full_Manuscript_合稿.docx：正文不再出现 Molina，1.x 清单与章节清单为历史记录'),
    'bingham2026': dict(
        index_status='ESCI（非 SCIE）',
        index_evidence='AgriEngineering 2624-7402：JCR IF 3.1 / Q2；2026-11 才进 Ei Compendex',
        citation_ok='暂缓（ESCI 不算 SCI/EI）'),
    'li2026': dict(
        index_status='SCIE',
        index_evidence='IJABE 1934-6344：2013 年起入 WoS 核心库；IF 3.1；Q2 农业工程 7/22',
        citation_ok='合规'),
    'park2024': dict(
        index_status='SCIE + Ei Compendex + Scopus',
        index_evidence='Aerospace 2226-4310：IF 2.5；JCR Q2；中科院工程技术 3 区',
        citation_ok='合规（需限定验证性质）'),
    'taseer2024': dict(
        index_status='SCIE + EI',
        index_evidence='Comput. Electron. Agric. 0168-1699：IF 10.3；中科院农林 1 区 TOP',
        citation_ok='合规'),
    'kumar2024': dict(
        index_status='SCIE + EI',
        index_evidence='IEEE RA-L：SCIE + EI',
        citation_ok='合规'),
    'bonyankhamseh2018': dict(
        index_status='SCIE',
        index_evidence='Robotics and Autonomous Systems：SCIE',
        citation_ok='合规'),
}


def idx_short(raw):
    if not raw:
        return ''
    r = raw.replace('／', '/').upper()
    if 'SCIE' in r and 'EI' in r:
        return 'SCIE + EI'
    if 'SCIE' in r:
        return 'SCIE'
    if 'ESCI' in r:
        return 'ESCI'
    if 'EI' in r:
        return 'EI'
    return raw


def main():
    bib_lib = parse_bib(os.path.join(ROOT, '文献/参考文献/references_1.1-1.4.bib'))
    bib_pool = parse_bib(os.path.join(ROOT, '文献/参考文献/references_pool.bib'))
    chk = parse_checklist(os.path.join(ROOT, '文献/参考文献/参考文献清单_1.1-1.3.md'))
    ch_refs, used_for = parse_chapter_refs()

    rows, bib_blocks = {}, []
    for key, raw, f in bib_lib + bib_pool:
        status = '在库' if (key, raw, f) in bib_lib else '备选池'
        surname = first_surname(f.get('author'))
        year = f.get('year', '')
        vip = ''
        if f.get('volume'):
            vip = f['volume']
            if f.get('number'):
                vip += '(%s)' % f['number']
            if f.get('pages'):
                vip += ': %s' % f['pages'].replace('--', '–')
        elif f.get('pages'):
            vip = f['pages']
        k2 = norm(surname) + str(year)
        info = chk.get(k2) or chk.get(norm(key.replace(year, '')) + str(year)) or {}
        parts = [p.strip() for p in f.get('author', '').split(' and ')]
        rows[key] = {
            'citekey': key,
            'first_author': surname + (' et al.' if len(parts) > 2 else ''),
            'year': str(year),
            'title': f.get('title', '').replace('{', '').replace('}', ''),
            'journal': f.get('journal', ''),
            'vol_issue_pages': vip,
            'doi': f.get('doi', ''),
            'index_status': idx_short(info.get('index', '')),
            'index_evidence': '参考文献清单 1.1–1.3（Crossref 2026-12-01 核验）' if info.get('index') else '',
            'citation_ok': '合规' if info.get('index') else '',
            'chapters': ';'.join(info.get('sections', [])),
            'claim_supported': info.get('support', ''),
            'evidence_location': '',
            'data_points': '',
            'status': status,
            'notes': '',
        }
        bib_blocks.append((key, raw))

    # 章节参考文献：并入或标记为章节独有
    for key, d in ch_refs.items():
        if key in rows:
            r = rows[key]
            chs = [c for c in r['chapters'].split(';') if c]
            for c in sorted(d['chapters']):
                if c not in chs:
                    chs.append(c)
            r['chapters'] = ';'.join(sorted(chs))
            r['doi'] = r['doi'] or d['doi']
            r['vol_issue_pages'] = r['vol_issue_pages'] or d['vol_issue_pages']
        else:
            rows[key] = {
                'citekey': key,
                'first_author': d.get('surname', '') + (' et al.' if d.get('authors', '').count(',') > 2 else ''),
                'year': re.search(r'\d{4}', key).group(0) if re.search(r'\d{4}', key) else '',
                'title': d['title'],
                'journal': d['journal'],
                'vol_issue_pages': d['vol_issue_pages'],
                'doi': d['doi'],
                'index_status': '',
                'index_evidence': '',
                'citation_ok': '待核',
                'chapters': ';'.join(sorted(d['chapters'])),
                'claim_supported': used_for.get(key, ''),
                'evidence_location': '',
                'data_points': '',
                'status': '章节独有（未入 bib）',
                'notes': '仅出现在章节引用清单，需补入统一 bib 并核收录'
                         + ('' if d['doi'] else '；DOI 待补'),
            }

    for key, ov in OVERRIDES.items():
        r = rows.setdefault(key, {f: '' for f in FIELDS} | {'citekey': key, 'status': '章节独有（未入 bib）'})
        r.update({k: v for k, v in ov.items()})

    for key, txt in used_for.items():
        if key in rows and txt and not rows[key]['claim_supported']:
            rows[key]['claim_supported'] = txt

    # 输出
    os.makedirs(REF, exist_ok=True)
    ordered = sorted(rows.values(), key=lambda r: (r['status'] != '在库', r.get('year') or '', r['citekey']))
    csv_path = os.path.join(REF, 'master.csv')
    with open(csv_path, 'w', encoding='utf-8', newline='') as fp:
        w = csv.DictWriter(fp, fieldnames=FIELDS)
        w.writeheader()
        for r in ordered:
            w.writerow({k: r.get(k, '') for k in FIELDS})
    print('master.csv: %d 条' % len(ordered))

    # 统一 bib：原始块 + 章节独有条目
    bib_out = [os.path.join(REF, 'bib')]
    os.makedirs(bib_out[0], exist_ok=True)
    seen, buf = set(), []
    for key, raw in bib_blocks:
        if key in seen:
            continue
        seen.add(key)
        buf.append(raw)
    for r in ordered:
        if r['citekey'] in seen:
            continue
        seen.add(r['citekey'])
        buf.append('@article{%s,\n  author  = {%s},\n  title   = {%s},\n  journal = {%s},\n'
                   '  volume  = {%s},\n  year    = {%s},\n  doi     = {%s},\n  note    = {待补齐卷期页}'
                   % (r['citekey'], r['first_author'], r['title'], r['journal'],
                      r['vol_issue_pages'], r['year'], r['doi']))
    header = ('% ============================================================\n'
              '% references_master.bib — 全稿统一参考文献库（自动合并）\n'
              '% 由 references/scripts/build_master.py 生成，请勿手改；\n'
              '% 修改请在 master.csv 中维护，或改源 bib 后重跑脚本。\n'
              '% ============================================================\n\n')
    with open(os.path.join(bib_out[0], 'references_master.bib'), 'w', encoding='utf-8') as fp:
        fp.write(header + '\n\n'.join(buf) + '\n')
    print('bib: %d 条' % len(seen))

    # 候选池（汇总表）
    cand = os.path.join(REF, 'candidates.csv')
    try:
        import openpyxl
        wb = openpyxl.load_workbook(os.path.join(
            ROOT, '文献/整理与核查/作业型飞行机器人_文献专利汇总表.xlsx'), read_only=True, data_only=True)
        ws = wb['02 汇总总表']
        rows_c = list(ws.iter_rows(values_only=True))
        hdr_i = next(i for i, r in enumerate(rows_c) if r and r[0] == '编号')
        hdr = [str(c or '') for c in rows_c[hdr_i]]
        keep = {'编号': 'id', '一级分类': 'category', '分组': 'group', '类型': 'type', '作业形态': 'mode',
                '标题': 'title', '作者 / 发明人': 'authors', '年份 / 申请日': 'year',
                '期刊卷期 / 申请号': 'venue', 'DOI / 公布号': 'doi', '核心问题': 'problem',
                '技术方法 / 技术方案': 'method', '主要贡献 / 创新点': 'contribution',
                '不足 / 局限': 'limitation', '参考价值': 'relevance', '来源人': 'source'}
        out = []
        for r in rows_c[hdr_i + 1:]:
            if not r or not r[0]:
                continue
            d = {}
            for i, h in enumerate(hdr):
                if h in keep and i < len(r):
                    d[keep[h]] = str(r[i]).strip() if r[i] is not None else ''
            if d.get('id'):
                out.append(d)
        cols = list(keep.values())
        with open(cand, 'w', encoding='utf-8', newline='') as fp:
            w = csv.DictWriter(fp, fieldnames=cols)
            w.writeheader()
            for d in out:
                w.writerow({k: d.get(k, '') for k in cols})
        wb.close()
        print('candidates.csv: %d 条' % len(out))
    except Exception as e:
        print('WARN 候选池生成失败:', e)

    # xlsx
    try:
        import openpyxl
        from openpyxl.styles import Font, Alignment, PatternFill
        from openpyxl.utils import get_column_letter
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = '文献主表'
        ws.append(FIELDS)
        for r in ordered:
            ws.append([r.get(k, '') for k in FIELDS])
        widths = [18, 20, 7, 55, 26, 14, 30, 14, 40, 16, 10, 40, 24, 24, 14, 30]
        for i, wd in enumerate(widths, 1):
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
        ws2.append(['citekey', 'status', 'citation_ok', 'chapters', '说明'])
        for r in ordered:
            if r['status'] != '在库' or r['citation_ok'] in ('', '待核') or not r['data_points']:
                ws2.append([r['citekey'], r['status'], r['citation_ok'], r['chapters'],
                            r['notes'] or ('未填原文数据' if not r['data_points'] else '')])
        for i, wd in enumerate([18, 22, 18, 12, 60], 1):
            ws2.column_dimensions[get_column_letter(i)].width = wd
        wb.save(os.path.join(REF, 'master.xlsx'))
        print('master.xlsx 已生成')
    except Exception as e:
        print('WARN xlsx 生成失败:', e)


if __name__ == '__main__':
    main()
