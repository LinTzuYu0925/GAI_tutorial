---
theme: default
title: 雜亂訊息變成一張表：雲端 API 還是自架
info: |
  生成式AI原理 · L19
  客服中心要把四個通路來的訂單訊息整理成一張表；法務擔心個資、資訊部要成本與速度。先遮個資，再用 Gemini API 批次整理、驗證、和標準答案表比對；同一個任務用 Qwen fp16、4-bit 自架再做一次，用數字填決策表。回家作業：同一套步驟，換成維修中心的送修登記。
colorSchema: light
fonts:
  provider: none
  sans: '"Noto Sans TC", "Microsoft JhengHei", "PingFang TC", Inter, Arial'
  mono: '"JetBrains Mono", Consolas'
lineNumbers: false
drawings:
  persist: false
transition: fade
mdc: true
exportFilename: 19-api-vs-self-host
layout: center
class: cover
---

<div class="eyebrow">生成式AI原理 · L19</div>

# 雜亂訊息變成一張表：雲端 API 還是自架

<p class="subtitle">四個通路來的訂單訊息 → 一張乾淨的表；同一個任務做三次：Gemini API、Qwen fp16、Qwen 4-bit</p>

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-8">
  <span class="chip">先看資料</span><span class="arrow">→</span>
  <span class="chip">遮個資</span><span class="arrow">→</span>
  <span class="chip">SDK 呼叫＋usage</span><span class="arrow">→</span>
  <span class="chip">規則＋驗證</span><span class="arrow">→</span>
  <span class="chip">批次 → 資料表</span><span class="arrow">→</span>
  <span class="chip">對答案</span><span class="arrow">→</span>
  <span class="chip">自架 4-bit</span><span class="arrow">→</span>
  <span class="chip">決策表</span>
</div>

<!--
★ 開場（2 分）：L02 呼叫過一次 API。今天做一件公司每天都在做的事：一堆格式亂七八糟的文字，整理成一張表。順便回答採購問題：這件事交給雲端，還是自己跑？
今天的 lab 是「跟著做」：每一步都看一次。回家作業是同一套步驟、換一份資料，自己做。
-->

---

<div class="eyebrow">00 · Frame（定義問題）</div>

# 客服中心＋資訊部／法務：訂單訊息要整理成一張表

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L19】部門：客服中心、資訊部／法務<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>LINE、Email、門市電話、官網表單來的訂單訊息，格式五花八門；每週約 1 萬則，要整理成一張表：訂單編號、產品、數量、金額、日期、縣市</dd>
    <dt>現況痛點</dt><dd>人工一則一則打；法務擔心客人的姓名、電話外流；資訊部擔心成本與速度</dd>
    <dt>成功指標（KPI）</dt><dd>和標準答案表比對的格子正確率、編造了幾格；每 1,000 則的成本、每則秒數；整理不出來的交給人</dd>
    <dt>可用資料</dt><dd>24 則合成訊息（姓名、電話都是假的）＋講師做好的標準答案表</dd>
    <dt>限制與法規</dt><dd>個資法；免費方案的輸入可能被拿去改進模型；開放權重的授權依大小不同</dd>
  </dl>
</div>

<!--
★ 需求單（3 分）：合成資料是今天能放心送到雲端的前提。KPI 有三個面向：品質（對答案）、成本、延遲；另外兩欄（個資、授權）要讀條款。
「整理不出來的交給人」很重要：自動化不是 100% 自動，是「知道哪幾則要人看」。
-->

---

<div class="eyebrow">學習目標</div>

# 今天結束時，你能夠……

1. **先看資料**，在送出前用 regex（正規表示式：描述文字樣式的寫法）**遮掉個資**
2. **讀懂**一次 SDK（軟體開發套件：官方提供的 Python 函式庫）呼叫和回傳的 usage，**算出**每 1,000 則的成本
3. **寫規則**要求 JSON 陣列、**逐列驗證**，把一批訊息整理成一張**結構化資料表**
4. **用** <code>transformers</code> 和 chat template 自架同一個任務，並載入 4-bit 版本
5. **用**和標準答案表比對的數字**填寫**雲端 vs 自架的決策表

<div class="takeaway mt-4">今天每一格都看懂；回家作業換一份資料（維修中心的送修登記），自己再做一次。</div>

<!--
★ 目標（1 分）。不教（Agent 模組）：串流、schema 強制輸出（structured outputs）、tool calling、MCP。只認名字：Ollama／GGUF、NF4／GPTQ／AWQ。
-->

---

<div class="eyebrow">00 · Frame · 目標</div>

# 今天要做出什麼：左邊的訊息 → 右邊的表

<div class="grid gap-3 mt-1 items-center" style="grid-template-columns:minmax(0,0.75fr) 28px minmax(0,1.25fr)">
<div class="flex flex-col gap-2 goal-msgs">
<div class="node"><strong>LINE</strong><small>哈囉～我上禮拜三在信義店買的 AirMove 耳機左耳沒聲音😭 單號 A20391，刷了 NT$2,490……陳小姐 0912-000-341</small></div>
<div class="node"><strong>Email</strong><small>訂單編號：a-20455。2026/11/02 官網訂購 20000 行充一顆，共新台幣壹仟貳佰玖拾元整……臺中市西屯區</small></div>
<div class="node"><strong>官網表單</strong><small>品項：降噪耳罩 NC700｜數量：1｜金額：3.99k｜購買日：昨天｜縣市：新北</small></div>
</div>
<div class="arrow" style="font-size:24px;text-align:center">→</div>
<div>

<table class="vlines tight goal-table">
<thead><tr><th>order_id</th><th>product</th><th>qty</th><th>amount</th><th>date</th><th>city</th></tr></thead>
<tbody>
<tr><td>A20391</td><td>AirMove 藍牙耳機</td><td>—</td><td>2490</td><td>2026-11-11</td><td>台北市</td></tr>
<tr><td>A20455</td><td>20000mAh 行動電源</td><td>1</td><td>1290</td><td>2026-11-02</td><td>台中市</td></tr>
<tr><td>—</td><td>NC700 降噪耳罩</td><td>1</td><td>3990</td><td>2026-11-17</td><td>新北市</td></tr>
</tbody>
</table>

<div class="muted mt-1" style="font-size:13px">— ＝訊息沒提到（留空，不要猜）。這是標準答案表的前三列。</div>

</div>
</div>

<div class="takeaway mt-3">結構化資料：一則一列、欄位固定、值的寫法固定（整數、YYYY-MM-DD、清單裡的名稱），才能排序、加總、匯入系統。</div>

<!--
★ 目標畫面（3 分）：請學員找出左邊每一則「難」在哪：上禮拜三要換算成日期、信義店要換成台北市、NT$2,490 和壹仟貳佰玖拾要變成數字、a-20455 要變大寫、3.99k、昨天、新北。人來做都要想一下，這就是為什麼要用 LLM。
第一列的數量是空的：訊息沒寫「幾個」。等一下會看到模型很想填 1。
-->

---

<div class="eyebrow">00 · Frame · 一把尺</div>

# 決策表：五個欄位，今天結束時填滿

<table class="mt-2" style="font-size:18px">
<thead><tr><th style="width:18%">準則</th><th>雲端 API</th><th>自架開放模型</th></tr></thead>
<tbody>
<tr><td><b>成本</b></td><td>按 token 付費，用多少付多少</td><td>按 GPU 時數付費，閒著也要付</td></tr>
<tr><td><b>個資</b></td><td>資料送出公司；看服務條款與存放地區；<b>免費額度的輸入可能被拿去改進產品</b></td><td>資料不出公司</td></tr>
<tr><td><b>授權</b></td><td>服務條款</td><td>模型卡的 license，<b>同一家族不同大小可能不同</b></td></tr>
<tr><td><b>延遲</b></td><td>網路往返＋排隊</td><td>看你的 GPU</td></tr>
<tr><td><b>品質</b></td><td>通常較強的大模型</td><td>T4 放得下的小模型</td></tr>
</tbody>
</table>

<div class="takeaway mt-3">每一格都要有證據：成本、延遲、品質用 lab 量（品質＝和標準答案表比對），個資、授權讀條款。</div>

<!--
★ Frame（2 分）：先讓學員憑直覺在心裡選一邊，下課前用 lab 的數字再選一次，看有沒有改變。這張表的格式來自 L01 的價值地圖：每個主張都要有證據。
-->

---

<div class="eyebrow">01 · Find（找工具）· 問 AI</div>

# 先問 AI：這件事交給哪個模型？

<div class="grid grid-cols-[1fr_1.15fr] gap-6 mt-2" style="font-size:18px">
<div>

- 任務：一段文字 → 固定欄位的資料，叫 <strong>資訊擷取</strong>（information extraction）
- 兩條路都要問：<b>雲端 API</b>（先用免費額度）和 <b>T4 上自架的開放模型</b>
- 和 L13、L14 一樣：把限制寫進問題，回答才好核對

</div>
<div>

<PromptBox>我要把幾萬則繁體中文的訂單訊息（裡面有客人的姓名、電話）整理成表格：訂單編號、產品、數量、金額、日期、縣市。我想比較兩條路：雲端 LLM API（先用免費額度），和在 Colab T4 上自架的開放模型。各推薦一個，並列出：模型名稱、付費的單價（每百萬 token）、免費額度的限制、免費額度的資料會不會被拿去改進模型、開放模型的授權和參數量、能不能用 Python 呼叫。</PromptBox>

</div>
</div>

<div class="takeaway mt-3">AI 的回答一定要核對：單價、免費額度、授權常常是舊的。下一頁是講師核對的結果。</div>

<!--
★ 問 AI（3 分）：找工具（技能 1）的第四次，這次同時找雲端和開放模型。提示詞裡的每一個要求，就是下一頁表格的一欄。學員的 AI 推薦了別的模型，用同一張表判斷。
-->

---

<div class="eyebrow">01 · Find · 核對</div>

# 核對：今天用 Gemini 3.5 Flash-Lite 和 Qwen2.5-1.5B

<table class="mt-1 tight" style="font-size:14px">
<thead><tr><th style="width:26%">模型</th><th>單價（美元／百萬 token）</th><th>免費額度</th><th>資料</th><th>授權、大小</th></tr></thead>
<tbody>
<tr><td><strong>gemini-3.5-flash-lite</strong>（雲端）</td><td>輸入 0.30、輸出 2.50</td><td>有；每分鐘、每天有上限</td><td><b>免費額度的輸入可能被拿去改進產品</b></td><td>服務條款</td></tr>
<tr><td><strong>Qwen2.5-1.5B-Instruct</strong>（自架）</td><td>—（付 GPU 時數）</td><td>—</td><td>不出這台機器</td><td>Apache-2.0；1.54B，fp16 約 3.1 GB</td></tr>
</tbody>
</table>

<div class="grid grid-cols-2 gap-4 mt-2 small-nodes">
<div class="node node--warm"><strong>所以：送雲端之前先遮個資</strong><small>今天只送合成資料，一樣先遮（養成習慣）</small></div>
<div class="node node--primary"><strong>同一家族，授權不一樣</strong><small>Qwen2.5-3B-Instruct 標 other：換大小就要重讀</small></div>
</div>

<CellRef id="S1" kind="run">開 <code>lab19-order-table.ipynb</code>（T4 GPU），設好金鑰；確認印出 <code>24 則訊息</code>、<code>有金鑰</code></CellRef>

<div class="src">單價與資料使用：Google AI Studio 價格頁、使用條款（2026-11-26 讀取，S2、S3）；Qwen 授權與參數量：Hugging Face API（2026-12-09，S5）</div>

<!--
★ 核對（3 分）：重點在「資料」那一欄：雲端便宜又強，但免費額度的輸入可能被再利用，這就是法務的擔心。所以今天的流程第一步是遮個資。
金鑰：到 Google AI Studio 申請；Colab 左側 🔑 密鑰新增 GEMINI_API_KEY、打開筆記本存取權；VS Code 連 Colab 的人用 .env 上傳（兩種方法筆記本都會試）。沒有金鑰的人 Part B 會跳過，看講師的數字。
學員跟做：S1 約 1 分（安裝套件）。
-->

---

<div class="eyebrow">02 · Try（先看結果）· 先看資料</div>

# 先看資料：24 則訊息，哪裡難？

<table class="tight vlines" style="font-size:15px">
<thead><tr><th style="width:8%">編號</th><th>原文（節錄）</th><th style="width:38%">難在哪</th></tr></thead>
<tbody>
<tr><td>M02</td><td>11/17 下午高雄巨蛋店來電：客人說買了兩支 S2 手錶……沒有單號，金額沒講</td><td>11/17 是<b>來電日</b>，不是購買日；「兩支」＝2；沒講的要留空</td></tr>
<tr><td>M03</td><td>訂單編號：a-20455……20000 行充一顆，共新台幣壹仟貳佰玖拾元整</td><td>編號大小寫和符號；「行充」是暱稱；國字大寫金額</td></tr>
<tr><td>M05</td><td>行動電源跟耳機各買一個 一共3780 訂單A20512 板橋店拿的</td><td>兩種產品在同一則</td></tr>
<tr><td>M06</td><td>我的 Airmov 耳機充電盒蓋子卡住打不開，請問怎麼處理？</td><td>錯字；幾乎什麼都沒提到</td></tr>
<tr><td>M14</td><td>Hi, order A20501. I bought 2 power banks on Nov 10……</td><td>英文訊息</td></tr>
</tbody>
</table>

<CellRef id="A1" kind="run">各通路幾則、前 6 則原文；哪幾則有電話、金額有哪些寫法、哪幾則用相對日期</CellRef>

<div class="expect">講師實跑：LINE 7、Email 6、官網表單 6、門市電話 5；含電話的訊息 8 則（M01、M02、M08、M10、M12、M14、M16、M20）；金額寫法有 NT$、元、k、仟、千；相對日期 7 則</div>

<!--
★ 先看資料（3 分）：和 L14 回家作業一樣，拿到資料先看。請學員說出：哪一則人來做也要想一下？
「先看」決定了後面兩件事：有電話 → 送出前要遮；寫法很多 → 規則要寫清楚。
數字是講師本機實跑（CPU，同一份筆記本程式；research/lab-runs.md 2026-12-09），T4 上 Part A 結果相同（純 Python）。
學員跟做：A1 約 1 分。
-->

---

<div class="eyebrow">02 · Try · 遮個資</div>

# 送出去之前，先在自己的電腦上遮掉個資

<div class="grid grid-cols-[1fr_1.1fr] gap-5 mt-1" style="font-size:16px">
<div class="flex flex-col gap-2">
<div class="node node--warm"><strong>為什麼在送出前遮</strong><small>一送出去就收不回來；免費額度的輸入可能被拿去改進產品。整理表格用不到姓名電話，就不要送</small></div>
<div class="node"><strong>regex（正規表示式）</strong><small>描述「長什麼樣子的文字」：<code>09</code> 開頭共 10 碼＝手機。<code>re.sub(樣式, "[電話]", text)</code>＝把符合的換成記號</small></div>
</div>
<div>

<div class="expect" style="margin-top:0">M01 送出：……可以換嗎？<b>[姓名] [電話]</b><br>M14 送出：……I live in Kaohsiung. - <b>Mr. Lee</b>, <b>[電話]</b></div>

<div class="muted mt-2" style="font-size:15px">講師實跑：遮完後，24 則都沒有電話了；但 M14 的英文稱呼「Mr. Lee」沒遮到：規則只寫了中文的先生、小姐。</div>

</div>
</div>

<CellRef id="A2" kind="todo" prompt>在 A2 格 mask_pii() 的 TODO 寫「遮個資」：依序把三種個資換成記號，每一種一行（re.sub），結果都存回 text。<br>
1. 手機換成 [電話]：09 開頭共 10 碼，或 +886 開頭；中間可能有 - 或空白<br>
2. 市話換成 [電話]：0 開頭的 1～2 碼區碼（可能有括號），後面 7～8 碼，中間可能有 - 或空白<br>
3. 稱呼換成 [姓名]：一個中文字加「先生」或「小姐」<br>
規則：只改 A2 的 TODO；不要加 import；每行上面加一行中文註解。</CellRef>

<CellRef id="A3" kind="run">每一則都遮一次存到 <code>masked</code>；檢查遮完還有沒有電話；印出 3 則遮前、遮後</CellRef>

<!--
★ 遮個資（5 分；學員跟做 4 分）：A2 是今天第一個「寫」的格：複製提示框給 AI agent，寫完逐行讀懂。三行 regex 不用背，重點是會檢查：A3 自動數「遮完還有沒有電話」。
Mr. Lee 沒遮到是故意留的：遮罩一定會漏（英文名字、地址、Email……），所以「只送合成或去識別化資料」和「讀條款」都還是要做。回家作業會多遮 Email、地址、全名。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">02 · Try · SDK 呼叫</div>

# 一次 SDK 呼叫：先送一則，看看回來什麼

```python
it = client.interactions.create(
    model="gemini-3.5-flash-lite",                  # 用哪個模型（有免費額度）
    system_instruction="請把這則訂單訊息整理成 JSON。",  # 系統提示詞：先寫得很簡單
    input=MSGS[0]["masked"],                        # 遮過個資的那一則
    generation_config={"max_output_tokens": 4096},  # 回覆最多幾個 token
)
print(it.output_text)                               # 模型的文字回覆
print(it.usage.total_input_tokens, it.usage.total_output_tokens)   # 用了多少 token
```

<CellRef id="B1" kind="run">一則遮過的訊息 → Gemini 的回覆和 usage</CellRef>

<div class="expect">講師實跑：模型回「請提供您的<b>姓名</b>和<b>電話</b>，我來為您辦理換貨登記！」，再附上它<b>自己發明的欄位</b>（store、item、issue、request……），日期寫成「上禮拜三」。usage：輸入 67、輸出 171 token</div>

<div class="takeaway mt-2">呼叫很簡單；只說「整理成 JSON」，模型就自己決定欄位、還想跟客人聊天：規則要我們寫（B3）。</div>

<!--
★ SDK（5 分；學員跟做 2 分）：一行一行讀：model、system_instruction、input、max_output_tokens；output_text 是文字，usage 是 token 計數（付費層的帳單依據）。
這一則的回覆是講師本機實跑（2026-12-09，research/lab-runs.md）；同一個模型每次回覆可能不一樣，學員看到的會不同，重點一樣：沒有規則，欄位是模型自己想的。
新版 Gemini 會忽略 temperature（S2）；開放模型（今天的 Qwen）還是用溫度。
-->

---

<div class="eyebrow">02 · Try · usage → 成本</div>

# 從 usage 算每 1,000 則的成本

<div class="grid grid-cols-[1.1fr_1fr] gap-4 mt-1 items-stretch small-nodes">
<div class="node"><strong>照著算（B1 那一則）</strong><small>輸入 67、輸出 171 token；單價 0.30／2.50 美元每百萬 token<br>每則 ＝ 67 × 0.30 ÷ 10⁶ ＋ 171 × 2.50 ÷ 10⁶ ≈ 0.00045 美元<br>每 1,000 則 ≈ <b>0.45 美元</b>（免費額度內是 0，但有上限）</small></div>
<div class="node node--primary"><strong>三個常被忘記的地方</strong><small>① 系統提示詞每次都要送<br>② 模型的內部思考也算輸出 token<br>③ 重試一次就多付一次<br>→ 用整批的 usage 平均（B6），不要用一則估</small></div>
</div>

<CellRef id="B2" kind="todo" prompt>在 B2 格 cost_per_1000() 的 TODO 寫「每 1,000 則的成本」。一步一行，存成冒號前的變數名稱。<br>
1. per_msg：每則的成本＝in_tok × price_in ÷ 100 萬 ＋ out_tok × price_out ÷ 100 萬<br>
2. 回傳 per_msg 乘 1,000<br>
規則：只改 B2 的 TODO；只用函式的四個參數；每行上面加一行中文註解。</CellRef>

<div class="expect">講師實跑：B1 那一則 → 每 1,000 則約 0.45 美元（只是一則的估計）</div>

<!--
★ 成本（4 分；學員跟做 2 分）：和 L17 的差別：L17 用 tokenizer 自己數，今天用 API 回傳的 usage，包含系統提示詞和思考。成本欄寫「若改付費層」的單價，否則自架的比較沒有意義。
單價：Google AI Studio 價格頁（2026-11-26 讀取，S3）；上線前請再查一次。
-->

---

<div class="eyebrow">03 · Open（打開黑盒子）· 規則</div>

# 規則寫清楚，表才整理得出來

<div class="grid grid-cols-[1.4fr_1fr] gap-4 mt-1 small-nodes">
<div>

<table class="vlines tight" style="font-size:15px">
<thead><tr><th style="width:20%">欄位</th><th>規則（節錄自 <code>SYSTEM</code>）</th></tr></thead>
<tbody>
<tr><td>全部</td><td>只輸出一個 JSON 陣列；<b>沒提到填 null，不要猜</b></td></tr>
<tr><td>order_id</td><td>A 加 5 位數字，大寫、去符號；發票號碼不是</td></tr>
<tr><td>product</td><td>只能是 8 個產品名稱之一；兩種以上填「多項」</td></tr>
<tr><td>qty amount</td><td>寫了才填整數；不要用定價推算</td></tr>
<tr><td>date</td><td>購買日 YYYY-MM-DD；用<b>收到日期</b>換算</td></tr>
<tr><td>city</td><td>門市換成縣市（8 家門市的對照表）</td></tr>
</tbody>
</table>

</div>
<div class="flex flex-col gap-2">
<div class="node node--primary"><strong>build_prompt：一次送一批</strong><small>每行「編號｜收到日期｜遮過的訊息」：編號讓回覆對得回原訊息；收到日期讓模型能換算「昨天」</small></div>
<div class="node"><strong>CHECKS：每個欄位怎樣才算合格</strong><small>一個 dict：欄位 → 檢查函式。例：order_id 要整個符合「A＋5 位數字」</small></div>
</div>
</div>

<CellRef id="B3" kind="read">讀 <code>SYSTEM</code> 的每一條規則、<code>build_prompt</code> 印出的前兩則、<code>CHECKS</code></CellRef>

<div class="takeaway mt-2">沒寫的規則，模型就自己猜（B1）。回家作業要自己寫這一格。</div>

<!--
★ 規則（4 分；學員跟做 2 分，讀）：對照 B1：只說「整理成 JSON」時，模型自己發明欄位。現在每個欄位都有規則，而且清單（產品、門市、縣市）直接放進提示詞。
為什麼產品名稱要給清單：「行充」「豆腐頭」「Airmov」要對到同一個名字，表格才能加總。
回家作業第 2 步：SYSTEM 由學員自己寫（欄位不同），這一頁的寫法就是範本。
-->

---

<div class="eyebrow">03 · Open · 驗證</div>

# 驗證，不要相信：一批回覆，逐列檢查

<div class="flex items-center gap-1 mt-1 pipe-nodes">
<div class="node" style="flex:1"><strong>① 去圍欄</strong><small>去掉 json 圍欄</small></div><span class="arrow">→</span>
<div class="node" style="flex:1"><strong>② json.loads</strong><small>失敗 → 整批不收</small></div><span class="arrow">→</span>
<div class="node" style="flex:1"><strong>③ 是陣列嗎</strong><small>不是 → 整批不收</small></div><span class="arrow">→</span>
<div class="node node--primary" style="flex:1.6"><strong>④ 逐列檢查</strong><small>id 對？欄位齊？值是 null 或過 <code>CHECKS</code>？</small></div><span class="arrow">→</span>
<div class="node node--secondary" style="flex:0.9"><strong>收下</strong><small>good[id]</small></div>
</div>

<div class="muted mt-1" style="font-size:14px">沒被收下的那一則：B6 單獨再問一次；還是不合格，就<b>交給人工</b>。</div>

<CellRef id="B4" kind="todo" prompt>在 B4 格 parse_batch() 的 TODO 寫「驗證一批回覆」：只收下合格的列。一步一行，存成冒號前的變數名稱。<br>
1. text：去掉開頭和結尾的 json 圍欄（三個反引號）<br>
2. data：用 json.loads 解析 text；解析失敗就回傳空 dict<br>
3. 如果 data 不是 list，回傳空 dict<br>
4. good：空 dict；逐列看 data：row 是 dict、row 的 id 在 ids 裡、FIELDS 每個欄位都有，而且每個值是 None 或通過 CHECKS[欄位]，才把 row 的 FIELDS 存進 good[row 的 id]<br>
5. 回傳 good<br>
規則：只改 B4 的 TODO；只用 FIELDS、CHECKS、ids；不要加 import；每行上面加一行中文註解。</CellRef>

<!--
★ 驗證（6 分；學員跟做 4 分）：常見誤解：「提示詞說了只輸出 JSON，它就一定會」。模型給的是「看起來像 JSON 的文字」：可能有圍欄、單引號、清單外的名稱、把數字寫成字串。
和逐則處理不同的地方：一批裡壞一列，只丟那一列，不丟整批。
schema 強制輸出（structured outputs）能從 API 端保證格式，留到 Agent 模組。
-->

---

<div class="eyebrow">03 · Open · 驗證 · 練習</div>

# 練習：這一批回覆，哪幾列會被收下？

<table class="fill tight vlines mt-1" style="font-size:15px">
<thead><tr><th style="width:62%">模型回覆的一列（外面有 ```json 圍欄）</th><th>收下／退回，為什麼</th></tr></thead>
<tbody>
<tr><td><code>{"id": "M01", "order_id": "A20391", "product": "AirMove 藍牙耳機", "qty": null, "amount": 2490, …}</code></td><td class="blank"><FillIn id="parse.a" hint="例：收下，因為……" /></td></tr>
<tr><td><code>{"id": "M02", "order_id": null, "product": "S2 手錶", "qty": 2, …}</code></td><td class="blank"><FillIn id="parse.b" /></td></tr>
<tr><td><code>{"id": "M03", "order_id": "A20455", …, "amount": "1,290", …}</code></td><td class="blank"><FillIn id="parse.c" /></td></tr>
<tr><td><code>{"id": "M04", "order_id": null, "product": "NC700 降噪耳罩", "qty": 1, "amount": 3990, …}</code></td><td class="blank"><FillIn id="parse.d" /></td></tr>
</tbody>
</table>

<div class="muted mt-1" style="font-size:15px">「…」代表其他欄位都正確。先寫答案，再跑 B5 對一下。</div>

<FillClear group="parse" />

<CellRef id="B5" kind="run">把這一批回覆交給你的 <code>parse_batch</code>，印出每一列收下或退回</CellRef>

<!--
★ 練習（5 分）：個人、不收回。關鍵發現：「S2 手錶」看起來對，卻不在產品清單；"1,290" 有引號：是字串，不是整數。
-->

---
hostOnly: true
---

<div class="eyebrow">03 · Open · 驗證 · 練習解答</div>

# 練習解答：收下、退回、退回、收下

<table class="vlines" style="font-size:18px">
<thead><tr><th style="width:12%">列</th><th style="width:14%">結果</th><th>為什麼</th></tr></thead>
<tbody>
<tr><td>M01</td><td>收下</td><td>每個值都是 null 或合格；圍欄先去掉了</td></tr>
<tr><td>M02</td><td>退回</td><td>「S2 手錶」不在產品清單（應是「智慧手錶 S2」）</td></tr>
<tr><td>M03</td><td>退回</td><td><code>"1,290"</code> 是字串，不是整數</td></tr>
<tr><td>M04</td><td>收下</td><td>格式、欄位、值都對</td></tr>
</tbody>
</table>

<div class="takeaway mt-4">怎麼判斷：B5 印出「收下、退回、退回、收下」。M02 最危險：沒有清單檢查，表裡就會有兩種寫法的同一個產品，加總就錯了。</div>

<!--
★ 解答（2 分）：退回的列不是丟掉：B6 會單獨再問一次，還是不行才交給人工。
-->

---

<div class="eyebrow">03 · Open · 批次</div>

# 批次：一次送 8 則，比一次送 1 則省很多

<div class="grid grid-cols-2 gap-6 mt-2" style="font-size:16px">
<div class="node"><strong>一次 1 則：24 次呼叫</strong><small>每次都要再送一遍 <code>SYSTEM</code>（規則很長）。講師實跑：這一則輸入 <b>535</b> token<br>免費額度的「每分鐘請求數」很快就用完</small></div>
<div class="node node--primary"><strong>一次 8 則：3 次呼叫</strong><small><code>SYSTEM</code> 每 8 則才送一次。講師實跑：平均每則輸入 <b>121</b> token<br>呼叫 3 次、14 秒，24 則都合格</small></div>
</div>

<div class="grid grid-cols-2 gap-6 mt-3" style="font-size:16px">
<div class="node node--warm"><strong>代價</strong><small>一個回覆壞掉，可能整批 8 則都要重來；一批太大，回覆可能被截斷（<code>max_output_tokens</code>）</small></div>
<div class="node node--secondary"><strong>所以要有編號</strong><small>回覆的每一列帶著 id：哪一列對到哪一則訊息不會亂；缺哪幾個 id，就只重問那幾則</small></div>
</div>

<CellRef id="B6" kind="run">24 則分 3 批送出；沒過的單獨再問一次；印出呼叫次數、秒數、每則 token；再送 1 則做對照</CellRef>

<div class="expect">講師實跑：呼叫 3 次、14 秒；合格 24 則，交給人工 0 則。一次 8 則：每則輸入 121、輸出 63 token；一次 1 則：輸入 535、輸出 93 token</div>

<!--
★ 批次（4 分；學員跟做 2 分）：535 vs 121：差的幾乎都是 SYSTEM，每次呼叫都要再送一次。批次越大越省，但一個回覆壞了損失越大，也更容易超過輸出上限：8 是一個折衷，回家作業加分題可以試別的大小。
免費額度有每分鐘請求上限，一次 1 則跑 1 萬則會一直被擋；批次也是為了這個。
數字是講師本機實跑（research/lab-runs.md 2026-12-09），每次會有一點不同。
-->

---

<div class="eyebrow">03 · Open · 資料表</div>

# 整理成一張資料表：每則一列，整理不出來的也要在表裡

<CellRef id="B7" kind="todo" prompt>在 B7 格 to_table() 的 TODO 寫「整理成資料表」。一步一行，存成冒號前的變數名稱。<br>
1. rows：msgs 的每一則一列：id、channel，加上 results 裡這一則的六個欄位（FIELDS）；不在 results 裡的，六個欄位都是 None。status：有結果填 "ok"，沒有填 "交給人工"<br>
2. df：rows 變成 DataFrame，欄位照 COLUMNS 的順序<br>
3. df：qty、amount 轉成可以有空值的整數（"Int64"）<br>
規則：只改 B7 的 TODO；不要加 import；每行上面加一行中文註解。</CellRef>

<table class="vlines mini mt-2">
<thead><tr><th>id</th><th>channel</th><th>order_id</th><th>product</th><th>qty</th><th>amount</th><th>date</th><th>city</th><th>status</th></tr></thead>
<tbody>
<tr><td>M01</td><td>LINE</td><td>A20391</td><td>AirMove 藍牙耳機</td><td>1</td><td>2490</td><td>2026-11-11</td><td>台北市</td><td>ok</td></tr>
<tr><td>M02</td><td>門市電話</td><td>—</td><td>智慧手錶 S2</td><td>2</td><td>—</td><td>—</td><td>高雄市</td><td>ok</td></tr>
<tr><td>M03</td><td>Email</td><td>A20455</td><td>20000mAh 行動電源</td><td>1</td><td>1290</td><td>2026-11-02</td><td>台中市</td><td>ok</td></tr>
</tbody>
</table>
<div class="shot-cap">B7 印出的前 3 列（講師實跑，雲端；— ＝空）。也存成 <code>orders_clean.csv</code>，Excel 打得開</div>

<div class="takeaway mt-2" style="font-size:17px">「交給人工」也留在表裡：表永遠是 24 列，整理不出來的不能「消失」。</div>

<!--
★ 資料表（5 分；學員跟做 3 分）：這張表就是今天的交付物，也是回家作業要交出來的東西。Int64（大寫 I）是 pandas 可以有空值的整數；一般的 int 不能有空值。
存 CSV 用 utf-8-sig：Excel 打開中文才不會亂碼。
看第一列：qty 是 1，可是 M01 沒寫數量。下一頁對答案就會看到。
-->

---

<div class="eyebrow">04 · Measure（量測驗收）· 對答案</div>

# 和標準答案表比對：紅格子在哪？

<div class="grid grid-cols-[1fr_1.1fr] gap-5 mt-1" style="font-size:16px">
<div class="flex flex-col gap-2">
<div class="node"><strong>格子正確率</strong><small>24 則 × 6 欄＝144 格，有幾格和答案一樣（兩邊都空也算對）</small></div>
<div class="node node--warm"><strong>編造</strong><small>答案是空的（訊息沒寫），表裡卻有值：最危險，因為看起來很正常</small></div>
<div class="node"><strong>漏掉</strong><small>答案有值，表裡卻是空的：比較安全，人看得出來</small></div>
</div>
<div>

<div class="expect" style="margin-top:0">講師實跑（雲端）：格子正確率 <b>94.4%</b>；整列全對 70.8%；<b>編造 6 格</b>、漏掉 1 格<br>每欄：order_id 100%、product 96%、<b>qty 75%</b>、amount 100%、date 96%、city 100%<br>每 1,000 則約 0.19 美元（付費層單價）</div>

<div class="muted mt-2" style="font-size:15px">錯的 8 格裡，6 格是 qty：訊息沒寫數量，模型填了 1 或 2。</div>

</div>
</div>

<CellRef id="B8" kind="run">我們寫好的 <code>compare</code>：你的表和標準答案表並排，不一樣的格子標紅；印出正確率、編造、漏掉、每 1,000 則成本</CellRef>

<div class="takeaway mt-2">一個分數不夠：要分開看「編造」和「漏掉」，再一格一格看紅格子為什麼錯。</div>

<!--
★ 對答案（4 分；學員跟做 1 分）：對答案的程式和標準答案表都是我們給的：學員不用寫評分程式，重點是讀紅格子。
規則明明寫「寫了數量才填」，模型還是很想填 1：這就是「編造」，看起來合理、其實訊息沒寫。下一頁一格一格看原因。
-->

---

<div class="eyebrow">04 · Measure · 練習</div>

# 練習：這四個紅格子，為什麼錯？

<table class="fill tight vlines mt-1" style="font-size:15px">
<thead><tr><th style="width:44%">原文（節錄）</th><th style="width:20%">表 ／ 答案</th><th>原因</th></tr></thead>
<tbody>
<tr><td>M01：……在信義店買的 AirMove 耳機左耳沒聲音……</td><td>qty：1 ／ 空</td><td class="blank"><PickIn id="red.m01" :options="['編造：訊息沒寫，表卻有值', '日期換算錯', '規則沒寫清楚，答案有爭議', '遮個資改到內容', '其他']" /></td></tr>
<tr><td>M08（收到 11-17，星期二）：客人上週六買空氣清淨機 P3……</td><td>date：2026-11-08 ／ 2026-11-14</td><td class="blank"><PickIn id="red.m08" :options="['編造：訊息沒寫，表卻有值', '日期換算錯', '規則沒寫清楚，答案有爭議', '遮個資改到內容', '其他']" /></td></tr>
<tr><td>M20：熟客說昨天買了 AirMove 跟 65W 充電頭，結帳 3180……</td><td>qty：2 ／ 空</td><td class="blank"><PickIn id="red.m20" :options="['編造：訊息沒寫，表卻有值', '日期換算錯', '規則沒寫清楚，答案有爭議', '遮個資改到內容', '其他']" /></td></tr>
<tr><td>M24：我在網路上看到你們的檯燈打折，是真的嗎</td><td>product：空 ／ 智慧檯燈 L1</td><td class="blank"><PickIn id="red.m24" :options="['編造：訊息沒寫，表卻有值', '日期換算錯', '規則沒寫清楚，答案有爭議', '遮個資改到內容', '其他']" /></td></tr>
</tbody>
</table>

<FillClear group="red" />

<div class="muted mt-2" style="font-size:16px">再想一題：如果要修，你會改<b>規則</b>（<code>SYSTEM</code>）、改<b>檢查</b>（<code>CHECKS</code>），還是改<b>標準答案</b>？</div>

<!--
★ 練習（4 分）：個人、不收回。這四格來自講師實跑；學員自己跑的紅格子可能不一樣，用同樣的選項判斷自己的。
-->

---
hostOnly: true
---

<div class="eyebrow">04 · Measure · 練習解答</div>

# 練習解答：兩格是模型錯，兩格是規則沒寫清楚

<table class="vlines" style="font-size:17px">
<thead><tr><th style="width:10%">格</th><th style="width:30%">原因</th><th>怎麼修</th></tr></thead>
<tbody>
<tr><td>M01 qty</td><td>編造</td><td>規則已經寫了「寫了數量才填」：模型沒照做。這種錯要靠<b>量</b>才抓得到；可以把規則放到更前面、加一個例子</td></tr>
<tr><td>M08 date</td><td>日期換算錯</td><td>11-17 是星期二，上週六是 11-14；模型多退了一週。可以在 <code>build_prompt</code> 加上星期幾，或日期改用程式算</td></tr>
<tr><td>M20 qty</td><td>規則沒寫清楚</td><td>買了兩樣、沒寫幾個：算 2 還是空？規則「多項時填總數」和「寫了才填」打架：先決定，再改規則或答案</td></tr>
<tr><td>M24 product</td><td>規則沒寫清楚</td><td>只說「檯燈」：我們只有一款檯燈，答案填 L1；模型留空也說得通。寫一條「只有一款的就填那一款」</td></tr>
</tbody>
</table>

<div class="takeaway mt-3">怎麼判斷：先問「訊息裡有沒有寫」，再問「規則有沒有寫清楚」。標準答案也是人做的，有爭議就先講好規則。</div>

<!--
★ 解答（3 分）：最重要的觀念：紅格子不一定是模型錯。M20、M24 是規則和答案表的問題：真實專案裡，先和需求單位把規則講清楚，比換更大的模型有用。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">05 · 自架（同一個任務）· chat template</div>

# 自架：transformers 的 generate ＋ chat template

```python
m = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": build_prompt(batch)}]
ids = tok.apply_chat_template(m, add_generation_prompt=True,
                              return_tensors="pt", return_dict=True).to(model.device)
out = model.generate(**ids, max_new_tokens=1024, do_sample=False)
reply = tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True)
```

<div class="grid grid-cols-3 gap-4 mt-2" style="font-size:16px">
<div class="node"><strong>chat template（對話範本）</strong><small>把 system／user 包成模型訓練時看過的格式（特殊 token 標出誰在說話）</small></div>
<div class="node"><strong>generate</strong><small>就是 L18 的接龍迴圈；<code>do_sample=False</code>＝每次選機率最高的（貪婪）</small></div>
<div class="node"><strong>decode</strong><small>切掉提示詞那一段，只留新生成的文字</small></div>
</div>

<CellRef id="C1" kind="run">載入 Qwen2.5-1.5B-Instruct 的 tokenizer，印出套完範本的文字（最後一段）</CellRef>

<div class="takeaway mt-2">只換「產生文字的函式」：<code>SYSTEM</code>、<code>build_prompt</code>、<code>parse_batch</code>、<code>to_table</code>、<code>compare</code> 都一樣，比較才公平。</div>

<!--
★ 自架（5 分；學員跟做 1 分）：C1 會印出 &lt;|im_start|&gt;system、&lt;|im_start|&gt;user、&lt;|im_start|&gt;assistant 這種特殊標記。明天 L20 的微調資料也要用同一個範本。
-->

---

<div class="eyebrow">05 · 自架 · 量化</div>

# 量化（quantization）：每個權重用更少的位元

<div class="grid grid-cols-[1.1fr_1fr] gap-6 mt-2 items-center">
<div>

<svg viewBox="0 0 400 170" style="width:100%" aria-label="一把尺上只有 16 個刻度；連續的權重值被移到最近的刻度上">
  <line x1="20" y1="80" x2="380" y2="80" stroke="var(--text)" stroke-width="2"/>
  <g stroke="var(--primary)" stroke-width="2">
  <line x1="20" y1="68" x2="20" y2="92"/><line x1="44" y1="68" x2="44" y2="92"/><line x1="68" y1="68" x2="68" y2="92"/><line x1="92" y1="68" x2="92" y2="92"/><line x1="116" y1="68" x2="116" y2="92"/><line x1="140" y1="68" x2="140" y2="92"/><line x1="164" y1="68" x2="164" y2="92"/><line x1="188" y1="68" x2="188" y2="92"/>
  <line x1="212" y1="68" x2="212" y2="92"/><line x1="236" y1="68" x2="236" y2="92"/><line x1="260" y1="68" x2="260" y2="92"/><line x1="284" y1="68" x2="284" y2="92"/><line x1="308" y1="68" x2="308" y2="92"/><line x1="332" y1="68" x2="332" y2="92"/><line x1="356" y1="68" x2="356" y2="92"/><line x1="380" y1="68" x2="380" y2="92"/></g>
  <circle cx="103" cy="40" r="6" fill="var(--warm-accent)"/><line x1="103" y1="46" x2="94" y2="66" stroke="var(--warm-accent)" stroke-width="2"/>
  <circle cx="247" cy="40" r="6" fill="var(--warm-accent)"/><line x1="247" y1="46" x2="238" y2="66" stroke="var(--warm-accent)" stroke-width="2"/>
  <text x="20" y="125" style="font-size:16px" fill="var(--primary)">4 bit ＝ 2⁴ ＝ 16 個刻度</text>
  <text x="20" y="155" style="font-size:16px" fill="var(--warm-accent)">橘點：原本的權重 → 移到最近的刻度</text>
</svg>

</div>
<div>

<table style="font-size:18px">
<thead><tr><th>格式</th><th>每個權重</th><th>1.5B 模型</th></tr></thead>
<tbody>
<tr><td>fp32</td><td>4 bytes</td><td>6 GB</td></tr>
<tr><td>fp16</td><td>2 bytes</td><td>3 GB</td></tr>
<tr><td>4-bit</td><td>≈ 0.5 byte</td><td>≈ 0.75 GB</td></tr>
</tbody>
</table>
<div class="shot-cap">只算權重；實際 VRAM 還要加上 KV cache 和計算空間（lab 實測）</div>

</div>
</div>

<div class="takeaway mt-2">和 L08 的 VQ 同一招：「移到最近的刻度」；省下記憶體，換一些精度（多少，lab 量）。</div>

<!--
★ 量化（4 分）：L04 學過「參數量 × 每個參數幾 byte」的估算，今天只是把 byte 數變小。DL 課第 67–72 頁提過模型壓縮。真正的 4-bit 方法每一小組權重有自己的尺（縮放係數），所以誤差比一把共用的尺小。
-->

---

<div class="eyebrow">05 · 自架 · 量化 · 練習</div>

# 練習：7B 模型放得進 T4 嗎？

<div class="grid grid-cols-[1fr_1.4fr] gap-5 mt-1" style="font-size:17px">
<div class="node"><strong>照著做：1.5B</strong><small>fp16：1.5 × 2 ＝ 3 GB<br>4-bit：1.5 × 0.5 ≈ 0.75 GB<br>T4 可用約 15 GB → 都放得下</small></div>
<div>

<table class="fill tight vlines">
<thead><tr><th style="width:20%">模型</th><th>fp16 權重（GB）</th><th>4-bit 權重（GB）</th><th>T4 放得下哪個？</th></tr></thead>
<tbody>
<tr><td>7B</td><td class="blank"><FillIn id="vram.7f" hint="例：參數量 × 2……" /></td><td class="blank"><FillIn id="vram.74" /></td><td class="blank"><FillIn id="vram.7ok" /></td></tr>
<tr><td>14B</td><td class="blank"><FillIn id="vram.14f" /></td><td class="blank"><FillIn id="vram.144" /></td><td class="blank"><FillIn id="vram.14ok" /></td></tr>
</tbody>
</table>

<FillClear group="vram" />

</div>
</div>

<div class="muted mt-2" style="font-size:16px">提醒：權重之外還要留空間給 KV cache 和計算（L18）；一次送 8 則，輸入變長，KV cache 也變大。</div>

<!--
★ 練習（4 分）：個人作業，和 L04 的 VRAM 練習同一個算法。發現：7B 在 fp16 剛好卡在邊緣（14 GB，沒空間給 KV cache），4-bit 就輕鬆放得下。
-->

---
hostOnly: true
---

<div class="eyebrow">05 · 自架 · 量化 · 練習解答</div>

# 練習解答：4-bit 讓 7B「放得下」

<table class="vlines" style="font-size:19px">
<thead><tr><th>模型</th><th>fp16</th><th>4-bit</th><th>T4（約 15 GB）</th></tr></thead>
<tbody>
<tr><td>7B</td><td>14 GB</td><td>≈ 3.5 GB</td><td>fp16 幾乎沒空間給 KV cache → 實務上用 4-bit</td></tr>
<tr><td>14B</td><td>28 GB</td><td>≈ 7 GB</td><td>只有 4-bit 放得下</td></tr>
</tbody>
</table>

<div class="takeaway mt-4">怎麼判斷：參數量（十億）× 每個權重幾 byte ＝ GB；再留幾 GB 給 KV cache 和計算。</div>

<!--
★ 解答（2 分）：實際 4-bit 檔案會比 0.5 byte × 參數量稍大：嵌入層、輸出層常保留較高精度。lab 量到的 VRAM 會說明這一點。
-->

---

<div class="eyebrow">05 · 自架 · fp16 vs 4-bit</div>

# 同一個任務，自架再做兩次：fp16 和 4-bit

<div class="grid grid-cols-2 gap-6 mt-2" style="font-size:16px">
<div class="node"><strong>C2：fp16</strong><small>同一份 <code>SYSTEM</code>、一次 8 則、同一個 <code>parse_batch</code>、<code>to_table</code>、<code>compare</code>；印出載入後 VRAM、每則秒數、紅格子</small></div>
<div class="node node--secondary"><strong>C3：4-bit（NF4）</strong><small>只多一個 <code>BitsAndBytesConfig</code>；bitsandbytes 需要 GPU</small></div>
</div>

<CellRef id="C2" kind="run">自架 fp16：同一套流程，印出 VRAM、合格幾則、格子正確率、前 8 列</CellRef>

<CellRef id="C3" kind="run">自架 4-bit：同一套流程，印出 VRAM、格子正確率</CellRef>

<div class="expect">講師本機 CPU 試跑（同一個 1.5B，fp32，不上決策表）：呼叫 27 次；合格 <b>1</b> 則、交給人工 <b>23</b> 則；格子正確率 34%。T4 的 fp16、4-bit 待實跑</div>

<div class="takeaway mt-2">先猜再看：小模型會在哪幾欄掉分？是格式壞掉（交給人工）多，還是編造多？</div>

<!--
★ fp16 vs 4-bit（6 分；學員跟做：C2、C3 各約數分鐘，T4 實測後更新）：等 C2 跑的時候，請學員先在心裡猜。
小模型常見的問題：回覆不是合法 JSON 陣列（整批退回 → 單獨重問 → 交給人工）、日期換算、把沒寫的填上。
講師本機 CPU 試跑同一個 1.5B（2026-12-09，research/lab-runs.md）：JSON 是合法的，但數量、金額、單號照抄原文（「一顆」「NT$2,490」「a-20455」）、寫「臺中市」，產品名稱還出現簡體字：CHECKS 全部擋下，所以幾乎都交給人工、編造 0 格。重點：驗證擋住了錯的值，沒有讓它進表；這也是 L20 要用微調解決的問題。
T4 上 fp16 是同一個模型、同樣不抽樣，結果應該很接近；以 T4 實跑為準。
-->

---

<div class="eyebrow">06 · Measure · 決策表</div>

# 三種做法並排：用數字填決策表

<table class="mt-1" style="font-size:16px">
<thead><tr><th style="width:24%">方法</th><th>格子正確率</th><th>編造</th><th>交給人工</th><th>秒／則</th><th>VRAM</th><th>每千則</th></tr></thead>
<tbody>
<tr><td>雲端 gemini-3.5-flash-lite</td><td>94.4%</td><td>6 格</td><td>0</td><td>0.6</td><td>0</td><td>$0.19</td></tr>
<tr><td>自架 fp16</td><td colspan="6" class="muted">待 T4 實跑</td></tr>
<tr><td>自架 4-bit</td><td colspan="6" class="muted">待 T4 實跑</td></tr>
</tbody>
</table>
<div class="shot-cap">雲端那一列：講師本機實跑（2026-12-09）；自架成本只算 GPU 租金（假設每小時 0.5 美元）</div>

<CellRef id="D1" kind="run">三種做法的比較表：格子正確率、整列全對、編造、交給人工、秒／則、VRAM、每千則美元</CellRef>

<div class="takeaway mt-2">決策表的成本、延遲、品質三欄填數字；個資、授權兩欄讀條款。雲端便宜又準，但要遮個資、讀條款；自架資料不出門，但要量品質夠不夠。</div>

<!--
★ 決策表（4 分）：請學員把自己的數字填進第 5 頁的決策表，再選一次：一開始的直覺有沒有改變？
秒／則：雲端 14 秒 ÷ 24 則（一次 8 則，含網路往返）。在比較表那一格改 GPU_PER_HOUR（0.2、2.0）重跑，看自架成本的結論會不會翻轉。
-->

---

<div class="eyebrow">07 · Ship（交付）</div>

# 交付：貼一則訊息 → 一列資料表

<div class="grid grid-cols-[1.1fr_1fr] gap-6 mt-2" style="font-size:18px">
<div>

- 用 4-bit 自架模型（資料不出這台機器）
- 先遮個資，再整理；畫面上顯示「送進模型的文字」
- 驗證不合格 → status 顯示「交給人工」，不亂猜
- <code>share=True</code>：暫時的公開網址（期限看執行時的輸出），只放合成資料示範（L04）

</div>
<div class="node node--primary"><strong>畫面</strong><small>輸入：訂單訊息、收到日期<br>輸出：已遮個資的文字、整理好的一列（order_id … city、status）<br>截圖待 T4 實跑</small></div>
</div>

<CellRef id="D2" kind="run">啟動 Gradio 小工具；打開印出的網址，貼一則自己寫的訂單訊息試試</CellRef>

<div class="takeaway mt-2">好的整理工具知道自己什麼時候不確定：不合格就交給人。</div>

<!--
★ Ship（4 分；學員跟做 3 分）：這是第五天的交付作品，也可以發展成期末專題。請學員貼一則「很難」的訊息（例如沒有任何數字），看會不會編造。分享網址不要貼到公開地方。
-->

---

<div class="eyebrow">07 · 延伸 · 講師示範</div>

# 筆電上跑：Ollama 與 GGUF

<div class="grid grid-cols-2 gap-6 mt-4" style="font-size:19px">
<div class="node"><strong>GGUF</strong><small>一種存放「已量化模型」的檔案格式，CPU 也能跑</small></div>
<div class="node node--secondary"><strong>Ollama</strong><small>在筆電上下載並執行 GGUF 模型的工具，一行指令就能對話；適合離線示範</small></div>
</div>

<div class="takeaway mt-4">同一個 4-bit 的想法，搬到筆電上：資料完全不出這台電腦。</div>

<!--
○ 示範（2 分）：講師筆電示範 `ollama run qwen2.5:1.5b`（課前先下載），把一則訂單訊息和 SYSTEM 貼進去。指令與版本待講師確認。學員不必操作。
-->

---

<div class="eyebrow">08 · 交接</div>

# 留給 Agent 模組：串流、schema 強制輸出、tool calling

<div class="grid grid-cols-3 gap-4 mt-4" style="font-size:17px">
<div class="node"><strong>串流（streaming）</strong><small>邊生成邊顯示，降低使用者感覺到的等待</small></div>
<div class="node node--secondary"><strong>schema 強制輸出</strong><small>由 API 保證輸出符合 JSON schema（欄位與型別的規格）：今天 <code>CHECKS</code> 檢查的型別，API 先幫你擋</small></div>
<div class="node node--primary"><strong>tool calling、MCP</strong><small>讓模型呼叫你的函式與外部系統（例如把整理好的列寫進資料庫）</small></div>
</div>

<div class="takeaway mt-4">今天停在「規則要求 JSON ＋ 自己驗證」：先懂為什麼需要驗證，Agent 模組再用工具自動化。schema 也擋不住「編造」：對答案還是要做。</div>

<!--
★ 交接（2 分）：課程地圖 §13：GAI 教到 SDK 呼叫、token 成本、JSON＋json.loads；Agent 模組 #3、#4 接手。schema 能保證 qty 是整數，但保證不了「訊息裡真的有寫數量」：M01 的紅格子 schema 一樣會放過。
-->

---

<div class="eyebrow">09 · 風險（Risk）</div>

# 風險：資料存放地區、服務條款、遮罩會漏、授權依大小不同

<table class="mt-2" style="font-size:16px">
<thead><tr><th style="width:20%">風險</th><th>例子</th><th style="width:36%">怎麼做</th></tr></thead>
<tbody>
<tr><td>資料存放地區</td><td>訂單訊息送到海外伺服器處理</td><td>和法務確認個資法與合約要求</td></tr>
<tr><td>輸入被再利用</td><td>免費額度的條款允許用輸入改進產品</td><td>讀服務條款；正式資料用付費層或自架</td></tr>
<tr><td>遮罩會漏</td><td>A3 的「Mr. Lee」沒遮到；地址、Email、全名今天都沒遮</td><td>遮完要檢查；遮罩不是保證，只是減少</td></tr>
<tr><td>編造的資料進了系統</td><td>M01 的數量 1：看起來正常，其實訊息沒寫</td><td>定期抽樣對答案；不合格的交給人</td></tr>
<tr><td>授權依大小不同</td><td>Qwen2.5-1.5B 是 Apache-2.0；同家族的 3B 是另一種授權</td><td>每一個大小都去讀模型卡的 license</td></tr>
</tbody>
</table>

<div class="src">授權：Hugging Face API（2026-12-09，S5）；免費額度資料使用：AI Studio 條款（S2）</div>

<!--
★ 風險（3 分）：授權依大小不同是最容易踩到的坑：測試時用 1.5B，上線時想換 3B 提升品質，授權就變了。法條細節由法務判斷。
-->

---

<div class="eyebrow">10 · 解決方案卡</div>

# 解決方案卡：今天這張單

<table class="fill tight mt-1" style="font-size:16px"><thead><tr><th style="width:34%">問題</th><th>你的答案</th></tr></thead><tbody>
<tr><td>1 輸入什麼、輸出什麼？（任務名稱）</td><td class="blank"><FillIn id="card.q1" hint="例：一段文字 → 固定欄位的一列：資訊擷取……" /></td></tr>
<tr><td>2 手上有什麼資料？</td><td class="blank"><FillIn id="card.q2" /></td></tr>
<tr><td>3 哪一類模型？</td><td class="blank"><FillIn id="card.q3" /></td></tr>
<tr><td>4 現成工具？為什麼選它？T4 跑得動嗎？授權、個資呢？</td><td class="blank"><FillIn id="card.q4" /></td></tr>
<tr><td>5 在我們的需求上怎麼量？</td><td class="blank"><FillIn id="card.q5" /></td></tr>
<tr><td>6 不夠時：哪個槓桿？要微調嗎？要改結構嗎？</td><td class="blank"><FillIn id="card.q6" hint="例：編造 → 改規則、加例子；小模型格式不穩 → …" /></td></tr>
</tbody></table>

<FillClear group="card" />

<div class="takeaway mt-2">每一堂都填同一張卡：課程結束時，你有一本自己的「遇到新需求怎麼解」手冊。</div>

<!--
★ 解決方案卡（3 分）：參考答案：1 資訊擷取：雜亂文字 → 結構化資料表；2 24 則合成訊息＋標準答案表；3 指令微調過的 LLM（聊天模型）；4 雲端 gemini-3.5-flash-lite（便宜、準，但免費額度的輸入可能被再利用 → 先遮個資）或自架 Qwen2.5-1.5B 4-bit（Apache-2.0，T4 上約 1 GB 權重，資料不出門）；5 和標準答案表逐格比對：格子正確率、編造、漏掉、交給人工；每千則成本、每則秒數；6 先改規則（SYSTEM）、加例子、改 CHECKS、調批次大小；小模型格式不穩或用詞不對 → 微調（L20 QLoRA）；不用改結構。
-->

---

<div class="eyebrow">10 · 遷移練習</div>

# 遷移練習：維修中心的送修登記，也要整理成一張表

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L19-遷移】部門：維修中心<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>門市手寫單、LINE、電話、Email 來的送修登記，要整理成一張表：序號、產品、問題類型、購買日期、還在不在保固、縣市</dd>
    <dt>可用資料</dt><dd>40 則合成送修登記＋標準答案表</dd>
    <dt>限制</dt><dd>姓名、電話、<b>Email、地址</b>不能送出公司；用 Gemini 免費額度；整理不出來的交給人</dd>
  </dl>
</div>

<div class="muted mt-3" style="font-size:18px">3 分鐘，在解決方案卡上想：今天的哪幾格可以直接用？哪幾格一定要改？保固要怎麼判斷？</div>

<!--
★ 遷移練習（3 分）：參考答案：直接用：build_prompt、parse_batch、extract_all、to_table、compare（欄位名稱換掉就好）；一定要改：mask_pii（多 Email、地址：縣市要留下來）、SYSTEM（新欄位的規則：序號寫法、問題類型的清單和優先順序、保固＝購買日加 12 個月）、CHECKS（新欄位的檢查）。
這張單就是回家作業：同一套步驟，自己做一次。
-->

---

<div class="eyebrow">總整理</div>

# 今天學到的概念鏈

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-4">
  <span class="chip">先看資料</span><span class="arrow">→</span>
  <span class="chip">送出前遮個資</span><span class="arrow">→</span>
  <span class="chip">SDK 呼叫＋usage → 成本</span><span class="arrow">→</span>
  <span class="chip">規則（SYSTEM）</span><span class="arrow">→</span>
  <span class="chip">逐列驗證（CHECKS）</span><span class="arrow">→</span>
  <span class="chip">批次＋編號</span><span class="arrow">→</span>
  <span class="chip">資料表</span><span class="arrow">→</span>
  <span class="chip">對答案：編造、漏掉</span><span class="arrow">→</span>
  <span class="chip">自架 4-bit</span><span class="arrow">→</span>
  <span class="chip">決策表</span>
</div>

<div class="takeaway mt-6">雲端或自架沒有標準答案：用同一個任務、同一張標準答案表量品質、成本、延遲，再讀條款與授權，才填得出決策表。</div>

<!--
★ 總整理（2 分）：請學員說出自己的選擇和一個數字證據。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 1／2（iPAS 題型）：點選答案

<Mcq id="quiz1.q1" :n="1" :answer="1"
  :options="['回覆的字數', '回傳的 usage（輸入、輸出 token 數）', '呼叫花的秒數', '提示詞的行數']"
  :why="['字數不是計費單位，計費看 token。', '', '秒數是延遲，不是費用。', '行數和費用無關。']"
  explain="API 回傳 usage：輸入、輸出各幾個 token，乘以單價就是這次的費用（付費層才真的收費）。">
呼叫雲端 LLM API 後，計算這次費用最直接的依據是？
</Mcq>

<Mcq id="quiz1.q2" :n="2" :answer="3"
  :options="['成功', '自動改成雙引號', '回傳空字串', '丟出例外，因為 JSON 要用雙引號']"
  :why="['JSON 標準只接受雙引號，單引號是 Python 字典的寫法。', 'json.loads 不會幫你修，所以 lab 才需要 parse_batch 做保護。', '解析失敗是丟出例外，不是回傳空字串。', '']"
  explain="單引號不是合法 JSON，json.loads 會丟出 JSONDecodeError；所以 parse_batch 要 try／except，整批退回再重問。">
模型回覆 <code>[&#123;'id': 'M01'&#125;]</code>（單引號），用 <code>json.loads</code> 解析會？
</Mcq>

<FillClear group="quiz1" corner />

<!--
★ 檢核 1／2（2 分）：學員自己點；點錯會出現「再想想」和該選項錯在哪，可再點一次。答案：1 B、2 D。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 2／2（iPAS 題型）：點選答案

<Mcq id="quiz2.q3" :n="3" :answer="2"
  :options="['28 GB', '14 GB', '3.5 GB', '0.7 GB']"
  :why="['28 GB 是 fp32（每個參數 4 bytes）。', '14 GB 是 fp16（每個參數 2 bytes）。', '', '0.7 GB 比 4-bit 實際需要的少了十倍。']"
  explain="4-bit ＝ 0.5 byte／參數，7B × 0.5 ＝ 3.5 GB（還要另加 KV cache 等額外開銷）。">
7B 參數的模型用 4-bit 載入，權重大約需要？
</Mcq>

<Mcq id="quiz2.q4" :n="4" :answer="1"
  :options="['表格格式不對，json.loads 會擋下來', '編造：訊息沒寫的值被填上，看起來很正常', '漏掉：表格是空的，一眼就看得出來', '交給人工：數字會變少']"
  :why="['格式完全正確：數量 1 是整數，CHECKS 也會收下。', '', '漏掉是答案有值、表格是空的；這裡剛好相反。', '這一列有通過驗證，不會交給人工。']"
  explain="訊息沒寫數量，表格卻填了 1：格式、型別都對，驗證擋不住，只有和標準答案比對才抓得到，所以最危險。">
訊息沒寫數量，模型卻在 qty 填了 1。這種錯叫什麼？為什麼最危險？
</Mcq>

<FillClear group="quiz2" corner />

<!--
★ 檢核 2／2（2 分）：學員自己點；點錯會出現「再想想」和該選項錯在哪，可再點一次。答案：3 C、4 B。
全部答案與理由：
1 B：API 回傳 usage：輸入、輸出各幾個 token，乘以單價就是這次的費用（付費層才真的收費）。
2 D：單引號不是合法 JSON，json.loads 會丟出 JSONDecodeError；所以 parse_batch 要 try／except，整批退回再重問。
3 C：4-bit ＝ 0.5 byte／參數，7B × 0.5 ＝ 3.5 GB（還要另加 KV cache 等額外開銷）。
4 B：格式、型別都對，驗證擋不住，只有和標準答案比對才抓得到。
-->

---

<div class="eyebrow">11 · 回家作業</div>

# 回家作業：把維修中心的送修登記整理成一張表

<div class="grid grid-cols-2 gap-3 mt-1 goal-msgs">
<div class="node"><strong>門市手寫</strong><small>S/N：480213｜品名：AirMove 耳機｜客訴：右耳無聲｜購買：2026.03.02｜門市：信義店｜客人：陳志明 0912-000-118</small></div>
<div class="node"><strong>LINE</strong><small>我的手錶 S2 螢幕整片黑掉 序號 sn-551 902 去年 12 月買的 在高雄巨蛋店</small></div>
</div>

<div class="arrow" style="text-align:center;font-size:18px;margin:2px 0">↓</div>

<table class="vlines tight goal-table">
<thead><tr><th>serial</th><th>product</th><th>issue</th><th>purchase_date</th><th>warranty</th><th>city</th></tr></thead>
<tbody>
<tr><td>SN480213</td><td>AirMove 藍牙耳機</td><td>聲音</td><td>2026-03-02</td><td>是</td><td>台北市</td></tr>
<tr><td>SN551902</td><td>智慧手錶 S2</td><td>螢幕</td><td>—</td><td>是</td><td>高雄市</td></tr>
</tbody>
</table>

<div class="grid grid-cols-2 gap-3 mt-2 small-nodes">
<div class="node node--primary"><strong>筆記本 <code>lab19b-repair-table.ipynb</code></strong><small>CPU 就可以；要 Gemini 金鑰（和課堂一樣）<br>① 看資料、遮個資 → ② 自己寫規則 → ③ 資料表＋對答案</small></div>
<div class="node node--warm"><strong>和課堂不一樣的地方</strong><small>多了 Email、地址要遮（縣市要留）；<code>SYSTEM</code>、<code>CHECKS</code> 自己寫；保固要算日期（購買日加 12 個月）</small></div>
</div>

<div class="takeaway mt-2" style="font-size:18px">每一步都對應課堂的一格：卡住就打開課堂 lab 的解答，找那一格。</div>

<!--
★ 回家作業（1 分）：課堂上只介紹這一頁；作業 1／3～3／3 學員回家做，下一堂（L20）開場 5 分鐘對答案。不收回。
I do → We do → You do：課堂 lab 每一格都看過一次（跟做），回家作業換資料、換欄位，提示變少。
整份作業在 CPU 上跑：講師本機實跑，送出 40 則共 5 次呼叫、約 23 秒（research/lab-runs.md 2026-12-09）。
-->

---

<div class="eyebrow">11 · 回家作業 · 作業 1／3</div>

# 作業 1／3：先看資料，再遮個資

<div class="muted" style="font-size:16px">跑筆記本第 0、1 步；第 1 步-2 的 <code>mask_pii</code> 交給 AI agent（提示詞在格子裡，照課堂 A2 擴充）；跑完填下表。</div>

<table class="fill tight mt-2" style="font-size:16px"><thead><tr><th style="width:46%">問題</th><th>你的答案</th></tr></thead><tbody>
<tr><td>1 一共幾則？各通路幾則？</td><td class="blank"><FillIn id="hw1.q1" /></td></tr>
<tr><td>2 有電話、Email、地址的各幾則？</td><td class="blank"><FillIn id="hw1.q2" /></td></tr>
<tr><td>3 序號有幾種寫法？舉兩個例子</td><td class="blank"><FillIn id="hw1.q3" hint="例：S/N：999999、……" /></td></tr>
<tr><td>4 遮地址時，為什麼縣市要留下來？</td><td class="blank"><FillIn id="hw1.q4" /></td></tr>
<tr><td>5 遮完之後，還有哪幾則的個資沒遮到？是哪一種？</td><td class="blank"><FillIn id="hw1.q5" hint="讀第 1 步-2 印出的「送出」，再自己掃一遍" /></td></tr>
</tbody></table>

<FillClear group="hw1" />

<div class="takeaway mt-2">自動檢查只抓得到你寫了規則的那幾種：遮完一定要自己再看一遍。</div>

<!--
★ 作業 1／3（回家，約 20 分）：個人作業、不收回。重點是第 4、5 題：遮個資和「表格要用的資訊」會互相衝突（地址裡的縣市）；而且自動檢查說「沒有了」，不代表真的沒有。
-->

---
hostOnly: true
---

<div class="eyebrow">11 · 回家作業 · 作業 1／3 解答</div>

# 作業 1／3 解答：40 則，自動檢查說「沒有了」，其實還有

<table class="vlines tight" style="font-size:16px"><tbody>
<tr><td style="width:6%">1</td><td>40 則：門市手寫 11、LINE 10、電話 10、Email 9</td></tr>
<tr><td>2</td><td>電話 13 則、Email 4 則（R04、R08、R21、R33）、地址 6 則（R03、R12、R21、R25、R30、R36）</td></tr>
<tr><td>3</td><td>7 種：<code>S/N：999999</code>、<code>SN 999 999</code>、<code>SN-999-999</code>、<code>SN999 999</code>、<code>SN999999</code>、<code>sn 999 999</code>、<code>sn-999 999</code></td></tr>
<tr><td>4</td><td>表格的 city 要從地址來（R03 新北市、R36 宜蘭縣）：縣市留著，區、路、門牌才遮。縣市本身認不出是哪一個人</td></tr>
<tr><td>5</td><td>遮完後電話、Email、地址都「沒有了」，但還有 3 個名字：R08「Kevin Wu」、R25「Grace」（英文）、R12「林怡君收」（沒有「客人：」標籤、也不是先生／小姐）</td></tr>
</tbody></table>

<div class="takeaway mt-3">怎麼判斷：regex 只遮得到你描述過的樣子；名字的寫法太多，所以正式資料還是要讀條款、用付費層或自架。</div>

<div class="src">數字：筆記本第 1 步、第 1 步-2，講師本機實跑 2026-12-09（research/lab-runs.md）</div>

<!--
★ 解答（下一堂開場，2 分）：第 5 題是重點，和課堂 A3 的「Mr. Lee」同一件事。學員的 mask_pii 如果寫得不一樣，漏的可能不同；只要說得出漏了什麼、為什麼漏，就是對的。
-->

---

<div class="eyebrow">11 · 回家作業 · 作業 2／3</div>

# 作業 2／3：規則自己寫

<div class="muted" style="font-size:16px">第 2 步的 <code>SYSTEM</code> 是空的：照 B3 的寫法，先在下表打草稿，再交給 AI agent（提示詞在格子裡）。</div>

<table class="fill tight vlines mt-2" style="font-size:15px"><thead><tr><th style="width:17%">欄位</th><th style="width:33%">要想清楚的事</th><th>你的規則</th></tr></thead><tbody>
<tr><td>serial</td><td>7 種寫法要變成同一種</td><td class="blank"><FillIn id="hw2.serial" hint="例：SN 加 6 位數字……" /></td></tr>
<tr><td>issue</td><td>六類；同時有兩個問題時誰優先？沒故障呢？</td><td class="blank"><FillIn id="hw2.issue" /></td></tr>
<tr><td>purchase_date</td><td>「去年雙十一」「上個月 3 號」「11/1」「半年前」</td><td class="blank"><FillIn id="hw2.date" /></td></tr>
<tr><td>warranty</td><td>保固 12 個月；只知道月份或「前年」時呢？</td><td class="blank"><FillIn id="hw2.warranty" /></td></tr>
<tr><td>city</td><td>門市、地址、「我住台中」、官網買的</td><td class="blank"><FillIn id="hw2.city" /></td></tr>
<tr><td>全部</td><td>沒提到怎麼辦？</td><td class="blank"><FillIn id="hw2.all" /></td></tr>
</tbody></table>

<FillClear group="hw2" />

<div class="takeaway mt-2">接著寫第 3 步-1 的 <code>CHECKS</code>（每個欄位怎樣才合格），再跑第 3、4 步。</div>

<!--
★ 作業 2／3（回家，約 20 分）：這是作業的核心：課堂的 SYSTEM 是給好的，這次要自己寫。寫不清楚的規則，第 4 步會變成紅格子，第 5 步就看得到。
-->

---
hostOnly: true
---

<div class="eyebrow">11 · 回家作業 · 作業 2／3 解答</div>

# 作業 2／3 解答：參考規則（解答筆記本的 SYSTEM）

<table class="vlines tight" style="font-size:15px"><tbody>
<tr><td style="width:16%">serial</td><td>SN 加 6 位數字，去掉空白和符號（S/N：480213、sn-551 902 → SN480213、SN551902）；看不清楚就 null</td></tr>
<tr><td>issue</td><td>只能是 充電／電池、螢幕、聲音、進水、外觀破損、其他。<b>進水優先</b>；發燙、膨脹、充不進電算 充電／電池；螢幕只算螢幕本身壞掉，顯示錯誤碼算其他；只是詢問填 null</td></tr>
<tr><td>purchase_date</td><td>YYYY-MM-DD；相對日期用收到日期換算；只知道年份、月份或「半年前」填 null</td></tr>
<tr><td>warranty</td><td>購買日加 12 個月還沒超過收到日期＝是；日期不完整但一定在內（半年前）或一定超過（前年）也要判斷；完全不知道填 null</td></tr>
<tr><td>city</td><td>門市換成縣市；地址或「住哪裡」也算；寫「台」不寫「臺」；官網買的又沒地址填 null</td></tr>
<tr><td>全部</td><td>只輸出 JSON 陣列；沒提到或看不出來填 null，不要猜</td></tr>
</tbody></table>

<div class="takeaway mt-3">怎麼判斷：每一條規則，都要能回答第 1 步看到的某一種寫法；規則之間不能打架。</div>

<!--
★ 解答（下一堂開場，2 分）：學員的規則用字不同沒關係。最常漏的：issue 的優先順序、warranty 在日期不完整時怎麼辦。
這份參考規則自己也有一個漏洞：「螢幕只算螢幕本身壞掉（黑、裂、觸控）」：檯燈的觸控也被算成螢幕（作業 3／3 的 R16）。
-->

---

<div class="eyebrow">11 · 回家作業 · 作業 3／3</div>

# 作業 3／3：交出資料表，看紅格子

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,1fr) minmax(0,1.2fr)">
<div>

<div class="muted" style="font-size:15px">第 3 步-1 的 <code>CHECKS</code> 交給 AI agent；跑第 3、4、5 步，填：</div>

<table class="fill tight mt-1" style="font-size:15px"><tbody>
<tr><td style="width:56%">你的表的前 3 列（貼上）</td><td class="blank"><FillIn id="hw3.rows" /></td></tr>
<tr><td>格子正確率</td><td class="blank"><FillIn id="hw3.acc" /></td></tr>
<tr><td>編造幾格？漏掉幾格？</td><td class="blank"><FillIn id="hw3.made" /></td></tr>
<tr><td>交給人工幾則？</td><td class="blank"><FillIn id="hw3.human" /></td></tr>
<tr><td>每 1,000 則約幾美元？</td><td class="blank"><FillIn id="hw3.cost" /></td></tr>
</tbody></table>

<div class="muted mt-2" style="font-size:15px">加分（第 6 步）：只加一條規則，再量一次。分數一定會變好嗎？</div>

</div>
<div>

<div class="muted" style="font-size:15px">第 5 步：錯最多的 6 則，各選一個最主要的原因</div>

<table class="fill tight vlines mt-1" style="font-size:15px"><thead><tr><th style="width:22%">第幾則</th><th>原因</th></tr></thead><tbody>
<tr><td class="blank"><FillIn id="hw3.w1" hint="R……" /></td><td class="blank"><PickIn id="hw3.y1" :options="['相對日期、沒寫年份的日期沒換算', '保固的日期算錯', '只知道月份卻填了日期（編造）', '問題類型的規則沒寫清楚', '遮個資改到內容', '其他']" /></td></tr>
<tr><td class="blank"><FillIn id="hw3.w2" /></td><td class="blank"><PickIn id="hw3.y2" :options="['相對日期、沒寫年份的日期沒換算', '保固的日期算錯', '只知道月份卻填了日期（編造）', '問題類型的規則沒寫清楚', '遮個資改到內容', '其他']" /></td></tr>
<tr><td class="blank"><FillIn id="hw3.w3" /></td><td class="blank"><PickIn id="hw3.y3" :options="['相對日期、沒寫年份的日期沒換算', '保固的日期算錯', '只知道月份卻填了日期（編造）', '問題類型的規則沒寫清楚', '遮個資改到內容', '其他']" /></td></tr>
<tr><td class="blank"><FillIn id="hw3.w4" /></td><td class="blank"><PickIn id="hw3.y4" :options="['相對日期、沒寫年份的日期沒換算', '保固的日期算錯', '只知道月份卻填了日期（編造）', '問題類型的規則沒寫清楚', '遮個資改到內容', '其他']" /></td></tr>
<tr><td class="blank"><FillIn id="hw3.w5" /></td><td class="blank"><PickIn id="hw3.y5" :options="['相對日期、沒寫年份的日期沒換算', '保固的日期算錯', '只知道月份卻填了日期（編造）', '問題類型的規則沒寫清楚', '遮個資改到內容', '其他']" /></td></tr>
<tr><td class="blank"><FillIn id="hw3.w6" /></td><td class="blank"><PickIn id="hw3.y6" :options="['相對日期、沒寫年份的日期沒換算', '保固的日期算錯', '只知道月份卻填了日期（編造）', '問題類型的規則沒寫清楚', '遮個資改到內容', '其他']" /></td></tr>
</tbody></table>

</div>
</div>

<FillClear group="hw3" corner />

<!--
★ 作業 3／3（回家，約 20 分）：對答案的程式（第 4 步）和標準答案表是我們給的；學員只要交出自己的表、讀紅格子。重點不是分數多高，而是說得出每個紅格子為什麼錯。
-->

---
hostOnly: true
---

<div class="eyebrow">11 · 回家作業 · 作業 3／3 解答</div>

# 作業 3／3 解答：錯的多半是日期，不是格式

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,0.85fr) minmax(0,1.15fr)">
<div>

<table class="vlines tight" style="font-size:15px"><tbody>
<tr><td style="width:58%">呼叫次數、時間</td><td>5 次、23 秒</td></tr>
<tr><td>格子正確率</td><td>95.8%</td></tr>
<tr><td>整列全對</td><td>82.5%</td></tr>
<tr><td>編造／漏掉</td><td>1 格／5 格</td></tr>
<tr><td>交給人工</td><td>0 則</td></tr>
<tr><td>每 1,000 則</td><td>約 0.25 美元</td></tr>
</tbody></table>

<div class="muted mt-2" style="font-size:14px">加分題：加一條「去年雙十一」的規則 → R24 的日期對了，但別的格子換了，整體 95.8% → 94.6%</div>

</div>
<div>

<table class="vlines tight" style="font-size:14px"><thead><tr><th style="width:12%">則</th><th>錯在哪</th><th style="width:38%">原因</th></tr></thead><tbody>
<tr><td>R17</td><td>「上個月 3 號」→ 日期、保固都空</td><td>相對日期沒換算</td></tr>
<tr><td>R35</td><td>「11/1」沒有年份 → 日期、保固都空</td><td>沒寫年份的日期沒換算</td></tr>
<tr><td>R27</td><td>「2025年10月」→ 填 2025-10-01；錶殼裂 → 螢幕</td><td>只知道月份卻填了日期；問題類型</td></tr>
<tr><td>R02</td><td>去年 12 月 → 保固填「否」</td><td>保固算錯（一定還在 12 個月內）</td></tr>
<tr><td>R12</td><td>2025-11-10 → 保固填「是」</td><td>保固算錯（2026-11-10 已過）</td></tr>
<tr><td>R16</td><td>檯燈「觸控沒反應」→ 螢幕</td><td>規則沒寫清楚：規則說觸控算螢幕</td></tr>
</tbody></table>

</div>
</div>

<div class="takeaway mt-2">怎麼判斷：格式都對（0 則交給人工），錯的是「要算」的欄位。日期、保固這種有公式的，交給程式算比交給模型猜可靠。</div>

<div class="src">gemini-3.5-flash-lite，講師本機實跑 2026-12-09（research/lab-runs.md）；每次執行結果會有一點不同</div>

<!--
★ 解答（下一堂開場，3 分）：學員的紅格子會和講師不同（規則不同、每次執行也不同）；用同樣的選項判斷就對了。
加分題的發現最重要：只改一條規則，分數反而掉了：R24 修好了，但 R02、R03、R10、R40 換了答案。模型每次跑不完全一樣，所以「量一次」不夠：要量幾次看平均，或固定的欄位交給程式。
更好的做法（L20 之後可以試）：模型只負責抽出「購買日期的原文」，日期換算和保固交給 Python。
-->

---

<div class="eyebrow">附錄 · 只認名字</div>

# NF4、GPTQ、AWQ：三種 4-bit 做法（選讀）

<div class="mt-4" style="font-size:19px">

- **NF4**（bitsandbytes）：刻度依常態分布排，載入時直接量化，不需要校準資料；今天的 lab 和明天的 QLoRA 用它
- **GPTQ**：用一小批校準資料，逐層找讓輸出誤差最小的量化方式
- **AWQ**：先找出最重要的權重（看激勵值 activation 的大小），保護它們再量化

</div>

<div class="takeaway mt-4">差別在「刻度怎麼排、要不要校準資料」；選哪個看部署工具支援什麼。</div>

<div class="src">S7（待確認）</div>

<!--
△ 附錄（1 分）：只認名字。看到模型名稱後面的 -GPTQ、-AWQ、-GGUF，知道是「已經量化好的版本」。
-->

---
hostOnly: true
---

<div class="eyebrow">下一步</div>

# 下一堂 L20：小模型的格式不穩，用詞也不對

<div style="font-size:19px" class="mt-4">

- 客服中心：開放模型常冒出簡體字和大陸用語，JSON 也不穩
- LLM 怎麼訓練出來的：預訓練 → SFT → 偏好調整 → 推理 RL
- 用 QLoRA（4-bit ＋ 今天的量化 ＋ L15 的 LoRA）在 T4 上微調，前後對照評估

</div>

<!--
★ 下一步（1 分）：預告。L20 開場 5 分鐘對回家作業的答案。請學員保留今天的比較表：明天微調完，用同樣的「對答案」想法再量一次。
-->
