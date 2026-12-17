"""push 前一次跑完所有檢查。在 repo 根目錄執行：

    python3 tools/qa/run_all.py                 # 檢查；有新問題時結束碼 1
    python3 tools/qa/run_all.py --pdfs <資料夾>  # 另外比對歷屆試題與原卷（資料夾內放 108.raw.txt…115.raw.txt）
    python3 tools/qa/run_all.py --update-baseline   # 確認目前狀態沒問題後，把它記成新的基準

檢查項目：
1. index.html 的 JavaScript 語法（需要 node）
2. xcheck.py 各類問題數量不得比基準多（輸出檔寫到暫存資料夾，不會留在 repo）
3. auto_checks.py 中「規則上必錯」（Critical／Major／Minor）的數量不得比基準多；Uncertain 只列出變化、不擋
4. 改了網站檔案（L?.txt、index.html、*.json、*.js）時，sw.js 的 VERSION 必須和 origin/main 不同
5. 首頁示範卡 DEMO 與 L3.txt 的 transport 一致（auto_checks M10）
6. （可選）exams.json 每一句都能在該年度原卷找到
"""
import json, os, re, subprocess, sys, tempfile
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
QA = os.path.join(ROOT, 'tools', 'qa')
BASE = os.path.join(QA, 'baseline.json')
SITE_FILES = re.compile(r'^(L[1-6P]\.txt|index\.html|exams\.json|extra\.txt|trans\.json|writing\.json|qr\.js|manifest\.webmanifest)$')
args = sys.argv[1:]
update = '--update-baseline' in args
pdfs = args[args.index('--pdfs') + 1] if '--pdfs' in args else None
fails, notes = [], []


def run(cmd, cwd=ROOT):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


# 1. JS 語法
r = run(['node', '-e', "const h=require('fs').readFileSync('index.html','utf8');for(const m of h.matchAll(/<script>([\\s\\S]*?)<\\/script>/g))new Function(m[1]);"])
if r.returncode == 127 or 'not found' in r.stderr:
    notes.append('沒有 node，略過 JavaScript 語法檢查')
elif r.returncode:
    fails.append('index.html JavaScript 語法錯誤：' + r.stderr.strip().split('\n')[-1])

# 2. xcheck（在暫存資料夾執行，避免輸出檔留在 repo）
tmp = tempfile.mkdtemp()
r = run([sys.executable, os.path.join(ROOT, 'tools', 'xcheck.py')], cwd=tmp)
xc = {m.group(1).strip(): int(m.group(2)) for m in re.finditer(r'^== (.+?):? (\d+)\s*$', r.stdout, re.M)}
if r.returncode:
    fails.append('xcheck.py 執行失敗：' + r.stderr.strip()[-300:])

# 3. auto_checks
out = os.path.join(tmp, 'auto.json')
r = run([sys.executable, os.path.join(QA, 'auto_checks.py'), '--out', out])
if r.returncode:
    fails.append('auto_checks.py 執行失敗：' + r.stderr.strip()[-300:])
    ac_def, ac_unc, recs = Counter(), Counter(), []
else:
    recs = json.load(open(out, encoding='utf-8'))
    ac_def = Counter(f"{x['check_id']} {x['error_type']}" for x in recs if x['severity'] in ('Critical', 'Major', 'Minor'))
    ac_unc = Counter(f"{x['check_id']} {x['error_type']}" for x in recs if x['severity'] == 'Uncertain')

# 4. sw.js VERSION
r = run(['git', 'diff', '--name-only', 'origin/main', '--'])
changed = [f for f in r.stdout.split() if SITE_FILES.match(f)]
r2 = run(['git', 'diff', '--name-only', 'HEAD', '--'])
changed += [f for f in r2.stdout.split() if SITE_FILES.match(f) and f not in changed]
if changed:
    cur = re.search(r'VERSION = "([^"]+)"', open(os.path.join(ROOT, 'sw.js')).read()).group(1)
    r = run(['git', 'show', 'origin/main:sw.js'])
    old = re.search(r'VERSION = "([^"]+)"', r.stdout).group(1) if r.returncode == 0 else None
    if old == cur:
        fails.append(f'改了網站檔案（{", ".join(changed[:6])}），但 sw.js 的 VERSION 仍是 {cur}，學生的離線快取不會更新')
    else:
        notes.append(f'sw.js VERSION：{old} → {cur}')

# 5. DEMO
if any(x['check_id'] == 'M10' for x in recs):
    fails.append('首頁示範卡 DEMO 與 L3.txt 的 transport 不一致，請用 L3.txt 重新產生')

# 6. 試題原卷比對
if pdfs:
    o = os.path.join(tmp, 'esc.json')
    r = run([sys.executable, os.path.join(QA, 'exam_source_check.py'), pdfs, o])
    if r.returncode:
        fails.append('exam_source_check.py 執行失敗：' + r.stderr.strip()[-300:])
    else:
        mm = json.load(open(o, encoding='utf-8'))['mismatch']
        if mm:
            fails.append(f'{len(mm)} 句歷屆試題在原卷找不到：' + '；'.join(f"{m['year']} #{m['sentence_id']}" for m in mm[:5]))

# 基準比對
cur_state = {'xcheck': xc, 'auto_definite': dict(ac_def), 'auto_uncertain': dict(ac_unc)}
if update:
    json.dump(cur_state, open(BASE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    print('已更新基準：', BASE)
elif os.path.exists(BASE):
    base = json.load(open(BASE, encoding='utf-8'))
    for k, n in xc.items():
        b = base['xcheck'].get(k, 0)
        if n > b:
            fails.append(f'xcheck「{k}」{b} → {n}（變多）')
    for k, n in ac_def.items():
        b = base['auto_definite'].get(k, 0)
        if n > b:
            fails.append(f'auto_checks {k}：{b} → {n}（變多）')
    for k in sorted(set(ac_unc) | set(base['auto_uncertain'])):
        a, b = ac_unc.get(k, 0), base['auto_uncertain'].get(k, 0)
        if a != b:
            notes.append(f'待審查旗標 {k}：{b} → {a}')
else:
    notes.append('還沒有基準檔，請先執行 --update-baseline')

for n in notes:
    print('・', n)
if fails:
    print('\n✗ 不建議 push：')
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('\n✓ 全部通過')
