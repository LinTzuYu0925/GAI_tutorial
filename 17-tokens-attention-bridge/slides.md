---
theme: default
title: 客服單要花多少 token？注意力從哪裡來
info: |
  生成式AI原理 · L17
  客服中心每天 2,000 張繁中客服單：先用 tokenizer 算成本；再看同一個「蘋果」怎麼在模型裡變成不同的意思，一步一步畫出注意力（Q、K、方格、softmax、遮罩、V），最後認出 Stable Diffusion 和 IP-Adapter 裡的 cross-attention。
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
exportFilename: 17-tokens-attention-bridge
layout: center
class: cover
---

<div class="eyebrow">生成式AI原理 · L17</div>

# 客服單要花多少 token？注意力從哪裡來

<p class="subtitle">先算錢；再看同一個「蘋果」怎麼在模型裡變成不同的意思，一步一步畫出注意力</p>

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-8">
  <span class="chip">token 與成本</span><span class="arrow">→</span>
  <span class="chip">BPE</span><span class="arrow">→</span>
  <span class="chip">嵌入＝查表</span><span class="arrow">→</span>
  <span class="chip">RNN／seq2seq 的瓶頸</span><span class="arrow">→</span>
  <span class="chip">E′ ＝ E ＋ ΔE</span><span class="arrow">→</span>
  <span class="chip">Q、K、方格、遮罩、V</span><span class="arrow">→</span>
  <span class="chip">cross-attention</span>
</div>

<!--
★ 開場（1 分）：第五天整天都在客服中心。今天先回答「用 LLM 處理客服單要花多少錢」，再回答「模型怎麼知道一個字在這句話裡是什麼意思」。後半段是 DL 課沒有教的「序列 → 注意力」橋接，用動畫一步一步畫。
-->

---

<div class="eyebrow">00 · Frame（定義問題）</div>

# 客服中心：每天 2,000 張繁中客服單，用 LLM 要花多少？

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L17】部門：客服中心<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>每天 2,000 張繁中客服單，交給 LLM 處理，每月要花多少？</dd>
    <dt>現況痛點</dt><dd>沒人算過 token；繁中比英文貴多少也不知道</dd>
    <dt>成功指標（KPI）</dt><dd>一張每月成本估算（寫出單價與查價日期）；能手算注意力的一列</dd>
    <dt>可用資料</dt><dd>講師製作的 40 張合成繁中客服單（附英文翻譯）</dd>
    <dt>限制與法規</dt><dd>不能把真實客服單送到免費 API（個資法）</dd>
    <dt>為何現有工具不夠</dt><dd>只數關鍵字的做法，分不出「先退款再寄回」和「先寄回再退款」，也分不出客人說的「蘋果」是手機還是水果</dd>
  </dl>
</div>

<!--
★ 需求單（3 分）：資料是合成的：每一張都是講師寫的，沒有真實姓名、電話、地址；真實客服單有個資，正式上線前要先去識別化（L19）。最後一列是今天後半段的伏筆：字一樣、意思不同。
-->

---

<div class="eyebrow">學習目標</div>

# 今天結束時，你能夠……

1. **數出**同一張客服單在 3 種 tokenizer 下的 token 數，**算出**每月成本
2. **說明** BPE 怎麼合併片段；嵌入＝編號 → 查表 → 向量
3. **說明**為什麼同一個字需要不同的向量，並**畫出** E′ ＝ E ＋ ΔE
4. **畫出並手算**單頭注意力：query、key、分數方格、÷√d、softmax、遮罩、value 加權和；寫成三行程式
5. **分辨** self-attention 和 cross-attention，並用它**解釋** L14 的文字條件、L15 IP-Adapter 的 `scale`

<div class="takeaway mt-4">後半段是 DL 課沒教過的橋：今天畫的那張方格，就是明天 GPT 每一層在做的事。</div>

<!--
★ 目標（1 分）。不教：多頭的細節與 Transformer 區塊（L18）、位置編碼（L18）、LSTM／GRU 的閘門公式（附錄只認名字）、參數量計算。
-->

---

<div class="eyebrow">00 · Frame · 一條算式</div>

# 成本 ＝ token 數 × 單價

<div class="node node--primary mt-2" style="font-size:21px;text-align:center;padding:8px">每月成本 ＝ 每月張數 ×（輸入 token × 輸入單價 ＋ 輸出 token × 輸出單價）</div>

<div class="grid grid-cols-2 gap-6 mt-3" style="font-size:18px">
<div>

- **token**：模型讀寫的最小單位（Vibe 01 學過）
- 廠商**按 token 收費**，單價寫成「每 100 萬個 token 多少美元」
- **輸出通常比輸入貴**：一次只能生一個 token
- 每月張數：2,000 × 30 ＝ **60,000 張**

</div>
<div class="node"><strong>先用假設的單價練習</strong><small>輸入 1 美元／百萬 token、輸出 5 美元／百萬 token（<b>假設值</b>，不是任何廠商的報價）<br>回覆長度 ≈ 客服單的 2 倍<br>→ 每張 token 數 × (1 ＋ 2 × 5) ÷ 1,000,000 × 60,000<br>＝ 每張 token 數 × <b>11 × 0.06</b> 美元</small></div>
</div>

<CellRef id="S1" kind="run">打開 <code>lab17-tokens-attention.ipynb</code>（執行階段：<strong>CPU 就可以</strong>）；載入 40 張合成客服單</CellRef>

<div class="takeaway mt-2">成本只差在一個數字：「一張客服單是幾個 token」。所以先數 token。</div>

<!--
★ Frame（3 分）：把算式拆開念：「張數乘上每張的錢；每張的錢＝讀進去的 token 乘讀的單價，加上寫出來的 token 乘寫的單價」。單價刻意用假設值，學員要自己去價格頁查真實價格、寫上查價日期（價格會變）。
學員跟做：S1 跑 1 分。常見誤解：「一個中文字＝一個 token」。下一頁就會看到不是。
-->

---

<div class="eyebrow">01 · Try（先看結果）</div>

# 同一張客服單，三種 tokenizer 切出來不一樣

<div class="grid grid-cols-[1.35fr_1fr] gap-5 mt-1 items-start">
<div style="font-size:16px;line-height:1.5">
<div class="node"><strong>o200k_base：38 個 token</strong><small>您好｜，我｜上｜週｜在｜官｜網｜買｜的｜▯｜▯｜牙｜耳｜機｜左｜耳｜沒有｜…</small></div>
<div class="node mt-1"><strong>cl100k_base：67 個 token</strong><small>您｜好｜，｜我｜上｜▯｜▯｜在｜▯｜▯｜▯｜▯｜▯｜▯｜▯｜的｜▯｜▯｜…</small></div>
<div class="node mt-1"><strong>Qwen2.5：35 個 token</strong><small>您好｜，｜我｜上｜週｜在｜官｜網｜買｜的｜藍｜牙｜耳｜機｜…</small></div>
</div>
<div>

<table style="font-size:16px">
<thead><tr><th>40 張平均</th><th>繁中</th><th>英文</th><th>÷</th></tr></thead>
<tbody>
<tr><td>o200k</td><td>26.4</td><td>22.2</td><td>1.19</td></tr>
<tr><td>cl100k</td><td>41.2</td><td>22.4</td><td><b>1.84</b></td></tr>
<tr><td>Qwen2.5</td><td>23.2</td><td>22.7</td><td>1.02</td></tr>
</tbody>
</table>

</div>
</div>

<CellRef id="A1" kind="run">三種 tokenizer 切第一張客服單（43 個字），再算 40 張的平均</CellRef>

<div class="shot-cap">▯＝一個字的部分位元組；÷＝繁中 ÷ 英文。A1 講師本機實跑（CPU）</div>

<div class="takeaway mt-1">繁中比較貴多少，看 tokenizer：cl100k 貴 1.84 倍，o200k、Qwen2.5 只差 0～2 成。</div>

<!--
★ Try（6 分）：先請學員猜「43 個字會是幾個 token」，再揭曉。▯ 是重點：cl100k 不認得「週」「藍」這些字，只好拆成位元組，一個字變 2～3 個 token。
Claude 的 tokenizer 沒有公開：要用 API 的 token 計數或回傳的 usage（L19）。學員跟做：A1 跑 1 分（第一次要下載 Qwen 的 tokenizer）。
-->

---

<div class="eyebrow">02 · Open（打開黑盒子）· BPE</div>

# BPE（位元組對編碼）：最常黏在一起的兩塊，合併成一塊

<div class="grid grid-cols-[1.1fr_1fr] gap-6 mt-2 items-start">
<div>

<table style="font-size:17px">
<thead><tr><th style="width:18%">第幾次</th><th>合併</th><th style="width:28%">出現次數</th></tr></thead>
<tbody>
<tr><td>1</td><td>嗎 ＋ ？ → <b>嗎？</b></td><td>19</td></tr>
<tr><td>2</td><td>可 ＋ 以 → <b>可以</b></td><td>15</td></tr>
<tr><td>4</td><td>沒 ＋ 有 → <b>沒有</b></td><td>7</td></tr>
<tr><td>5</td><td>耳 ＋ 機 → <b>耳機</b></td><td>6</td></tr>
<tr><td>9</td><td>手 ＋ 錶 → <b>手錶</b></td><td>5</td></tr>
</tbody>
</table>

</div>
<div style="font-size:18px">

1. 數每一對**相鄰**片段出現幾次
2. 最多的那一對 → 合併成新片段，加進詞彙表
3. 回到 1，重複幾萬次

<div class="node node--primary mt-3"><strong>結果</strong><small>常見的詞（可以、耳機）變成 1 個 token；少見的字被拆成位元組。訓練資料裡中文越多，中文越「便宜」</small></div>

</div>
</div>

<CellRef id="A2" kind="run">在 40 張客服單上，從「一個字一塊」開始合併 10 次</CellRef>

<div class="takeaway mt-2">tokenizer 是「從資料統計出來的」：它常看到什麼，什麼就便宜。</div>

<!--
★ BPE（5 分）：這就是前一頁的原因。真正的 tokenizer 從位元組（byte）開始、在大量網路文字上合併：英文多，英文就便宜。
注意：第 3 次合併「，請」跨過了標點：BPE 只看次數，不懂文法。等一下的「蘋果」也是：Qwen 把「蘋」拆成兩個位元組片段，只有「果」是一個完整的 token。
學員跟做：A2 跑不到 1 分。
-->

---

<div class="eyebrow">02 · Open · 練習</div>

# 練習：估算每月帳單

<div class="grid grid-cols-[1fr_1.35fr] gap-5 mt-1" style="font-size:16px">
<div class="node"><strong>照著做：o200k_base</strong><small>每張平均 26.4 個 token<br>每月 ＝ 26.4 × 11 × 0.06<br>＝ 26.4 × 0.66 ≈ <b>17.4 美元</b><br>（11 ＝ 輸入 1 ＋ 回覆 2 倍 × 5；0.06 ＝ 60,000 張 ÷ 100 萬）</small></div>
<div>

<table class="fill tight vlines">
<thead><tr><th style="width:30%">tokenizer</th><th style="width:22%">每張 token</th><th>每月（美元）</th></tr></thead>
<tbody>
<tr><td>cl100k_base</td><td>41.2</td><td class="blank"><FillIn id="cost.cl100k" hint="例：12.3……" /></td></tr>
<tr><td>Qwen2.5</td><td>23.2</td><td class="blank"><FillIn id="cost.qwen" /></td></tr>
<tr><td colspan="2">最貴的是最便宜的幾倍？</td><td class="blank"><FillIn id="cost.ratio" /></td></tr>
</tbody>
</table>

<FillClear group="cost" />

</div>
</div>

<CellRef id="A3" kind="todo" prompt>在 A3 格的 TODO 寫 monthly_cost()：把一張單的 token 數換成每月要付的美元。一步一行。<br>
1. per_ticket：一張單的錢＝輸入 ticket_tokens × PRICE_IN ＋ 輸出 ticket_tokens × REPLY_RATIO × PRICE_OUT；單價是「每 100 萬 token」，所以要除以 1e6<br>
2. 回傳 per_ticket × TICKETS_PER_DAY × DAYS<br>
規則：只改 A3 的 TODO；只用上面的名稱；不要加 import；每行上面加一行中文註解。<br>
檢查：印出的數字要和你手算的一樣；不對就說明錯在哪裡，不要硬改數字。</CellRef>

<!--
★ 練習（6 分）：先手算（3 分），再把提示詞交給 agent 寫 A3（2 分），對照 A3 印出的數字。個人、不收回。重點不是金額本身（單價是假設的），而是「同樣的客服單，換 tokenizer 就差將近一倍」。
學員跟做：A3 寫 2 分。
-->

---
hostOnly: true
---

<div class="eyebrow">02 · Open · 練習解答</div>

# 練習解答：同一批客服單，最多差 1.8 倍

<table class="vlines" style="font-size:19px">
<thead><tr><th style="width:30%">tokenizer</th><th>算式</th><th style="width:24%">每月</th></tr></thead>
<tbody>
<tr><td>o200k_base</td><td>26.4 × 0.66</td><td>≈ 17.4 美元</td></tr>
<tr><td>cl100k_base</td><td>41.2 × 0.66</td><td>≈ 27.2 美元</td></tr>
<tr><td>Qwen2.5</td><td>23.2 × 0.66</td><td>≈ 15.3 美元</td></tr>
<tr><td colspan="2">最貴 ÷ 最便宜</td><td>27.2 ÷ 15.3 ≈ 1.8 倍</td></tr>
</tbody>
</table>

<div class="expect mt-3">A3 講師本機實跑：<code>cl100k_base  繁中  27.19 美元／月</code>　<code>Qwen2.5  繁中  15.30 美元／月</code>（用沒四捨五入的平均）</div>

<div class="takeaway mt-3">怎麼判斷：成本和 token 數成正比，所以倍數就是 token 數的比：41.2 ÷ 23.2 ≈ 1.8。</div>

<!--
★ 解答（2 分）：真實系統還有每次都要送的系統提示詞，L19 會從 API 回傳的 usage 直接讀。
-->

---
clicks: 1
class: manim-page
---

<div class="eyebrow">02 · Open · 嵌入（embedding）</div>

# 嵌入：token 編號 → 查表 → 意思空間裡的一支箭頭

<div class="grid grid-cols-[0.75fr_1.25fr] gap-4 mt-1 items-center">
<div>

<svg viewBox="0 0 360 250" style="width:100%" aria-label="token 編號 113794 指向一張很高的表格中的一列，那一列是 896 個數字">
  <defs><marker id="emb-a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--primary)"/></marker></defs>
  <rect x="0" y="92" width="118" height="56" rx="6" fill="var(--soft-blue)" stroke="var(--primary)"/>
  <text x="34" y="116" style="font-size:16px" fill="var(--text)">退款</text><text x="10" y="138" style="font-size:16px" fill="var(--text)">＝113794</text>
  <line x1="118" y1="120" x2="148" y2="120" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#emb-a)"/>
  <rect x="150" y="20" width="200" height="200" fill="var(--surface)" stroke="#b8b8b8"/>
  <line x1="150" y1="60" x2="350" y2="60" stroke="#b8b8b8"/><line x1="150" y1="100" x2="350" y2="100" stroke="#b8b8b8"/>
  <rect x="150" y="105" width="200" height="30" fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-width="2"/>
  <text x="160" y="126" style="font-size:16px" fill="var(--text)">第 113794 列：896 個數字</text>
  <line x1="150" y1="140" x2="350" y2="140" stroke="#b8b8b8"/><line x1="150" y1="180" x2="350" y2="180" stroke="#b8b8b8"/>
  <text x="150" y="242" style="font-size:16px" fill="var(--muted-text)">151,936 列 × 896 欄</text>
</svg>

</div>
<div>

<ManimClip scene="EmbedSpace" :to="1" height="270px" alt="3D 的意思空間：退貨、換貨、退款三支藍色箭頭從原點出發，退貨和換貨的方向幾乎一樣，中間標一段小夾角；點一下，耳機、手錶、發票三支灰色箭頭指向別的方向，鏡頭慢慢轉一圈" />

</div>
</div>

<CellRef id="B1" kind="run">讀 Qwen2.5-0.5B（約 1 GB）；查 6 個詞的向量，兩兩算 cosine 相似度（方向多接近）</CellRef>

<div class="shot-cap">右圖示意（真的有 896 維）。B1 講師本機實跑的 cosine：退貨–換貨 0.54、退貨–退款 0.34、耳機–手錶 0.16</div>

<div class="takeaway mt-1">嵌入空間（embedding space）＝意思的空間：意思相近的詞，箭頭方向也相近。</div>

<!--
★ 嵌入（4 分）：和 L13 的類別嵌入 nn.Embedding 是同一個東西，只是表更大。左邊：編號＝第幾列；右邊：那一列的 896 個數字，就是「意思的空間」裡的一支箭頭（3Blue1Brown〈Attention in transformers〉2:49 的 E(mole) 畫法）。
進頁先播：退貨、換貨、退款三支藍色箭頭，退貨和換貨方向很近。點一下：耳機、手錶、發票指向別的方向，鏡頭轉一圈讓學員看出是立體的。
這張圖是示意（方向是手擺的，3 維也裝不下真的關係）；真的數字在下面那行：cosine 量的就是兩支箭頭的夾角，越接近 1 方向越近。學員的筆記本 B1 會畫出 6×6 的相似度表。
誠實提醒：退貨和換貨都含「貨」這個 token，所以 0.54 有一部分是共用 token 的關係。
第 13 頁開始，我們把這個空間攤平成一張 2D 的「意思的地圖」來畫。
重點伏筆：查表只看編號，不看旁邊的字。第 13 頁會回來。學員跟做：B1 跑 1～2 分（下載模型）。
-->

---

<div class="eyebrow">03 · 序列 → 注意力的橋 · 1</div>

# 只數字的詞袋，分不出順序

<div class="grid grid-cols-2 gap-6 mt-3" style="font-size:20px">
<div class="node node--primary"><strong>先退款再寄回</strong><small>客人想要的流程</small></div>
<div class="node node--warm"><strong>先寄回再退款</strong><small>公司規定的流程</small></div>
</div>

<div class="mt-3" style="font-size:18px">

- 詞袋（bag of words）：只記「每個字出現幾次」，例如「先 1、退 1、款 1、再 1、寄 1、回 1」
- 兩句的詞袋**完全一樣**，意思卻相反
- 客服單裡還有：「**不是不喜歡**這支手錶，是錶帶太短」：「不」出現兩次，意思是「喜歡」

</div>

<CellRef id="B2" kind="run">比較兩句的詞袋</CellRef>

<div class="expect">B2 講師本機實跑：<code>詞袋一樣嗎？ True ← 一樣，但對客服來說是相反的流程</code></div>

<div class="takeaway mt-2">意思藏在順序裡：模型要知道「哪個字在哪個字前面」。</div>

<!--
★ 橋 1（3 分）：ML 課用過的詞袋／TF-IDF 特徵就是這樣，不管順序。請學員想一個自己工作上「字一樣、順序不同、意思相反」的例子（不用說出來）。
-->

---

<div class="eyebrow">03 · 序列 → 注意力的橋 · 2</div>

# 傳統做法：RNN 一個字一個字讀，只帶一本小筆記本

<svg viewBox="0 0 900 200" style="width:66%;margin:0 auto;display:block" aria-label="五個方塊排成一列，每個方塊讀一個字，往右傳一個小向量 h；越往右，第一個字的資訊越淡">
  <defs><marker id="rnn-a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--warm-accent)"/></marker>
  <marker id="rnn-b" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--primary)"/></marker></defs>
  <g style="font-size:18px">
  <rect x="20" y="60" width="110" height="60" rx="8" fill="var(--soft-blue)" stroke="var(--primary)"/><text x="62" y="96" fill="var(--text)">RNN</text>
  <rect x="200" y="60" width="110" height="60" rx="8" fill="var(--soft-blue)" stroke="var(--primary)"/><text x="242" y="96" fill="var(--text)">RNN</text>
  <rect x="380" y="60" width="110" height="60" rx="8" fill="var(--soft-blue)" stroke="var(--primary)"/><text x="422" y="96" fill="var(--text)">RNN</text>
  <rect x="560" y="60" width="110" height="60" rx="8" fill="var(--soft-blue)" stroke="var(--primary)"/><text x="602" y="96" fill="var(--text)">RNN</text>
  <rect x="740" y="60" width="110" height="60" rx="8" fill="var(--soft-blue)" stroke="var(--primary)"/><text x="782" y="96" fill="var(--text)">RNN</text>
  <text x="60" y="180" fill="var(--text)">先</text><text x="240" y="180" fill="var(--text)">退款</text><text x="420" y="180" fill="var(--text)">再</text><text x="600" y="180" fill="var(--text)">寄回</text><text x="780" y="180" fill="var(--text)">嗎</text>
  </g>
  <g stroke="var(--primary)" stroke-width="2"><line x1="75" y1="160" x2="75" y2="124" marker-end="url(#rnn-b)"/><line x1="255" y1="160" x2="255" y2="124" marker-end="url(#rnn-b)"/><line x1="435" y1="160" x2="435" y2="124" marker-end="url(#rnn-b)"/><line x1="615" y1="160" x2="615" y2="124" marker-end="url(#rnn-b)"/><line x1="795" y1="160" x2="795" y2="124" marker-end="url(#rnn-b)"/></g>
  <g stroke="var(--warm-accent)" stroke-width="3"><line x1="130" y1="90" x2="196" y2="90" marker-end="url(#rnn-a)"/><line x1="310" y1="90" x2="376" y2="90" marker-end="url(#rnn-a)"/><line x1="490" y1="90" x2="556" y2="90" marker-end="url(#rnn-a)"/><line x1="670" y1="90" x2="736" y2="90" marker-end="url(#rnn-a)"/></g>
  <text x="140" y="50" style="font-size:17px" fill="var(--warm-accent)">h₁</text><text x="320" y="50" style="font-size:17px" fill="var(--warm-accent)">h₂</text><text x="500" y="50" style="font-size:17px" fill="var(--warm-accent)">h₃</text><text x="680" y="50" style="font-size:17px" fill="var(--warm-accent)">h₄</text>
</svg>

<div class="grid grid-cols-2 gap-6 mt-1" style="font-size:17px">
<div>

- RNN（循環神經網路）每一步：讀一個字 ＋ 上一步的 **h**（隱藏狀態，hidden state）→ 新的 h
- 順序有了：「先」一定比「退款」早進來

</div>
<div class="node node--warm"><strong>瓶頸</strong><small>整句話的記憶都塞在一個固定長度的 h；句子一長，前面的字被一路改寫、越來越淡。而且要一個字等一個字，不能平行算</small></div>
</div>

<div class="takeaway mt-2">RNN 解決了順序，卻把所有記憶塞進同一本小筆記本。</div>

<div class="src">DL 課第 7、29 頁提過 RNN 的名字，沒有實作（curriculum-analysis）</div>

<!--
★ 橋 2（4 分）：比喻：一個人聽電話，只准在一張便利貼上記筆記，每聽一個字就擦掉一點重寫。聽完 50 個字，第一個字還剩多少？LSTM／GRU 是加了「閘門」的 RNN，附錄頁只認名字。
常見誤解：「RNN 看得到整句」。它每一步只看得到現在這個字和 h。
-->

---

<div class="eyebrow">03 · 序列 → 注意力的橋 · 3</div>

# seq2seq：整張客服單壓成一個向量，再寫回覆

<svg viewBox="0 0 900 190" style="width:100%" aria-label="左邊四個編碼器方塊把客服單讀完，最後只留下一個向量 c，像漏斗；右邊解碼器只能看 c 來寫回覆">
  <defs><marker id="s2s-a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--warm-accent)"/></marker></defs>
  <g style="font-size:17px">
  <rect x="10" y="60" width="80" height="50" rx="8" fill="var(--soft-blue)" stroke="var(--primary)"/><rect x="110" y="60" width="80" height="50" rx="8" fill="var(--soft-blue)" stroke="var(--primary)"/><rect x="210" y="60" width="80" height="50" rx="8" fill="var(--soft-blue)" stroke="var(--primary)"/><rect x="310" y="60" width="80" height="50" rx="8" fill="var(--soft-blue)" stroke="var(--primary)"/>
  <text x="28" y="90" style="font-size:15px" fill="var(--text)">RNN</text><text x="128" y="90" style="font-size:15px" fill="var(--text)">RNN</text><text x="228" y="90" style="font-size:15px" fill="var(--text)">RNN</text><text x="328" y="90" style="font-size:15px" fill="var(--text)">RNN</text>
  <text x="20" y="140" fill="var(--text)">左耳</text><text x="115" y="140" fill="var(--text)">沒有聲音</text><text x="230" y="140" fill="var(--text)">……</text><text x="320" y="140" fill="var(--text)">換貨嗎</text>
  <text x="120" y="40" fill="var(--primary)">編碼器（讀客服單）</text>
  <circle cx="470" cy="85" r="26" fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-width="3"/><text x="462" y="91" fill="var(--text)">c</text>
  <text x="400" y="150" fill="var(--warm-accent)">只剩一個向量</text>
  <rect x="560" y="60" width="80" height="50" rx="8" fill="var(--surface)" stroke="var(--secondary)"/><rect x="660" y="60" width="80" height="50" rx="8" fill="var(--surface)" stroke="var(--secondary)"/><rect x="760" y="60" width="80" height="50" rx="8" fill="var(--surface)" stroke="var(--secondary)"/>
  <text x="575" y="140" fill="var(--text)">您好</text><text x="680" y="140" fill="var(--text)">請</text><text x="770" y="140" fill="var(--text)">……</text>
  <text x="600" y="40" fill="var(--secondary)">解碼器（寫回覆）</text>
  </g>
  <g stroke="var(--warm-accent)" stroke-width="2.5"><line x1="90" y1="85" x2="106" y2="85" marker-end="url(#s2s-a)"/><line x1="190" y1="85" x2="206" y2="85" marker-end="url(#s2s-a)"/><line x1="290" y1="85" x2="306" y2="85" marker-end="url(#s2s-a)"/><line x1="640" y1="85" x2="656" y2="85" marker-end="url(#s2s-a)"/><line x1="740" y1="85" x2="756" y2="85" marker-end="url(#s2s-a)"/></g>
  <line x1="390" y1="85" x2="440" y2="85" stroke="var(--warm-accent)" stroke-width="3" marker-end="url(#s2s-a)"/>
  <line x1="496" y1="85" x2="556" y2="85" stroke="var(--warm-accent)" stroke-width="3" marker-end="url(#s2s-a)"/>
</svg>

<div class="mt-2" style="font-size:19px">

- 回覆客服單是 seq2seq（序列到序列）：一串字進、一串字出，長度不一樣
- 一個 RNN 讀完整句（**編碼器**），另一個 RNN 照著寫（**解碼器**）；解碼器**只能看那一個向量 c**
- 寫「換貨」時，它**不知道該回頭看原句的哪一個位置**，因為位置早被壓進 c 了

</div>

<div class="takeaway mt-3">能不能讓每個字，直接回頭看它需要的那幾個字？這就是注意力。</div>

<!--
★ 橋 3（3 分）：同一個漏斗的比喻：電話聽完，只交出一張便利貼給寫回信的人。2014 年的機器翻譯就是這樣，長句翻得特別差。下一段先不講公式，先看「回頭看」到底要做成什麼樣子。
-->

---
clicks: 1
class: manim-page
---

<div class="eyebrow">04 · 注意力 · 動機</div>

# 查表的問題：「蘋果」不管在哪一句，都拿到同一個向量

<ManimClip scene="SameVector" :to="1" alt="三句話裡的「蘋果」都用黃框圈起來，各自連到一串一模一樣的數字；在一張意思的地圖上，它們是同一個點，落在「手機品牌」和「水果」兩塊區域中間" />

<!--
★ 動機（2 分）：點一下播下一段。先講「為什麼要有它」，再講怎麼算（3Blue1Brown〈Attention in transformers, step-by-step〉2:00 起的教法：同一個字三種意思，查表拿到同一個向量）。我們用蘋果：手機品牌 vs 水果，客服單兩種都會出現。
查表（第 9 頁）只看編號，旁邊有什麼字完全沒用到。
-->

---
clicks: 2
class: manim-page
---

<div class="eyebrow">04 · 注意力 · 實測</div>

# 實測：同一個「果」，第 0 層一個點，第 12 層分兩群

<div class="grid grid-cols-[1.45fr_1fr] gap-3 items-start">
<div>

<ManimClip scene="ProbeLayers" :to="2" height="330px" alt="Qwen2.5-0.5B 裡 8 句話的「果」：第 0 層 8 個點疊在一起，往上一層一層分開，第 12 層手機品牌 4 個點在右邊、水果 4 個點在左邊" />

</div>
<div>

<div class="expect" style="font-size:15px">C1 講師本機實跑（cosine，先減平均）：<br>
<table class="tight" style="font-size:15px;margin-top:4px">
<thead><tr><th>層</th><th>同意思（手機）</th><th>同意思（水果）</th><th>跨意思</th></tr></thead>
<tbody>
<tr><td>0</td><td colspan="3">8 個向量完全一樣</td></tr>
<tr><td>2</td><td>0.15</td><td>−0.04</td><td>−0.27</td></tr>
<tr><td>4</td><td>0.49</td><td>0.08</td><td>−0.42</td></tr>
<tr><td>12</td><td>0.52</td><td>0.50</td><td>−0.63</td></tr>
</tbody>
</table>
</div>

<div class="muted mt-2" style="font-size:15px">「蘋果」切成 <code>['＊', '＊', '果']</code>：取「果」這個 token</div>

</div>
</div>

<CellRef id="C1" kind="run">8 句「蘋果」（4 句手機品牌、4 句水果）：每一層的「果」兩兩比 cosine，畫第 0／4／12 層的 2D 圖</CellRef>

<!--
★ 實測（5 分）：這頁是真的，不是示意：同一個模型、同一個字，第 0 層（查表）8 個向量完全一樣；往上幾層，手機的 4 句互相變像（0.5），和水果的變不像（−0.6）。
誠實說：向量會變，是注意力和 MLP 一起做的；但「把別的字的資訊帶過來」的只有注意力。2D 圖是 PCA 投影（把 896 維壓成 2 維看），只用來看分群。
學員跟做：C1 跑 1 分。
-->

---
clicks: 2
class: manim-page
---

<div class="eyebrow">04 · 注意力 · ΔE</div>

# 注意力要做的事：算一支箭頭 ΔE，加上去

<ManimClip scene="DeltaE" :to="2" alt="意思的地圖上，「果」查表的 E 箭頭停在兩區中間；注意力算出一支灰色的 ΔE 箭頭，接上去之後，E′ 落進「手機品牌」那一區；ΔE 來自句子前面的「手機」「品牌」" />

<!--
★ ΔE（3 分）：關鍵句：注意力不是把字「換成」別的向量，而是算一個變化 ΔE，加到原本的 E 上：E′ ＝ E ＋ ΔE。這支箭頭從前面相關的字來（手機、品牌）。
這個「加上去」明天會叫殘差連接（L18）。地圖的方向是畫的（示意）。
-->

---
clicks: 2
class: manim-page
---

<div class="eyebrow">04 · 注意力 · ΔE</div>

# 一次一點：「裂了」加一支、「左下角」再加一支

<ManimClip scene="OneAtATime" :to="2" alt="「左下角 裂了 的 螢幕」：螢幕的箭頭先被「裂了」推一段，變成「裂了的螢幕」，再被「左下角」推一段，變成「左下角裂了的螢幕」" />

<!--
★ 一次一點（2 分）：3Blue1Brown 2:53 起用 tower → Eiffel tower → miniature Eiffel tower；我們用客服單會出現的「左下角裂了的螢幕」。每個相關的字貢獻一支箭頭，意思一次精確一點。
注意例子裡修飾的字都在「螢幕」前面：下一頁說明為什麼。
-->

---

<div class="eyebrow">04 · 注意力 · 方向</div>

# 只能往前看：決定意思的字放在後面，就分不開

<div class="grid grid-cols-2 gap-5 mt-2" style="font-size:17px">
<div class="node node--primary"><strong>決定意思的字在前面：分得開</strong><small>手機品牌是<b>蘋果</b>／早餐吃了一顆<b>蘋果</b><br>第 12 層：同意思 cosine 約 0.5，跨意思約 −0.6（第 14 頁）</small></div>
<div class="node node--warm"><strong>決定意思的字在後面：完全一樣</strong><small>這個<b>蘋果</b>手機殼裂了／這個<b>蘋果</b>很甜<br>「果」在 25 層裡的向量，一個數字都沒變</small></div>
</div>

<div class="expect mt-2">C1 講師本機實跑（最後一行）：<br><code>「這個蘋果手機殼裂了」vs「這個蘋果很甜」：「果」在 25 層裡最大的差 0.000000（模型只看得到前面的字）</code></div>

<div class="mt-3" style="font-size:18px">

- GPT 這類模型是**一個字一個字往後寫**的：寫到「果」的時候，後面的字還不存在
- 所以每個字只准看**自己和前面**的字；第 21 頁會在方格上畫出來（遮罩）
- 最後一個字看得到整句：模型要預測下一個字時，用的就是它

</div>

<div class="takeaway mt-2">讀一句話時，每個字只收集它前面的字；越後面的字，收集得越多。</div>

<!--
★ 只能往前看（3 分）：講師備課時第一次的實驗就失敗了：把決定意思的字放在後面（「我的蘋果手機充不了電」），怎麼量都分不開。原因就是這頁：「果」看不到後面。這個失敗正好說明了遮罩。
補充：BERT 這類「讀懂用」的模型兩邊都看得到；今天和明天的 GPT 類只看前面。
-->

---
clicks: 2
class: manim-page
---

<div class="eyebrow">04 · 注意力 · Query</div>

# Query：每個字問一個問題

<ManimClip scene="Query" :to="2" alt="「藍色 無線 耳機 壞了」：耳機冒出對話框「前面有形容我的字嗎？」；耳機的嵌入 E（896 個數字）乘上 W_Q，變成 query q（64 個數字）；最後每個字都用同一個 W_Q 各得一個 q" />

<!--
★ Query（5 分）：3Blue1Brown 6:14 起：名詞問「我前面有形容詞嗎？」。我們的例子是「耳機」問。務必說：這個問題是為了講解編的；真實的 W_Q 學到什麼很難讀（第 30 頁會看真的）。
W_Q 就是一個 nn.Linear（03a 學過）：Qwen2.5-0.5B 每個頭把 896 個數字變成 64 個（896 ÷ 14 個頭）；GPT-3 是 12,288 → 128。W_Q 裡的數字是訓練學出來的。
-->

---
clicks: 2
class: manim-page
---

<div class="eyebrow">04 · 注意力 · Key</div>

# Key：每個字準備一個回答；對得上＝內積大

<ManimClip scene="Key" :to="2" alt="每個字乘上 W_K 得到 key；在 query／key 空間裡，耳機的 q 和藍色、無線的 k 方向接近，內積 3.2、3.6；耳機自己 1.2、壞了 2.4" />

<!--
★ Key（5 分）：3Blue1Brown 7:47 起：key 是「可能回答 query 的東西」，兩者方向對齊就代表對得上。query 和 key 住在同一個比較小的空間（64 維，畫成 2 維），才能比。
內積在 D4-2 用過（cosine 就是長度都是 1 的內積）。這四個數就是下一頁方格裡「耳機」那一列。
常見誤解：key 和 value 是同一個。key 用來「比」，value 用來「拿」（第 22 頁）。
-->

---
clicks: 2
class: manim-page
---

<div class="eyebrow">04 · 注意力 · 方格</div>

# 分數方格：點越大，越對得上

<ManimClip scene="ScoreGrid" :to="2" alt="四乘四的方格：每一列是一個字的 q（左邊 字→E→W_Q→q），每一欄是一個字的 k（上面 字→E→W_K→k）；先亮「耳機」那一列，再填滿整張，點越大分數越高" />

<!--
★ 方格（4 分）：3Blue1Brown 8:27 起的畫法：「一個全是圓點的方格，圓越大＝內積越大」。他的 query 在欄，我們放在列，和論文、lab、softmax(dim=-1) 一致。
全部一次算完就是 Q × Kᵀ（矩陣相乘）。方格裡的數字是學出來的嗎？不是：方格是每次讀一句話時，用 W_Q、W_K 現算的。
-->

---
clicks: 2
class: manim-page
---

<div class="eyebrow">04 · 注意力 · softmax 與遮罩</div>

# ÷√d、softmax、遮罩：每一列變成「看多少」

<ManimClip scene="ScoreGrid" :from="3" :to="5" alt="「耳機」那一列分數 3.2、3.6、1.2、2.4，除以 √d 再 softmax 變成 0.31、0.37、0.11、0.21；接著右上三角形的格子標紅、填 −∞；softmax 之後變成 0，「耳機」那一列變成 0.39、0.47、0.14、0" />

<!--
★ softmax 與遮罩（5 分）：softmax 是 DL 課第 16 頁學過的：把一列分數變成 0～1、加起來＝1。÷√d 的原因在第 26 頁的實驗。
遮罩：第 17 頁的「只能往前看」，在方格上就是右上三角形全部設成 −∞，softmax 之後變 0。「壞了」和耳機其實有關，但它在後面，耳機看不到它。
這張 softmax 之後的方格叫注意力圖樣（attention pattern）。
-->

---
clicks: 2
class: manim-page
---

<div class="eyebrow">04 · 注意力 · Value</div>

# Value：每個字給出的變化，照權重加起來就是 ΔE

<ManimClip scene="ValueSum" :to="2" alt="每個字乘上 W_V 得到 value；「耳機」那一列的權重 0.39、0.47、0.14、0 分別乘上 v，頭接尾加起來得到 ΔE；ΔE 接到耳機的 E 後面，E′ 落進「藍色無線耳機」那一區" />

<!--
★ Value（5 分）：3Blue1Brown 13:10 起：value 是「如果被看到，要加進什麼」。權重大的字貢獻多；加起來就是第 15 頁那支 ΔE。
每一列都做一樣的事：四個字同時各得到自己的 ΔE。value 的方向是畫的（示意），權重沿用上一頁。
-->

---

<div class="eyebrow">04 · 注意力 · 整理</div>

# 一條式子：剛才的每一頁，都是它的一部分

<div class="mt-6" style="font-size:34px;text-align:center;letter-spacing:.02em">
Attention ＝ <span class="cq" style="padding:2px 8px">softmax</span> ( <span class="cq" style="padding:2px 8px">Q</span> <span class="ck" style="padding:2px 8px">Kᵀ</span> ÷ <span style="border:2px solid var(--border);border-radius:6px;padding:0 8px">√d</span> ) <span class="cv" style="padding:2px 8px">V</span>
</div>

<div class="grid grid-cols-5 gap-3 mt-6" style="font-size:16px">
<div class="node"><strong>Q</strong><small>每個字的問題：E × W_Q（第 18 頁）</small></div>
<div class="node"><strong>K</strong><small>每個字的回答：E × W_K（第 19 頁）</small></div>
<div class="node"><strong>Q Kᵀ</strong><small>分數方格，列＝query（第 20 頁）</small></div>
<div class="node"><strong>÷√d、softmax</strong><small>每一列加起來＝1；生成時加遮罩（第 21 頁）</small></div>
<div class="node"><strong>× V</strong><small>照權重加 value ＝ ΔE（第 22 頁）</small></div>
</div>

<div class="takeaway mt-6">只有 W_Q、W_K、W_V 是訓練出來的；方格是每讀一句話就現算一次。</div>

<!--
★ 式子（2 分）：整條式子今天只出現這一次，每一項都指回前面畫過的圖。請學員指著式子說：「Q 是第幾頁？」
-->

---

<div class="eyebrow">04 · 注意力 · 練習</div>

# 練習：手算「退貨」這一列

<div class="grid grid-cols-[1fr_1.3fr] gap-5 mt-1" style="font-size:16px">
<div>

<table class="vlines tight">
<thead><tr><th></th><th><span class="ck">key</span></th><th><span class="cv">value</span></th></tr></thead>
<tbody>
<tr><td>螢幕</td><td>[1, 0, 0, 0]</td><td>[1, 0]</td></tr>
<tr><td>破了</td><td>[0, 0, 2, 0]</td><td>[0, 1]</td></tr>
<tr><td>退貨</td><td>[1, 0, 1, 0]</td><td>[1, 1]</td></tr>
</tbody>
</table>

<div class="node mt-2"><strong>照著做：「螢幕」這一列</strong><small>q ＝ [1, 0, 0, 0]，d ＝ 4，√d ＝ 2<br>q·k：1、0、1 → ÷2：0.5、0、0.5<br>softmax：<b>0.38、0.23、0.38</b><br>輸出：0.38×[1,0] ＋ 0.23×[0,1] ＋ 0.38×[1,1] ＝ [0.77, 0.62]</small></div>

<div class="muted mt-1" style="font-size:14px">e^0 ＝ 1、e^0.5 ≈ 1.65、e^1 ≈ 2.72；這題不加遮罩</div>

</div>
<div>

<span class="cq">query「退貨」</span>：q ＝ <code>&#91;1, 0, 1, 0&#93;</code>

<table class="fill tight vlines mt-1">
<thead><tr><th style="width:22%">步驟</th><th>螢幕</th><th>破了</th><th>退貨</th></tr></thead>
<tbody>
<tr><td>q·k</td><td class="blank"><FillIn id="att.s1" hint="例：3……" /></td><td class="blank"><FillIn id="att.s2" /></td><td class="blank"><FillIn id="att.s3" /></td></tr>
<tr><td>÷ √d</td><td class="blank"><FillIn id="att.d1" /></td><td class="blank"><FillIn id="att.d2" /></td><td class="blank"><FillIn id="att.d3" /></td></tr>
<tr><td>權重</td><td class="blank"><FillIn id="att.w1" /></td><td class="blank"><FillIn id="att.w2" /></td><td class="blank"><FillIn id="att.w3" /></td></tr>
<tr><td>輸出</td><td colspan="3" class="blank"><FillIn id="att.out" hint="例：[0.1, 0.9]……" /></td></tr>
</tbody>
</table>

<FillClear group="att" />

</div>
</div>

<!--
★ 無 AI 檢核點（6 分）：個人作業、不收回。要學員自己發現：「退貨」最注意的不是「螢幕」，而是「破了」和自己。權重的三個數加起來一定等於 1，可以自我檢查。
這組數字是 lab C2 的玩具 Q、K、V（不是訓練出來的），等一下 C2 會印出同一列。
-->

---
hostOnly: true
---

<div class="eyebrow">04 · 注意力 · 練習解答</div>

# 練習解答：「退貨」看「破了」和自己最多

<table class="vlines" style="font-size:19px">
<thead><tr><th style="width:22%">步驟</th><th>螢幕</th><th>破了</th><th>退貨</th></tr></thead>
<tbody>
<tr><td>q·k</td><td>1</td><td>2</td><td>2</td></tr>
<tr><td>÷ √d</td><td>0.5</td><td>1</td><td>1</td></tr>
<tr><td>權重</td><td>1.65 ÷ 7.09 ≈ 0.23</td><td>2.72 ÷ 7.09 ≈ 0.38</td><td>≈ 0.38</td></tr>
<tr><td>輸出</td><td colspan="3">0.23×[1,0] ＋ 0.38×[0,1] ＋ 0.38×[1,1] ≈ [0.62, 0.77]</td></tr>
</tbody>
</table>

<div class="takeaway mt-4">怎麼判斷：權重加起來 ＝ 1；C2 印出 <code>{'螢幕': 0.233, '破了': 0.384, '退貨': 0.384}</code>、輸出 <code>[0.616, 0.767]</code>。</div>

<!--
★ 解答（2 分）：7.09 ＝ 1.65 ＋ 2.72 ＋ 2.72。和「螢幕」那一列比：同一組 key 和 value，換一個 query，權重就換了。
-->

---

<div class="eyebrow">04 · 注意力 · 程式</div>

# 寫成三行程式：式子的三段，各一行

<CellRef id="C2" kind="todo" prompt>在 C2 格的 TODO 寫 attention()：第 23 頁那條式子。一步一行，存成冒號前的變數名稱。<br>
1. scores：每個 query 和每個 key 的內積，再除以 √d（Q、K、d；math.sqrt）<br>
2. weights：scores 的每一列做 softmax，讓每一列加起來＝1（torch.softmax，dim 要選「每一列」）<br>
3. out：用 weights 把 V 加權相加<br>
規則：只改 C2 的 TODO；只用上面的名稱；不要加 import；每行上面加一行中文註解，寫意思和 shape（n 個字）。<br>
檢查：每一列的和要是 1，「退貨」那一列要和第 24 頁的手算一樣；不對就說明錯在哪裡，不要硬改數字。</CellRef>

<div class="expect">C2 講師本機實跑：<code>每一列的和： tensor([1., 1., 1.])</code>　<code>「退貨」那一列： {'螢幕': 0.233, '破了': 0.384, '退貨': 0.384}</code></div>

<CellRef id="C3" kind="run">為什麼要 ÷√d：d ＝ 64 的隨機向量，不除和除以 √64 各做一次 softmax</CellRef>

<div class="expect">C3 講師本機實跑：<code>不除 √d，最大的權重： 0.812</code>　<code>除以 √d，最大的權重： 0.273</code>：不除就太早「只看一個字」</div>

<!--
★ 程式（5 分）：常見錯誤：softmax(dim=0)：變成每一「欄」加起來＝1，數字看起來也在 0～1 之間，但意思錯了；「每一列的和」那行會抓到。
√d 只要一句話：d 越大，內積的數字範圍越大，所以除以 √d 拉回來。學員跟做：C2 寫 3 分、C3 跑不到 1 分。
-->

---
clicks: 2
class: manim-page
---

<div class="eyebrow">04 · 注意力 · 成本</div>

# 方格是 n × n：token 數再平方

<ManimClip scene="GridGrows" :to="2" height="340px" alt="一張客服單 23 個 token 是 23 乘 23 的小方格 529 格；1,000 個 token 是 1,000,000 格，客服單的方格只剩角落一點；4,000 個 token 是 16,000,000 格" />

<CellRef id="C4" kind="run">token 數 → 一張方格幾格；Qwen2.5-0.5B 每次要算幾張方格</CellRef>

<!--
★ n²（3 分）：接回前半段：前半段算 token 數付錢，這裡 token 數還要再平方，才是注意力的計算量。這也是 context window 很貴、長文件比較慢的原因。Qwen2.5-0.5B：24 層 × 14 個頭 ＝ 336 張方格（C4 從模型設定讀出來）。
學員跟做：C4 跑不到 1 分。
-->

---
clicks: 2
class: manim-page
---

<div class="eyebrow">04 · 注意力 · cross-attention</div>

# 同一招換欄位：self-attention 和 cross-attention

<ManimClip scene="SelfCross" :to="2" alt="左邊 self-attention 方格的列和欄都是「藍色 無線 耳機 壞了」，有遮罩；變成 cross-attention 後，列換成圖的四個小塊，欄換成提示詞 a、pink、backpack、park，沒有遮罩；式子一樣，只換了 K、V 從哪裡來" />

<!--
★ self vs cross（3 分）：機制鏈：L14 第 20 頁「圖的每一塊去查每一個字」，今天終於知道怎麼算：Q 來自 U-Net 裡圖的每一塊，K、V 來自 CLIP 讀完的提示詞。提示詞整句一起給，所以不用遮罩。
seq2seq（第 12 頁）的解法也是 cross-attention：解碼器寫每一個字時當 query，去查客服單每個字的 key、value，自己決定回頭看哪裡（Bahdanau 2014 的想法，附錄）。3Blue1Brown 18:22 起也講到：翻譯時 query 來自一個語言、key 來自另一個語言。
-->

---
clicks: 2
class: manim-page
---

<div class="eyebrow">04 · 注意力 · cross-attention</div>

# IP-Adapter ＝ 兩個 cross-attention 相加

<ManimClip scene="TwoCrossAdd" :to="2" alt="圖的四個小塊用同一組 Q：左邊查提示詞（SD1.5 原本的，凍結），得到 ΔE（文字）；右邊查參考照的 4 個 token（IP-Adapter 多接的，訓練過），得到 ΔE（參考照）；ΔE ＝ ΔE（文字）＋ scale × ΔE（參考照）" />

<div class="src">IP-Adapter：Ye et al., 2023（decoupled cross-attention）；L15 第 11 頁</div>

<!--
★ IP-Adapter（3 分）：L15 第 11 頁說「IP-Adapter 在旁邊多接一組查參考照的連線」，這頁把它畫成式子：同一個 Q，一次查提示詞、一次查參考照（參考照先用影像編碼器變成 4 個 token），兩支 ΔE 相加。SD1.5 原本的 W_K、W_V 不動，只有新的那一組是訓練過的。
L15 A3 調的 scale 0.3／0.6／0.9 就是乘在第二支 ΔE 上的倍數；scale ＝ 0 等於沒裝。
-->

---

<div class="eyebrow">05 · Measure（量測）</div>

# 真實模型在看哪裡？（剛才的例子是編的）

<div class="grid grid-cols-[0.85fr_1.15fr] gap-5 mt-1 items-start">
<div>

<img class="photo" src="/lab17-d1-heatmap.png" alt="Qwen2.5-0.5B 第 12 層的注意力熱力圖，只有左下三角形有顏色，大多集中在對角線附近" style="height:300px">

</div>
<div style="font-size:16px">

句子：「錶帶太短戴不上，可以只換錶帶嗎？」

| 看什麼 | 實際 |
|---|---|
| 只有左下三角有顏色？ | 是：每個字只看自己和**前面**的字（第 21 頁的遮罩） |
| 第一個 token 拿多少？ | 平均 0.47：模型的「休息站」，先拿掉再畫 |
| 「換」最注意？ | 自己 0.26、只 0.16、可以 0.13 |

<div class="node node--warm mt-2"><strong>第 18–22 頁的「耳機問形容詞」是編的</strong><small>真實的頭學到什麼，要像這樣量出來；而且每一層、每個頭都不一樣</small></div>

</div>
</div>

<CellRef id="D1" kind="run">Qwen2.5-0.5B 讀一句客服單，畫第 12 層的注意力（所有頭平均，拿掉第一個 token）</CellRef>

<div class="takeaway mt-1">熱力圖是線索，不是模型做決定的理由。</div>

<!--
★ Measure（5 分）：3Blue1Brown 5:44 也明講他的形容詞例子是編的。誠實講結果：這一層大多看附近的字，「換」最注意「只」和「可以」：合理，但不是每一層、每個頭都這樣。可以請學員把 LAYER 改成 2 或 20 重跑 D1，比較看看（一次只改一件事）。
注意力圖常被當成「模型的解釋」，但有研究指出它不一定反映模型做決定的原因（S8，待確認）：當線索看就好。學員跟做：D1 跑不到 1 分。
-->

---

<div class="eyebrow">06 · 遷移練習</div>

# 遷移練習：行銷部的單

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L17-T】部門：行銷部<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>每週把 30 份、每份約 5,000 字的產品說明書丟給 LLM 摘要，要花多少？為什麼長文件比較慢？</dd>
  </dl>
</div>

<div class="grid grid-cols-3 gap-3 mt-3" style="font-size:16px">
<div class="node"><strong>1　數 token</strong><small>用 A1 的「每個 token 幾個字」估一份說明書幾個 token</small></div>
<div class="node"><strong>2　算錢</strong><small>同一條成本算式：每週份數 ×（輸入 ＋ 摘要輸出）× 單價</small></div>
<div class="node"><strong>3　說明慢在哪</strong><small>用 C4：一份說明書的方格，是一張客服單的幾倍？</small></div>
</div>

<div class="muted mt-3" style="font-size:16px">不用訓練，也不用自己寫注意力：今天的兩個工具（token 成本、n²）就夠了。寫在筆記本最後的「交付」格。</div>

<!--
★ 遷移練習（4 分）：個人、不收回。參考答案：Qwen2.5 每個 token 約 1.25 字 → 一份約 4,000 token；C4：4,000 個 token 的方格是一張客服單的約 3 萬倍；所以實務上會切段（chunk）分批摘要。成本照算式代入學員查到的單價。
「遷移」在這裡是「把今天的方法用到新的單」，不是遷移學習。
-->

---

<div class="eyebrow">總整理</div>

# 今天學到的概念鏈

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-4">
  <span class="chip">token 數 × 單價</span><span class="arrow">→</span>
  <span class="chip">BPE：常見的合併</span><span class="arrow">→</span>
  <span class="chip">嵌入：編號查表</span><span class="arrow">→</span>
  <span class="chip">RNN、seq2seq：一個向量</span><span class="arrow">→</span>
  <span class="chip">E′ ＝ E ＋ ΔE</span><span class="arrow">→</span>
  <span class="chip">Q、K → 方格 → softmax、遮罩 → V</span><span class="arrow">→</span>
  <span class="chip">cross：換 K、V 的來源</span>
</div>

<div class="takeaway mt-6">注意力 ＝ 每個字問（Q）、每個字答（K）、照「看多少」把每個字給的（V）加起來，變成 ΔE 加回自己。</div>

<div class="muted mt-3" style="font-size:17px">明天的 GPT：把這一格疊 24 層、每層開 14 個頭，再加上位置。</div>

<!--
★ 總整理（2 分）：請學員不看投影片，說出 Q、K、V 各是什麼，以及 self 和 cross 差在哪裡。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 1／2（iPAS 題型）：點選答案

<Mcq id="quiz1.q1" :n="1" :answer="1"
  :options="['中文字數不同', '詞彙表從不同的訓練資料統計出來', '網路速度不同', '模型參數量不同']"
  :why="['字數是同一張單的字數，不會變；差別在切法。', '', '網路速度和 token 數無關。', '參數量是模型大小，tokenizer 是獨立的前處理。']"
  explain="每個 tokenizer 的詞彙表來自自己的訓練資料，繁中常用字詞有沒有收進去，決定一句話被切成幾個 token。">
同一張繁中客服單，用不同 tokenizer 算出的 token 數不同，主要原因是？
</Mcq>

<Mcq id="quiz1.q2" :n="2" :answer="2"
  :options="['嵌入表裡「蘋果」有好幾列', '注意力把「蘋果」換成另一個字的向量', '注意力算出 ΔE 加到「蘋果」上，ΔE 來自前面相關的字', '模型偷看了後面的字']"
  :why="['嵌入表一個 token 只有一列；第 0 層 8 句完全一樣。', '不是換掉，是加上一個變化：E′ ＝ E ＋ ΔE。', '', '這類模型只看得到前面的字（第 17 頁：後面的字改了，「果」一個數字都沒變）。']"
  explain="查表的 E 都一樣；注意力用前面的字算出 ΔE，加上去之後 E′ 才帶有這句話的意思。">
同一個「蘋果」，到第 12 層時，手機品牌的句子和水果的句子分成兩群。原因是？
</Mcq>

<FillClear group="quiz1" corner />

<!--
★ 檢核 1／2（2 分）：學員自己點；點錯會出現「再想想」和該選項錯在哪，可再點一次。答案：1 B、2 C。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 2／2（iPAS 題型）：點選答案

<Mcq id="quiz2.q3" :n="3" :answer="1"
  :options="['讓每一欄加起來等於 1', '後面的字不能影響前面的字：右上角設成 −∞，softmax 後變 0', '把分數太小的格子拿掉', '除以 √d 的另一種寫法']"
  :why="['softmax 是每一列加起來等於 1，和遮罩無關。', '', '遮罩看的是位置（前後），不是分數大小。', '÷√d 是縮小分數範圍，和遮罩是兩件事。']"
  explain="寫到某個字時，後面的字還不存在，所以方格右上三角形（後面的字）先設成 −∞，softmax 之後權重是 0。">
注意力方格的「遮罩」在做什麼？
</Mcq>

<Mcq id="quiz2.q4" :n="4" :answer="3"
  :options="['Q、K、V 都來自提示詞', 'Q 來自提示詞，K、V 來自圖', '公式和 self-attention 不同，不用 softmax', 'Q 來自圖的每一塊，K、V 來自提示詞；式子一樣']"
  :why="['那樣圖就沒有去查文字了。', '方向反了：是圖去查文字，所以 Q 在圖這邊。', 'cross-attention 一樣是 softmax(QKᵀ ÷ √d) V，只換了 K、V 的來源。', '']"
  explain="cross-attention 只換 K、V 從哪裡來：Stable Diffusion 裡，圖的每一塊當 query，去查提示詞的 key、value；IP-Adapter 再多查一次參考照。">
Stable Diffusion 用 cross-attention 把提示詞加進圖裡。哪一個說法正確？
</Mcq>

<FillClear group="quiz2" corner />

<!--
★ 檢核 2／2（2 分）：答案：3 B、4 D。
全部答案與理由：
1 B：每個 tokenizer 的詞彙表來自自己的訓練資料。
2 C：查表的 E 都一樣；注意力用前面的字算出 ΔE，加上去。
3 B：後面的字還不存在，右上三角形設成 −∞，softmax 後權重 0。
4 D：cross-attention 只換 K、V 的來源；圖的每一塊當 query。
-->

---
hostOnly: true
---

<div class="eyebrow">下一步</div>

# 下一堂 L18：模型怎麼「寫」出一封回覆

<div style="font-size:19px" class="mt-4">

- 客服主管：不信任黑盒子，先懂它怎麼寫
- 寫字 ＝ 預測下一個 token，一直重複（L02 的文字接龍）
- 今天的注意力 → 多頭、殘差（E′ ＝ E ＋ ΔE）、位置編碼 → Transformer 區塊 → 自己訓練一個迷你 GPT

</div>

<!--
★ 下一步（1 分）：預告。今天的 attention() 和遮罩方格明天會直接用到。
-->

---

<div class="eyebrow">附錄 · 只認名字</div>

# 多頭（multi-head）：同時問好幾個問題

<div class="grid grid-cols-2 gap-6 mt-4" style="font-size:19px">
<div class="node"><strong>一個頭 ＝ 一組 W_Q、W_K、W_V</strong><small>今天畫的一張方格，就是一個頭。每個頭問不同的問題（例：形容詞改名詞、代名詞指誰）</small></div>
<div class="node node--primary"><strong>多頭：各算各的 ΔE，再加起來</strong><small>Qwen2.5-0.5B 每層 14 個頭（C4 讀出來的）；每個頭的方格各自產生一支 ΔE</small></div>
</div>

<div class="takeaway mt-4">多頭＝同一層並排好幾張方格；L18 會寫成程式。</div>

<div class="src">3Blue1Brown〈Attention in transformers, step-by-step〉19:19 起（多頭）</div>

<!--
△ 附錄（0 分）：學員問到才講。L18 細講。
-->

---

<div class="eyebrow">附錄 · 只認名字</div>

# LSTM、GRU：幫 RNN 加上「閘門」

<div class="grid grid-cols-2 gap-6 mt-4" style="font-size:19px">
<div class="node"><strong>LSTM（長短期記憶）、GRU（閘門循環單元）</strong><small>在 RNN 的小筆記本上加幾個「閘門」：決定哪些舊筆記要擦、哪些新內容要寫進去。比 RNN 記得久</small></div>
<div class="node node--warm"><strong>還是同一個瓶頸</strong><small>仍然一個字等一個字算；仍然只有一本固定大小的筆記本。注意力和 Transformer 讓它們在 LLM 裡退場</small></div>
</div>

<div class="takeaway mt-4">看到 LSTM、GRU：知道是「加了閘門的 RNN」就夠了。</div>

<div class="src">官方課程地圖列有 LSTM／GRU；DL 課沒有教（curriculum-analysis）</div>

<!--
△ 附錄（0 分）：只認名字，不講閘門公式。語音、感測器時間序列等小型任務仍然常用。
-->

---

<div class="eyebrow">附錄 · 選讀</div>

# 注意力的由來：翻譯模型「回頭看」原句

<div class="mt-4" style="font-size:19px">

- 2014 年 Bahdanau 等人：seq2seq 的解碼器每寫一個字，對編碼器的**每一個** h 算分數、softmax、加權相加
- 它是「解碼器看編碼器」：今天第 28 頁的 cross-attention
- 2017 年 *Attention Is All You Need*：乾脆拿掉 RNN，只留注意力 → Transformer（明天）

</div>

<div class="takeaway mt-4">從「RNN ＋ 注意力」到「只要注意力」：拿掉一個字等一個字的限制，才能用 GPU 平行算。</div>

<div class="src">Bahdanau, Cho, Bengio, 2014（S5，待確認）；Vaswani et al., 2017（S6，待確認）</div>

<!--
△ 附錄（0 分）：學員問「注意力是誰發明的」時再講。
-->
