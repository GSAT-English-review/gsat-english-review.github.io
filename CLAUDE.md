# 學測七千單字查詢

給台灣準備學測的高中生查單字的靜態網站，部署在 GitHub Pages：https://aaronhuang1006-debug.github.io/vocab-7000/
作者是英文家教黃咨翰。回覆一律用台灣繁體中文。

## 搬家（進行中）
- 新網址：https://gsat-english-review.github.io/（GitHub 組織 GSAT-English-review、repo `gsat-english-review.github.io`）。舊網址 https://aaronhuang1006-debug.github.io/vocab-7000/ 在過渡期繼續運作。
- 兩邊用同一份程式。舊網址（`OLD_SITE`）上方顯示搬家提示（`#moveBar`），按鈕把單字本（V7K2 代碼）＋翻譯作答紀錄（base64 JSON）打包成 `NEW_HOME#move=代碼~翻譯資料`；新網址開啟後確認合併（`showMoveImport`／`doMove`）。測試時在網址加 `?oldsite=1` 模擬舊網址。統計事件：`old-site-open`（有人打開舊網址）、`move-go`（按了搬家）、`move-done`（新網址完成合併），用來判斷什麼時候可以停用舊網址。
- 兩個 repo 都要推：舊 repo `aaronhuang1006-debug/vocab-7000` 與新 repo `GSAT-English-review/gsat-english-review.github.io` 內容保持一致（本機 vocab-7000 的 remote `neworg` 指向新 repo）。
- 不可以把舊網址直接轉到新網址：舊頁面打不開，學生資料就拿不出來。

## 檔案
- 入口頁：沒有網址 hash 時先顯示選單（`showPortal`），兩張卡片「七千單字查詢」（`goHome`）與「歷年翻譯回顧」；`body[data-mode]`＝portal／vocab／trans，翻譯模式會隱藏級別按鈕與搜尋框。頁首「首頁」與標題都回到選單。
- `trans.json`：108–115 學測中譯英 16 題（年度 y、題號 n、中文 zh、參考譯法 ans、其他譯法 alt、句構拆解 st（`[英文片段, 角色, 說明]`，角色 S 主詞／V 動詞／O 受詞／C 補語／M 修飾語／J 連接詞，片段用空格接起來必須等於 ans，網頁用它把參考譯法上色）、逐段拆解 seg、重點單字 words、文法重點 grammar、常見錯誤 errs）。參考譯法與詳解為本站撰寫，非大考中心官方答案，頁面上有註明。之後加新年度的題目，照同樣格式加在檔案裡即可。每題另有 terms（`[中文, 英文, 說明]`，題目中看得懂中文卻想不到英文的說法），彙整成「歷年翻譯詞彙」頁，可搜尋、可遮住英文自我測驗（`flags.termHide`）。網址：`#trans`（年度列表）、`#ty115`（該年度兩題＋本年度詞彙）、`#t115-1`（單題）、`#tterms`（歷年翻譯詞彙）；學生的譯文草稿、「看過詳解」與每次作答紀錄（`att[題號] = [{t 時間, text 譯文, m 各意群自評 2/1/0}]`）存在 localStorage `vocab7000.trans.v1`。批改＝自動檢查（比對 errs 的錯誤寫法、words 重點字、句首大寫、句尾標點、長度）＋依 seg 意群自評換算 4 分；沒有 AI 批改（靜態網站無伺服器）。統計事件 `trans-115-1`（看詳解）、`trans-try-115-1`（送出作答）。
- `index.html`：整個網頁（搜尋、中文反查、排版、發音），詞表與級別以 `RAW` 字串內嵌在 script 裡（每行 `headword|level|同形異義標記`，共 6,371 行）。
- `L1.txt`–`L6.txt`：各級單字內容，網頁依查詢的級別用 `fetch("L{n}.txt")` 載入並解析。
- `LP.txt`：591 個學測常考片語的內容（headword 行寫成 `phrase | P`，沒有字根行）。片語清單在 `tools/phrases_list.txt`，也以 `phrase|P|` 的形式加在 `index.html` 的 `RAW` 詞表後面；網頁把片語當成等級「P」處理，所以搜尋、單字本、字卡、單字表都通用。片語 headword 裡的 sb／sth／one's／oneself 只放在兩段固定字之間。
- `exams.json`：108–115 學測歷屆試題比對結果（每個詞條出現在哪一年、哪個大題、哪一句），由 tools/exam_index.py 從試卷 PDF 文字產生（`python3 exam_index.py <試卷txt資料夾> exams.json phrases_list.txt`，需要旁邊有 words.json）；比對時略過閱讀測驗題目固定句型；170 個功能詞（冠詞、代名詞、介系詞、連接詞、be／助動詞等）列在 `skip`，不列出歷屆試題。
- `extra.txt`：例句與歷屆試題裡出現、但不在 Level 1–6／片語表的 1,193 個字的簡要解釋（`字<TAB>詞性. 中文`，含人名地名），點字查詢查不到詞表時才載入。之後新增或修改例句、更新歷屆試題時，句子裡若出現新的詞表外單字，要補進這個檔案。
- `qr.js`：QR code 產生器（qrcode-generator 1.4.4，MIT），只在單字本按「產生轉移連結」時載入。
- `sw.js`、`manifest.webmanifest`、`icon-*.png`、`apple-touch-icon.png`：讓網站可加入手機主畫面（PWA）並離線使用。
- 使用統計：GoatCounter（https://vocab7000.goatcounter.com，帳號是咨翰的），`index.html` 裡的 `GC_CODE` 與 `track()` 會送出 `word-…`、`phrase-…`、`list-L1`…`list-LP`、`root-…`、`zh-…`（中文反查）、`tap-…`（點例句／歷屆試題裡的字）、`review` 事件；不用 cookie、不追蹤個人。只在 github.io 上啟用，本機測試不會送出。
- 點字查詢：例句（`.ex .en`）與歷屆試題句子（`.exsen`）裡的字可以點，上方跳出 `#peek` 小卡（級別、前 3 個詞義、發音、看完整解釋、加入單字本）；用 `resolveWord()` 把變化形導回原形（`IRR` 不規則表＋`lemmaCandidates`）；詞表查不到時用 `resolveExtra()` 查 `extra.txt`，標「詞表外」，統計事件為 `tap-x-…`。
- 中文反查：輸入中文時，網頁載入全部 L?.txt／LP.txt，比對詞義行 `|` 前面的中文（以；、，／分詞），不比對用法欄；結果頁網址為 `#zh=中文`。不懂中文同義詞，所以詞義的中文寫法會直接影響查不查得到。
- 單字本存在學生瀏覽器的 localStorage（`vocab7000.book.v1`），沒有伺服器。不要改這個 key 或網站網址，否則學生的單字本會消失。
- 單字本分級：單字本上方有「全部／L1–L6／片語」按鈕（`flags.bookLv` 記住選擇），「全部」時依級別分組；兩個級別都有的字（如 bear）算在較低的那一級（`bookLvOf`）；開始複習只複習目前選的級別。
- 單字本轉移：轉移連結 `#import=V7K2.…`，每個字 10 個字元（詞表位置＋熟練度＋加入日＋複習日），詞表位置用 `index.html` 內 `IDX` 的原始順序並附檢查碼；所以 **RAW 新增詞條只能加在最後，不可插入或重排**，否則舊連結會失效。舊的 `V7K1.` 代碼仍可匯入。
- 詞表來源是大考中心高中英文參考詞彙表的舊版（每級約 1,080 字）。不要換成 111 學年度新版。

## 內容格式（每個字一段，段與段之間空一行）
```
headword | L級別
詞性. 中文意思 | 常考搭配、句型或易錯點（可空，但 | 要保留）
例: 英文例句 | 中文翻譯
相關: 字(類型,中文) / 字(類型,中文)
字根: 部件(意思) + 部件(意思) | 說明 | 同字根字1, 同字根字2
```
- headword 必須與 `index.html` 內 `RAW` 詞表的寫法一字不差，否則網頁查不到。
- 「易錯：」「注意：」這類提醒寫在詞義行 `|` 後面的用法欄，不要另起一行詞義。
- 詞性只能用 n. v. adj. adv. prep. conj. pron. aux. art. interj. num.；一字多義分行，最常用的在前。
- 相關字類型只能是：衍生字、同義字、反義字、易混淆字、片語、相關字；括號內用半形逗號。
- 字根只寫有可靠字源的；基礎字或不確定時整行省略，不可編造。
- 中文用台灣用語，不可出現簡體字或中國大陸用語。

## 工具
- `tools/xcheck.py`：內容交叉比對（格式、詞表對應、簡體字、例句、相關字矛盾），改內容後先跑一次；說明見檔案開頭。
- `tools/REVIEW_BRIEF.md`：語義審查的子代理指示。2026-11 已用 14 個子代理全面審過 6,962 個詞條並修正 57 處；要再審時把詞條切成約 500 個一份，照這份指示產出 jsonl，人工確認後再套用。
- 直接修改 repo 裡的 `index.html` 與 `L?.txt`／`LP.txt` 即可（`index.html` 就是完成品，沒有另外的建置步驟）。

## 工作流程
- 改動網頁或內容後，先用 `python3 -m http.server` 在本機開 http://localhost:8000 測試（直接雙擊 index.html 會因為無法 fetch 而查不到詞義）。
- **改了任何網站檔案（尤其 L?.txt、index.html）都要把 `sw.js` 的 `VERSION` 加 1**，否則已安裝到主畫面的學生會一直看到舊的快取內容。
- 咨翰確認後再 commit 並 push 到 main；GitHub Pages 約 1–2 分鐘後更新，學生端即生效。
- 學生正在使用這個網站：push 前要確認所有查詢仍正常，不要推上未經確認的改動。

## 已知可改進
- 字根行比例：L4 約 44%、L5 約 26%（偏少）、L6 約 56%。
- 少數例句跨字重複（約 27 組）或長度偏長／偏短。
- 語義審查採「沒把握不報」，仍可能有少數錯誤，靠使用回報補正。
- 中文反查不懂同義詞（例如查「開心」找不到 happy），可依統計中的 `zh-…` 事件補常見說法。
