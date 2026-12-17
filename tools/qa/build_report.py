"""把程式檢查、模型判斷、外部查證整合成試行報告。

python3 tools/qa/build_report.py <work_dir> <out_dir>
work_dir 需要：sample.json、sample_auto.json、full_auto.json、transport_program.json、model_L1..6.tsv
"""
import json, csv, sys, os, re
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl_data import load_entries

W, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
FIELDS = ['id', 'word', 'level', 'field', 'original_value', 'suggested_value', 'error_type', 'severity', 'reason',
          'confidence', 'reference_url', 'verification_status', 'review_status', 'method', 'check_id', 'source_line']

# ---------- 外部查證紀錄（只列本次實際讀取成功的頁面） ----------
FETCHED_OK = {
    'etym_transport': 'https://www.etymonline.com/word/transport',
    'etym_passport': 'https://www.etymonline.com/word/passport',
    'etym_export': 'https://www.etymonline.com/word/export',
    'etym_sacrifice': 'https://www.etymonline.com/word/sacrifice',
    'etym_transition': 'https://www.etymonline.com/word/transition',
    'mw_thes_transport': 'https://www.merriam-webster.com/thesaurus/transport',
    'mw_refute': 'https://www.merriam-webster.com/dictionary/refute',
    'old_transport': 'https://www.oxfordlearnersdictionaries.com/definition/english/transport_2',
    'old_prosecute': 'https://www.oxfordlearnersdictionaries.com/definition/english/prosecute',
    'old_sue': 'https://www.oxfordlearnersdictionaries.com/definition/english/sue',
    'old_supplement': 'https://www.oxfordlearnersdictionaries.com/definition/english/supplement_1',
    'old_complement_n': 'https://www.oxfordlearnersdictionaries.com/definition/english/complement_2',
}
FETCH_FAILED = ['https://dictionary.cambridge.org/dictionary/english/transport（網站回傳錯誤，未取得內容）',
                'https://www.merriam-webster.com/grammar/complement-vs-compliment-vs-supplement（網站回傳錯誤，未取得內容）']

# (樣本編號, 原值片段) -> 查證結果覆寫
VERIFY = {
    (36, 'transport'): dict(urls=['etym_transport', 'etym_passport'], status='externally_verified',
                            note='Etymonline：transport 來自 trans + portare（搬運）；passport 的 port 來自 portus（港口）。'),
    (218, 'sacrifice'): dict(urls=['etym_sacrifice'], status='externally_verified',
                             note='Etymonline：sacrifice 來自 sacrificium（sacra + facere），不是由英文 sacred 衍生，兩者同源於 sacer。'),
    (267, 'transition'): dict(urls=['etym_transition'], status='externally_verified',
                              note='Etymonline：transition 直接來自拉丁文 transitionem（transire），不是由英文 transit 加詞綴而來。'),
    (279, 'sue'): dict(urls=['old_prosecute', 'old_sue'], status='externally_verified',
                       note='Oxford Learner\'s：prosecute＝以刑事罪名起訴；sue＝因對方造成損害而提出（民事）訴訟，例句為違約、損害賠償、過失。'),
    (242, 'deny'): dict(urls=['mw_refute'], status='externally_verified_revised', severity='Minor',
                        suggested='deny(同義字,否認)（保留；用法欄加註：refute 的核心意思是「提出證據駁倒」，學測多考這個意思）',
                        error_type='usage_note_missing',
                        reason='原判斷為 Major（refute≠deny），但 Merriam-Webster 列出 refute 第二義「否認⋯的真實性」並把 deny 列為同義字，故下修：不算誤標，只需提醒核心意思。',
                        note='Merriam-Webster：refute 1. 以論證或證據證明為誤；2. 否認⋯的真實或正確性。'),
    (273, 'supplement'): dict(urls=['old_supplement', 'old_complement_n'], status='externally_checked_inconclusive',
                              severity='Uncertain', confidence='low',
                              reason='原判斷為 Major（典型易混淆字），但 Oxford Learner\'s 對兩字名詞的定義都含「改善或使完整」，語意有重疊；仍建議人工決定是否改標易混淆字（complement 多指互補相配）。',
                              note='Oxford Learner\'s：supplement＝為了改善或補完而加上的東西；complement（n.）＝使另一物更好或更完整的東西。'),
}

# ---------- 載入 ----------
E = {(e['w'], e['l']): e for e in load_entries()}
sample = json.load(open(f'{W}/sample.json', encoding='utf-8'))
for i, s in enumerate(sample):
    s['n'] = i + 1
by_n = {s['n']: s for s in sample}
rows = []
rid = 0


def add(**k):
    global rid
    rid += 1
    r = {f: '' for f in FIELDS}
    r.update(k)
    r['id'] = f'QA-{rid:04d}'
    rows.append(r)
    return r


# ---------- 1. 模型判斷 ----------
model_hits = defaultdict(list)
for lv in range(1, 7):
    for line in open(f'{W}/model_L{lv}.tsv', encoding='utf-8'):
        if not line.strip():
            continue
        n, word, field, orig, sugg, et, sev, reason, conf = line.rstrip('\n').split('\t')
        n = int(n)
        s = by_n[n]
        assert s['w'] == word, (n, word, s['w'])
        r = dict(word=word, level=s['l'], field=field, original_value=orig, suggested_value=sugg, error_type=et,
                 severity=sev, reason=reason, confidence=conf, reference_url='', verification_status='model_judgment',
                 review_status='pending_review', method='model', check_id='MODEL', source_line=f"L{s['l']}.txt:{s['line']}")
        for (vn, key), v in VERIFY.items():
            if vn == n and key in orig:
                r['reference_url'] = ' ; '.join(FETCHED_OK[u] for u in v['urls'])
                r['verification_status'] = v['status']
                for f in ('severity', 'suggested', 'error_type', 'reason', 'confidence'):
                    if f in v:
                        r['suggested_value' if f == 'suggested' else f] = v[f]
                r['reason'] += '［查證］' + v['note']
        model_hits[n].append(add(**r))

# ---------- 2. 程式檢查（樣本）＋模型分流 ----------
sa = json.load(open(f'{W}/sample_auto.json', encoding='utf-8'))
# 模型逐筆分流：TP＝確認、FP＝誤報、UNC＝無法確定
TRIAGE = {
    ('T06', 'actor/actress', 'director'): ('TP', 'Minor', '同字根字欄放了只共用字尾 -or 的字'),
    ('T06', 'actor/actress', 'waitress'): ('TP', 'Minor', '同字根字欄放了只共用字尾 -ress 的字'),
    ('T07', 'actor/actress', None): ('FP', '', '拆解正確，是程式無法處理「／」寫法'),
    ('S02', 'bit', None): ('FP', '', 'a bit ≈ a little，片語層次同義'),
    ('S08', 'chart', None): ('FP', '', '雙向類型不同但都可接受'),
    ('E04', 'home', None): ('FP', '', '慣用語例句，短是合理的'),
    ('S04', 'life', None): ('FP', '', 'life／live／lively 屬同一詞族'),
    ('E03', 'song', None): ('TP', 'Minor', '例句與另一詞條重複'),
    ('S08', 'sound', None): ('UNC', 'Uncertain', '問題在 voice 詞條：voice→sound 標同義字值得複查（不在本次樣本）'),
    ('S06', 'take', None): ('FP', '', 'take／bring 是語意上的經典易混淆字'),
    ('S02', 'world', None): ('TP', 'Minor', 'world 是名詞，global 是形容詞，詞性不同不應標同義（模型逐字審查時漏看，由程式補上）'),
    ('S08', 'anywhere/anyplace', None): ('FP', '', '雙向類型不同但都可接受'),
    ('S08', 'dawn', None): ('UNC', 'Uncertain', '問題在 twilight 詞條：twilight→dawn 標反義字值得複查（twilight 也可指黎明微光）'),
    ('E02', 'fisherman', None): ('FP', '', '例句用複數 fishermen，正確'),
    ('S08', 'highway', None): ('FP', '', '雙向類型不同但都可接受'),
    ('T06', 'respect', None): ('FP', '', 'expect 來自 ex + spectare，確實同字根（程式無法處理 x 吞掉 s）'),
    ('T06', 'surface', None): ('TP', 'Minor', '已由模型判斷記錄'),
    ('S08', 'bride', None): ('FP', '', 'bride／groom 互為對稱關係，兩種標法都可接受'),
    ('S08', 'image', None): ('FP', '', '雙向類型不同但都可接受'),
    ('T06', 'kilogram/kg', None): ('FP', '', 'kilo- 是有意義的構詞成分，列共用 kilo- 的字可接受'),
    ('T07', 'kilogram/kg', None): ('FP', '', '拆解正確，是程式以縮寫 kg 比對'),
    ('T06', 'microphone/mike', None): ('FP', '', 'micro- 是有意義的構詞成分'),
    ('T07', 'microphone/mike', None): ('FP', '', '拆解正確，是程式以 mike 比對'),
    ('S08', 'remove', None): ('FP', '', '片語與同義字類型差異可接受'),
    ('T06', 'endanger', None): ('TP', 'Minor', '已由模型判斷記錄'),
    ('E03', 'host', None): ('TP', 'Minor', '例句與另一詞條重複'),
    ('T06', 'industrialize', 'industrious'): ('FP', '', 'industrious 與 industry 同源'),
    ('T06', 'industrialize', 'modernize'): ('TP', 'Minor', '已由模型判斷記錄'),
    ('T06', 'instinct', None): ('UNC', 'Uncertain', '已由模型判斷記錄為待查證'),
    ('S06', 'mostly', None): ('FP', '', 'mostly／almost 是常見易混淆字'),
    ('T06', 'reception', None): ('FP', '', 'receive 的 ceive 與 cept 同源（capere）'),
    ('T06', 'transfer', None): ('TP', 'Minor', '已由模型判斷記錄'),
    ('T06', 'molecule', None): ('TP', 'Minor', '已由模型判斷記錄'),
    ('T06', 'overwork', None): ('TP', 'Minor', '同字根字欄放了只共用字首 over- 的字（overdo、overeat 不含 work）'),
    ('S08', 'bias', None): ('UNC', 'Uncertain', '問題在 discrimination 詞條：discrimination（行為）→bias（態度）標同義字值得複查'),
    ('S08', 'complement', None): ('TP', 'Uncertain', '與模型判斷一致（另一端 supplement 詞條標為易混淆字）'),
    ('S08', 'eloquence', None): ('FP', '', '可接受'),
    ('T06', 'hospitable', None): ('FP', '', 'host 與 hospitable 同源於拉丁文 hospes'),
    ('T06', 'prosecute', None): ('FP', '', 'execute 來自 ex + sequi，與 secut 同源'),
    ('T06', 'transit', None): ('FP', '', 'exit、initial 都含拉丁文 ire（走），同字根'),
    ('X08', 'swell', None): ('FP', '', 'swollen 是 swell 的過去分詞（不規則）'),
}
prog_stats = Counter()
for r in sa:
    cid = r['check_id']
    if cid == 'S03':
        prog_stats['S03_superseded'] += 1
        continue
    key = (cid, r['word'], r['original_value']) if (cid, r['word'], r['original_value']) in TRIAGE else (cid, r['word'], None)
    if key not in TRIAGE:
        raise SystemExit(f'未分流的程式旗標：{cid} {r["word"]} {r["original_value"]}')
    verdict, sev, note = TRIAGE[key]
    prog_stats[verdict] += 1
    if verdict == 'FP':
        continue
    x = dict(r)
    x.pop('line', None)
    lvl = r['level']
    if verdict == 'TP' and note.startswith('已由模型判斷記錄') or (cid == 'S08' and r['word'] == 'complement'):
        continue    # 與模型判斷重複，不另列
    x['severity'] = sev
    x['reason'] = r['reason'] + '［模型分流］' + note
    x['verification_status'] = 'program_flag_model_confirmed' if verdict == 'TP' else 'program_flag_unresolved'
    x['source_line'] = ''
    for s in sample:
        if s['w'] == r['word'] and s['l'] == lvl:
            x['source_line'] = f"L{lvl}.txt:{s['line']}"
    x['field'] = r['field']
    add(**{k: x.get(k, '') for k in FIELDS if k != 'id'})

# ---------- 3. 沒有問題的詞條：Pass ----------
flagged = defaultdict(list)
for r in rows:
    flagged[(r['word'], r['level'])].append(r)
for s in sample:
    rs = flagged.get((s['w'], s['l']), [])
    if not any(r['severity'] in ('Critical', 'Major', 'Minor', 'Uncertain') for r in rs):
        add(word=s['w'], level=s['l'], field='(all)', original_value='', suggested_value='', error_type='none',
            severity='Pass', reason='程式檢查無確認問題；模型逐項檢查詞義、詞性、例句、相關字、字根皆未發現問題', confidence='medium',
            reference_url='', verification_status='model_judgment', review_status='pending_review', method='program+model',
            check_id='PASS', source_line=f"L{s['l']}.txt:{s['line']}")

# ---------- 4. transport 指定案例 ----------
tp = json.load(open(f'{W}/transport_program.json', encoding='utf-8'))
tcase = []
real_flags = [r for r in tp if r['line'] == 'fixture#0' and r['check_id'] not in ('E03',)]
bad = {r['check_id']: r for r in tp if r['line'] == 'fixture#1'}
tcase.append(dict(case='真實 transport 詞條不應被誤判', expected='相關字、字根都不產生關係類旗標', got=f'{len(real_flags)} 個關係類旗標', ok=len(real_flags) == 0, layer='程式'))
tcase.append(dict(case='export 標為 transport 的同義字', expected='偵測並判定非同義字', got=('S01 shared_root_labeled_synonym（' + bad['S01']['confidence'] + '）') if 'S01' in bad else '未偵測', ok='S01' in bad, layer='程式＋模型＋外部查證'))
tcase.append(dict(case='passport 標為 transport 的衍生字', expected='偵測並判定非衍生字', got=('S04 derivative_no_morph_base：' + bad['S04']['reason']) if 'S04' in bad else '未偵測', ok='S04' in bad, layer='程式＋外部查證'))
tcase.append(dict(case='import 標為 transport 的反義字（額外陷阱）', expected='偵測', got='程式未偵測；需模型判斷（import 的反義是 export）', ok=False, layer='模型'))
tcase.append(dict(case='passport 列入 transport 的同字根字（額外陷阱）', expected='偵測', got='程式未偵測（拼字含 port）；需字源查證（Etymonline：passport 的 port＝港口）', ok=False, layer='外部查證'))
json.dump(tcase, open(f'{W}/transport_case_results.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------- 輸出 ----------
def wcsv(path, rs):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rs:
            w.writerow({k: r.get(k, '') for k in FIELDS})

wcsv(f'{OUT}/vocabulary_audit.csv', rows)
json.dump({'meta': {'scope': '試行：L1–L6 各隨機 50 字（seed 20261217），共 300 字', 'generated': '2026-12-17',
                    'base_commit': '5743904', 'note': '僅為報告，未修改任何網站檔案；review_status 全部為 pending_review'},
           'records': rows}, open(f'{OUT}/vocabulary_audit.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
unc = [r for r in rows if r['severity'] == 'Uncertain']
wcsv(f'{OUT}/uncertain_cases.csv', unc)
fixes = [{'id': r['id'], 'word': r['word'], 'level': r['level'], 'file': r['source_line'], 'field': r['field'],
          'severity': r['severity'], 'error_type': r['error_type'], 'old': r['original_value'], 'new': r['suggested_value'],
          'reason': r['reason'], 'confidence': r['confidence'], 'reference_url': r['reference_url'],
          'verification_status': r['verification_status'], 'review_status': 'pending_review',
          'auto_applicable': bool(r['suggested_value']) and not r['suggested_value'].startswith('（')}
         for r in rows if r['severity'] in ('Critical', 'Major', 'Minor')]
sev_order = {'Critical': 0, 'Major': 1, 'Minor': 2}
fixes.sort(key=lambda f: (sev_order[f['severity']], f['id']))
json.dump({'meta': {'warning': '提案修正，未套用。auto_applicable=false 表示建議值是說明文字，需人工改寫後才能套用。',
                    'apply_rule': '咨翰逐筆把 review_status 改成 approved / rejected / modified 後，再由腳本套用 approved 的項目並跑 xcheck.py 與 auto_checks.py。'},
           'fixes': fixes}, open(f'{OUT}/proposed_fixes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------- 統計 ----------
stats = {}
conf_rows = [r for r in rows if r['severity'] in ('Critical', 'Major', 'Minor')]
for lv in '123456':
    ws = [s for s in sample if s['l'] == lv]
    ent_err = {(r['word']) for r in conf_rows if r['level'] == lv}
    ent_maj = {(r['word']) for r in conf_rows if r['level'] == lv and r['severity'] in ('Critical', 'Major')}
    ent_unc = {(r['word']) for r in rows if r['level'] == lv and r['severity'] == 'Uncertain'}
    stats[lv] = dict(n=len(ws), entries_with_error=len(ent_err), entries_with_major=len(ent_maj), entries_uncertain=len(ent_unc),
                     findings=sum(1 for r in conf_rows if r['level'] == lv))
# 欄位
items = Counter()
for s in sample:
    e = E[(s['w'], s['l'])]
    items['sense'] += len(e['senses']); items['example'] += len(e['ex']); items['related'] += len(e['rel'])
    items['root'] += 1 if e['root_raw'] else 0
fieldmap = {'sense': 'sense', 'example': 'example', 'example_zh': 'example', 'related': 'related', 'root': 'root'}
fcount = Counter(fieldmap.get(r['field'], r['field']) for r in conf_rows)
methods = Counter(r['verification_status'] for r in rows if r['severity'] != 'Pass')
etypes = Counter(r['error_type'] for r in conf_rows)
sevs = Counter(r['severity'] for r in rows)
json.dump({'levels': stats, 'items': items, 'field_findings': fcount, 'methods': methods, 'error_types': etypes,
           'severity': sevs, 'program_triage': prog_stats, 'n_rows': len(rows), 'n_fixes': len(fixes), 'n_uncertain': len(unc)},
          open(f'{W}/stats.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=dict)
print(json.dumps({'levels': stats, 'items': items, 'field_findings': fcount, 'methods': methods, 'error_types': etypes,
                  'severity': sevs, 'program_triage': prog_stats, 'n_rows': len(rows), 'n_fixes': len(fixes), 'n_uncertain': len(unc)},
                 ensure_ascii=False, indent=1, default=dict))
print(json.dumps(tcase, ensure_ascii=False, indent=1))
