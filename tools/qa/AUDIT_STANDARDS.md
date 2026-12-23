# Wordloom 單字資料審查標準（Vocabulary QA Standards）v0.2

適用：L1–L6.txt、LP.txt、extra.txt、exams.json，以及 **index.html 內寫死的資料：首頁示範卡 `DEMO`、聯想積木範例 `BKEX`**（v0.1 漏列）。審查只產出報告與建議，**不直接修改正式資料**；所有修正必須經咨翰確認後才套用。

## 〇、已定案的政策（2026-12-17 咨翰決定）

| 編號 | 決定 | 內容 |
|---|---|---|
| P1 | 新增「複合字」類型（選項 1B） | 相關字類型由 6 種增為 7 種：衍生字、**複合字**、同義字、反義字、易混淆字、片語、相關字。兩個（或以上）能獨立使用的英文字組成的字（sunrise、bookshelf、football、website、wheelchair）標「複合字」；「衍生字」只留給詞幹＋詞綴或轉類（transport→transportation、happy→happiness）。複合字不論有無連字號（absent-minded、well-being）都算。 |
| P3 | 否定字首（選項 A，2026-12-18） | 本字加 un-／in-／im-／il-／ir-／dis-／non- 且意思相反（happy／unhappy、honest／dishonest），兩邊都標「反義字」。意思不是相反的（discover、undo、unlike、misunderstand、helpless）不在此列。 |
| P4 | 同源字族（選項 B，2026-12-18） | 只在拉丁文／古法文同源、不是英文加詞綴的字（poor／poverty、voice／vocal、receive／recipient），可保留「衍生字」。字源其實無關（民間字源，例如 outrage／rage、sorrow／sorry）或是平行複合字（lifetime／lifelong）才改。 |
| P2 | 同字根字欄採嚴格標準（選項 2A） | 字根行第三欄只放**共用同一個字根**的字。只共用文法性字首或字尾（en-、sur-、dis-、over-、-ize、-or、-ress、-cule、-tion⋯）的字不得列入。例外：本身有具體意思的構詞成分（kilo- 千、micro- 小、tele- 遠、auto- 自己、bio- 生命、geo- 地、photo- 光、phone 聲音、graph／gram 寫、meter 測量、scope 看、thermo- 熱、mono- 單一、multi- 多、tri- 三⋯），可以列共用它的字。找不到可靠同字根字時，第三欄留空，不硬湊。字源不同但拼字相同者（airport 的 port＝港口 vs transport 的 port＝搬運）不得列為同字根。 |
| — | 第 3 項（重建 exams.json）、第 4 項（冒犯性用語） | 尚未決定 |

## 一、四層審查與標記方式

| 層 | method / verification_status | 誰做 | 能下的結論 |
|---|---|---|---|
| 1 程式檢查 | `program` / `program_detected`（規則上必錯）或 `program_flag`（啟發式） | `tools/qa/auto_checks.py` | 只有格式、缺漏、自我指向這類「規則必錯」可給 Critical/Major/Minor；其餘一律 `Uncertain`＋`pending_review` |
| 2 模型判斷 | `model` / `model_judgment` | 語言模型逐字閱讀 | 可給嚴重度，但 `reference_url` 為空，視為**未驗證** |
| 3 外部查證 | `model` / `externally_verified` | 實際開啟字典頁面 | `reference_url` 只能填**本次實際讀取成功**的網址；讀取失敗的不得列出 |
| 4 人工確認 | `review_status = approved / rejected / modified` | 咨翰 | 只有這一層可以把建議變成正式修改 |

`review_status` 預設一律 `pending_review`。無法確認的項目 `severity = Uncertain`，不得寫成錯誤。

## 二、嚴重程度

- **Critical**：學生照著學會直接答錯或寫錯（詞義錯、詞性錯、例句文法錯、反義字其實同義）；或網頁查不到內容。
- **Major**：明顯誤導（語意關係標錯，如同字根被標成同義字、無構詞關係被標成衍生字；字根拆解錯；漏掉學測常考核心詞義；中英例句語意不一致）。
- **Minor**：不影響理解但應修正（例句重複、標點、用語不夠自然、相關字中文不精準）。
- **Pass**：已逐項檢查且無問題。
- **Uncertain**：有疑點但現有資料或來源無法確認，需要人工或外部查證。

## 三、逐字檢查項目（10 項）

1. **中文釋義**：意思正確；台灣繁體字與台灣用語（軟體、影片、網路、計程車；不可用視頻、軟件、信息、質量〔指品質時〕）。注意 `占／佔`、`污／汙` 在台灣皆為正字，**不得**當簡體字報錯。
2. **詞性對應**：每一行的詞性要和中文意思的詞類一致（adj. 對應「⋯的」、adv. 對應「⋯地」或狀態副詞）；不存在的詞性（例：把 `alive` 標成 n.）是 Critical。
3. **英文例句**：文法正確、自然、符合母語者用法；目標字使用的詞義要是詞義欄列出的意思。
4. **中英一致**：中文翻譯不漏譯關鍵資訊、不添加英文沒有的意思；時態與否定要對應。
5. **近義字**：詞性相容，且至少在一個**特定詞義**上可互換（標示的中文要指出是哪個詞義）。
6. **反義字**：在同一個語意維度上相反（hot/cold），且詞性相同。
7. **衍生字**：必須有真正的構詞關係（同一詞幹加詞綴或轉類）。
8. **字首、字根、字尾、字源**：只寫可靠字源；部件意思必須與字源相符；同字根字必須來自同一個拉丁／希臘字根，**不能**只是拼字相同（passport 的 port＝港口，transport 的 port＝搬運）。
9. **搭配詞**：用法欄的搭配必須是自然英文（例：make a decision，不是 do a decision）。
10. **過度簡化**：給高中生的提醒不可錯誤概括（例：「a 用在子音字母前」→ 應為「子音發音前」）。

## 四、語意關係嚴格定義

| 關係 | 本站類型 | 成立條件 | 反例（不可這樣標） |
|---|---|---|---|
| Synonym 同義 | 同義字 | 詞性相容，至少一個特定詞義可在句中互換而意思不變 | transport ≠ export（export 只是「運到國外賣」，對學生而言是下位詞／同字根字） |
| Antonym 反義 | 反義字 | 同一語意維度相反，詞性相同 | import 不是 transport 的反義字（import 的反義是 export） |
| Derivative 衍生 | 衍生字 | 同一詞幹＋詞綴（transport → transportation）或轉類 | passport 不是 transport 的衍生字；sunrise 是複合字；shelves 是複數（屈折變化，不列）；ID 是縮寫 |
| Compound 複合 | 複合字（P1） | 由兩個以上可獨立使用的字組成（sun + rise、book + shelf、wheel + chair） | fourteen（-teen 是字尾）、civilian（-ian 是字尾）、microorganism（micro- 是構詞成分，算衍生字） |
| Word Family 詞族 | 衍生字／相關字 | 同一詞幹的所有形式（strong, strength, strengthen） | 只是主題相同的字 |
| Shared Root 同字根 | 字根行的同字根字 | 來自同一個古典字根且字源可查 | 拼字巧合（passport 的 port 是 portus） |
| Confusable 易混淆 | 易混淆字 | 拼字、發音或用法容易混淆（affect/effect、imply/infer） | 只是同主題 |
| Collocation 搭配 | 片語／用法欄 | 自然固定搭配 | 直翻的中式英文 |
| Thematic 主題聯想 | 相關字 | 同主題但無上述關係 | — |

**禁止**因拼字相似、共同主題或共同字根，就判定為同義字或衍生字。本站有 7 種類型（P1 後）；Word Family、Shared Root、Collocation、Thematic 在現行格式中分別對應「衍生字／字根行／片語或用法欄／相關字」。審查時先判斷真正關係，再對應到現行類型。

## 五、查證原則

- 優先來源：Cambridge Dictionary、Oxford Learner's Dictionaries、Merriam-Webster（含 Thesaurus）、Etymonline、WordNet、大考中心官方試題與詞彙表。
- 只有**本次實際讀取成功**的頁面才可列為 `reference_url`、`verification_status = externally_verified`。讀取失敗（例如 Cambridge 回傳錯誤）就寫明失敗，不列網址。
- 來源之間不一致時（例：Merriam-Webster Thesaurus 在廣義 send 的意思下列出 export），照實寫出，並依「對高中生是否會誤導」下判斷。
- 不得為了增加資料量杜撰相關字或字根；沒把握就建議刪除，而不是改成另一個猜測。
