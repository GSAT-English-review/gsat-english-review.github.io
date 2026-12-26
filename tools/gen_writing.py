#!/usr/bin/env python3
"""產生 writing.json（作文萬用架構與搭配句）。sents 只能加在各模組最後，收藏用「模組id-序號」記錄。"""
import json, sys

M = []
def mod(id, name, en, ys, when, frame, sents, model, traps):
    M.append(dict(id=id, name=name, en=en, ys=ys, when=when,
                  frame=frame, sents=sents, model=model, traps=traps))

# frame: [角色, 這一步要做什麼, 句型骨架（只供撰寫參考，不輸出）]
# sents: [英文（[ ] 是要自己填的地方）, 中文, 用法提醒, 角色, 程度 1 基礎／2 進階／3 高分]（只能加在最後）
# model: {y, p, title, s: [[句子, 角色], ...]}

mod("pic", "描述圖片", "Describing a picture", [109, 110, 111, 114, 115],
    "題目要你「描述圖片內容／場景／現象」。幾乎每年第一段都是這個任務。",
    [["主題句", "一句話交代圖片整體在呈現什麼：時間、地點、主題", "The picture shows [a scene] at [place]."],
     ["整體場景", "人物是誰、在做什麼（用現在進行式）", "Some [people] are [V-ing], while others are [V-ing]."],
     ["細節", "挑 2–3 個具體細節：位置、告示、表情", "In the foreground, [N] ..."],
     ["對比或補充", "兩張圖時寫對比；一張圖時補一個關鍵細節", "In sharp contrast, the second picture shows [N]."],
     ["收束", "用一句推論收尾，帶出第二段，但不要開始寫看法", "The scene suggests that [S + V]."]],
    [["The picture shows a crowded [place] on a sunny afternoon.", "圖片呈現一個晴朗午後擠滿人的〔地方〕。", "寫出時間地點，比 This is a picture about... 具體得多。", "主題句", 1],
     ["The two pictures present two completely different [scenes].", "這兩張圖呈現兩個截然不同的〔場景〕。", "對比圖（111、114 年）的開頭句。", "主題句", 1],
     ["As we can see in the first picture, [S + V].", "從第一張圖可以看到〔⋯〕。", "As we can see 後面直接接逗號和句子，不要寫成 As we can see that。", "整體場景", 1],
     ["Some [people] are [V-ing], while others are [V-ing].", "有些人在〔⋯〕，有些人則在〔⋯〕。", "others 指「其他一些人」；the others 是「剩下的全部」，意思不同。", "整體場景", 2],
     ["In the foreground, [people] are busy [V-ing].", "前景裡，〔人〕正忙著〔⋯〕。", "busy 後面接 V-ing，不接 to V。背景用 In the background。", "細節", 2],
     ["A sign that reads “[text]” stands nearby.", "旁邊立著一個寫著「⋯」的告示牌。", "read 在這裡是「寫著」。告示內容用引號。", "細節", 2],
     ["Judging from [their expressions], they seem to be [adj].", "從〔他們的表情〕看來，他們似乎很〔⋯〕。", "描述表情、推測心情，讓描述不只是列物品。", "細節", 3],
     ["In sharp contrast, the second picture shows [N].", "相較之下，第二張圖呈現的是〔⋯〕。", "兩張圖要對比時用，前面要先寫完第一張圖。", "對比或補充", 2],
     ["On the left side of the picture, [S + V], while on the right, [S + V].", "圖的左邊〔⋯〕，而右邊〔⋯〕。", "while 連接兩個對比的子句，前面加逗號。", "對比或補充", 2],
     ["The scene suggests that [S + V].", "這個場景顯示〔⋯〕。", "第一段的收尾：做一個合理推論，看法留到第二段再寫。", "收束", 2],
     ["The picture captures a moment when [S + V].", "圖片捕捉到〔⋯〕的那一刻。", "a moment when 後面接完整句子。", "主題句", 2],
     ["Depicted in the picture is [a scene] where [S + V].", "圖中描繪的是〔⋯〕的場景。", "倒裝句：過去分詞放句首、主詞在 is 後面。寫不熟就不要用。", "主題句", 3],
     ["There are many [people] in the picture. They are [V-ing].", "圖裡有很多〔人〕，他們正在〔⋯〕。", "描述圖片用現在進行式：are + V-ing。", "整體場景", 1],
     ["[People] can be seen [V-ing], with [N] [V-ing / adj] beside them.", "可以看到〔人〕在〔⋯〕，旁邊還有〔⋯〕。", "with + 受詞 + 補語，補充同時存在的狀況。", "整體場景", 3],
     ["A [man] is [V-ing] near the [N].", "有一個〔男人〕在〔⋯〕旁邊〔⋯〕。", "最基本的細節句：誰＋在做什麼＋在哪裡。", "細節", 1],
     ["However, the second picture is different. In it, [S + V].", "不過第二張圖不一樣，圖中〔⋯〕。", "兩句寫完對比，比硬套長句安全。", "對比或補充", 1],
     ["Whereas the first picture shows [N], the second one reveals [N].", "第一張圖呈現〔⋯〕，第二張則顯示〔⋯〕。", "whereas 連接兩個對比子句，語氣比 while 正式。", "對比或補充", 3],
     ["It seems that [S + V].", "看起來〔⋯〕。", "It seems that 比 It looks like 正式，適合寫作。", "收束", 1],
     ["What the scene reveals is that [S + V].", "這個場景透露出的是〔⋯〕。", "What 子句當主詞，動詞用 is。", "收束", 3]],
    {"y": 110, "p": 1, "title": "描述遊客到訪花田的新聞畫面", "s": [
        ["The picture shows a beautiful flower field on a sunny spring day.", "主題句"],
        ["Some visitors are walking along the path, while others are stepping right into the field to take selfies.", "整體場景"],
        ["A sign that reads “Feel free to enjoy the flowers and take photos, but please do not walk on them” stands at the entrance.", "細節"],
        ["However, a young couple is lying among the flowers, and many of the plants around them have already been crushed.", "對比或補充"],
        ["The scene suggests that some visitors care more about getting a perfect photo than about respecting the owner's hard work.", "收束"]]},
    ["把圖裡的東西列成清單（There is a dog. There is a tree.），沒寫人物在做什麼。",
     "時態混亂：描述圖片統一用現在式／現在進行式。",
     "題目說第一段描述、第二段才寫看法，卻在第一段就開始評論。"])

mod("story", "敘述事件發展與結果", "Telling what happens next", [109],
    "題目要你「想像接下來的發展與結果」或「敘述一件事」。",
    [["承接句", "從圖片最後的狀況接下去，交代轉折點", "Just as [S + V], [S + V]."],
     ["事件發展", "按時間順序寫出 1–2 個動作", "All of a sudden, [S + V]."],
     ["轉折", "讓事情變糟或出現轉機", "To make matters worse, [S + V]. / Fortunately, [S + V]."],
     ["結果", "清楚交代最後怎麼了", "In the end, [S + V]."],
     ["收束", "一句感受或教訓", "From this experience, [S] learned that [S + V]."]],
    [["Just as [S + V], [something unexpected] happened.", "正當〔⋯〕的時候，發生了〔意外的事〕。", "用來接上圖片的最後一刻。敘事全段用過去式。", "承接句", 2],
     ["What started as [a small thing] turned into [a big problem].", "原本只是〔小事〕，後來卻變成〔大問題〕。", "turn into 表示「演變成」。", "承接句", 3],
     ["All of a sudden, [S + V].", "突然間，〔⋯〕。", "也可以用 Suddenly,；不要每句都用，一段一次就好。", "事件發展", 1],
     ["Without thinking twice, [S + V].", "〔某人〕想都沒想就〔⋯〕。", "主詞要是做這個動作的人。", "事件發展", 2],
     ["To make matters worse, [S + V].", "更糟的是，〔⋯〕。", "讓故事有起伏，閱卷老師會注意到。", "轉折", 2],
     ["Fortunately, thanks to [someone], [S + V].", "幸好有〔某人〕，〔⋯〕。", "thanks to 後面接名詞，不接句子。", "轉折", 2],
     ["It was not until [time / event] that [S + V].", "直到〔⋯〕，〔⋯〕才〔⋯〕。", "that 後面用一般語序，不必倒裝。", "結果", 3],
     ["In the end, [S + V].", "最後，〔⋯〕。", "In the end＝最後；at the end of 是「在⋯的末尾」，後面要接名詞。", "結果", 1],
     ["From this experience, [S] learned that [S + V].", "從這次經驗中，〔某人〕學到〔⋯〕。", "結尾一句帶出意義就好，不要說教一大段。", "收束", 1],
     ["When [S + past V], [S + past V].", "當〔⋯〕時，〔⋯〕。", "敘事全段用過去式。", "承接句", 1],
     ["Hardly had [S] [V-pp] when [S + past V].", "〔⋯〕一〔⋯〕，〔⋯〕就〔⋯〕。", "否定副詞放句首要倒裝：Hardly had + 主詞 + p.p.。", "事件發展", 3],
     ["Luckily, [S + past V].", "幸好〔⋯〕。", "Luckily＝Fortunately，後面接完整句子。", "轉折", 1],
     ["Had it not been for [N], [S] would have [V-pp].", "要不是〔⋯〕，〔⋯〕早就〔⋯〕了。", "與過去事實相反的假設，省略 if 後倒裝。", "轉折", 3],
     ["It turned out that [S + past V].", "結果〔⋯〕。", "交代出乎意料的結果。", "結果", 2],
     ["This incident reminded [everyone] that [S + V].", "這件事提醒〔大家〕〔⋯〕。", "remind + 人 + that 子句。", "收束", 2],
     ["Looking back, [S] realized that [S + V].", "回頭來看，〔⋯〕明白了〔⋯〕。", "分詞構句：Looking back 的主詞要和後面主詞相同。", "收束", 3]],
    {"y": 109, "p": 2, "title": "賣場週年慶：接下來的發展和結果", "s": [
        ["Just as the store opened its doors, hundreds of shoppers rushed inside.", "承接句"],
        ["All of a sudden, an elderly woman near the entrance was pushed to the ground.", "事件發展"],
        ["To make matters worse, the people behind her kept moving forward without noticing her.", "轉折"],
        ["Fortunately, thanks to a quick-thinking security guard, the crowd finally stopped.", "轉折"],
        ["In the end, the woman was taken to a hospital, and the store decided to let shoppers in one small group at a time.", "結果"],
        ["From this incident, many people learned that no discount is worth more than someone's safety.", "收束"]]},
    ["只寫結果、沒寫過程，整段兩三句就結束，字數不夠。",
     "現在式、過去式混用；敘述已發生的事全段用過去式。",
     "題目要「接下來的發展」，卻又重新描述一次圖片。"])

mod("exp", "以自身經驗舉例", "Using a personal experience", [112, 114, 115],
    "題目寫「以個人或親友的經驗為例」「根據你的經驗或觀察」。",
    [["帶入經驗", "一句話告訴讀者要舉的例子", "Take my own experience for example."],
     ["背景", "誰、什麼時候、在哪裡", "Last [time], my [friend] and I [past V]."],
     ["經過", "發生了什麼，原本以為怎樣、結果怎樣", "At first, I thought [S + V], but it turned out that [S + V]."],
     ["結果與感受", "當下的心情或後果", "I felt [adj] when [S + V]."],
     ["連回論點", "把經驗接回題目要你說明的重點", "This experience made me realize that [S + V]."]],
    [["Take my own experience for example.", "以我自己的經驗為例。", "Take ⋯ for example 是完整句子，後面加句號。", "帶入經驗", 1],
     ["I still remember the time when [I + past V].", "我還記得那次〔⋯〕。", "when 後面用過去式。", "帶入經驗", 2],
     ["A similar thing happened to my [friend / cousin].", "類似的事也發生在我〔朋友〕身上。", "happen to sb，不能寫成被動 was happened。", "帶入經驗", 1],
     ["Last [summer], my [cousin] and I [past V].", "去年〔夏天〕，我和〔表哥〕〔⋯〕。", "寫出具體的人、時間、地點，經驗才可信。", "背景", 1],
     ["At first, I thought [S + V], but it turned out that [S + V].", "起初我以為〔⋯〕，結果卻是〔⋯〕。", "it turned out that＝結果發現。", "經過", 2],
     ["I felt [embarrassed / relieved / confused] when [S + V].", "當〔⋯〕時，我覺得很〔尷尬／鬆了一口氣／困惑〕。", "人的感受用 -ed 形容詞：I felt bored，不是 I felt boring。", "結果與感受", 1],
     ["This experience made me realize that [S + V].", "這次經驗讓我明白〔⋯〕。", "make + 人 + 原形動詞：made me realize，不是 made me to realize。", "連回論點", 2],
     ["Since then, I have [V-pp] ...", "從那之後，我就一直〔⋯〕。", "Since then 搭配現在完成式。", "連回論點", 2],
     ["That is why I believe [S + V].", "這就是為什麼我認為〔⋯〕。", "把故事接回你的論點，經驗才不會變成離題。", "連回論點", 1],
     ["A case in point is what happened to me [last year].", "一個很好的例子是我〔去年〕遇到的事。", "a case in point＝恰好的例子。", "帶入經驗", 3],
     ["It was a [rainy afternoon], and I was [V-ing] when [S + past V].", "那是一個〔下雨的午後〕，我正在〔⋯〕時，〔⋯〕。", "過去進行式＋when：正在做某事時發生另一件事。", "背景", 2],
     ["Having just [V-pp], [S] [past V] ...", "剛〔⋯〕完，〔⋯〕就〔⋯〕。", "完成式分詞構句，主詞要和後面一致。", "背景", 3],
     ["I [past V], but [S] [past V].", "我〔⋯〕，可是〔⋯〕。", "最簡單的經過：做了什麼＋結果不如預期。", "經過", 1],
     ["Much to my surprise, [S + past V], which [past V] ...", "出乎我意料的是〔⋯〕，這讓〔⋯〕。", "which 前加逗號，可以指前面整件事。", "經過", 3],
     ["I was so [embarrassed] that I [past V].", "我〔尷尬〕到〔⋯〕。", "so + 形容詞 + that，表示程度和結果。", "結果與感受", 2],
     ["Only then did I realize [that / how S + V].", "直到那時我才明白〔⋯〕。", "Only then 放句首要倒裝：did I realize。", "結果與感受", 3],
     ["It was this experience that made me understand [N / that S + V].", "正是這次經驗讓我明白〔⋯〕。", "強調句 It was ⋯ that，把經驗接回論點。", "連回論點", 3]],
    {"y": 112, "p": 2, "title": "表情符號造成的誤會（第二段前半）", "s": [
        ["Take my own experience for example.", "帶入經驗"],
        ["Last month, I sent a smiley face to my aunt after she told me she had passed her driving test.", "背景"],
        ["To me, it simply meant I was happy for her, but it turned out that she thought I was being sarcastic.", "經過"],
        ["I felt confused when she did not reply to me for a whole day.", "結果與感受"],
        ["This experience made me realize that the same emoji can mean different things to people of different ages.", "連回論點"]]},
    ["經驗寫得太長，佔掉整段，結果題目要的另一件事（如化解方法）沒寫到。",
     "經驗和論點沒有連起來，讀起來像在講故事。",
     "人稱跳來跳去：一下 I、一下 you、一下 we。"])

mod("reason", "說明原因", "Explaining reasons", [108, 111, 112, 113, 115],
    "題目寫「說明原因」「解釋理由」「為何⋯」。常和別的任務搭在同一段。",
    [["主題句", "先說「有幾個原因」，讓讀者知道接下來要列", "There are several reasons why [S + V]."],
     ["原因一", "第一個原因，一句講清楚", "One reason is that [S + V]."],
     ["說明或例子", "用例子或具體情況支撐原因一", "For example, [S + V]."],
     ["原因二", "第二個原因", "Another reason is that [S + V]."],
     ["收束", "一句總結兩個原因", "In short, [S + V]."]],
    [["There are several reasons why [S + V].", "〔⋯〕有幾個原因。", "why 後面用一般語序：why people like emojis，不是 why do people like emojis。", "主題句", 1],
     ["One reason is that [S + V].", "原因之一是〔⋯〕。", "reason is that，不要寫成 reason is because（重複）。", "原因一", 1],
     ["The main reason is that [S + V].", "主要原因是〔⋯〕。", "只有一個重點原因時用這句。", "原因一", 1],
     ["This is mainly because [S + V].", "這主要是因為〔⋯〕。", "接在一個現象後面解釋原因。", "原因一", 2],
     ["For one thing, [S + V]. For another, [S + V].", "一方面〔⋯〕，另一方面〔⋯〕。", "兩個原因份量差不多時用。", "原因一", 2],
     ["For example, [S + V].", "例如，〔⋯〕。", "For example 後面接完整句子；such as 後面只能接名詞。", "說明或例子", 1],
     ["As a result of [N], [S + V].", "由於〔⋯〕，〔⋯〕。", "As a result of 後面接名詞；As a result, 後面接句子，意思是「結果」。", "說明或例子", 2],
     ["Another reason is that [S + V].", "另一個原因是〔⋯〕。", "和 One reason is that 成對使用。", "原因二", 1],
     ["Since [S + V], it is no wonder that [S + V].", "既然〔⋯〕，難怪〔⋯〕。", "用在收束原因、帶出結論。", "收束", 3],
     ["In short, [S + V].", "簡單來說，〔⋯〕。", "總結剛才的原因，不要再加新的論點。", "收束", 1],
     ["[N] has become popular for several reasons.", "〔⋯〕受歡迎有幾個原因。", "主詞是單數名詞時用 has。", "主題句", 2],
     ["The popularity of [N] can be attributed to several factors.", "〔⋯〕受歡迎可以歸因於幾個因素。", "名詞化（popularity）＋attribute to，學術感強。", "主題句", 3],
     ["Chief among these reasons is [N].", "這些原因中最主要的是〔⋯〕。", "倒裝：形容詞片語放句首，主詞在後。", "原因一", 3],
     ["A typical example would be [N], which [V-s] ...", "一個典型的例子是〔⋯〕，它〔⋯〕。", "which 補充說明例子。", "說明或例子", 3],
     ["Apart from this, [S + V].", "除此之外，〔⋯〕。", "Apart from this 後面接逗號和句子。", "原因二", 2],
     ["Equally important is the fact that [S + V].", "同樣重要的是〔⋯〕。", "倒裝：Equally important 放句首。", "原因二", 3],
     ["These are the main reasons why [S + V].", "這些就是〔⋯〕的主要原因。", "why 後面用一般語序。", "收束", 2]],
    {"y": 112, "p": 1, "title": "人們為何喜歡使用表情符號", "s": [
        ["There are several reasons why people love using emojis.", "主題句"],
        ["One reason is that they save time.", "原因一"],
        ["For example, instead of typing a long reply, we can simply send a thumbs-up to say “OK” or “Well done.”", "說明或例子"],
        ["Another reason is that emojis show feelings that words alone cannot express. For instance, a laughing face tells the reader that we are only joking.", "原因二"],
        ["In short, emojis make online conversations both faster and warmer.", "收束"]]},
    ["原因只有一句、沒有例子，整段很空。",
     "寫成 The reason is because ⋯（because 和 reason is that 重複）。",
     "Because ⋯. 單獨成句（Because I like it.）在寫作中是不完整的句子。"])

mod("effect", "說明影響", "Explaining effects", [115],
    "題目寫「可能的影響」「造成什麼結果」。",
    [["主題句", "點出這個現象會帶來影響，最好分正反面", "This trend has had a great impact on [N]."],
     ["正面影響", "好的影響", "On the positive side, [S + V]."],
     ["例子", "用觀察或身邊的例子支撐", "My [neighbor], for example, [V-s] ..."],
     ["負面影響", "壞的影響或隱憂", "On the negative side, [S + V]."],
     ["收束", "長遠來看會怎樣", "In the long run, [S + V]."]],
    [["This trend has had a great impact on [N].", "這個趨勢對〔⋯〕造成很大的影響。", "have an impact on；impact 前面要有 a/an。", "主題句", 2],
     ["[N] not only [V1] but also [V2].", "〔⋯〕不但〔⋯〕，而且〔⋯〕。", "not only 和 but also 後面的詞性要一致。", "主題句", 2],
     ["On the positive side, [S + V].", "好的一面是〔⋯〕。", "和 On the negative side 成對使用，結構清楚。", "正面影響", 1],
     ["As a result, [S + V].", "因此，〔⋯〕。", "後面接完整句子。", "正面影響", 1],
     ["[My neighbor], for example, [V-s] ...", "例如我的〔鄰居〕〔⋯〕。", "for example 可以放在句中，前後加逗號。", "例子", 2],
     ["On the negative side, [S + V].", "不好的一面是〔⋯〕。", "也可以用 However, there are also some downsides.", "負面影響", 1],
     ["This may lead to [N / V-ing].", "這可能導致〔⋯〕。", "lead to 的 to 是介系詞，後面接名詞或 V-ing。", "負面影響", 2],
     ["If this continues, [S] may [V].", "如果這樣下去，〔⋯〕可能會〔⋯〕。", "推測未來的影響。", "收束", 1],
     ["In the long run, [S + V].", "長遠來看，〔⋯〕。", "收尾時把影響拉到更大的層面。", "收束", 2],
     ["This trend has both good and bad effects.", "這個趨勢有好有壞。", "effect 是名詞「影響」；affect 是動詞。", "主題句", 1],
     ["This trend, while beneficial in many ways, also brings about some problems.", "這個趨勢雖然在很多方面有好處，也帶來一些問題。", "插入 while + 形容詞做讓步；bring about＝造成。", "主題句", 3],
     ["One obvious benefit is that [S + V].", "一個明顯的好處是〔⋯〕。", "benefit is that 後面接完整句子。", "正面影響", 2],
     ["[N] can greatly [V], making [N] [adj].", "〔⋯〕能大大〔⋯〕，讓〔⋯〕變得〔⋯〕。", "句尾分詞片語表示結果。", "正面影響", 3],
     ["For example, my [aunt] [V-s] ...", "例如，我的〔阿姨〕〔⋯〕。", "最穩的舉例：寫一個身邊的真實人物。", "例子", 1],
     ["This is evident in the case of [N], where [S + V].", "這在〔⋯〕的例子中很明顯，〔⋯〕。", "where 指前面那個情況。", "例子", 3],
     ["What is worrying, however, is that [S + V].", "然而令人擔心的是〔⋯〕。", "What 子句當主詞，however 插在中間。", "負面影響", 3],
     ["Should this trend continue, [S] may [V].", "如果這個趨勢持續下去，〔⋯〕可能會〔⋯〕。", "省略 if 的倒裝：Should + 主詞 + 原形動詞。", "收束", 3]],
    {"y": 115, "p": 2, "title": "養寵物風氣的影響", "s": [
        ["This trend has had a great impact on both people and animals.", "主題句"],
        ["On the positive side, pets bring their owners comfort and company, especially people who live alone.", "正面影響"],
        ["My neighbor, for example, says her dog is the reason she goes out for a walk every morning.", "例子"],
        ["On the negative side, raising a pet costs much more than before, and some owners who cannot afford it end up abandoning their animals.", "負面影響"],
        ["In the long run, if people do not think carefully before getting a pet, the number of stray animals may keep increasing.", "收束"]]},
    ["只寫「影響很大」，沒寫是什麼影響、影響到誰。",
     "lead to 後面接原形動詞（lead to increase ✗ → lead to an increase ✓）。",
     "題目要「原因以及影響」，只寫了其中一個。"])

mod("opinion", "表達看法與立場", "Giving your opinion", [110, 114],
    "題目寫「表達你的看法」「以⋯的立場說明」「你的想法」。",
    [["立場句", "第一句就清楚表態", "In my opinion, [S + V]."],
     ["讓步", "先承認另一方的道理，再轉回你的立場", "It is true that [S + V]; however, [S + V]."],
     ["理由或經驗", "1–2 個理由，最好配一個經驗或例子", "For one thing, [S + V]."],
     ["收束", "重申立場，可加一句建議", "For these reasons, I firmly believe that [S + V]."]],
    [["In my opinion, [S + V].", "我認為〔⋯〕。", "不要寫 In my opinion, I think ⋯（意思重複）。", "立場句", 1],
     ["Personally, I believe that [S + V].", "就我個人而言，我相信〔⋯〕。", "換個說法，避免整篇都是 I think。", "立場句", 1],
     ["I am in favor of [N / V-ing] for two reasons.", "我贊成〔⋯〕，原因有兩個。", "be in favor of 贊成；be against 反對，後面都接名詞或 V-ing。", "立場句", 2],
     ["From [the owner's] point of view, [S + V].", "站在〔主人〕的立場，〔⋯〕。", "題目指定立場（如 110 年遊客或場所主人）時一定要用上。", "立場句", 2],
     ["It is true that [S + V]; however, [S + V].", "的確〔⋯〕；然而〔⋯〕。", "讓步句讓論點更有說服力。分號後面接 however。", "讓步", 2],
     ["Although some people argue that [S + V], I think [S + V].", "雖然有人認為〔⋯〕，但我覺得〔⋯〕。", "Although 和 but 不能在同一句一起用。", "讓步", 2],
     ["There is no denying that [S + V].", "不可否認，〔⋯〕。", "承認一個事實，常接在讓步位置。", "讓步", 3],
     ["For one thing, [S + V]. For another, [S + V].", "一方面〔⋯〕，此外〔⋯〕。", "列出兩個理由；接著用 Take my own experience for example. 帶一個經驗更好。", "理由或經驗", 2],
     ["Last year, I [past V], and [S + past V].", "去年我〔⋯〕，結果〔⋯〕。", "題目要「看法與經驗」時，經驗用過去式寫 2–3 句就夠。", "理由或經驗", 1],
     ["For these reasons, I firmly believe that [S + V].", "基於這些理由，我堅信〔⋯〕。", "結論句，和開頭立場一致。", "收束", 2],
     ["It would be better if [S + past V].", "如果〔⋯〕會比較好。", "假設語氣：if 子句用過去式。給建議時很好用。", "收束", 2],
     ["As far as I am concerned, [S + V].", "就我而言，〔⋯〕。", "不要寫成 As far as I am concerning。", "立場句", 3],
     ["Some people think [S + V], but I don't agree.", "有些人認為〔⋯〕，但我不同意。", "but 前面加逗號。", "讓步", 1],
     ["Not only does [S] [V], but [S] also [V].", "〔⋯〕不但〔⋯〕，而且〔⋯〕。", "Not only 放句首要倒裝：Not only does + 主詞 + 原形動詞。", "理由或經驗", 3],
     ["Therefore, I think [S + V].", "因此，我認為〔⋯〕。", "最穩的結論句，和開頭立場要一致。", "收束", 1],
     ["All things considered, [S + V].", "綜合考量之下，〔⋯〕。", "獨立分詞構句，固定用法。", "收束", 3]],
    {"y": 114, "p": 2, "title": "對放颱風假的看法與經驗", "s": [
        ["In my opinion, typhoon days off are necessary, but they should be used wisely.", "立場句"],
        ["It is true that some people treat a typhoon day as an extra holiday; however, its main purpose is to keep everyone safe.", "讓步"],
        ["Last year, during a typhoon day, a huge tree fell onto the road I take to school every morning.", "理由或經驗"],
        ["If classes had not been canceled, I might have been hurt.", "理由或經驗"],
        ["For this reason, I firmly believe that typhoon days off should be kept, and people should stay indoors instead of going out to have fun.", "收束"]]},
    ["立場模糊：一下說好、一下說不好，最後沒結論。",
     "題目要「看法與經驗」，只寫看法沒寫經驗。",
     "Although ⋯, but ⋯ 同時出現。"])

mod("choice", "做選擇並說明理由", "Making a choice", [111, 113],
    "題目寫「你會選擇哪一個」「你心目中理想的⋯」「你最想⋯」。",
    [["寫出選擇", "第一句直接回答題目問的選擇", "If I could choose one [N], I would choose [N]."],
     ["理由", "為什麼選它", "I choose [N] mainly because [S + V]."],
     ["具體情境", "用自己的情況讓理由更具體", "As a [high school student], I often [V] ..."],
     ["比較", "和其他選項比，為什麼它更重要", "Compared with [the others], [S + V]."],
     ["收束", "再說一次選擇", "That is why I would choose [N]."]],
    [["If I could choose one [N], I would choose [N].", "如果我能選一個〔⋯〕，我會選〔⋯〕。", "假設語氣：could ⋯ would，兩邊都要用過去式助動詞。", "寫出選擇", 2],
     ["Of the three [problems], the one I most want to [solve] is [N].", "三個〔問題〕中，我最想〔解決〕的是〔⋯〕。", "三選一的題目（113 年）直接回答。", "寫出選擇", 2],
     ["My ideal [park] would be a place where [S + V].", "我理想中的〔公園〕會是一個〔⋯〕的地方。", "where 後面接完整句子。描寫理想樣貌（111 年）用。", "寫出選擇", 2],
     ["I choose [N] mainly because [S + V].", "我選〔⋯〕主要是因為〔⋯〕。", "mainly 放在 because 前面。", "理由", 1],
     ["With [N], I would be able to [V].", "有了〔⋯〕，我就能〔⋯〕。", "would be able to 後面接原形動詞。", "理由", 2],
     ["To me, nothing is more [important] than [N / V-ing].", "對我來說，沒有什麼比〔⋯〕更〔重要〕。", "用比較級表達最高級的意思。", "理由", 3],
     ["As a [high school student], I often [V] ...", "身為〔高中生〕，我常常〔⋯〕。", "把理由接到自己身上，比空泛的道理有說服力。", "具體情境", 1],
     ["Compared with [the others], [N] [V-s] ...", "和〔其他選項〕相比，〔⋯〕。", "比較時兩邊要是同一類東西。", "比較", 2],
     ["Unlike [A], [B] [V-s] ...", "和〔A〕不同，〔B〕〔⋯〕。", "Unlike 後面接名詞。", "比較", 2],
     ["That is why I would choose [N].", "這就是為什麼我會選〔⋯〕。", "收尾再點一次選擇，讓閱卷老師一眼看到答案。", "收束", 1],
     ["I would choose [N].", "我會選〔⋯〕。", "題目是假設情境，用 would。", "寫出選擇", 1],
     ["Were I given the chance to [V], I would [V] without hesitation.", "如果我有機會〔⋯〕，我會毫不猶豫〔⋯〕。", "省略 if 的倒裝：Were I given ⋯。", "寫出選擇", 3],
     ["Whenever I [V], I [V].", "每當我〔⋯〕，我就〔⋯〕。", "whenever 後面用現在式描述習慣。", "具體情境", 2],
     ["As someone who often [V-s], I know how [adj] it is to [V].", "身為一個常常〔⋯〕的人，我知道〔⋯〕有多〔⋯〕。", "how + 形容詞 + it is to V。", "具體情境", 3],
     ["[A] is more [adj] than [B].", "〔A〕比〔B〕更〔⋯〕。", "多數兩音節以上的形容詞用 more（more important、more careful）；但 -y 結尾的兩音節形容詞改成 -ier（easy→easier、happy→happier）。不要寫 more easier（重複比較）。", "比較", 1],
     ["While [A] [V-s], [B] [V-s], which is why [S + V].", "〔A〕〔⋯〕，而〔B〕〔⋯〕，這就是為什麼〔⋯〕。", "while 對比＋which is why 帶出結論。", "比較", 3],
     ["For these reasons, [N] is my first choice.", "基於這些理由，〔⋯〕是我的第一選擇。", "收尾點出選擇。", "收束", 2],
     ["Given all these reasons, it is clear that [S + V].", "綜合這些理由，〔⋯〕很明顯。", "Given 當介系詞＝考慮到。", "收束", 3]],
    {"y": 113, "p": 1, "title": "最想讓機器人小幫手解決哪個問題", "s": [
        ["Of the three problems, the one I most want to solve is mood swings.", "寫出選擇"],
        ["I choose it mainly because it affects my relationships with the people I love.", "理由"],
        ["As a high school student, I often feel happy one minute and upset the next, and I sometimes say hurtful things to my family without meaning to.", "具體情境"],
        ["Compared with a first heartbreak, which usually fades with time, mood swings affect my daily life almost every day.", "比較"],
        ["That is why I would choose to have my robot helper deal with this problem first.", "收束"]]},
    ["寫了一大段才講出選擇，閱卷老師找不到答案。",
     "If I can choose ⋯, I will ⋯ 雖然不算錯，但題目是假設情境，用 could／would 比較好。",
     "三個選項都寫一點，結果哪一個都沒講清楚。"])

mod("solve", "提出解決方法或建議", "Suggesting solutions", [108, 112, 113],
    "題目寫「提出化解的方法」「可以用什麼方式」「如何分工合作」。",
    [["主題句", "點出接下來要說方法", "To solve this problem, [S] can [V]."],
     ["方法一", "第一個方法，寫出誰做、怎麼做", "First, [S] should [V]."],
     ["效果", "這樣做會有什麼好處", "By [V-ing], [S] can [V]."],
     ["方法二", "第二個方法", "Besides, [S] could [V]."],
     ["收束", "做到之後會怎樣", "In this way, [S + V]."]],
    [["To solve this problem, [S] can [V].", "要解決這個問題，〔⋯〕可以〔⋯〕。", "To solve 不定詞放句首表目的，主詞要是能做這件事的人。", "主題句", 1],
     ["One effective way to [V] is to [V].", "〔⋯〕的一個有效方法是〔⋯〕。", "way to V 和 is to V 兩邊都是不定詞。", "主題句", 2],
     ["First, [S] should [V].", "首先，〔⋯〕應該〔⋯〕。", "方法要具體：寫出誰做、做什麼。", "方法一", 1],
     ["Instead of [V-ing], we should [V].", "與其〔⋯〕，我們應該〔⋯〕。", "Instead of 後面接 V-ing。", "方法一", 2],
     ["By [V-ing], [S] can [V].", "藉由〔⋯〕，〔⋯〕就能〔⋯〕。", "By 後面接 V-ing，說明方法帶來的效果。", "效果", 2],
     ["Besides, [S] could [V].", "此外，〔⋯〕也可以〔⋯〕。", "could 語氣比 should 委婉，適合提建議。", "方法二", 1],
     ["[S] could work together with [N] to [V].", "〔⋯〕可以和〔⋯〕合作來〔⋯〕。", "work together with 適合寫分工合作（113 年）。", "方法二", 2],
     ["It would be helpful if [S + past V].", "如果〔⋯〕會很有幫助。", "假設語氣：if 子句用過去式。", "方法二", 2],
     ["In this way, [S + V].", "這樣一來，〔⋯〕。", "收束句，說明做到之後的結果。", "收束", 1],
     ["If everyone [V-s], [S] will [V].", "只要每個人都〔⋯〕，〔⋯〕就會〔⋯〕。", "if 子句用現在式表示未來，主要子句用 will。", "收束", 1],
     ["Several measures could be taken to tackle this problem.", "可以採取幾項措施來處理這個問題。", "被動語態＋tackle（處理），語氣正式。", "主題句", 3],
     ["The first step would be to [V], so that [S] can [V].", "第一步會是〔⋯〕，讓〔⋯〕能〔⋯〕。", "so that 後面接目的。", "方法一", 3],
     ["This can help [people] [V].", "這能幫助〔人〕〔⋯〕。", "help + 人 + 原形動詞。", "效果", 1],
     ["Doing so would not only [V] but also [V].", "這麼做不只能〔⋯〕，還能〔⋯〕。", "動名詞 Doing so 當主詞。", "效果", 3],
     ["Another solution worth trying is to [V].", "另一個值得一試的方法是〔⋯〕。", "worth + V-ing。", "方法二", 3],
     ["With these efforts, [S] will [V].", "有了這些努力，〔⋯〕就會〔⋯〕。", "With + 名詞，說明做到之後的結果。", "收束", 2],
     ["Only by [V-ing] can [S] [V].", "唯有〔⋯〕，〔⋯〕才能〔⋯〕。", "Only by 放句首要倒裝：can + 主詞。", "收束", 3]],
    {"y": 108, "p": 2, "title": "用什麼方式向世界介紹臺灣", "s": [
        ["There are several ways to introduce these features to the world.", "主題句"],
        ["First, the government should invite foreign YouTubers to visit our night markets and share their experiences online.", "方法一"],
        ["By watching their videos, people around the world can see how lively and friendly Taiwan is.", "效果"],
        ["Besides, local schools could invite international students to stay with Taiwanese families for a week.", "方法二"],
        ["In this way, visitors would not only enjoy our food but also feel the warmth of our people.", "收束"]]},
    ["方法太空泛（We should work hard. / Everyone should be careful.），沒說怎麼做。",
     "只寫一個方法就結束，字數不夠。",
     "should 用太多，整段像命令；可以換 could、It would be helpful if。"])

mod("intro", "介紹事物並說明特色", "Introducing features", [108, 111, 113],
    "題目寫「描述這二個面向或事物」「說明各有何特色」「具備什麼特質或能力」。",
    [["主題句", "點出要介紹的對象", "When it comes to [N], the first thing that comes to my mind is [N]."],
     ["第一項", "第一個事物或特色", "[N] is famous for its [N]."],
     ["特色或原因", "為什麼它特別", "What makes [N] special is that [S + V]."],
     ["第二項", "第二個事物或特色", "Another thing that [S + V] is [N]."],
     ["收束", "總結這些特色", "It is [N] that makes [N] [adj]."]],
    [["When it comes to [N], the first thing that comes to my mind is [N].", "說到〔⋯〕，我第一個想到的是〔⋯〕。", "When it comes to 的 to 是介系詞，後面接名詞或 V-ing。", "主題句", 2],
     ["One of the things I am most proud of is [N].", "我最引以為傲的事物之一是〔⋯〕。", "one of + 複數名詞，但動詞用單數 is。", "主題句", 2],
     ["[N] is famous for its [N].", "〔⋯〕以它的〔⋯〕聞名。", "be famous for＝因⋯有名；be famous as＝以⋯身分有名。", "第一項", 1],
     ["[N] features [N] such as [N] and [N].", "〔⋯〕的特色是有〔⋯〕，例如〔⋯〕和〔⋯〕。", "feature 當動詞＝以⋯為特色。such as 後面只接名詞。", "第一項", 2],
     ["What makes [N] special is that [S + V].", "〔⋯〕特別的地方在於〔⋯〕。", "What 子句當主詞，動詞用單數 is。", "特色或原因", 3],
     ["[N] is not only [adj] but also [adj].", "〔⋯〕不但〔⋯〕，而且〔⋯〕。", "前後詞性一致：兩個都是形容詞。", "特色或原因", 2],
     ["Whether you are [A] or [B], you can [V].", "不論你是〔A〕還是〔B〕，都可以〔⋯〕。", "強調適合各種人。", "特色或原因", 2],
     ["Another thing that [S + V] is [N].", "另一個〔⋯〕的是〔⋯〕。", "介紹第二項時用，跟第一項做出區隔。", "第二項", 1],
     ["My robot helper would need to be [adj] and able to [V].", "我的機器人小幫手需要〔⋯〕，而且能夠〔⋯〕。", "描述特質（形容詞）和能力（able to V）時用（113 年）。", "第二項", 2],
     ["It is [N] that makes [N] [adj].", "正是〔⋯〕讓〔⋯〕變得〔⋯〕。", "強調句 It is ⋯ that，收尾很有力。", "收束", 3],
     ["I am proud of two things about [N]: [A] and [B].", "〔⋯〕有兩件事讓我驕傲：〔A〕和〔B〕。", "冒號後面列出兩項。", "主題句", 1],
     ["Of all the things [N] has to offer, [A] and [B] stand out the most.", "在〔⋯〕的所有特色中，〔A〕和〔B〕最突出。", "stand out＝突出；主詞是兩樣東西，動詞用複數。", "主題句", 3],
     ["Known for [N], [N] attracts [people] from all over the world.", "以〔⋯〕聞名的〔⋯〕吸引了世界各地的〔人〕。", "過去分詞片語放句首，修飾後面的主詞。", "第一項", 3],
     ["It is [adj] and [adj], so [S + V].", "它〔⋯〕又〔⋯〕，所以〔⋯〕。", "so 前面加逗號。", "特色或原因", 1],
     ["Equally impressive is [N], which [V-s] ...", "同樣令人印象深刻的是〔⋯〕，它〔⋯〕。", "倒裝：Equally impressive 放句首。", "第二項", 3],
     ["These are the things I like most about [N].", "這些就是我最喜歡〔⋯〕的地方。", "簡單收尾，點出主題。", "收束", 1],
     ["Because of these features, [N] is a place worth visiting.", "因為這些特色，〔⋯〕是一個值得造訪的地方。", "worth + V-ing。", "收束", 2]],
    {"y": 108, "p": 1, "title": "臺灣最讓你驕傲的兩件事", "s": [
        ["When it comes to Taiwan, the first things that come to my mind are its night markets and its friendly people.", "主題句"],
        ["Taiwan's night markets are famous for their wide variety of cheap and delicious food, such as stinky tofu and bubble tea.", "第一項"],
        ["What makes them special is that they are not only places to eat but also places where people of all ages gather and relax.", "特色或原因"],
        ["Another thing that makes me proud is the kindness of Taiwanese people, who are always willing to help lost tourists find their way.", "第二項"],
        ["It is this warmth that makes Taiwan a place people want to visit again and again.", "收束"]]},
    ["只寫名稱沒寫特色（Taiwan has night markets. They are good.）。",
     "題目要兩個面向，卻只寫一個，或兩個都只寫一句。",
     "形容詞只會用 good、nice、great，可以換 lively、convenient、unique。"])

# 連接詞：[英文, 中文, 用法提醒]
LINKS = [
    ["列舉", [["First of all,", "首先", "後面接逗號和句子。"], ["To begin with,", "首先", "和 First of all 同義，換著用。"], ["Second,", "第二", "不寫 Secondly 也可以。"], ["Finally,", "最後", "列舉最後一點。Last but not least 是「最後但同樣重要」，用太多顯得陳腔濫調，一篇最多一次。"]]],
    ["補充", [["In addition,", "此外", "後面接完整句子。"], ["Moreover,", "而且", "語氣比 In addition 正式。"], ["Besides,", "此外", "Besides, 有逗號是副詞；besides 沒逗號是介系詞，後面接名詞或 V-ing。"], ["What is more,", "而且；此外（更進一步）", "加上更有份量的一點。"]]],
    ["舉例", [["For example,", "例如", "後面接完整句子。"], ["For instance,", "例如", "和 For example 換著用。"], ["such as", "像是", "後面只接名詞：such as stinky tofu and bubble tea。不能接句子。"], ["Take ⋯ for example.", "以⋯為例", "完整句子，後面加句號。"]]],
    ["轉折", [["However,", "然而", "接在句號或分號後面；用逗號連接兩個句子是錯的。"], ["On the other hand,", "另一方面", "比較兩面；On the contrary 是「恰恰相反」，意思不同。"], ["Nevertheless,", "儘管如此", "語氣比 However 強。"], ["Even so,", "即使如此", "口語一點的轉折。"]]],
    ["因果", [["Therefore,", "因此", "後面接結論。"], ["As a result,", "結果", "後面接句子；As a result of 後面接名詞。"], ["Because of this,", "因為這樣", "Because of 後面接名詞，because 後面接句子。"], ["That is why", "這就是為什麼", "後面直接接句子：That is why I love it."]]],
    ["時間", [["At first,", "起初", "常和 later 或 but 一起用，表示後來改變。"], ["Later,", "後來", "敘事時用。"], ["Meanwhile,", "同時", "描述圖片或故事裡同時發生的事。"], ["Eventually,", "最後終於", "經過一段時間後的結果。"]]],
    ["結論", [["In short,", "簡單來說", "總結一段。"], ["All in all,", "總而言之", "總結整篇。"], ["To sum up,", "總結", "後面接逗號。"], ["For these reasons,", "基於這些理由", "表達看法的結論句開頭。"]]],
]

# 不要這樣寫：[常見寫法, 問題, 改法]
AVOID = [
    ["With the development of technology, ...／In this modern society, ...", "和題目無關的大開場，閱卷老師讀完還不知道你要寫什麼。", "第一句就寫題目的主角：The picture shows ⋯／There are several reasons why ⋯"],
    ["Every coin has two sides.", "陳腔濫調，大家都寫，拿不到內容分。", "直接寫出兩面各是什麼：On the positive side, ⋯ On the negative side, ⋯"],
    ["In my opinion, I think ⋯", "In my opinion 和 I think 意思重複。", "二選一：In my opinion, ⋯ 或 I think ⋯"],
    ["As we all know, ⋯", "常常接一句不見得大家都知道的事，空洞又武斷。", "刪掉，直接寫內容；要舉事實就給具體例子。"],
    ["背一整段「萬用段落」硬套上去", "和題目要求對不上就是離題，內容分會很低。萬用的是架構和句型，不是內容。", "先拆題，把每個要求對到一個段落任務，再用句型寫自己的內容。"],
]

# 歷屆拆題：題目以本站文字摘要，不是原文
PROMPTS = [
    {"y": 115, "topic": "養寵物的風氣與寵物角色的改變", "p": [
        {"task": "描述圖片中呈現的現象", "m": ["pic"],
         "plan": ["主題句：圖片呈現寵物在生活中越來越像家人", "挑 2–3 個圖中畫面，寫出人和寵物在做什麼", "收束：推論寵物的角色已經和過去不同"]},
        {"task": "依自身經驗或觀察，說明原因及可能的影響", "m": ["reason", "effect", "exp"],
         "plan": ["原因：1–2 個（例如陪伴、生活型態改變），配一個身邊的例子", "影響：好處一個、隱憂一個", "收束：長遠來看會怎樣"]}],
     "words": [["companion", "陪伴者"], ["treat pets like family", "把寵物當家人"], ["pet owner", "飼主"], ["live alone", "獨居"], ["abandon", "棄養"], ["stray animal", "流浪動物"]]},
    {"y": 114, "topic": "颱風假", "p": [
        {"task": "根據對比圖，描述颱風假時可能出現的兩種情景", "m": ["pic"],
         "plan": ["主題句：兩張圖呈現截然不同的颱風假", "第一張圖：人們在做什麼", "In sharp contrast, 第二張圖：人們在做什麼", "收束：同一個颱風假，有人重視安全、有人當成放假"]},
        {"task": "說明你對放颱風假的看法與經驗", "m": ["opinion", "exp"],
         "plan": ["立場句：贊成／反對，或有條件贊成", "讓步：承認另一面", "一個颱風天的經驗", "收束：重申立場"]}],
     "words": [["typhoon day off", "颱風假"], ["strong winds and heavy rain", "強風豪雨"], ["stay indoors", "待在室內"], ["cancel classes", "停課"], ["safety", "安全"], ["take advantage of", "利用"]]},
    {"y": 113, "topic": "機器人小幫手解決青少年的困擾", "p": [
        {"task": "三個問題中最想解決哪一個，並解釋原因", "m": ["choice", "reason"],
         "plan": ["第一句就寫出選擇", "理由＋自己的具體情況", "和另外兩個問題比較", "收束：再說一次選擇"]},
        {"task": "希望機器人具備什麼特質或能力，可以如何分工合作解決問題", "m": ["intro", "solve"],
         "plan": ["特質：形容詞（patient、understanding）", "能力：able to V", "分工：機器人做什麼、我自己做什麼", "收束：這樣一來問題會怎樣改善"]}],
     "words": [["first heartbreak", "初次失戀"], ["care what others think", "在意別人的眼光"], ["mood swings", "情緒起伏"], ["emotional support", "情緒支持"], ["patient", "有耐心的"], ["work together", "合作"]]},
    {"y": 112, "topic": "表情符號（emoji）", "p": [
        {"task": "說明人們為何喜歡用表情符號，舉一至二例說明它在溝通上的功能", "m": ["reason"],
         "plan": ["主題句：人們愛用 emoji 有幾個原因", "原因一＋舉一個 emoji 當例子", "原因二＋舉一個 emoji 當例子", "收束"]},
        {"task": "以個人或親友經驗為例，討論可能造成的誤會或困擾，並提出化解方法", "m": ["exp", "solve"],
         "plan": ["帶入經驗：誰、傳了什麼、對方怎麼理解", "結果與感受", "化解方法 1–2 個（例如加上文字說明）", "收束"]}],
     "words": [["convey", "傳達"], ["tone", "語氣"], ["misunderstanding", "誤會"], ["misinterpret", "誤解"], ["generation gap", "代溝"], ["clarify", "釐清"]]},
    {"y": 111, "topic": "不同的公園", "p": [
        {"task": "描述圖 A 和圖 B 中的公園各有何特色", "m": ["pic", "intro"],
         "plan": ["主題句：兩座公園風格完全不同", "公園 A 的特色（設施、人在做什麼）", "In sharp contrast, 公園 B 的特色", "收束"]},
        {"task": "說明你心目中理想公園的樣貌與特色，並解釋理由", "m": ["choice", "reason"],
         "plan": ["My ideal park would be a place where ⋯", "特色一＋理由", "特色二＋理由", "收束"]}],
     "words": [["playground", "遊樂場"], ["facility", "設施"], ["shade", "樹蔭"], ["peaceful", "寧靜的"], ["pet-friendly", "對寵物友善的"], ["people of all ages", "各年齡層的人"]]},
    {"y": 110, "topic": "遊客到訪某場所的新聞畫面（花田與告示）", "p": [
        {"task": "描述圖片內容，包括人、事、物與發生的事情", "m": ["pic"],
         "plan": ["主題句：時間、地點", "人：遊客在做什麼", "物：告示寫什麼", "事：遊客的行為和告示的衝突", "收束"]},
        {"task": "以遊客或場所主人的立場，表達你的看法", "m": ["opinion"],
         "plan": ["From the owner's point of view, ⋯（一定要選定一個立場）", "讓步＋理由", "建議", "收束：重申看法"]}],
     "words": [["flower field", "花田"], ["trample", "踐踏"], ["ignore the sign", "無視告示"], ["take selfies", "自拍"], ["respect", "尊重"], ["considerate", "體貼的"]]},
    {"y": 109, "topic": "賣場週年慶的新聞報導", "p": [
        {"task": "描述兩張圖片的場景，以及正在發生的狀況", "m": ["pic"],
         "plan": ["主題句：週年慶當天的賣場", "第一張圖：玻璃門一推開，人群衝進去", "第二張圖：大家擠在櫃台前搶購", "收束：帶出接下來的事件"]},
        {"task": "敘述該事件接下來的發展和結果", "m": ["story"],
         "plan": ["承接句（過去式）", "事件發展 1–2 步", "轉折：變糟或轉機", "結果", "收束：一句教訓"]}],
     "words": [["anniversary sale", "週年慶"], ["discount", "折扣"], ["line up", "排隊"], ["rush into", "衝進"], ["chaos", "混亂"], ["security guard", "警衛"]]},
    {"y": 108, "topic": "臺灣最讓你驕傲的兩個面向", "p": [
        {"task": "描述兩個面向或事物，並說明它們為何讓你引以為榮", "m": ["intro", "reason"],
         "plan": ["主題句：說到臺灣，我想到⋯和⋯", "第一項＋特色＋為何驕傲", "第二項＋特色＋為何驕傲", "收束"]},
        {"task": "說明可以用什麼方式介紹或行銷這些臺灣特色", "m": ["solve"],
         "plan": ["主題句：可以用⋯的方式介紹給世界", "方法一＋效果", "方法二", "收束：這樣一來世界會更了解臺灣"]}],
     "words": [["night market", "夜市"], ["hospitality", "熱情好客"], ["convenient", "方便的"], ["promote", "推廣"], ["social media", "社群媒體"], ["tourist", "觀光客"]]},
]

# 第二批句型（tools/writing_more_sents.py）接在各模組最後
sys.path.insert(0, __import__("os").path.dirname(__file__))
from writing_more_sents import MORE
for m in M:
    old = {x[0] for x in m["sents"]}
    for x in MORE.get(m["id"], []):
        assert x[0] not in old, ("重複句型", m["id"], x[0]); m["sents"].append(x)
# 自我檢查：每個模組的 sents 角色都在 frame 裡、model 角色也在
for m in M:
    roles = [f[0] for f in m["frame"]]
    for s in m["sents"]:
        assert s[3] in roles, (m["id"], s)
        assert s[0].count("[") == s[0].count("]"), s
    for r in roles:
        assert any(s[3] == r for s in m["sents"]), (m["id"], "frame 角色沒有句子", r)
ids = {m["id"] for m in M}
for p in PROMPTS:
    for part in p["p"]:
        for mid in part["m"]:
            assert mid in ids, mid
    # 模組的 ys 要和拆題一致
for m in M:
    real = sorted({p["y"] for p in PROMPTS for part in p["p"] if m["id"] in part["m"]})
    assert real == sorted(m["ys"]), (m["id"], real, m["ys"])

# 範例段落的基礎版（1）與高分版（3）：同樣內容、不同程度。進階版（2）就是上面各模組 model 的 s。
MODEL_LV = {
 "pic": {1: [["The picture shows a big flower field on a sunny day.", "主題句"],
             ["There are many visitors in the field. Some are taking pictures, and some are walking among the flowers.", "整體場景"],
             ["Near the path, there is a sign. It says, “Please do not walk on the flowers.”", "細節"],
             ["However, a young couple is lying on the flowers, and many flowers are damaged.", "對比或補充"],
             ["It seems that some visitors do not care about the sign.", "收束"]],
         3: [["Depicted in the picture is a sea of blooming flowers on a bright spring afternoon, where crowds of visitors have gathered.", "主題句"],
             ["Some are strolling along the path, phones in hand, while others have wandered deep into the field in search of the perfect shot.", "整體場景"],
             ["Standing at the entrance is a sign that reads “You are welcome to enjoy the flowers and take photos, but please do not walk on them.”", "細節"],
             ["Ironically, just a few steps away, a young couple can be seen lying among the flowers, with the plants beneath them flattened.", "對比或補充"],
             ["What the scene reveals is that some visitors value a good photo far more than the owner's hard work.", "收束"]]},
 "story": {1: [["When the store opened, a lot of people ran inside.", "承接句"],
               ["Suddenly, an old woman fell down near the door.", "事件發展"],
               ["The people behind her did not see her and kept walking.", "轉折"],
               ["Luckily, a guard saw her and asked everyone to stop.", "轉折"],
               ["In the end, the woman went to the hospital, and after that the store let people in slowly.", "結果"],
               ["From this experience, people learned that safety is more important than a good price.", "收束"]],
           3: [["Hardly had the doors opened when hundreds of shoppers rushed inside.", "承接句"],
               ["In the confusion, an elderly woman near the entrance was knocked to the ground.", "事件發展"],
               ["Unaware of what had happened, the people behind her kept pushing forward.", "轉折"],
               ["Had it not been for a quick-thinking security guard who shouted for everyone to stop, she could have been seriously injured.", "轉折"],
               ["It was not until an ambulance arrived that the crowd finally calmed down. Later, the store decided to let shoppers in one small group at a time.", "結果"],
               ["Looking back, many shoppers realized that no discount is worth more than someone's safety.", "收束"]]},
 "exp": {1: [["Take my own experience for example.", "帶入經驗"],
             ["Last month, my aunt passed her driving test, and I sent her a smiley face.", "背景"],
             ["I wanted to say I was happy for her, but she thought I was laughing at her.", "經過"],
             ["She did not answer me for a whole day, and I felt very confused.", "結果與感受"],
             ["This experience made me understand that one emoji can mean different things to different people.", "連回論點"]],
         3: [["A case in point is what happened between my aunt and me last month.", "帶入經驗"],
             ["Having just passed her driving test, she sent me the good news, and I replied with a simple smiley face.", "背景"],
             ["Much to my surprise, she took it as sarcasm, which left her hurt and silent for a whole day.", "經過"],
             ["Only then did I realize how differently people of different generations read the same emoji.", "結果與感受"],
             ["It was this experience that made me understand the importance of adding a few words to an emoji.", "連回論點"]]},
 "reason": {1: [["There are several reasons why people like to use emojis.", "主題句"],
                ["One reason is that emojis are fast and easy.", "原因一"],
                ["For example, we can send a thumbs-up to say “OK.”", "說明或例子"],
                ["Another reason is that emojis can show our feelings. A laughing face tells others that we are joking.", "原因二"],
                ["In short, emojis make chatting easier and more fun.", "收束"]],
            3: [["The popularity of emojis can be attributed to two main factors.", "主題句"],
                ["Chief among them is speed: a single symbol can replace an entire sentence.", "原因一"],
                ["A typical example would be the thumbs-up, which can mean anything from “OK” to “Well done.”", "說明或例子"],
                ["Equally important is the fact that emojis convey emotions that plain words often fail to express; a laughing face, for instance, shows that a teasing remark is only a joke.", "原因二"],
                ["Since emojis make online conversations both faster and warmer, it is no wonder that people of all ages rely on them.", "收束"]]},
 "effect": {1: [["This trend has both good and bad effects.", "主題句"],
                ["On the positive side, pets can keep their owners company, especially people who live alone.", "正面影響"],
                ["For example, my neighbor walks her dog every morning, and she feels happier.", "例子"],
                ["On the negative side, pets cost a lot of money, and some owners leave their pets on the street.", "負面影響"],
                ["If this continues, there will be more and more stray animals.", "收束"]],
            3: [["This trend, while beneficial in many ways, also brings about some serious problems.", "主題句"],
                ["Pets can greatly ease loneliness, making daily life more meaningful for people who live alone.", "正面影響"],
                ["This is evident in the case of my neighbor, who now goes out for a walk every morning because of her dog.", "例子"],
                ["What is worrying, however, is that the rising cost of pet care has led some owners to abandon their animals.", "負面影響"],
                ["Should this trend continue without proper education, the number of stray animals may keep rising.", "收束"]]},
 "opinion": {1: [["In my opinion, we need typhoon days off.", "立場句"],
                 ["Some people think a typhoon day is just a holiday, but I don't agree.", "讓步"],
                 ["Last year, during a typhoon day, a big tree fell on the road to my school.", "理由或經驗"],
                 ["I was very glad that I stayed at home that day.", "理由或經驗"],
                 ["Therefore, I think typhoon days off are important for everyone's safety.", "收束"]],
             3: [["As far as I am concerned, typhoon days off are essential, provided that they are used for their real purpose.", "立場句"],
                 ["There is no denying that some people treat a typhoon day as an extra holiday; however, this should not make us forget that its main purpose is to keep everyone safe.", "讓步"],
                 ["Not only did a typhoon last year knock a huge tree onto the road I take to school, but it also flooded several streets nearby.", "理由或經驗"],
                 ["Had classes not been canceled, I might well have been hurt on my way to school.", "理由或經驗"],
                 ["All things considered, I firmly believe that typhoon days off should be kept, and that people should stay indoors rather than go out to have fun.", "收束"]]},
 "choice": {1: [["Of the three problems, I would choose mood swings.", "寫出選擇"],
                ["I choose it because it often hurts my family and me.", "理由"],
                ["As a high school student, I am happy one minute and angry the next. Sometimes I say mean things to my family.", "具體情境"],
                ["A first heartbreak is sad, but mood swings are more serious because they happen almost every day.", "比較"],
                ["That is why I would choose mood swings.", "收束"]],
            3: [["Were I given a robot helper, I would ask it to deal with my mood swings without hesitation.", "寫出選擇"],
                ["To me, nothing is more important than my relationships with the people I love, and mood swings threaten them more than anything else.", "理由"],
                ["As someone who often feels cheerful one minute and irritable the next, I know how easily a careless word can hurt my family.", "具體情境"],
                ["While a first heartbreak usually fades with time, mood swings affect my daily life almost every day, which is why they matter more to me.", "比較"],
                ["Given all these reasons, it is clear that mood swings are the problem I most need help with.", "收束"]]},
 "solve": {1: [["There are two ways to introduce these things to the world.", "主題句"],
               ["First, the government should invite foreign YouTubers to visit our night markets.", "方法一"],
               ["This can help people around the world see how fun Taiwan is.", "效果"],
               ["Besides, schools could invite international students to live with Taiwanese families.", "方法二"],
               ["In this way, more people will know and love Taiwan.", "收束"]],
           3: [["Several measures could be taken to introduce these treasures of Taiwan to the world.", "主題句"],
               ["The first step would be to invite foreign YouTubers to explore our night markets, so that their viewers can experience Taiwan's lively atmosphere through the screen.", "方法一"],
               ["Doing so would not only attract tourists but also present a true picture of everyday life in Taiwan.", "效果"],
               ["Another solution worth trying is to set up homestay programs in which international students live with Taiwanese families.", "方法二"],
               ["Only by letting people experience our culture firsthand can we truly make Taiwan known to the world.", "收束"]]},
 "intro": {1: [["I am proud of two things about Taiwan: night markets and friendly people.", "主題句"],
               ["Taiwan's night markets are famous for their cheap and delicious food.", "第一項"],
               ["They are busy and fun, so many people go there after work or school.", "特色或原因"],
               ["Another thing is the people. Taiwanese people are kind and always help tourists who get lost.", "第二項"],
               ["These are the things I like most about Taiwan.", "收束"]],
           3: [["Of all the things Taiwan has to offer, its night markets and its people stand out the most.", "主題句"],
               ["Known for their endless variety of street food, Taiwan's night markets attract visitors from all over the world.", "第一項"],
               ["What makes them special is that they serve not only as places to eat but also as places where people of all ages come together.", "特色或原因"],
               ["Equally impressive is the warmth of Taiwanese people, who rarely hesitate to help a lost tourist find the way.", "第二項"],
               ["It is this warmth that turns a first-time visitor into a returning one.", "收束"]]},
}
LEVELS = [[1, "基礎", "簡單句、常用句型，先求每句都寫對"], [2, "進階", "加上子句、轉折、讓步，句子有變化"], [3, "高分", "分詞構句、倒裝、強調句；寫錯反而扣分，有把握才用"]]
for m in M:
    v = {"2": m["model"].pop("s")}
    for k in (1, 3): v[str(k)] = MODEL_LV[m["id"]][k]
    m["model"]["v"] = v
    roles = [f[0] for f in m["frame"]]
    for k, ss in v.items():
        for s in ss: assert s[1] in roles, (m["id"], k, s)
    for s in m["sents"]: assert len(s) == 5 and s[4] in (1, 2, 3), (m["id"], s)
    for r in roles:
        for lv in (1, 2, 3):
            assert sum(s[3] == r and s[4] == lv for s in m["sents"]) >= 2, (m["id"], "每個步驟每種程度至少兩句", r, lv)

# 歷屆範文：每一年自己的一篇（tools/writing_essays.py）。段落任務頁的範例也從這裡取，
# 所以上面各模組的 model／MODEL_LV 不再輸出（留著只當寫作參考）。
sys.path.insert(0, __import__("os").path.dirname(__file__))
from writing_essays import ESSAYS
MID = {m["id"]: m for m in M}
for p in PROMPTS:
    e = ESSAYS[p["y"]]
    assert sorted(e) == [1, 2, 3], p["y"]
    for lv, paras in e.items():
        assert len(paras) == 2, (p["y"], lv)
        n = 0
        for k, para in enumerate(paras):
            used = set()
            for txt, tag in para:
                mid, role = tag.split(":")
                assert mid in p["p"][k]["m"], (p["y"], lv, k, tag, "不是這段題目的段落任務")
                assert role in [f[0] for f in MID[mid]["frame"]], (p["y"], tag)
                used.add(mid); n += len(txt.split())
            assert used == set(p["p"][k]["m"]), (p["y"], lv, k, "這段有任務沒寫到", set(p["p"][k]["m"]) - used)
        assert n >= 120, (p["y"], lv, "全文不到 120 字", n)
        print(p["y"], lv, n, "字")
    p["essay"] = {str(lv): paras for lv, paras in e.items()}
for m in M: m.pop("model", None)
for m in M: m["frame"] = [f[:2] for f in m["frame"]]   # 句型骨架只留在這份腳本裡參考，網頁直接列搭配句
out = dict(levels=LEVELS, mods=M, links=LINKS, avoid=AVOID, prompts=PROMPTS)
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("mods", len(M), "sents", sum(len(m["sents"]) for m in M), "links", sum(len(g[1]) for g in LINKS))
