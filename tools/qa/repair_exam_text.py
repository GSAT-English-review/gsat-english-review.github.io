"""修復 exams.json 中抽字錯亂的句子（2026-12）。只改文字，不碰比對規則；改完要用 exam_index.py 的規則重建 index。

python3 tools/qa/repair_exam_text.py <pdf_dir> <exams.json> <out.json> --report r.json

pdf_dir 需要：{year}.txt（pdftotext -layout）、111.col.txt、113.col.txt（依座標分欄的閱讀順序）。

1. 段落：抽字時左右欄交錯或空格號碼獨占一行造成語序錯亂 → 從原卷取整段原文，用網站同一條切句規則重新切句，
   沿用原本的句子編號，不夠的加在最後，多出的清成空字串（沒有任何字會對到它）。
2. 選項：詞彙題、綜合測驗的選項句整批換成原卷逐題的選項行；換之前確認舊資料裡的每個選項都在新版裡。
3. 其他選項句：(A)(C)(B)(D) 這種只是順序錯的，依字母排序。
4. 圖片標籤（地圖、店名清單）不是句子 → 清空。
"""
import json, re, sys, os

pdf_dir, inp, outp = sys.argv[1], sys.argv[2], sys.argv[3]
rep_path = sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else None
E = json.load(open(inp, encoding='utf-8'))
S, Y, SEC = E['sentences'], E['years'], E['sections']
YI = {y: i for i, y in enumerate(Y)}
SI = {s: i for i, s in enumerate(SEC)}
SPLIT = re.compile(r'(?<=[.?!])\s+(?=["“(]?[A-Z0-9_])')   # 與 exam_index.py 相同（多允許 __ 開頭的空格）
report = {'passages': [], 'options': [], 'reordered': [], 'cleared': []}


def src(y, kind):
    t = open(os.path.join(pdf_dir, f'{y}.{kind}.txt' if kind != 'layout' else f'{y}.txt'), encoding='utf-8').read()
    return t


def flat(text):
    t = re.sub(r'-\n\s*(?=[a-z])', '', text)                  # 斷行連字號
    t = re.sub(r'—\n\s*', '—', t)                              # 破折號後的換行
    t = re.sub(r'\n\s*-\s*\d+\s*-\s*(?=\n)', '\n', t)          # 頁碼 - 9 -
    return re.sub(r'\s+', ' ', t)


def excerpt(text, start, end):
    t = flat(text)
    i = t.index(start)
    j = t.index(end, i) + len(end)
    return t[i:j].strip()


def blanks(t, rng=None, letters=False):
    if letters:
        t = re.sub(r'\(\s*([A-J])\s*\)', r'__\1__', t)
    if rng:
        lo, hi = rng
        t = re.sub(r'(?<![\d.$,/:-])\b(\d{1,2})\b(?![\d%.,:/-]\d|\s*(?:%|percent|years?|minutes?|hours?|days?|tons?)\b)',
                   lambda m: f'__{m.group(1)}__' if lo <= int(m.group(1)) <= hi else m.group(0), t)
    return re.sub(r'\s+([,.;:!?])', r' \1', t)


def replace_ids(ids, sents, y, sec, label):
    sents = [s.strip() for s in sents if s.strip()]
    old = [S[i][2] for i in ids]
    for k, i in enumerate(ids):
        S[i][2] = sents[k] if k < len(sents) else ''
    added = []
    for s in sents[len(ids):]:
        S.append([YI[y], SI[sec], s]); added.append(len(S) - 1)
    report['passages'].append({'label': label, 'year': y, 'section': sec, 'ids': ids, 'appended': added,
                               'old': old, 'new': sents})


# ---------- 1. 段落 ----------
P = [
    # (年, 大題, 來源, 起, 迄, 要替換的句子編號, 空格範圍, 空格是字母)
    (109, '文意選填', 'layout', 'Many babies, for example', 'worth the effort.', list(range(304, 309)), (31, 40), False),
    (111, '文意選填', 'layout', 'These people were not trained', 'severe injuries.', [677], (21, 30), False),
    (111, '混合題', 'col', 'Yusra Mardini is a swimmer', 'Olympic Team in 2021 Tokyo Games.', list(range(779, 800)), None, False),
    (111, '混合題', 'layout', 'With her amazing courage', 'of his coaches.', list(range(800, 804)), None, True),
    (112, '文意選填', 'layout', 'Coconut water, which contains', 'how to drink it.', [873], (21, 30), False),
    (113, '文意選填', 'layout', 'Feeling that he needed a private', 'disconnected phone line.', [1074, 1075], (21, 30), False),
    (113, '混合題', 'col', 'Jackdaws are birds in the crow family', 'ever-changing environment.', list(range(1178, 1189)), None, False),
    (113, '混合題', 'layout', 'Studies show that animals like jackdaws', 'challenging environment.', [1189], (47, 50), False),
    (114, '文意選填', 'layout', 'Located at the heart of Paris', 'for over 800 years.', [1255], (21, 30), False),
    (114, '混合題', 'layout', 'Modern zoos serve the purposes', 'enjoy in the wild.', [1384], (47, 50), False),
    (115, '綜合測驗', 'layout', 'It is customary for big groups', 'of the dim sum experience.', [1438, 1440], (11, 20), False),
]
for y, sec, kind, a, b, ids, rng, letters in P:
    for i in ids:
        assert Y[S[i][0]] == y and SEC[S[i][1]] == sec, (y, sec, i, S[i])
    t = excerpt(src(y, kind), a, b)
    t = blanks(t, rng, letters)
    replace_ids(ids, SPLIT.split(t), y, sec, f'{y} {sec} {a[:30]}…')

# ---------- 2. 詞彙題、綜合測驗的選項 ----------
OPT_LINE = re.compile(r'^\s*(?:\d+\.\s*)?\(A\)\s*(.+?)\s+\(B\)\s*(.+?)\s+\(C\)\s*(.+?)\s+\(D\)\s*(.+?)\s*$')
QNUM = re.compile(r'^\s*(\d{1,2})\.\s')


def option_lines(lay):
    """回傳 [(題號, (A,B,C,D))]：題號取自同一行或前面最近的「N.」題目行。"""
    out, q = [], None
    L = lay.split('\n')
    for k, line in enumerate(L):
        m = QNUM.match(line)
        if m:
            q = int(m.group(1))
        if '(E)' in line:                                    # 文意選填的字庫，不是四選一
            continue
        if '(A)' in line and '(C)' not in line and k + 1 < len(L) and re.match(r'^\s*\(C\)', L[k + 1]):
            line = line + '   ' + L[k + 1].strip()             # (C)(D) 換到下一行的選項
        o = OPT_LINE.match(line)
        if o and q is not None:
            out.append((q, o.groups()))
    return out


def ranges(lay):
    flat_t = re.sub(r'\s+', '', lay)
    m = re.search(r'綜合測驗.{0,120}?第(\d+)(?:題)?至第?(\d+)題', flat_t)
    lo, hi = int(m.group(1)), int(m.group(2))
    return {'詞彙題': (1, lo - 1), '綜合測驗': (lo, hi)}
ITEM = re.compile(r'\(\s*([A-J])\s*\)\s*(.+?)(?=\s*\(\s*[A-J]\s*\)|$)')


def is_opt(t):
    return bool(re.match(r'^\(\s*[A-J]\s*\)', t))


for y in Y:
    lay = src(y, 'layout')
    QL = option_lines(lay)
    RG = ranges(lay)
    for sec in ('詞彙題', '綜合測驗'):
        lo, hi = RG[sec]
        lines = [l for q, l in QL if lo <= q <= hi]
        clean = [f'(A) {a} (B) {b} (C) {c} (D) {d}' for a, b, c, d in lines]
        ids = [i for i, s in enumerate(S) if s[0] == YI[y] and SEC[s[1]] == sec and is_opt(s[2])]
        if not ids:
            continue
        old_items = {it.strip().rstrip('.') for i in ids for _, it in ITEM.findall(S[i][2])}
        # 這一大題的選項行：凡是有任何一個選項出現在舊資料中的行，依原卷順序
        sec_lines = clean                                   # 這一大題原卷的全部選項行（依題號）
        if len(sec_lines) != hi - lo + 1:
            report['options'].append({'year': y, 'section': sec, 'status': f'skipped: 原卷只抓到 {len(sec_lines)} 行選項，應有 {hi - lo + 1} 行'})
            continue
        new_items = {x.strip().rstrip('.') for c in sec_lines for _, x in ITEM.findall(c)}
        other = {x.strip().rstrip('.') for q, l in QL if not (lo <= q <= hi) for x in l}
        missing = sorted(old_items - new_items - other)     # 誤歸到這一大題、其實屬於另一大題的選項片段，由另一大題的完整選項行涵蓋
        garbled = [i for i in ids if S[i][2] not in sec_lines]
        if not garbled:
            continue
        if missing:
            report['options'].append({'year': y, 'section': sec, 'status': 'skipped: 舊選項在原卷選項行中找不到', 'missing': missing})
            continue
        old = [S[i][2] for i in ids]
        for k, i in enumerate(ids):
            S[i][2] = sec_lines[k] if k < len(sec_lines) else ''
        added = []
        for c in sec_lines[len(ids):]:
            S.append([YI[y], SI[sec], c]); added.append(len(S) - 1)
        report['options'].append({'year': y, 'section': sec, 'ids': ids, 'appended': added,
                                  'old_garbled': [S_old for S_old in old if S_old not in sec_lines], 'n_lines': len(sec_lines)})

# ---------- 3. 其他選項句：只是字母順序錯 ----------
for i, (yi, si, t) in enumerate(S):
    if not is_opt(t) or SEC[si] in ('詞彙題', '綜合測驗'):
        continue
    items = ITEM.findall(t)
    letters = [l for l, _ in items]
    if len(set(letters)) == len(letters) and letters != sorted(letters):
        nt = ' '.join(f'({l}) {x.strip()}' for l, x in sorted(items))
        nt = re.sub(r'\(\s*([IJ])\s*\)', r'(\1)', nt)
        report['reordered'].append({'id': i, 'old': t, 'new': nt}); S[i][2] = nt

# ---------- 4. 圖片標籤 ----------
for i, (yi, si, t) in enumerate(S):
    if re.search(r'(PACIFIC OCEAN|ATLANTIC OCEAN|WEDDELL SEA).*(PACIFIC OCEAN|ATLANTIC OCEAN|ANTARCTICA)', t) or \
       re.match(r'^North America Europe Asia', t) or re.match(r'^Oh Eco .*Aroma Paradise A\.$', t):
        m = re.search(r'In many old castles in Europe.*$', t)
        nt = m.group(0) if m else ''
        report['cleared'].append({'id': i, 'old': t, 'new': nt}); S[i][2] = nt

json.dump(E, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
if rep_path:
    json.dump(report, open(rep_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('passages', len(report['passages']), '| option groups', len(report['options']),
      '| reordered', len(report['reordered']), '| cleared', len(report['cleared']), '| sentences', len(S))
