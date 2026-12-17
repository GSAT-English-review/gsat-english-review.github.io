"""Wordloom 自動化資料檢查（第一層：程式檢查）。唯讀，不修改任何網站檔案。

python3 tools/qa/auto_checks.py [--out DIR] [--only w1,w2|--sample sample.json] [--fixtures]

每筆結果都標 method=program。
- severity 只有在「規則上一定是錯」的時候才給 Critical/Major/Minor（例如格式壞掉、欄位缺漏、自我指向）。
- 啟發式規則（例句沒對到目標字、衍生字看不出構詞、同字根被標成同義等）一律 severity=Uncertain、
  review_status=pending_review，交給模型判斷與人工確認，不直接認定為錯誤。
"""
import re, json, sys, os, argparse
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wl_data import load_all, variants, POS_OK, REL_TYPES, LEVELS

try:
    from opencc import OpenCC
    S2T = OpenCC('s2tw')
except Exception:
    S2T = None
try:
    from wordfreq import zipf_frequency
except Exception:
    zipf_frequency = None

# 繁體字但其實是簡繁轉換後仍正確的字（opencc 會誤報）
S2T_FALSE = set('台游里干后征杰据虱志面才系谷松划冲咸卷借了余并只周向回丑于')
# 台灣教育部字表或台灣常用字中本來就存在的字（單看字無法判斷對錯，改用 CTX_WRONG 依詞判斷）
TW_OK_CHARS = set('污准占祕岩斗托雇采伙栗夸霉凶郁佣吁')
CTX_WRONG = [(r'准確|標准|精准|准時|准備|水准|校准|瞄准', '準'), (r'戰斗|奮斗|斗爭|斗志|搏斗|打斗|爭斗', '鬥'),
             (r'夸張|夸獎|夸大|夸耀', '誇'), (r'憂郁|郁悶|抑郁|郁卒', '鬱'), (r'采取|采用|采訪|采集|采購|開采|采納', '採'),
             (r'雇傭', '僱傭'), (r'托付|委托|拜托|推托|托運', '託'),
             ]
# 轉成繁體後仍是中國大陸用語的詞（Uncertain：有些在特定語境可接受）
MAINLAND = {'視頻': '影片', '軟件': '軟體', '硬件': '硬體', '網絡': '網路', '打印': '列印',
            '鼠標': '滑鼠', '屏幕': '螢幕', '默認': '預設', '博客': '部落格', '短信': '簡訊', '激光': '雷射',
            '硬盤': '硬碟', '數據庫': '資料庫', '程序員': '程式設計師', '出租車': '計程車', '土豆': '馬鈴薯',
            '高清': '高畫質', '優化': '最佳化', '充電寶': '行動電源', '方便面': '泡麵',
            '公交': '公車', '酸奶': '優格',
            '冰箱貼': '冰箱磁鐵', '打車': '叫計程車', '點贊': '按讚', '靠譜': '可靠', '給力': '很棒', '牛逼': '很厲害',
            '搞定': '處理好', '視屏': '影片', '移動電話': '手機', '內存': '記憶體', '芯片': '晶片', 'U盤': '隨身碟',
            '服務器': '伺服器', '互聯網': '網際網路', '人工智能': '人工智慧'}

LATIN_ROOTS = ['port', 'spect', 'spic', 'dict', 'duct', 'duce', 'mit', 'miss', 'ject', 'tract', 'vert', 'vers',
               'scrib', 'script', 'struct', 'press', 'pose', 'pone', 'cede', 'ceed', 'cess', 'fer', 'gress',
               'cept', 'ceive', 'tain', 'tent', 'vid', 'vis', 'voc', 'voke', 'rupt', 'pel', 'puls', 'pend',
               'pens', 'sist', 'stit', 'flect', 'flex', 'form', 'fract', 'grad', 'lect', 'loc', 'mot', 'mov',
               'pli', 'ply', 'quire', 'quest', 'sens', 'sent', 'solv', 'spir', 'tend', 'tens', 'tort', 'vent',
               'vinc', 'vict', 'clude', 'clus', 'cur', 'fect', 'fic', 'fuse', 'gen', 'here', 'hes', 'jur',
               'lude', 'nounce', 'pute', 'serv', 'sign', 'sume', 'sump', 'tribut', 'vade', 'volv', 'cord']
PREFIXES = ['trans', 'inter', 'intro', 'super', 'under', 'over', 'counter', 'contra', 'circum', 'ex', 'e',
            'im', 'in', 'il', 'ir', 're', 'de', 'dis', 'com', 'con', 'col', 'cor', 'co', 'sup', 'sub', 'sus',
            'pro', 'pre', 'per', 'ab', 'ad', 'ap', 'as', 'at', 'ac', 'af', 'ob', 'op', 'se', 'sur', 'un',
            'mis', 'non', 'anti', 'en', 'em', 'pass', '']
DERIV_PREFIX = ['un', 'in', 'im', 'il', 'ir', 'dis', 're', 'mis', 'non', 'over', 'under', 'out', 'pre', 'de',
                'anti', 'en', 'em', 'inter', 'co', 'self-', 'up', 'fore', 'post', 'sub', 'super', 'trans', 'ex']

IRR_TXT = '''be am is are was were been being|have has had having|do does did done doing|go goes went gone going
see saw seen|take took taken|give gave given|come came|get got gotten|make made|know knew known|think thought
find found|tell told|become became|leave left|feel felt|bring brought|begin began begun|keep kept|hold held
write wrote written|stand stood|hear heard|mean meant|meet met|run ran|pay paid|sit sat|speak spoke spoken
lie lay lain lying|lead led|grow grew grown|lose lost|fall fell fallen|send sent|build built|understand understood
draw drew drawn|break broke broken|spend spent|rise rose risen|drive drove driven|buy bought|wear wore worn
choose chose chosen|seek sought|throw threw thrown|catch caught|deal dealt|win won|forget forgot forgotten|sell sold
fight fought|teach taught|eat ate eaten|sing sang sung|swim swam swum|fly flew flown|drink drank drunk|ring rang rung
shoot shot|hide hid hidden|bite bit bitten|shake shook shaken|steal stole stolen|freeze froze frozen|forgive forgave forgiven
hang hung|feed fed|bleed bled|flee fled|bind bound|grind ground|wind wound|sting stung|swing swung|cling clung
dig dug|stick stuck|strike struck stricken|spin spun|weep wept|sweep swept|sleep slept|creep crept|kneel knelt|lend lent
bend bent|beat beaten|blow blew blown|tear tore torn|swear swore sworn|bear bore born borne|ride rode ridden|arise arose arisen
sink sank sunk|shrink shrank shrunk|stink stank|spring sprang sprung|undertake undertook undertaken|withdraw withdrew withdrawn
overcome overcame|forbid forbade forbidden|mistake mistook mistaken|weave wove woven|tread trod trodden|slide slid
light lit|leap leapt|dream dreamt|burn burnt|spell spelt|spill spilt|spoil spoilt|smell smelt|learn learnt|dwell dwelt
seize seized|say said|lay laid|pay paid|overtake overtook overtaken|wring wrung|lay laid|mislay mislaid|undergo underwent undergone|foresee foresaw foreseen|outdo outdid outdone|overhear overheard|mislead misled|uphold upheld|withstand withstood|withhold withheld|forsee|thrust|burst|cast|shed|split|spread|quit|bet|bid|awake awoke awoken|wake woke woken|slay slew slain|sew sewn|sow sown|mow mown|prove proven|show shown
child children|man men|woman women|foot feet|tooth teeth|mouse mice|goose geese|person people|ox oxen|leaf leaves
knife knives|wife wives|life lives|half halves|wolf wolves|shelf shelves|thief thieves|loaf loaves|crisis crises
good better best|bad worse worst|well better best|many more most|much more most|little less least|far farther further farthest furthest
analysis analyses|phenomenon phenomena|criterion criteria|medium media|bacterium bacteria|thesis theses|hypothesis hypotheses
i me my mine myself|he him his himself|she her hers herself|we us our ours ourselves|they them their theirs themselves
you your yours yourself yourselves|it its itself|who whom whose|this these|that those|a an|one one's oneself|sb someone somebody|sth something'''
IRR = defaultdict(set)
for line in IRR_TXT.split('|'):
    ws = line.split()
    for x in ws:
        IRR[x].update(ws)


def forms(w):
    w = w.lower()
    out = {w} | IRR.get(w, set())
    for x in list(out):
        out |= {x + 's', x + 'es', x + 'ed', x + 'd', x + 'ing', x + 'er', x + 'est', x + 'ly', x + "'s", x + 'ers', x + 'ings'}
        if x.endswith('y'):
            out |= {x[:-1] + 'ies', x[:-1] + 'ied', x[:-1] + 'ier', x[:-1] + 'iest', x[:-1] + 'ily'}
        if x.endswith('e'):
            out |= {x[:-1] + 'ing', x[:-1] + 'ed', x[:-1] + 'er', x[:-1] + 'est'}
        if x.endswith('ie'):
            out.add(x[:-2] + 'ying')
        if re.search(r'[^aeiou][aeiou][bdgklmnprt]$', x):
            out |= {x + x[-1] + 'ed', x + x[-1] + 'ing', x + x[-1] + 'er', x + x[-1] + 'est'}
        if x.endswith('f'):
            out.add(x[:-1] + 'ves')
        if x.endswith('fe'):
            out.add(x[:-2] + 'ves')
        if x.endswith('ic'):
            out |= {x + 'ked', x + 'king', x + 'ally'}
        if x.endswith('le'):
            out.add(x[:-1] + 'y')
    return out


def toks(s):
    return re.findall(r"[a-z]+(?:[-'][a-z]+)*", s.lower().replace('’', "'"))


GAP = {'sb', 'sth', "one's", 'oneself', 'be', 'a', 'the', 'an'}


def contains_target(w, sentence, is_phrase):
    low = sentence.lower().replace('’', "'").replace('é', 'e')
    if not is_phrase and len(w) >= 5 and w.lower() in low:
        return True
    tset = set(toks(sentence))
    # 片語拆成「固定字」逐一比對（允許 sb/sth 位置插入其他字）
    for v in variants(w):
        v = v.replace('’', "'").replace('é', 'e')
        parts = [p.strip(".'") for p in v.lower().replace('-', ' ').split() if not (is_phrase and p in GAP)]
        parts = [p for p in parts if p]
        if not parts:
            continue
        flat = set(toks(low.replace('-', ' ').replace('.', ' '))) | set(toks(low))
        if all((forms(p) & flat) or (len(p) >= 5 and any(t.startswith(p[:-1]) for t in flat)) for p in parts):
            return True
        if ' ' not in v and not is_phrase and len(v) >= 5 and any(t.startswith(v.lower()[:-1]) for t in tset):
            return True
    return False


def rec(word, level, field, original, error_type, severity, reason, confidence, suggested='', line=None,
        status='program_detected', check=''):
    return {'word': word, 'level': level, 'field': field, 'original_value': original,
            'suggested_value': suggested, 'error_type': error_type, 'severity': severity, 'reason': reason,
            'confidence': confidence, 'reference_url': '', 'verification_status': status,
            'review_status': 'pending_review', 'method': 'program', 'check_id': check, 'line': line}


def lev(a, b):
    if abs(len(a) - len(b)) > 1:
        return 2
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def stem_core(w):
    w = w.lower()
    for suf in ['ization', 'isation', 'ational', 'fulness', 'iveness', 'ousness', 'ically', 'ation', 'ition',
                'ement', 'ment', 'ness', 'less', 'able', 'ible', 'ance', 'ence', 'ship', 'hood', 'ward',
                'tion', 'sion', 'ical', 'ally', 'ful', 'ous', 'ive', 'ist', 'ism', 'ity', 'ize', 'ise', 'ify',
                'ing', 'ion', 'ant', 'ent', 'ary', 'ory', 'ery', 'al', 'ly', 'er', 'or', 'ed', 'en', 'ic', 'y',
                'e', 's']:
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[:-len(suf)]
    return w


def strip_prefix(w):
    w = w.lower()
    for p in sorted(DERIV_PREFIX, key=len, reverse=True):
        if w.startswith(p) and len(w) - len(p) >= 3:
            return w[len(p):]
    return w


def morph_related(a, b):
    """兩個字是否有可見的構詞關係（同一詞幹＋詞綴）。只用來產生待審查旗標。"""
    a, b = a.lower(), b.lower()
    if a in b or b in a:
        return True
    cands_a = {a, stem_core(a), strip_prefix(a), stem_core(strip_prefix(a))}
    cands_b = {b, stem_core(b), strip_prefix(b), stem_core(strip_prefix(b))}
    for x in cands_a:
        for y in cands_b:
            k = 0
            while k < min(len(x), len(y)) and x[k] == y[k]:
                k += 1
            if k >= max(4, min(len(x), len(y)) - 1) or (k >= 3 and (x == y[:k] or y == x[:k]) and min(len(x), len(y)) <= 4):
                return True
    return False


def skel(w):
    w = re.sub(r'[aeiouy]', '', w.lower())
    return re.sub(r'(.)\1', r'\1', w)


def skel_related(a, b):
    x, y = skel(a), skel(b)
    k = 0
    while k < min(len(x), len(y)) and x[k] == y[k]:
        k += 1
    return k >= 3 or (k >= 2 and min(len(x), len(y)) <= 3)


def root_split(w):
    """回傳 (prefix, root, rest) 的所有可能拆法。"""
    w = w.lower()
    out = []
    for r in LATIN_ROOTS:
        i = w.find(r)
        if i >= 0:
            pre = w[:i]
            if pre in PREFIXES:
                out.append((pre, r, w[i + len(r):]))
    return out


def shared_root_diff_prefix(a, b):
    for pa, ra, _ in root_split(a):
        for pb, rb, _ in root_split(b):
            if ra == rb and pa != pb:
                return ra, pa or '∅', pb or '∅'
    return None


# ---------- 政策 P1：複合字 ----------
AFFIX_LIKE = set("""ion ions ian ician able ible ability ibility multi inter intra micro macro ultra super sub most teen teens ty ward wards ship hood dom ness less ful like wise ism ist ment ments ence ance ency ancy er ers or ors ing ings ed en ity ive ous ious al ally ly ize ise ization ation ition tion sion ic ical ics ish ary ory ery ure age ate ee eer ette let ling some y ie s es est ward un in im il ir dis mis non pre re de anti over under out up down self co ex sur en em fore post semi bi tri mono poly""".split())
# 視為可獨立使用的「字」的最低詞頻（Zipf）
COMP_MIN_ZIPF = 3.0


def _wordlike(x):
    if len(x) < 2 or x in AFFIX_LIKE:
        return False
    if zipf_frequency is None:
        return len(x) >= 3
    return zipf_frequency(x, 'en') >= COMP_MIN_ZIPF


def compound_parts(word, part):
    """若 word 是含 part 的複合字，回傳另一半；否則 None。part 必須是 word 的完整組成字。"""
    w = word.lower().strip(); p = part.lower().strip()
    if ' ' in w or ' ' in p or w == p or len(p) < 2:
        return None
    if '-' in w:
        bits = w.split('-')
        if p in bits:
            rest = [b for b in bits if b != p]
            return '-'.join(rest) if rest and all(_wordlike(b) or b in ('well', 'self') for b in rest) else None
    w2 = w.replace('-', '')
    if w2.startswith(p):
        rest = w2[len(p):]
        # 雙寫子音＋字尾（regret+t+able、plan+n+er）不是複合字
        if rest and rest[0] == p[-1] and rest[1:] in ('able', 'ible', 'er', 'ers', 'ed', 'ing', 'est', 'y', 'ie', 'ish', 'ery', 'ar', 'ence', 'ance', 'ent', 'ant', 'al', 'ous', 'ly'):
            rest = ''
        if rest and _wordlike(rest):
            return rest
    if w2.endswith(p):
        rest = w2[:-len(p)]
        if _wordlike(rest):
            return rest
    return None


def is_compound_pair(a, b):
    """a、b 其中一個是以另一個為完整組成字的複合字。"""
    return compound_parts(a, b) or compound_parts(b, a)


# ---------- 政策 P2：同字根字欄 ----------
MEANINGFUL_ELEMENTS = set("""kilo milli centi micro macro mega tele auto bio geo photo phono phone graph gram logy log psych hydro thermo baro meter metr scope tri bi uni mono multi poly semi omni cent ped pod manu aqua terra astro cosmo chron dem demo anthrop phil soph path theo zoo""".split())


def root_family_violations(comp, fam, selfs):
    """回傳 [(family_word, 只共用的部件)]：同字根字只與本字共用文法性字首／字尾。"""
    parts = [x.strip() for x in comp.split(' + ')]
    cores, affixes = [], []
    for p in parts:
        m = re.match(r'^(.+?)\((.+)\)$', p)
        form = (m.group(1) if m else p).strip()
        bare = form.strip('-').lower().replace('／', '/').split('/')[0]
        if not bare:
            continue
        is_affix = form.endswith('-') or form.startswith('-')
        if is_affix and bare not in MEANINGFUL_ELEMENTS:
            affixes.append(bare)
        else:
            cores.append(bare)
    out = []
    for f in [x.strip() for x in fam.split(',') if x.strip()]:
        fl = f.lower()
        if fl in selfs:
            continue
        def has(core):
            if len(core) < 3:
                return core in fl
            return core in fl or core[:-1] in fl or (len(core) >= 5 and core[:-2] in fl)
        if cores and not any(has(c) for c in cores):
            shared = [a for a in affixes if (fl.startswith(a) or fl.endswith(a))]
            if shared:
                out.append((f, shared))
    return out


def zh_chars(s):
    return set(re.findall(r'[\u4e00-\u9fff]', s)) - set('的地得了著過一個是在把被使讓與和或者之於')


def run(D, only=None, fixtures=None):
    R = []
    raw = D['raw']
    E = list(D['entries'])
    if fixtures:
        E += fixtures
    extra = D['extra']
    ex = D['exams']

    raw_keys = defaultdict(list)
    for r in raw:
        for v in variants(r['w']):
            raw_keys[v.lower()].append(r)
    by_key = defaultdict(list)
    for e in E:
        if e['w']:
            for v in variants(e['w']):
                by_key[v.lower()].append(e)

    def in_scope(e):
        return only is None or (e['w'], e['l']) in only or e.get('fixture')

    # ---------- 1. 詞表對應與重複 ----------
    want = Counter((r['w'], r['l']) for r in raw)
    got = Counter((e['w'], e['l']) for e in E if not e.get('fixture'))
    if only is None:
        for k, n in want.items():
            if n > 1:
                R.append(rec(k[0], k[1], 'RAW', k[0], 'duplicate_headword', 'Major', f'RAW 詞表中重複 {n} 次', 'high', check='C01'))
            if got[k] == 0:
                R.append(rec(k[0], k[1], 'entry', '', 'missing_entry', 'Critical', '詞表有此字，但 L 檔沒有內容，網頁查不到詞義', 'high', check='C02'))
        for k, n in got.items():
            if k not in want:
                R.append(rec(k[0], k[1], 'headword', k[0], 'orphan_entry', 'Major', 'L 檔有內容但 RAW 詞表沒有，網頁無法搜尋到', 'high', check='C03'))
            elif n > 1:
                R.append(rec(k[0], k[1], 'entry', k[0], 'duplicate_entry', 'Major', f'同級內容重複 {n} 次（網頁會合併兩段詞義）', 'high', check='C04'))

    # 跨級同字：RAW 本身就有同形異義標記時視為原始詞表設計
    lv_of = defaultdict(set)
    for r in raw:
        lv_of[r['w']].add(r['l'])
    if only is None:
        for w, ls in lv_of.items():
            if len(ls) > 1:
                marks = {r['mark'] for r in raw if r['w'] == w}
                if marks == {''}:
                    R.append(rec(w, '/'.join(sorted(ls)), 'RAW', w, 'cross_level_duplicate', 'Uncertain',
                                 '同一字出現在多個級別且沒有同形異義標記；可能是大考中心原始詞表如此，需確認', 'low',
                                 status='program_flag', check='C05'))

    # 同一片語是否重複（大小寫／one's 寫法不同）
    if only is None:
        normp = defaultdict(list)
        for e in E:
            if e['l'] == 'P':
                k = re.sub(r"\b(sb|sth|one's|oneself|someone|something)\b", '_', e['w'].lower())
                k = re.sub(r'\s+', ' ', k).strip()
                normp[k].append(e['w'])
        for k, ws in normp.items():
            if len(ws) > 1:
                R.append(rec(' / '.join(ws), 'P', 'headword', ' / '.join(ws), 'near_duplicate_phrase', 'Uncertain',
                             '片語只差在 sb/sth/one\'s 寫法，可能重複', 'medium', status='program_flag', check='C06'))

    ex_count = Counter(x['en'].strip().lower() for e in E for x in e['ex'])
    ex_norm = defaultdict(list)
    for e in E:
        for x in e['ex']:
            ex_norm[' '.join(toks(x['en']))].append(e['w'])

    for e in E:
        if not in_scope(e):
            continue
        w, l, ln = e['w'] or e['raw_head'], e['l'] or '?', e['line']
        if not e['w']:
            R.append(rec(w, l, 'headword', e['raw_head'], 'format', 'Critical', '字頭行格式錯誤，網頁無法解析', 'high', line=ln, check='F01'))
            continue
        for u in e['unknown']:
            R.append(rec(w, l, 'unknown_line', u, 'format', 'Major', '無法辨識的行，網頁會忽略', 'high', line=ln, check='F02'))
        # ---------- 2. 欄位缺漏 ----------
        if not e['senses']:
            R.append(rec(w, l, 'senses', '', 'missing_field', 'Critical', '沒有詞義行', 'high', line=ln, check='M01'))
        if not e['ex']:
            R.append(rec(w, l, 'example', '', 'missing_field', 'Major', '沒有例句', 'high', line=ln, check='M02'))
        if len(e['ex']) > 1:
            R.append(rec(w, l, 'example', ' || '.join(x['raw'] for x in e['ex']), 'format', 'Minor', '例句超過一行，網頁只顯示第一句', 'high', line=ln, check='M03'))
        if not e['rel']:
            R.append(rec(w, l, 'related', '', 'missing_field', 'Minor', '沒有相關字', 'high', line=ln, check='M04'))
        for s in e['senses']:
            if not s['zh']:
                R.append(rec(w, l, 'sense', s['raw'], 'missing_field', 'Critical', '詞義行沒有中文意思', 'high', line=ln, check='M05'))
            if not s['has_bar']:
                R.append(rec(w, l, 'sense', s['raw'], 'format', 'Minor', '詞義行缺少 |（用法欄分隔）', 'high', line=ln, check='M06'))
            # ---------- 3. 詞性格式 ----------
            pos = s['pos']
            ps = [p.rstrip('.') for p in pos.split('/')]
            if not pos.endswith('.') or any(p not in POS_OK for p in ps):
                R.append(rec(w, l, 'pos', pos, 'pos_format', 'Major', f'詞性 {pos!r} 不在允許清單 {sorted(POS_OK)}', 'high', line=ln, check='P01'))
            # 中文與詞性的粗略一致性（只當旗標）
            zh = s['zh']
            if ps == ['adv'] and re.search(r'的$', zh.split('；')[0]) and not re.search(r'地', zh):
                R.append(rec(w, l, 'pos', s['raw'], 'pos_meaning_mismatch', 'Uncertain', '標 adv. 但中文以「的」結尾，像形容詞', 'low', status='program_flag', line=ln, check='P02'))
            if ps == ['adj'] and all(re.search(r'地$', z) for z in re.split('[；;]', zh) if z):
                R.append(rec(w, l, 'pos', s['raw'], 'pos_meaning_mismatch', 'Uncertain', '標 adj. 但中文都以「地」結尾，像副詞', 'low', status='program_flag', line=ln, check='P03'))
        # ---------- 4. 例句 ----------
        for x in e['ex']:
            if x['nparts'] != 2 or not x['zh']:
                R.append(rec(w, l, 'example', x['raw'], 'missing_field', 'Major', '例句缺少中文翻譯或分隔格式錯誤', 'high', line=ln, check='E01'))
                continue
            if not contains_target(w, x['en'], l == 'P'):
                R.append(rec(w, l, 'example', x['en'], 'example_missing_target', 'Uncertain',
                             '程式找不到目標字或規則變化形；可能是不規則變化、複合字，或例句真的沒用到', 'medium',
                             status='program_flag', line=ln, check='E02'))
            if ex_count[x['en'].strip().lower()] > 1:
                R.append(rec(w, l, 'example', x['en'], 'duplicate_example', 'Minor',
                             f'同一句例句被 {ex_count[x["en"].strip().lower()]} 個詞條使用', 'high', line=ln, check='E03'))
            n = len(toks(x['en']))
            if n < 5 or n > 30:
                R.append(rec(w, l, 'example', x['en'], 'example_length', 'Uncertain', f'例句 {n} 字，偏{"短" if n < 5 else "長"}', 'low', status='program_flag', line=ln, check='E04'))
            if re.search(r'[\u4e00-\u9fff]', x['en']):
                R.append(rec(w, l, 'example', x['en'], 'format', 'Major', '英文例句中混入中文', 'high', line=ln, check='E05'))
            if not re.search(r'[\u4e00-\u9fff]', x['zh']):
                R.append(rec(w, l, 'example_zh', x['zh'], 'format', 'Major', '中文翻譯沒有中文字', 'high', line=ln, check='E06'))
            if x['en'] and x['en'][0].islower() and not x['en'].startswith(('e.g', 'iPhone', 'eBay')):
                R.append(rec(w, l, 'example', x['en'], 'grammar_surface', 'Uncertain', '例句開頭小寫', 'low', status='program_flag', line=ln, check='E07'))
            if x['en'] and not re.search(r'[.!?"”\')]$', x['en'].strip()):
                R.append(rec(w, l, 'example', x['en'], 'grammar_surface', 'Minor', '例句結尾沒有標點', 'high', line=ln, check='E08'))
            if re.search(r'\s{2,}|\s[,.;:?!]', x['en']):
                R.append(rec(w, l, 'example', x['en'], 'grammar_surface', 'Minor', '多餘空格或標點前有空格', 'high', line=ln, check='E09'))
            ratio = len(re.findall(r'[\u4e00-\u9fff]', x['zh'])) / max(1, n)
            if ratio < 0.6 or ratio > 4.5:
                R.append(rec(w, l, 'example_zh', x['zh'], 'translation_length', 'Uncertain', f'中英長度比異常（{ratio:.2f} 中文字／英文字），可能漏譯或多譯', 'low', status='program_flag', line=ln, check='E10'))
        # ---------- 5. 相關字 ----------
        selfs = {v.lower() for v in variants(w)}
        seen = set()
        my_pos = {p.rstrip('.') for s in e['senses'] for p in s['pos'].split('/')}
        my_zh = set().union(*[zh_chars(s['zh']) for s in e['senses']]) if e['senses'] else set()
        for r in e['rel']:
            if r['w'] is None:
                R.append(rec(w, l, 'related', r['raw'], 'format', 'Major', '相關字格式錯誤（應為 字(類型,中文)）', 'high', line=ln, check='R01'))
                continue
            rw = r['w'].lower()
            if r['type'] not in REL_TYPES:
                R.append(rec(w, l, 'related', r['raw'], 'relation_type_invalid', 'Major', f'相關字類型 {r["type"]!r} 不在允許清單', 'high', line=ln, check='R02'))
            if rw in selfs:
                homog = len([x for x in raw if x['w'].lower() == w.lower() or x['w'].lower() in selfs]) > 1 or r['w'] != r['w'].lower()
                if homog:
                    R.append(rec(w, l, 'related', r['raw'], 'homograph_self_link', 'Uncertain', '相關字與本字同形（同形異義字互指，可能是刻意設計；網頁點下去會回到同一個查詢頁，學生可能以為連結壞掉）', 'medium', status='program_flag', line=ln, check='R03b'))
                else:
                    R.append(rec(w, l, 'related', r['raw'], 'self_reference', 'Minor', '相關字指向自己（點下去回到同一頁）；若要提示另一個詞義，應改寫成第二條詞義行', 'high', line=ln, check='R03'))
            if rw in seen:
                R.append(rec(w, l, 'related', r['raw'], 'duplicate_related', 'Minor', '同一個相關字列了兩次', 'high', line=ln, check='R04'))
            seen.add(rw)
            if not r['zh']:
                R.append(rec(w, l, 'related', r['raw'], 'missing_field', 'Minor', '相關字沒有中文', 'high', line=ln, check='R05'))
            if r['type'] == '片語' and ' ' not in rw and '-' not in rw:
                R.append(rec(w, l, 'related', r['raw'], 'relation_type', 'Major', '標成片語但只有一個字', 'high', line=ln, check='R06'))
            in_list = rw in raw_keys
            if not in_list and ' ' not in rw:
                # 拼字疑似錯誤：與某個詞表字只差一個字母、而且不是常見英文字
                near = [k for k in raw_keys if ' ' not in k and abs(len(k) - len(rw)) <= 1 and k[0] == rw[0] and lev(k, rw) == 1]
                common = zipf_frequency(rw, 'en') if zipf_frequency else 3
                if near and common < 1.5:
                    R.append(rec(w, l, 'related', r['raw'], 'possible_typo_link', 'Major', f'相關字不在詞表，且與詞表字 {near[:3]} 只差一個字母，又不是常見英文字（Zipf {common}）', 'medium', suggested=near[0], line=ln, check='R07'))
                elif common < 1.0 and rw not in extra:
                    R.append(rec(w, l, 'related', r['raw'], 'nonword_link', 'Uncertain', f'相關字不在詞表，在一般英文語料中幾乎不存在（Zipf {common}）', 'medium', status='program_flag', line=ln, check='R08'))
            targets = by_key.get(rw, [])
            # 5a. 同義字：同字根不同字首（例：transport / export）
            if r['type'] == '同義字' and ' ' not in rw:
                sr = shared_root_diff_prefix(w.split('/')[0].split('(')[0], rw)
                if sr:
                    tz = zh_chars(r['zh'])
                    overlap = bool(tz & my_zh)
                    R.append(rec(w, l, 'related', r['raw'], 'shared_root_labeled_synonym', 'Uncertain',
                                 f'兩字共用字根 {sr[0]}，但字首不同（{sr[1]} vs {sr[2]}）；同字根不等於同義。'
                                 + ('中文詞義也沒有交集，誤標可能性高。' if not overlap else '中文詞義有交集，可能確實同義。'),
                                 'medium' if not overlap else 'low', suggested='（改列為字根行的同字根字，或刪除）',
                                 status='program_flag', line=ln, check='S01'))
                # 5b. 同義字詞性不相容
                if targets:
                    tpos = {p.rstrip('.') for t in targets for s in t['senses'] for p in s['pos'].split('/')}
                    if tpos and my_pos and not (tpos & my_pos):
                        R.append(rec(w, l, 'related', r['raw'], 'synonym_pos_mismatch', 'Uncertain',
                                     f'同義字詞性不相容：本字 {sorted(my_pos)}，{rw} {sorted(tpos)}', 'medium', status='program_flag', line=ln, check='S02'))
                # 5c. 同義字中文與本字所有詞義零交集
                tz = zh_chars(r['zh'])
                if tz and my_zh and not (tz & my_zh):
                    R.append(rec(w, l, 'related', r['raw'], 'synonym_gloss_no_overlap', 'Uncertain',
                                 f'同義字的中文「{r["zh"]}」與本字任何詞義都沒有共同中文字（可能只是換句話說，也可能誤標）', 'low',
                                 status='program_flag', line=ln, check='S03'))
            # 5d. 衍生字必須有可見的構詞關係
            if r['type'] == '衍生字' and ' ' not in rw:
                base = min(selfs, key=len)
                if not any(morph_related(s, rw) or skel_related(s, rw) for s in selfs) and not (IRR.get(base, set()) & {rw}):
                    sr = shared_root_diff_prefix(base, rw)
                    R.append(rec(w, l, 'related', r['raw'], 'derivative_no_morph_base', 'Uncertain',
                                 '標為衍生字，但看不出共同詞幹＋詞綴的構詞關係'
                                 + (f'；兩字只共用字根 {sr[0]}，應屬 Shared Root 而非 Derivative' if sr else '') , 'medium',
                                 suggested='（若只共用字根，移到字根行；若是易混淆字，改類型）', status='program_flag', line=ln, check='S04'))
            # 5d2. 政策 P1：衍生字其實是複合字
            if r['type'] == '衍生字':
                cp = next((is_compound_pair(sv, rw) for sv in selfs if is_compound_pair(sv, rw)), None)
                if cp:
                    R.append(rec(w, l, 'related', r['raw'], 'compound_labeled_derivative', 'Uncertain',
                                 f'疑似複合字（另一個組成字：{cp}）被標成衍生字；依政策 P1 應標「複合字」', 'medium',
                                 suggested=r['raw'].replace('(衍生字,', '(複合字,'), status='program_flag', line=ln, check='S09'))
            if r['type'] == '複合字':
                if not any(is_compound_pair(sv, rw) for sv in selfs):
                    R.append(rec(w, l, 'related', r['raw'], 'compound_type_unsupported', 'Uncertain',
                                 '標為複合字，但程式看不出兩字是「完整組成字」關係', 'low', status='program_flag', line=ln, check='S10'))
            # 5e. 反義字中文與本字相同
            if r['type'] == '反義字':
                tz = zh_chars(r['zh'])
                for s in e['senses']:
                    if r['zh'] and r['zh'] in s['zh'].split('；'):
                        R.append(rec(w, l, 'related', r['raw'], 'antonym_same_gloss', 'Major', f'反義字的中文與本字詞義「{r["zh"]}」相同', 'high', line=ln, check='S05'))
                        break
            # 5f. 易混淆字至少要拼字或讀音相近
            if r['type'] == '易混淆字' and ' ' not in rw:
                base = min(selfs, key=len)
                k = 0
                while k < min(len(base), len(rw)) and base[k] == rw[k]:
                    k += 1
                if lev(base, rw) > 3 and k < 3 and not base[-3:] == rw[-3:] and not tz_safe(r['zh']):
                    R.append(rec(w, l, 'related', r['raw'], 'confusable_dissimilar', 'Uncertain', '標為易混淆字，但拼字差異大（可能是語意易混淆，需確認）', 'low', status='program_flag', line=ln, check='S06'))
            # 5g. 雙向一致性
            for t in targets:
                for r2 in t['rel']:
                    if r2['w'] and r2['w'].lower() in selfs and r2['type'] and r['type'] != r2['type']:
                        pair = frozenset([r['type'], r2['type']])
                        if pair == frozenset(['同義字', '反義字']):
                            R.append(rec(w, l, 'related', r['raw'], 'relation_contradiction', 'Major',
                                         f'{w}→{rw} 是{r["type"]}，但 {t["w"]}→{r2["w"]} 是{r2["type"]}（互相矛盾）', 'high', line=ln, check='S07'))
                        elif w < t['w'] and pair & {'同義字', '反義字', '衍生字'} and pair != frozenset(['衍生字', '相關字']):
                            R.append(rec(w, l, 'related', r['raw'], 'relation_asymmetric', 'Uncertain',
                                         f'{w}→{rw} 是{r["type"]}，但 {t["w"]}→{r2["w"]} 是{r2["type"]}（雙向不一致）', 'low', status='program_flag', line=ln, check='S08'))
        # ---------- 6. 字根 ----------
        if e['root_raw']:
            if e['l'] == 'P':
                R.append(rec(w, l, 'root', e['root_raw'], 'format', 'Minor', '片語不應有字根行', 'high', line=ln, check='T01'))
            if len(e['root']) != 3:
                R.append(rec(w, l, 'root', e['root_raw'], 'format', 'Major', '字根行要剛好兩個 |', 'high', line=ln, check='T02'))
            else:
                comp, expl, fam = e['root']
                parts = [p.strip() for p in comp.split(' + ')]
                bare = []
                for p in parts:
                    mm = re.match(r'^(.+?)\((.+)\)$', p)
                    if not mm and not p.startswith('-'):
                        R.append(rec(w, l, 'root', p, 'format', 'Minor', '字根部件應寫成 部件(意思)', 'high', line=ln, check='T03'))
                    if mm:
                        bare.append(mm.group(1).strip().strip('-').lower())
                    else:
                        bare.append(p.strip('-').lower())
                famw = [f.strip() for f in fam.split(',') if f.strip()]
                # 政策 P2：同字根字欄可以留空，不再檢查 T04
                for f in famw:
                    fl = f.lower()
                    if fl in selfs:
                        R.append(rec(w, l, 'root', f, 'self_reference', 'Minor', '同字根字列了自己', 'high', line=ln, check='T05'))
                    # 家族字必須含有某個非字首字尾的部件（允許母音變化：去掉最後一個字母比對）
                    core = [b for b in bare if len(b) >= 3 and not comp_is_affix(b, parts)]
                    if core and not any(b in fl or b[:-1] in fl for b in core if len(b) >= 3):
                        R.append(rec(w, l, 'root', f, 'root_family_no_shared_part', 'Uncertain',
                                     f'同字根字 {f} 看不出含有字根部件 {core}（可能是字形變化，也可能不同源）', 'low',
                                     status='program_flag', line=ln, check='T06'))
                # 政策 P2：同字根字只共用文法性字首／字尾
                for f, shared in root_family_violations(comp, fam, selfs):
                    R.append(rec(w, l, 'root', f, 'root_family_affix_only', 'Uncertain',
                                 f'同字根字 {f} 只與本字共用字首／字尾 {shared}，不共用字根；依政策 P2 不應列入', 'medium',
                                 suggested=e['root_raw'].rsplit('|', 1)[0] + '| ' + ', '.join(x.strip() for x in fam.split(',') if x.strip() and x.strip() != f),
                                 status='program_flag', line=ln, check='T08'))
                # 拆解部件拼起來應該約等於原字
                joined = ''.join(bare)
                base = min(selfs, key=len).lower()
                if joined and lev2(joined, base) > max(3, len(base) // 2):
                    R.append(rec(w, l, 'root', comp, 'root_split_mismatch', 'Uncertain',
                                 f'部件拼起來（{joined}）與原字（{base}）差異大，拆解可能不完整或錯誤', 'low',
                                 status='program_flag', line=ln, check='T07'))
        # ---------- 7. 簡體字與中國大陸用語 ----------
        txt = e['block']
        if S2T:
            bad = sorted({c for c in txt if '\u4e00' <= c <= '\u9fff' and c not in S2T_FALSE and c not in TW_OK_CHARS and S2T.convert(c) != c})
            if bad:
                R.append(rec(w, l, 'zh_text', ''.join(bad), 'simplified_chinese', 'Major',
                             '簡體字：' + '、'.join(f'{c}→{S2T.convert(c)}' for c in bad), 'high', line=ln, check='Z01'))
        for pat, good in CTX_WRONG:
            for m in re.finditer(pat, txt):
                R.append(rec(w, l, 'zh_text', m.group(0), 'wrong_character', 'Uncertain',
                             f'「{m.group(0)}」在這個詞裡通常寫作「{good}」（同音或簡化字誤用）', 'medium', suggested=good,
                             status='program_flag', line=ln, check='Z03'))
        for k, v in MAINLAND.items():
            if k in txt:
                R.append(rec(w, l, 'zh_text', k, 'mainland_usage', 'Uncertain', f'疑似中國大陸用語「{k}」，台灣多用「{v}」', 'medium', suggested=v, status='program_flag', line=ln, check='Z02'))
        # ---------- 8. 級別異常（詞頻） ----------
        if zipf_frequency and l in '123456' and ' ' not in w:
            zf = max(zipf_frequency(v, 'en') for v in variants(w))
            if (l == '1' and zf < 3.6) or (l == '2' and zf < 3.2) or (l == '6' and zf > 5.4) or (l == '5' and zf > 5.6):
                R.append(rec(w, l, 'level', l, 'level_anomaly', 'Uncertain',
                             f'一般英文詞頻 Zipf={zf:.2f}，與 Level {l} 的預期差距大。級別來自大考中心詞表，本站不應自行更改；僅供教學提醒', 'low',
                             status='program_flag', line=ln, check='L01'))
        if l in '123456' and (w, l) not in want and not e.get('fixture'):
            R.append(rec(w, l, 'level', l, 'level_mismatch', 'Major', 'L 檔級別與 RAW 詞表不一致', 'high', line=ln, check='L02'))

    # ---------- 8b. index.html 內寫死的資料（DEMO、BKEX） ----------
    if only is None or fixtures is None:
        try:
            from wl_data import load_embedded
            emb = load_embedded()
            demo = emb['demo']
            for r in demo.get('related', []):
                raw_item = json.dumps(r, ensure_ascii=False)
                if r['type'] == '同義字' and shared_root_diff_prefix('transport', r['w'].lower()):
                    sr = shared_root_diff_prefix('transport', r['w'].lower())
                    R.append(rec('transport', 'DEMO', 'index.html DEMO.related', raw_item, 'shared_root_labeled_synonym', 'Uncertain',
                                 f'首頁示範卡：共用字根 {sr[0]}、字首不同（{sr[1]} vs {sr[2]}），同字根不等於同義', 'medium', status='program_flag', check='S01'))
                if r['type'] == '衍生字' and not morph_related('transport', r['w']):
                    R.append(rec('transport', 'DEMO', 'index.html DEMO.related', raw_item, 'derivative_no_morph_base', 'Uncertain',
                                 '首頁示範卡：標為衍生字，但看不出構詞關係', 'medium', status='program_flag', check='S04'))
            l3 = [e for e in E if e['w'] == 'transport' and e['l'] == '3']
            if l3 and {(x['w'], x['type']) for x in l3[0]['rel']} != {(x['w'], x['type']) for x in demo.get('related', [])}:
                R.append(rec('transport', 'DEMO', 'index.html DEMO', '首頁示範卡相關字與 L3.txt 不同', 'duplicate_data_source', 'Major',
                             '首頁示範卡是寫死的另一份資料，與 L3.txt 的 transport 詞條不同步', 'high', check='M10'))
        except Exception as ex_:
            R.append(rec('(index.html)', '-', 'DEMO/BKEX', str(ex_), 'parse_error', 'Uncertain', '無法解析內嵌資料', 'low', status='program_flag', check='M11'))

    # ---------- 9. 歷屆試題 ----------
    if only is None or True:
        R += exam_checks(ex, raw_keys, only)
    return R


def tz_safe(zh):
    return False


def comp_is_affix(b, parts):
    for p in parts:
        if p.lower().lstrip().startswith(b) and (p.strip().endswith('-') or p.split('(')[0].strip().endswith('-')):
            return True
        if p.split('(')[0].strip().startswith('-') and p.split('(')[0].strip().strip('-').lower() == b:
            return True
    return False


def lev2(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def exam_checks(ex, raw_keys, only):
    R = []
    years, secs, S, idx = ex['years'], ex['sections'], ex['sentences'], ex['index']
    skip = set(ex['skip'])
    only_keys = None
    if only is not None:
        only_keys = set()
        for (w, l) in only:
            only_keys |= {v.lower() for v in variants(w)}
    # 結構
    if only is None:
        R.append(rec('(exams.json)', '-', 'schema', 'sentences=[year_idx, section_idx, text]', 'exam_no_question_number', 'Major',
                     'exams.json 只記年度與大題，沒有題號，無法依題號回查原卷；「題號對應」無法驗證', 'high', check='X01'))
        for i, s in enumerate(S):
            y, sec, t = s
            if not t.strip():
                continue                                   # 已清空的句子（圖片標籤、重建後多出的舊編號）
            if not (0 <= y < len(years)) or not (0 <= sec < len(secs)):
                R.append(rec('(exams.json)', '-', f'sentence#{i}', json.dumps(s, ensure_ascii=False), 'exam_bad_index', 'Critical', '年度或大題索引超出範圍', 'high', check='X02'))
            # PDF 抽字殘留：句中出現孤立的行號／頁碼
            m = re.search(r'(?<![\d$(])\b([1-9]\d?)\b(?![\d%,.:)\-]|\s*(?:years?|percent|minutes?|hours?|days?|km|kg|people|times|st|nd|rd|th|°|million|billion|thousand|AD|BC|centur|month|week|meters?|feet|miles|dollars|grams?|cm|mm|degrees?|seconds?|pages?|of|out|-))', t)
            if m and not re.match(r'^\(?[A-J]\)', t) and not re.search(r'\b(19|20)\d\d\b', t):
                ctx = t[max(0, m.start() - 25): m.end() + 25]
                if re.search(r'[a-z] ' + m.group(1) + r' [a-z]', t) and secs[sec] not in ('綜合測驗', '文意選填'):
                    R.append(rec('(exams.json)', years[y], f'sentence#{i}', t, 'exam_bare_number', 'Uncertain',
                                 f'句中出現孤立數字「{m.group(1)}」（…{ctx}…）：可能是題號空格，也可能是 PDF 抽字殘留，需對照原卷', 'low',
                                 status='program_flag', check='X03'))
            if re.search(r'[a-z]- [a-z]', t) and not re.search(r'\b(well|self|long|short|so|non|re|co|anti|pre|post|two|three|four|five)- ', t):
                R.append(rec('(exams.json)', years[y], f'sentence#{i}', t, 'exam_text_artifact', 'Uncertain', '疑似斷行連字號未接回（例：con- tinue）', 'low', status='program_flag', check='X04'))
            if len(toks(t)) < 3 and '_' not in t and not re.match(r'^\(?[A-J]\)', t) and not t.rstrip().endswith('?'):
                R.append(rec('(exams.json)', years[y], f'sentence#{i}', t, 'exam_text_fragment', 'Uncertain', '句子過短，可能是切句錯誤或殘片', 'low', status='program_flag', check='X05'))
        nb = sum(1 for s in S if secs[s[1]] in ('綜合測驗', '文意選填') and re.search(r'[a-z,] \d{1,2} [a-z]', s[2]))
        R.append(rec('(exams.json)', '-', 'sentences', f'{nb} 句', 'exam_cloze_blank_display', 'Minor',
                     f'綜合測驗／文意選填的空格在 exams.json 裡是裸數字（例：my father cared 40 about…），共 {nb} 句；網頁直接顯示，學生可能看不懂。題號資訊其實就在這裡，可改顯示成「__40__」', 'high', check='X10'))
        # 重複句
        c = Counter((s[0], s[2]) for s in S if s[2].strip())
        for (y, t), n in c.items():
            if n > 1:
                R.append(rec('(exams.json)', years[y], 'sentence', t, 'exam_duplicate_sentence', 'Minor', f'同年度同一句出現 {n} 次', 'high', check='X06'))
    # 索引正確性：每個 key 的每一句是否真的含有該字（或其變化形），並找出「一個字同時記給兩個 key」的歧義
    tok_cache = {}
    for k, ids in idx.items():
        if only_keys is not None and k not in only_keys:
            continue
        if k not in raw_keys and k not in skip:
            # exams 的 key 可能是複數等額外形式
            pass
        for i in ids:
            if not (0 <= i < len(S)):
                R.append(rec(k, '-', 'exams.index', str(i), 'exam_bad_index', 'Critical', '指向不存在的句子', 'high', check='X07'))
                continue
            t = S[i][2]
            if i not in tok_cache:
                tok_cache[i] = set(toks(t)) | set(toks(t.replace('-', ' ').replace('—', ' ')))
            ts = tok_cache[i]
            if ' ' in k:
                continue
            fs = forms(k)
            hit = ts & fs
            if not hit:
                R.append(rec(k, years[S[i][0]], 'exams.index', t, 'exam_index_no_match', 'Uncertain',
                             f'索引說句子含「{k}」，但程式找不到該字或規則變化形（可能是不規則變化，也可能是誤配，例如 adding 被記給 ad）', 'medium', status='program_flag', check='X08'))
            else:
                # 歧義：匹配到的形式只能透過去掉 -d/-ed/-er 得到，而且另一個 key 也是這個形式的原形（例：cared → care / car）
                for h in hit:
                    if h == k or h in IRR.get(k, set()):
                        continue
                    others = [o for o in (k + 'e',) if o in raw_keys and h in forms(o) and o in idx and i in idx[o]]
                    if others and (h not in forms_strict(k) or (h == k + 'es' and (k + 'e') in raw_keys)):
                        longer = others[0]
                        if True:
                            R.append(rec(k, years[S[i][0]], 'exams.index', t, 'exam_lemma_ambiguity', 'Uncertain',
                                         f'句中的「{h}」同時被記給 {k} 與 {longer}；只能靠去掉 -d/-st/-r 才對得到 {k}，多半是 {longer} 的變化形（{k} 誤配），但仍需看句意（例：suited 其實是 suit 的過去分詞）', 'medium',
                                         suggested=f'從 index["{k}"] 移除句子 #{i}', status='program_flag', check='X09'))
    return R


def forms_strict(k):
    # 不靠「去掉 -d／-r」得到的變化形（cared 不屬於 car）
    return {k, k + 's', k + 'es', k + 'ing', k + "'s"} | IRR.get(k, set()) | ({k + k[-1] + 'ed', k + k[-1] + 'ing'} if re.search(r'[^aeiou][aeiou][bdgklmnprt]$', k) else set())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=None)
    ap.add_argument('--sample', default=None)
    ap.add_argument('--fixtures', default=None)
    a = ap.parse_args()
    D = load_all()
    only = None
    if a.sample:
        only = {(x['w'], x['l']) for x in json.load(open(a.sample, encoding='utf-8'))}
    fixtures = None
    if a.fixtures:
        from wl_data import parse_entry
        fixtures = []
        for b in open(a.fixtures, encoding='utf-8').read().strip().split('\n\n'):
            e = parse_entry(b, 'X', 0)
            e['fixture'] = True
            e['file'] = 'fixture'
            fixtures.append(e)
        only = only or set()
    R = run(D, only, fixtures)
    if a.out:
        json.dump(R, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    c = Counter((r['check_id'], r['error_type'], r['severity']) for r in R)
    for k, n in sorted(c.items()):
        print(n, *k)
    print('total', len(R))


if __name__ == '__main__':
    main()
