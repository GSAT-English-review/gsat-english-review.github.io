# 英霸 Wordloom（原名：學測七千單字查詢）

網站名稱：中文「英霸」、英文「Wordloom」；入口頁標題「學測英文複習」。分頁標題、主畫面名稱（manifest、apple-mobile-web-app-title）都用這個名字；七千單字區的標題仍是「學測七千單字查詢」。網址不改。

給台灣準備學測的高中生查單字的靜態網站，部署在 GitHub Pages：https://gsat-english-review.github.io/
作者是英文家教黃咨翰。回覆一律用台灣繁體中文。

## 網址
- 正式網址：https://gsat-english-review.github.io/（GitHub 組織 GSAT-English-review、repo `gsat-english-review.github.io`；本機 remote 名稱 `neworg`）。
- 2026-12 已從舊網址 https://aaronhuang1006-debug.github.io/vocab-7000/ 搬過來，學生都已搬完，搬家功能已移除。舊 repo 只留轉址頁：開啟後清掉舊的離線快取並轉到新網址（保留 # 後面的內容，舊的單字連結仍可用）。之後只推新 repo。

## 檔案
- 入口頁：沒有網址 hash 時先顯示選單（`showPortal`），四張卡片「七千單字查詢」（`goHome`）、「歷年翻譯回顧」、「聯想積木」、「作文架構與句型」；`body[data-mode]`＝portal／vocab／trans／blocks／write，翻譯模式會隱藏級別按鈕與搜尋框。頁首「首頁」與標題都回到選單。
- `trans.json`：108–115 學測中譯英 16 題（年度 y、題號 n、中文 zh、參考譯法 ans、其他譯法 alt、句構拆解 st（`[英文片段, 角色, 說明]`，角色 S 主詞／V 動詞／O 受詞／C 補語／M 修飾語／J 連接詞，片段用空格接起來必須等於 ans，網頁用它把參考譯法上色）、逐段拆解 seg、重點單字 words、文法重點 grammar、常見錯誤 errs）。參考譯法與詳解為本站撰寫，非大考中心官方答案，頁面上有註明。之後加新年度的題目，照同樣格式加在檔案裡即可。每題另有 terms（`[中文, 英文, 說明]`，題目中看得懂中文卻想不到英文的說法），彙整成「歷年翻譯詞彙」頁，可搜尋、可遮住英文自我測驗（`flags.termHide`）。網址：`#trans`（年度列表）、`#ty115`（該年度兩題＋本年度詞彙）、`#t115-1`（單題）、`#tterms`（歷年翻譯詞彙）；學生的譯文草稿、「看過詳解」與每次作答紀錄（`att[題號] = [{t 時間, text 譯文, m 各意群自評 2/1/0}]`）存在 localStorage `vocab7000.trans.v1`。批改＝逐段自動判分＋對不到的才自評，換算 4 分：每題的 `ok` 與 seg 對應，列出每個意群可接受的說法（樣式語法：空格分字、a/b 擇一、`x?` 可省略、`!x` 後面不能接 x、`*` 任意字尾、`_` 連成多字、`~` 隔 0–4 字、`~~` 隔 0–8 字，見 index.html `okRe`）；`es` 標出每個 errs 屬於哪一段。對到 ok → 2 分，偵測到該段的常見錯誤 → 1 分，都對不到 → 請學生自評；學生按的按鈕會覆蓋自動結果（`m` 只存學生自己按的）。大寫開頭的錯誤寫法只比對句首。每題 alt 有 4 個其他譯法。改 ok／alt 後要確認 ans 與所有 alt 都能自動拿滿分（測試腳本放在 tools/ 外的工作區，必要時重寫：把每個 ans/alt 丟進 autoMarks 檢查全為 2）。沒有 AI 批改（靜態網站無伺服器）。統計事件 `trans-115-1`（看詳解）、`trans-try-115-1`（送出作答）。
- 作文架構與句型（入口第四張卡片，`body[data-mode=write]`）：`writing.json` 由 `tools/gen_writing.py` 產生（`python3 tools/gen_writing.py writing.json`，內容改在腳本裡，腳本會檢查角色與年份是否一致）。9 個段落任務 `mods`（描述圖片、敘述發展、經驗舉例、說明原因、說明影響、表達看法、做選擇、解決方法、介紹特色），每個有 `frame`（[角色, 這一步要做什麼]）、`sents`（[英文, 中文, 用法提醒, 角色, 程度]，程度 1 基礎／2 進階／3 高分，網頁同一步驟內依程度排序；腳本會檢查每個步驟每種程度至少兩句；第二批句型寫在 `tools/writing_more_sents.py`，產生時接在各模組最後；`[ ]` 是要學生自己填的地方，網頁顯示成色塊、點了不查字）、常見失分 `traps`；另有連接詞 `links`、地雷句 `avoid`、108–115 拆題 `prompts`（題目是本站摘要，不是原文）。每一年都有自己的範文 `prompts[].essay`（基礎／進階／高分三版，各兩段），寫在 `tools/writing_essays.py`，依該年題目與圖片內容撰寫（2026-12 看過原卷圖片重寫；之前各任務頁的範例段落是借用別年題目、圖片細節靠猜，已停用）；每句標「任務id:步驟」，腳本會檢查任務屬於該段題目、每段要求的任務都寫到、全文至少 120 字。段落任務頁的「歷屆範文」直接從各年範文取出該任務那一段，不另外寫。網址：`#write`、`#w-模組id`、`#wy115`、`#wsent`（句型總覽）、`#wfav`（收藏）、`#wtools`（連接詞與地雷句）。收藏存在 localStorage `vocab7000.write.v1`（`fav["模組id-序號"]`），所以 **sents 只能加在各模組最後，不可插入或重排**，否則收藏會對錯句子。頁面上方可選「全部／基礎／進階／高分」（`flags.wLv`，只用 CSS 隱藏，不重畫）。統計事件 `write`、`write-lv1`…、`write-模組id`、`write-y115`、`write-tools`、`write-fav`。
- `index.html`：整個網頁（搜尋、中文反查、排版、發音），詞表與級別以 `RAW` 字串內嵌在 script 裡（每行 `headword|level|同形異義標記`，共 6,371 行）。
- `L1.txt`–`L6.txt`：各級單字內容，網頁依查詢的級別用 `fetch("L{n}.txt")` 載入並解析。
- 首頁示範卡（`goHome` → `showDemo`，transport）：先顯示 `index.html` 內的 `DEMO` 備用內容，再換成 `L3.txt` 的正式詞條。`DEMO` 只是離線備用，改 transport 詞條時請一併用 L3.txt 重新產生（2026-12 起；之前兩份不同步，首頁曾把 passport 標成衍生字、export 標成同義字）。
- `LP.txt`：591 個學測常考片語的內容（headword 行寫成 `phrase | P`，沒有字根行）。片語清單在 `tools/phrases_list.txt`，也以 `phrase|P|` 的形式加在 `index.html` 的 `RAW` 詞表後面；網頁把片語當成等級「P」處理，所以搜尋、單字本、字卡、單字表都通用。片語 headword 裡的 sb／sth／one's／oneself 只放在兩段固定字之間。
- `exams.json`：108–115 學測歷屆試題比對結果（每個詞條出現在哪一年、哪個大題、哪一句），由 tools/exam_index.py 從試卷 PDF 文字產生（`python3 exam_index.py <試卷txt資料夾> exams.json phrases_list.txt`，需要旁邊有 words.json）；比對時略過閱讀測驗題目固定句型；170 個功能詞（冠詞、代名詞、介系詞、連接詞、be／助動詞等）列在 `skip`，不列出歷屆試題。2026-12 修正：①還原字形時不再把 cared／sites／stripes／United／adding 配給 car／sit／strip／unit／ad（`lemmas()`，例外 `KEEP_SHORT`）；②綜合測驗、文意選填、篇章結構、混合題的空格題號標成 `__40__`（題號範圍從原卷說明讀出，日期與單位不轉換）。`words.json` 不在 repo 裡：用 RAW 的 L1–L6 詞條（不含片語）產生 `[{"w":headword}]` 即可重現。2026-12 第二次修正：抽字遺失的空格號碼已補回（`tools/qa/restore_blanks.py`，對照 `pdftotext -layout` 的原卷文字）；雙欄或語序錯亂的段落、混在一起的選項、地圖與店名等圖片標籤已修正或清空（`tools/qa/repair_exam_text.py`，雙欄段落用依座標分欄的文字）。清空的句子留空字串、沿用原編號，不會對到任何字。`tools/qa/exam_source_check.py` 比對每一句都能在原卷（raw／-layout／分欄任一）找到。重新產生 exams.json 時，要用 -layout 文字（單欄段落才會保留空格號碼），雙欄頁面另外處理。
- `extra.txt`：例句與歷屆試題裡出現、但不在 Level 1–6／片語表的 1,193 個字的簡要解釋（`字<TAB>詞性. 中文`，含人名地名），點字查詢查不到詞表時才載入。之後新增或修改例句、更新歷屆試題時，句子裡若出現新的詞表外單字，要補進這個檔案。
- `qr.js`：QR code 產生器（qrcode-generator 1.4.4，MIT），只在單字本按「產生轉移連結」時載入。
- `sw.js`、`manifest.webmanifest`、`icon-*.png`、`apple-touch-icon.png`：讓網站可加入手機主畫面（PWA）並離線使用。
- 使用統計：GoatCounter（https://vocab7000.goatcounter.com，帳號是咨翰的），`index.html` 裡的 `GC_CODE` 與 `track()` 會送出 `word-…`、`phrase-…`、`list-L1`…`list-LP`、`root-…`、`zh-…`（中文反查）、`tap-…`（點例句／歷屆試題裡的字）、`review` 事件；不用 cookie、不追蹤個人。只在 github.io 上啟用，本機測試不會送出。
- 點字查詢：例句（`.ex .en`）與歷屆試題句子（`.exsen`）裡的字可以點，上方跳出 `#peek` 小卡（級別、前 3 個詞義、發音、看完整解釋、加入單字本）；用 `resolveWord()` 把變化形導回原形（`IRR` 不規則表＋`lemmaCandidates`）；詞表查不到時用 `resolveExtra()` 查 `extra.txt`，標「詞表外」，統計事件為 `tap-x-…`。
- 中文反查：輸入中文時，網頁載入全部 L?.txt／LP.txt，比對詞義行 `|` 前面的中文（以；、，／分詞），不比對用法欄；結果頁網址為 `#zh=中文`。不懂中文同義詞，所以詞義的中文寫法會直接影響查不查得到。
- 聯想積木：學生從一個字開始，把聯想到的字一塊一塊接成樹狀（`showBlocksList`／`showBoard`），每塊記錄字、詞表 key、中文、與上一塊的關係（同義／反義／衍生／複合／易混淆／片語／搭配詞／相關／我的聯想；詞表外的字可在積木選單自己寫中文）；接新積木時會列出網站資料裡該字的相關字供一鍵接上，也可用英文或中文搜尋、或輸入詞表外的字（中文取自 extra.txt）。存在 localStorage `vocab7000.blocks.v1`。網址 `#blocks`、`#b-代號`。點進來先看範例分頁（`#blocks`，依 `BXG` 分組），「我的積木」分頁是 `#bmine`。內建 17 組範例（`BKEX`，網址 `#bx-1`…，新範例加在最後以免舊連結錯位）只能看、可「複製這組，接著拼」；範例裡的字必須是詞表寫法。單字頁「相關字」標題旁可「用這個字拼聯想積木」。
- 單字本存在學生瀏覽器的 localStorage（`vocab7000.book.v1`），沒有伺服器。不要改這個 key 或網站網址，否則學生的單字本會消失。
- 單字本分級：單字本上方有「全部／L1–L6／片語」按鈕（`flags.bookLv` 記住選擇），「全部」時依級別分組；兩個級別都有的字（如 bear）算在較低的那一級（`bookLvOf`）；開始複習只複習目前選的級別。
- 單字本轉移（換手機用）：轉移連結 `#import=V7K2.…`，每個字 10 個字元（詞表位置＋熟練度＋加入日＋複習日），詞表位置用 `index.html` 內 `IDX` 的原始順序並附檢查碼；所以 **RAW 新增詞條只能加在最後，不可插入或重排**，否則舊連結會失效。舊的 `V7K1.` 代碼仍可匯入。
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
- 相關字類型只能是：衍生字、複合字、同義字、反義字、易混淆字、片語、相關字；括號內用半形逗號。衍生字用於「詞幹＋詞綴」或轉類（transport→transportation、happy→happiness），也可用於只在拉丁文／古法文同源的字族（poor／poverty、voice／vocal）；加否定字首而意思相反的字（happy／unhappy、honest／dishonest）標反義字，雙向一致；兩個能獨立使用的字組成的字（sunrise、bookshelf、website）標複合字（2026-12 決定）。
- 字根行第三欄（同字根字）只放共用同一字根的字，不放只共用字首或字尾的字（surface 不列 surpass）；kilo-、micro-、tele- 這類有具體意思的構詞成分可例外。找不到可靠的就留空（`字根: ⋯ | 說明 | `），網頁會自動不顯示（2026-12 決定）。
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
