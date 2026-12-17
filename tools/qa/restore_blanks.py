"""把抽字時遺失的空格題號補回 exams.json 的句子（例：the dimples may with time → the dimples may __38__ with time）。

python3 tools/qa/restore_blanks.py <pdf_layout_txt_dir> <exams.json> <out.json> [--report r.json]
pdf_layout_txt_dir 內放 `pdftotext -layout` 的 108.txt…115.txt（單欄段落的空格號碼會留在原位）。

做法：把句子的英文字逐字對到原卷文字（忽略數字與標點），對齊成功後，原卷在這段字之間、
或緊接在句首前（前一個字是句末標點時）的數字，若落在該大題的題號範圍內、而且這一大題還沒有這個號碼，
就插回對應位置。對不齊（雙欄錯亂）的句子不動，列在報告裡給人工處理。
"""
import json, re, sys, os


def question_ranges(txt):
    # 與 tools/exam_index.py 相同：從原卷說明「第 11 題至第 20 題」讀出各大題題號範圍
    flat = re.sub(r'\s+', '', txt)
    out = {}
    for sec in ('綜合測驗', '文意選填', '篇章結構', '混合題'):
        m = re.search(re.escape(sec) + r'.{0,120}?第(\d+)(?:題)?至第?(\d+)題', flat)
        if m: out[sec] = (int(m.group(1)), int(m.group(2)))
    return out

src, inp, outp = sys.argv[1], sys.argv[2], sys.argv[3]
rep_path = sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else None
E = json.load(open(inp, encoding='utf-8'))
S, Y, SEC = E['sentences'], E['years'], E['sections']
SECS = ('綜合測驗', '文意選填', '篇章結構', '混合題')
TOK = re.compile(r"\d+|[A-Za-z]+(?:['’][A-Za-z]+)?|[.!?]")

def norm(w):
    return w.lower().replace('’', "'")

layout = {}
for y in Y:
    t = open(os.path.join(src, f'{y}.txt'), encoding='utf-8').read()
    t = re.sub(r'-\n\s*', '', t)                      # 斷行連字號
    toks = TOK.findall(t)
    layout[y] = {'toks': toks, 'qr': question_ranges(t)}

present = {}
for yi, si, t in S:
    key = (Y[yi], SEC[si])
    present.setdefault(key, set()).update(int(x) for x in re.findall(r'__(\d+)__', t))

report = {'restored': [], 'unaligned': [], 'skipped_ambiguous': []}
for i, (yi, si, t) in enumerate(S):
    y, sec = Y[yi], SEC[si]
    if sec not in SECS or t.lstrip().startswith('('):     # 選項句不補（後面接的是下一題題號）
        continue
    L = layout[y]
    if sec not in L['qr']:
        continue
    lo, hi = L['qr'][sec]
    words = [norm(w) for w in re.findall(r"[A-Za-z]+(?:['’][A-Za-z]+)?", t)]
    if len(words) < 3:
        continue
    lw = [(k, norm(w)) for k, w in enumerate(L['toks']) if re.match(r'[A-Za-z]', w)]
    seq = [w for _, w in lw]
    n = len(words)
    hits = [s for s in range(len(seq) - n + 1) if seq[s] == words[0] and seq[s:s + n] == words]
    if len(hits) != 1:
        (report['unaligned'] if not hits else report['skipped_ambiguous']).append({'id': i, 'year': y, 'section': sec, 'text': t})
        continue
    s0 = hits[0]
    first_k, last_k = lw[s0][0], lw[s0 + n - 1][0]
    # 句中與句首前的候選數字（token 位置 → 數字）
    cands = []
    for k in range(first_k + 1, last_k):
        if L['toks'][k].isdigit():
            cands.append(k)
    k = first_k - 1
    if k >= 0 and L['toks'][k].isdigit() and (k == 0 or L['toks'][k - 1] in '.!?'):
        cands.insert(0, k)
    k = last_k + 1                                         # 句尾的空格：a sign of 32 .
    if k + 1 < len(L['toks']) and L['toks'][k].isdigit() and L['toks'][k + 1] in '.!?':
        cands.append(k)
    new_nums = []
    MONTHS = {'january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'}
    for k in cands:
        v = int(L['toks'][k])
        nxt = L['toks'][k + 1].lower() if k + 1 < len(L['toks']) else ''
        if nxt in MONTHS:                                  # 25 June 1977 是日期，不是空格
            continue
        if lo <= v <= hi and v not in present[(y, sec)] and f'__{v}__' not in t:
            # 這個數字前面（原卷）是哪一個字：用來決定插入位置
            before = sum(1 for kk, _ in lw[s0:s0 + n] if kk < k)
            if before == n:                                # 句尾：插在最後一個字後面、句號前面
                new_nums.append((n, v)); continue
            new_nums.append((before, v))
    if not new_nums:
        continue
    # 依「前面有幾個字」把 __N__ 插回原句
    spans = [m for m in re.finditer(r"[A-Za-z]+(?:['’][A-Za-z]+)?", t)]
    nt = t
    for before, v in sorted(new_nums, reverse=True):
        pos = 0 if before == 0 else spans[before - 1].end()
        if before == len(spans):
            nt = nt[:pos] + f' __{v}__' + nt[pos:]; present[(y, sec)].add(v); continue
        if before:
            # 原卷的空格在前一個字之後的數字與標點後面（3,000, __21__ the；fields. __25__ its；good.” __31__ When）
            m = re.match(r'[^A-Za-z_]*', nt[pos:])
            run = m.group(0)
            if run.strip():
                pos += len(run.rstrip())
        ins = f'__{v}__ ' if before == 0 else f' __{v}__'
        nt = nt[:pos] + ins + nt[pos:]
        present[(y, sec)].add(v)
    nt = re.sub(r'__(\d+)__ \1\b', r'__\1__', nt)
    nt = re.sub(r'\b(\d+) __\1__', r'__\1__', nt)          # 原本就有的裸數字（January 29 post-holiday）不要重複
    nt = re.sub(r'\s+', ' ', nt).strip()
    report['restored'].append({'id': i, 'year': y, 'section': sec, 'numbers': [v for _, v in sorted(new_nums)], 'old': t, 'new': nt})
    S[i][2] = nt

json.dump(E, open(outp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
if rep_path:
    json.dump(report, open(rep_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('restored sentences', len(report['restored']), 'numbers', sum(len(r['numbers']) for r in report['restored']),
      '| unaligned', len(report['unaligned']), '| ambiguous', len(report['skipped_ambiguous']))
