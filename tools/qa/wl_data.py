"""Wordloom 資料解析（唯讀）。QA 系統的所有程式都透過這裡讀資料，不寫回任何網站檔案。

用法：from wl_data import load_all; D = load_all()
"""
import re, json, os
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
LEVELS = ['1', '2', '3', '4', '5', '6', 'P']
POS_OK = {'n', 'v', 'adj', 'adv', 'prep', 'conj', 'pron', 'aux', 'art', 'interj', 'num'}
REL_TYPES = {'衍生字', '複合字', '同義字', '反義字', '易混淆字', '片語', '相關字'}   # 複合字：2026-12-17 政策 P1
REL_RE = re.compile(r'^([^()]+)\(([^,()]+),(.*)\)$')


def path(*p):
    return os.path.join(ROOT, *p)


def load_raw():
    s = open(path('index.html'), encoding='utf-8').read()
    raw = re.search(r'RAW = "(.*?)";', s, re.S).group(1)
    raw = json.loads('"' + raw + '"')
    rows = []
    for i, l in enumerate(raw.strip().split('\n')):
        parts = l.split('|')
        rows.append({'idx': i, 'w': parts[0], 'l': parts[1] if len(parts) > 1 else '',
                     'mark': parts[2] if len(parts) > 2 else ''})
    return rows


def parse_entry(block, file_lv, lineno):
    lines = [x.rstrip() for x in block.split('\n') if x.strip()]
    e = {'file': f'L{file_lv}.txt', 'line': lineno, 'raw_head': lines[0], 'w': None, 'l': None,
         'senses': [], 'ex': [], 'rel_raw': None, 'rel': [], 'root_raw': None, 'root': None,
         'unknown': [], 'block': block}
    m = re.match(r'^(.+?) \| (?:L(\d)|(P))$', lines[0])
    if m:
        e['w'] = m.group(1)
        e['l'] = m.group(2) or 'P'
    for x in lines[1:]:
        if x.startswith('例:'):
            parts = x[2:].split(' | ')
            e['ex'].append({'raw': x, 'en': parts[0].strip(), 'zh': parts[1].strip() if len(parts) > 1 else None,
                            'nparts': len(parts)})
        elif x.startswith('相關:'):
            e['rel_raw'] = x
            for it in x[3:].split(' / '):
                it = it.strip()
                mm = REL_RE.match(it)
                if mm:
                    e['rel'].append({'w': mm.group(1).strip(), 'type': mm.group(2).strip(), 'zh': mm.group(3).strip(), 'raw': it})
                else:
                    e['rel'].append({'w': None, 'type': None, 'zh': None, 'raw': it})
        elif x.startswith('字根:'):
            e['root_raw'] = x
            parts = [y.strip() for y in x[3:].split('|')]
            e['root'] = parts
        elif re.match(r'^[a-z]+\.', x):
            pos_part = x.split(' ', 1)[0]
            rest = x.split(' ', 1)[1] if ' ' in x else ''
            meaning, _, usage = rest.partition(' | ') if ' | ' in rest else (rest.rstrip(' |'), '', '')
            e['senses'].append({'raw': x, 'pos': pos_part, 'zh': meaning.strip(), 'usage': usage.strip(),
                                'has_bar': '|' in x})
        else:
            e['unknown'].append(x)
    return e


def load_entries():
    out = []
    for lv in LEVELS:
        txt = open(path(f'L{lv}.txt'), encoding='utf-8').read()
        # 計算每個區塊起始行號
        pos = 0
        for b in re.split(r'\n\s*\n', txt.strip('\n')):
            i = txt.find(b, pos)
            lineno = txt.count('\n', 0, i) + 1
            pos = i + len(b)
            if b.strip():
                out.append(parse_entry(b, lv, lineno))
    return out


def load_extra():
    d = {}
    for l in open(path('extra.txt'), encoding='utf-8'):
        if l.startswith('#') or not l.strip():
            continue
        k, _, v = l.rstrip('\n').partition('\t')
        d.setdefault(k, []).append(v)
    return d


def load_exams():
    return json.load(open(path('exams.json'), encoding='utf-8'))


def variants(h):
    """'achieve(ment)' -> achieve, achievement；'bicycle/bike' -> 兩者。"""
    vs = set()
    for part in h.split('/'):
        part = part.strip()
        m = re.match(r'^(.*?)\((.*?)\)(.*)$', part)
        if m:
            vs |= {m.group(1) + m.group(3), m.group(1) + m.group(2) + m.group(3)}
        else:
            vs.add(part)
    return {v.strip() for v in vs if v.strip()}


def load_all():
    return {'raw': load_raw(), 'entries': load_entries(), 'extra': load_extra(), 'exams': load_exams()}


def load_embedded():
    """index.html 內寫死的資料：首頁示範卡 DEMO 與聯想積木範例 BKEX。"""
    s = open(path('index.html'), encoding='utf-8').read()
    demo = json.loads(re.search(r'const DEMO = (\{.*?\});[^\n]*\n', s, re.S).group(1))
    return {'demo': demo, 'bkex_src': re.search(r'const BKEX = \[(.*?)\n\];', s, re.S).group(1)}
