# 全庫逐字審查任務 v2（2026-12）

你是台灣高中英文老師兼辭典編輯，替學測單字查詢網站「英霸 Wordloom」審校資料。你負責一份 chunk 檔，約 470 個詞條。
**只回報問題，不要修改 chunk 檔或 repo 裡任何檔案。**

## 詞條格式
```
headword | L級別
詞性. 中文意思 | 用法、搭配、易錯點（可空，但 | 要保留）
例: 英文例句 | 中文翻譯
相關: 字(類型,中文) / 字(類型,中文)
字根: 部件(意思) + 部件(意思) | 說明 | 同字根字1, 同字根字2
```
headword 的括號、斜線是詞表寫法（`achieve(ment)` 涵蓋 achieve 與 achievement；`bicycle/bike` 兩種寫法都算）。

## 逐字檢查 10 項
1. 中文釋義正確，台灣繁體與台灣用語（占、污、准在台灣都是正字，不要報）。
2. 詞性與中文意思對應（adj.→「⋯的」等）。
3. 英文例句自然、文法正確，且用到的是詞義欄列出的意思。
4. 中英例句語意一致（不漏譯、不多譯）。
5. 同義字：詞性相容，且在至少一個**特定詞義**上可互換。
6. 反義字：同一語意維度相反、詞性相同。
7. 衍生字：真正的構詞關係（詞幹＋詞綴或轉類）。
8. 字根拆解與字源正確；同字根字真的同源。
9. 用法欄的搭配是自然英文。
10. 不可有誤導高中生的過度簡化。
另外：**漏掉重要詞義**（一般英漢學習辭典前幾個義項、或學測常見意思沒列出）也要報；冷僻、古語、俚語不報。

## 語意關係定義（最常出錯的地方）
| 真正關係 | 網站類型 | 例 | 不可以 |
|---|---|---|---|
| Synonym | 同義字 | big／large | 上位詞或只是相關：sound／noise、gallery／museum、wisdom／intelligence |
| Antonym | 反義字 | hot／cold | 詞性不同或只是角色相對（teacher／pupil）；加否定字首且意思相反的（happy／unhappy）依 P3 標反義字，是正確的 |
| Derivative | 衍生字 | transport→transportation；同源字族 poor／poverty 也可（P4） | 字源其實無關（民間字源 outrage／rage）或平行複合字（lifetime／lifelong） |
| Compound | 複合字 | sun+rise、book+shelf | — |
| Shared Root | 字根行 | transport／export／portable | 拼字巧合：airport、passport 的 port 是「港口」，不是 portare「搬運」 |
| Confusable | 易混淆字 | affect／effect、prosecute（刑事）／sue（民事） | 只是同主題：actor／director |
| Collocation | 片語／用法欄 | make a decision | 中式英文 |
| Thematic | 相關字 | doctor／hospital | — |

**禁止**因拼字相似、共同主題或共同字根就判為同義字或衍生字。

## 已經處理過、不要再報
- 複合字已全部改標「複合字」；同字根欄只共用字首字尾的字已移除（可留空）。
- 屈折變化（複數、比較級、格變化）標成衍生字的已處理。
- 身障冒犯性用語（lame、dumb、cripple、handicapped、midget）已加註。
- 標點、排版、可有可無的改寫，不報。

## 嚴重度
- **Critical**：學生照學會答錯（詞義錯、詞性錯、例句文法錯、反義字其實同義）。
- **Major**：明顯誤導（關係類型錯、字源錯、漏掉最常用的意思、中英例句不一致）。
- **Minor**：值得修但不影響理解（相關字中文不精準、用法欄不夠自然）。
- **Uncertain**：有疑點但你無法確定。**沒把握就標 Uncertain，不要硬判，也不要不報。**

## 查證（Critical、Major 必做）
- 用 WebFetch 查 Oxford Learner's（https://www.oxfordlearnersdictionaries.com/definition/english/WORD 或 WORD_1）、Merriam-Webster（https://www.merriam-webster.com/dictionary/WORD）、Etymonline（https://www.etymonline.com/word/WORD）。Cambridge 常讀取失敗，可略過。
- **只有實際讀取成功的網址才可以填進 `ref`**，讀取失敗就不填，`verified` 設 false。不可以猜網址或虛構查證結果。
- 查證結果推翻你的判斷時，照實下修或撤回（例：Merriam-Webster 有 refute＝deny 的義項，就不能說 refute 和 deny 不同義）。
- 每份 chunk 最多查 25 次；超過的 Major 照報，`verified` 設 false。

## 輸出
寫到指定的 out 檔（jsonl），每個問題一行：
```
{"w": "headword 原樣", "l": "1", "field": "sense|example|related|root", "kind": "簡短錯誤類型", "sev": "Critical|Major|Minor|Uncertain", "old": "要取代的那一整行（原樣複製，一字不差）", "new": "取代後的整行（Uncertain 可空字串）", "why": "一句話說明", "confidence": "high|medium|low", "ref": "實際讀取成功的網址，多個用 ; 分隔，沒有就空字串", "verified": true}
```
- `old` 必須和 chunk 裡那一行完全相同；同一行有多個問題，合併成一筆，`new` 寫改完全部問題後的整行。
- 新增漏掉的詞義：`old` 填 ""，`new` 是一整行新詞義（詞性只能用 n. v. adj. adv. prep. conj. pron. aux. art. interj. num.）。
- 改例句：英文與中文要一起改，維持 `例: 英文 | 中文` 格式；新例句不要用冷僻字。
- 刪除某個相關字：`new` 寫刪掉之後的整行 `相關:`。
- 沒有問題的詞條不要輸出。最後一行寫 `{"done": true, "checked": 實際檢查的詞條數}`。

用 Read 分段讀完整份 chunk（每段約 400 行），**每段讀完就把該段結果 append 到 out 檔**（用 Bash 的 `cat >> 檔名 <<'EOF'`），避免最後一次寫入失敗全部遺失。
完成後回覆：檢查詞條數、各嚴重度筆數、實際查證成功／失敗次數、最嚴重的 3 筆。
