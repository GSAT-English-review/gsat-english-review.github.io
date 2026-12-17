"""exams.json 句子與原卷 PDF 文字比對（第一層：程式檢查）。

python3 tools/qa/exam_source_check.py <pdf_txt_dir> <out_json>
pdf_txt_dir 內放 108.raw.txt … 115.raw.txt（pdftotext 輸出）。只讀不寫網站檔案。
比對方式：雙方都正規化（小寫、統一引號與破折號、去掉空白與非字母數字），句子必須是原卷文字的子字串。
對不到的再用 difflib 找最相近的片段，列出差異讓人工判斷。
"""
import json, re, sys, os, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl_data import load_exams

src, out = sys.argv[1], sys.argv[2]
ex = load_exams()


def norm(s):
    s = s.lower().replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('—', '-').replace('–', '-')
    s = re.sub(r'-\s*\n\s*', '', s)          # 斷行連字號
    return re.sub(r'[^a-z0-9]', '', s)


pdf = {}
for y in ex['years']:
    # 三種抽字結果任一吻合即可：raw（預設）、{y}.txt（-layout，單欄語序正確、保留空格號碼）、{y}.col.txt（依座標分欄）
    parts = []
    for name in (f'{y}.raw.txt', f'{y}.txt', f'{y}.col.txt'):
        fp = os.path.join(src, name)
        if os.path.exists(fp):
            parts.append(norm(open(fp, encoding='utf-8').read()))
    pdf[y] = '|'.join(parts)

res = {'checked': 0, 'exact': 0, 'mismatch': [], 'by_year': {}}
for i, (yi, sec, t) in enumerate(ex['sentences']):
    y = ex['years'][yi]
    res['checked'] += 1
    by = res['by_year'].setdefault(str(y), {'checked': 0, 'exact': 0})
    by['checked'] += 1
    if not t.strip():
        res['exact'] += 1; by['exact'] += 1; continue          # 已清空的句子（圖片標籤、多出的舊編號）
    n = norm(re.sub(r'__([A-Z])__', r'\1', re.sub(r'__\d+__', '', t)).replace('_', ''))
    if n and n in pdf[y]:
        res['exact'] += 1
        by['exact'] += 1
        continue
    # 允許空格題號（cloze 的數字）與選項字母造成的差異：去掉所有數字再比一次
    n2 = re.sub(r'\d', '', n)
    if n2 and n2 in re.sub(r'\d', '', pdf[y]):
        res['exact'] += 1
        by['exact'] += 1
        continue
    sm = difflib.SequenceMatcher(None, pdf[y], n, autojunk=False)
    m = sm.find_longest_match(0, len(pdf[y]), 0, len(n))
    ratio = m.size / max(1, len(n))
    res['mismatch'].append({'sentence_id': i, 'year': y, 'section': ex['sections'][sec], 'text': t,
                            'longest_common_ratio': round(ratio, 3)})
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(res['checked'], res['exact'], len(res['mismatch']))
for y, b in res['by_year'].items():
    print(y, b)
for m in sorted(res['mismatch'], key=lambda m: m['longest_common_ratio'])[:40]:
    print(m['year'], m['section'], m['longest_common_ratio'], '|', m['text'][:120])
