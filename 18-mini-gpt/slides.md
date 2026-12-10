---
theme: default
title: 模型怎麼寫出一封回覆
info: |
  生成式AI原理 · L18
  客服主管要先懂模型怎麼「寫」：先用真的 Qwen 看下一個 token 的機率、用 generate() 的旋鈕；再打開它：嵌入 →（注意力 → MLP）× 24 → 每個 token 一個分數；最後載入講師訓練的迷你 GPT，看它一步一步學會寫字，做出樣本表。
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
exportFilename: 18-mini-gpt
layout: center
class: cover
---

<div class="eyebrow">生成式AI原理 · L18</div>

# 模型怎麼寫出一封回覆

<p class="subtitle">先用真的模型；再打開它，一塊一塊放大；最後看一個迷你 GPT 怎麼學會寫字</p>

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-8">
  <span class="chip">預測、抽一個、接上去</span><span class="arrow">→</span>
  <span class="chip">generate() 的旋鈕</span><span class="arrow">→</span>
  <span class="chip">注意力 ＋ MLP ＝ 一個區塊</span><span class="arrow">→</span>
  <span class="chip">每個 token 一個分數</span><span class="arrow">→</span>
  <span class="chip">cross-entropy</span><span class="arrow">→</span>
  <span class="chip">溫度、top-k、top-p</span><span class="arrow">→</span>
  <span class="chip">KV cache</span>
</div>

<!--
★ 開場（1 分）：昨天（L17）畫出注意力的一張方格。今天把它裝進一個完整的 GPT：先用真的模型，再打開它，最後看一個小模型怎麼一步一步學會寫字。
-->

---

<div class="eyebrow">00 · Frame（定義問題）</div>

# 客服中心：交給模型寫之前，主管要先懂它怎麼寫

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L18】部門：客服中心<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>想讓模型幫忙寫客服回覆草稿；主管不信任黑盒子：它到底怎麼「寫」？為什麼同一張單每次寫得不一樣？</dd>
    <dt>現況痛點</dt><dd>有人說「把溫度調低就好」，但沒人說得出溫度調的是什麼、要調到多少</dd>
    <dt>成功指標（KPI）</dt><dd>一張樣本表（設定 → 樣本 → 照抄率 → 評語）＋ 一組建議的旋鈕設定，帶到 L19 的分流助理</dd>
    <dt>可用資料</dt><dd>5,606 封合成繁中客服回覆（課程用模板產生）；開放模型 Qwen2.5-0.5B-Instruct</dd>
    <dt>限制與法規</dt><dd>Colab（CPU 或 T4）；不用真實客服資料</dd>
    <dt>為何現有工具不夠</dt><dd>L17 只有一張注意力方格，還不會寫字</dd>
  </dl>
</div>

<!--
★ 需求單（3 分）：今天的交付是「樣本表＋建議設定」，不是一個模型。主管要的是「看得懂、調得動」。語料是模板做的，沒有真實個資；模板裡故意留了一個錯，第 30 頁會用到。
-->

---

<div class="eyebrow">學習目標</div>

# 今天結束時，你能夠……

1. **使用** `generate()` 的 `temperature`、`top_k`、`top_p`，用樣本表說出該選哪一組
2. **畫出** GPT 從 token 到「下一個 token 的機率」的整條路：注意力、MLP、輸出層各做什麼
3. **讀懂** loss 曲線：cross-entropy ＝ 最大概似；說出 loss 6.0 和 0.17 各代表什麼
4. **解釋**遮罩為什麼讓一句話能同時練每個位置，拿掉遮罩為什麼 loss 很低卻寫不出字
5. **說明** KV cache 為什麼加速

<div class="takeaway mt-4">今天看的迷你 GPT 和 ChatGPT、Claude 是同一個家族：差在大小、資料和後續訓練（L20）。</div>

<!--
★ 目標（1 分）。不教：注意力本身（L17 教過）、n² 成本（L17 第 27 頁）、RoPE 公式（附錄）、預訓練以外的訓練階段（L20）。
-->

---

<div class="eyebrow">00 · Frame · 回到 L02</div>

# 預測、抽一個、接上去，再來一次

<div class="grid grid-cols-[1.25fr_1fr] gap-6 mt-2 items-center">
<div>

<div class="loop-row">
  <div class="loop-text">您好，關於您的耳機左耳沒有聲音，我們<span class="loop-new" v-click>可以</span></div>
  <div class="loop-box">GPT</div>
  <div class="loop-bars">
    <div class="bar-row pick"><span>可以</span><i style="width:100%"></i><b>0.21</b></div>
    <div class="bar-row"><span>需要</span><i style="width:30%"></i><b>0.06</b></div>
    <div class="bar-row"><span>的</span><i style="width:17%"></i><b>0.04</b></div>
    <div class="bar-row"><span>…</span></div>
  </div>
</div>

<div class="node mt-3" v-click><strong>聊天機器人也是同一個迴圈</strong><small>前面先放一段「對話劇本」：系統說明 → 使用者：…… → 助理：<b>（從這裡開始接）</b>。L19 會看到這段劇本（chat template）</small></div>

</div>
<div style="font-size:19px">

1. **預測**：模型看前面所有的字，給**每一個** token 一個機率
2. **抽一個**：照機率抽（或直接選第一名）
3. **接上去**：抽到的字接在句子後面
4. 回到 1

<div class="takeaway mt-3">一封回覆＝這個迴圈跑幾百次；每次只決定一個 token。</div>

</div>
</div>

<!--
★ Frame（3 分）：L02 玩過文字接龍。這裡用 3Blue1Brown〈Transformers, the tech behind LLMs〉（DL 第 5 章，S15）開頭的講法：左邊文字、中間模型、右邊一排機率，抽中的字接到句子後面再跑一次。長條是 Qwen 的真實機率（下一頁自己跑）。
點一下：聊天也是同一個迴圈，只是前面多了一段對話劇本。常見誤解：「模型一次想好整封信」。
-->

---

<div class="eyebrow">01 · Try（先看結果）</div>

# 先猜再跑：Qwen 覺得下一個 token 是什麼？

<div class="grid grid-cols-[1fr_1.1fr] gap-6 mt-1 items-start">
<div style="font-size:18px">

<div class="node node--warm"><strong>先猜</strong><small>「您好，關於您的耳機左耳沒有聲音，我們」後面，第一名是什麼？機率大概幾成？寫在筆記本旁邊再跑</small></div>

<CellRef id="S1" kind="run">打開 <code>lab18-mini-gpt.ipynb</code>（執行階段：<strong>CPU 就可以</strong>，T4 比較快）</CellRef>

<CellRef id="A1" kind="run">Qwen2.5-0.5B-Instruct：最後一個位置的分數（logits）→ softmax → 前 10 名</CellRef>

</div>
<div>

<table style="font-size:16px">
<thead><tr><th>token</th><th>logit</th><th>機率</th></tr></thead>
<tbody>
<tr><td>可以</td><td>15.15</td><td>0.213</td></tr>
<tr><td>需要</td><td>13.93</td><td>0.063</td></tr>
<tr><td>的</td><td>13.40</td><td>0.037</td></tr>
<tr><td>應該</td><td>13.38</td><td>0.036</td></tr>
<tr><td>會</td><td>12.96</td><td>0.024</td></tr>
<tr><td>先</td><td>12.74</td><td>0.019</td></tr>
<tr><td colspan="3">……第 7–10 名：來、要、已經、現在（0.012–0.017）</td></tr>
</tbody>
</table>
<div class="shot-cap">A1 講師本機實跑（CPU，fp32）</div>

</div>
</div>

<div class="takeaway mt-2">模型給的是一整排機率，不是一個答案；第一名也只有兩成。</div>

<!--
★ Try（4 分）：先猜再跑。重點：第一名「可以」只有約兩成，後面還有一長串。logit 那一欄先不用懂，第 15 頁會打開。
學員跟做：S1、A1 跑 2 分（第一次要下載約 1 GB 的模型）。
-->

---

<div class="eyebrow">01 · Try</div>

# `generate()`：同一張單寫三次，三封不一樣

```python
qwen.generate(**ids, max_new_tokens=40, do_sample=True, temperature=0.7, top_p=0.9)
```

<CellRef id="A2" kind="run">同一個開頭，換 3 個 seed 各寫一次；再用 <code>do_sample=False</code> 寫一次</CellRef>

<div class="expect" style="font-size:15.5px;line-height:1.55">A2 講師本機實跑：<br>
<b>seed 0</b>：…我們<u>需要怎麼做呢？ 您好！如果您在描述的“耳朵”是指您自己耳朵，那么您可能遇到了一些听力问题。</u>……<br><b>seed 1</b>：…我們<u>可以透過什麼方式解決呢？ 在處理耳機問題時，首先需要確認耳機是否正常工作。</u>……<br><b>seed 2</b>：…我們<u>可以做什麼？ 首先，請確保您使用的是正確的音源設備……如果您正在使用蓝牙耳机或</u>……<br><b>do_sample=False</b>：…我們<u>可以試著用右耳聽嗎？如果不行，我們可以考慮換另一個耳機嗎？</u>……</div>

<div class="grid grid-cols-3 gap-3 mt-2" style="font-size:16px">
<div class="node"><strong>do_sample＝True</strong><small>照機率抽：每次不一樣（seed 固定就一樣）</small></div>
<div class="node"><strong>temperature、top_p、top_k</strong><small>都在改那一排機率：第 23 頁打開</small></div>
<div class="node node--warm"><strong>注意：混進簡體字</strong><small>seed 0、2 寫出「那么」「听力问题」「蓝牙耳机」：小模型常見，L20 就是要修這個</small></div>
</div>

<div class="takeaway mt-2">旋鈕就在 <code>generate()</code> 的參數裡：先會用，等一下再打開它們在做什麼。</div>

<!--
★ Try（4 分）：這就是業界的用法：不用自己寫迴圈，`generate()` 幫你跑「預測、抽一個、接上去」。三個 seed 三封不一樣；do_sample=False 永遠選第一名，每次都一樣。
底線是模型自己寫的部分。誠實講：seed 0、2 混進了簡體字和大陸用語（實跑結果，沒有修改）；0.5B 的小模型很常見，L20 的需求單就是這個問題。另外 seed 0 把「耳機」誤會成耳朵：流暢 ≠ 正確（第 30 頁）。
學員跟做：A2 跑 1 分。
-->

---

<div class="eyebrow">02 · Open（打開黑盒子）· 整條路</div>

# 剛才那個模型裡面有什麼？（今天的地圖）

<svg viewBox="0 0 940 300" style="width:100%" aria-label="由左到右：一句話切成 token；每個 token 查表變成一支向量；經過注意力（向量彼此交流）和 MLP（每個向量自己問問題），這一對疊 24 層；只拿最後一個位置的向量，乘上輸出矩陣，變成 151,936 個分數；softmax 之後就是下一個 token 的機率長條">
  <defs><marker id="map-a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--primary)"/></marker></defs>
  <g style="font-size:16px">
  <g>
    <rect x="6" y="40" width="130" height="96" rx="8" fill="var(--surface)" stroke="#b8b8b8"/>
    <text x="16" y="66" style="font-size:14px" fill="var(--text)">您好｜，｜關於</text><text x="16" y="90" style="font-size:14px" fill="var(--text)">｜…｜我們</text>
    <text x="18" y="124" style="font-size:14px" fill="var(--muted-text)">token（L17）</text>
  </g>
  <g v-click>
    <line x1="136" y1="88" x2="166" y2="88" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#map-a)"/>
    <rect x="170" y="40" width="120" height="96" rx="8" fill="var(--soft-blue)" stroke="var(--primary)"/>
    <text x="186" y="66" fill="var(--text)">嵌入＋位置</text><text x="182" y="92" style="font-size:14px" fill="var(--muted-text)">每個 token</text><text x="182" y="112" style="font-size:14px" fill="var(--muted-text)">→ 896 維向量</text>
  </g>
  <g v-click>
    <line x1="290" y1="88" x2="320" y2="88" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#map-a)"/>
    <rect x="316" y="18" width="320" height="140" rx="10" fill="none" stroke="var(--primary)" stroke-width="2" stroke-dasharray="6 4"/>
    <text x="520" y="40" style="font-size:18px;font-weight:700" fill="var(--primary)">× 24 層</text>
    <rect x="330" y="50" width="140" height="96" rx="8" fill="var(--soft-amber)" stroke="var(--warm-accent)"/>
    <text x="346" y="78" fill="var(--text)">注意力</text><text x="346" y="102" style="font-size:14px" fill="var(--muted-text)">向量彼此交流</text><text x="346" y="124" style="font-size:14px" fill="var(--muted-text)">（L17、第 8 頁）</text>
    <line x1="470" y1="98" x2="486" y2="98" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#map-a)"/>
    <rect x="490" y="50" width="136" height="96" rx="8" fill="var(--soft-teal)" stroke="var(--secondary)"/>
    <text x="506" y="78" fill="var(--text)">MLP</text><text x="506" y="102" style="font-size:14px" fill="var(--muted-text)">每個向量自己</text><text x="506" y="124" style="font-size:14px" fill="var(--muted-text)">問問題（第 9 頁）</text>
  </g>
  <g v-click>
    <path d="M636,88 L700,88 L700,200 L640,200" fill="none" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#map-a)"/>
    <rect x="430" y="176" width="206" height="50" rx="8" fill="var(--surface)" stroke="#b8b8b8"/>
    <text x="444" y="207" fill="var(--text)">只拿<tspan font-weight="700">最後一支</tspan>向量</text>
  </g>
  <g v-click>
    <line x1="430" y1="201" x2="400" y2="201" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#map-a)"/>
    <rect x="200" y="176" width="196" height="50" rx="8" fill="var(--soft-blue)" stroke="var(--primary)"/>
    <text x="212" y="198" fill="var(--text)">× 輸出矩陣</text><text x="212" y="218" style="font-size:14px" fill="var(--muted-text)">151,936 個分數（第 15 頁）</text>
    <line x1="200" y1="201" x2="170" y2="201" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#map-a)"/>
    <rect x="6" y="166" width="160" height="120" rx="8" fill="#fff" stroke="#b8b8b8"/>
    <text x="16" y="188" style="font-size:14px" fill="var(--muted-text)">softmax → 機率</text>
    <rect x="16" y="198" width="92" height="14" fill="var(--primary)"/><text x="112" y="210" style="font-size:13px" fill="var(--text)">可以</text>
    <rect x="16" y="220" width="28" height="14" fill="var(--primary)" opacity=".7"/><text x="48" y="232" style="font-size:13px" fill="var(--text)">需要</text>
    <rect x="16" y="242" width="16" height="14" fill="var(--primary)" opacity=".6"/><text x="36" y="254" style="font-size:13px" fill="var(--text)">的</text>
    <text x="16" y="276" style="font-size:13px" fill="var(--muted-text)">＝第 5 頁的長條</text>
  </g>
  </g>
</svg>

<CellRef id="A3" kind="run">讀 Qwen 的設定檔：層數、頭數、向量維度、MLP 寬度、詞彙表大小</CellRef>

<!--
★ 地圖（5 分）：照 3Blue1Brown DL 第 5 章 3:03 的順序（S15）：一句話切成 token → 每個變成一支向量 → 注意力、MLP 交替很多層 → 只拿最後一支向量 → 每個 token 一個分數 → 長條。一次點一塊。
這張是今天的地圖：接下來第 8–15 頁，右上角的小地圖會亮起現在放大的那一塊。數字都是 A3 從 Qwen 自己讀出來的。
學員跟做：A3 跑不到 1 分。
-->

---
clicks: 2
class: manim-page
---

<GptMap at="attn" />

<div class="eyebrow">02 · Open · 地圖第 1 塊 · 回顧 L17</div>

# 回顧 L17：注意力＝向量彼此交流，算一支 ΔE 加回去

<div class="grid grid-cols-2 gap-4 mt-1">
<ManimClip scene="ValueSum" :to="2" height="300px" alt="L17 的影片：每個字乘上 W_V 得到 value；「耳機」那一列的權重分別乘上 v，頭接尾加起來得到 ΔE；ΔE 接到耳機的 E 後面，E′ 落進「藍色無線耳機」那一區" />
<div style="font-size:18px">

- 每個字問（Q）、每個字答（K）→ 分數方格 → softmax、遮罩 → 照權重把 V 加起來 ＝ **ΔE**
- **E′ ＝ E ＋ ΔE**：不是換掉，是**加上**一支箭頭（L17 第 15 頁）
- 只有注意力會把**別的字**的資訊帶過來

</div>
</div>

<div class="takeaway mt-2">今天只回顧這一頁；新的東西是「它旁邊還有什麼」。</div>

<!--
★ 回顧（2 分）：機制鏈：注意力在 L17 教過，這裡只放 L17 的影片（ValueSum，點兩下播完），不重講 Q、K、V。問一句：「ΔE 是加上去，還是換掉？」答：加上去。
-->

---

<GptMap at="mlp" />

<div class="eyebrow">02 · Open · 地圖第 2 塊 · MLP</div>

# MLP：注意力搬來資訊後，每個向量自己問一串問題

<svg viewBox="0 0 940 290" style="width:100%" aria-label="上排：例句「我買了一個行動電源，它很重」，正在處理「它」；注意力給「我」0.02、「買了一個」0.08、「行動電源」0.85，「很重」在後面被遮罩；所以 E′它 ＝ E它 ＋ 0.85 V行動電源 ＋ ⋯，「它」裡面有了行動電源的資訊。下排：MLP 只看這一支 E′：E′ 的每個元素都連到一個感知器，一個感知器問一個問題（是行動電源嗎？1.0；是耳機嗎？負 0.8；在問保固嗎？負 0.3），很多個感知器並排就是一層全連接；ReLU 把負的變 0；亮著的感知器連出去的權重是「20000mAh、不能托運」的方向，得到 ΔE；上方一條線把 E′ 繞過去，加回來">
  <defs><marker id="mlp-a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--primary)"/></marker></defs>
  <g style="font-size:16px">
  <!-- 上排：注意力（第 8 頁）把別人的資訊搬進「它」 -->
  <text x="10" y="18" style="font-size:15px;font-weight:700" fill="var(--warm-accent)">先：注意力（第 8 頁）＝開會，把別人的資訊加到自己身上</text>
  <g style="font-size:13px" fill="var(--muted-text)" text-anchor="middle">
    <text x="30" y="46">0.02</text><text x="98" y="46">0.08</text><text x="188" y="46" font-weight="700" fill="var(--warm-accent)">0.85</text><text x="249" y="46">0.01</text><text x="288" y="46">0.04</text><text x="340" y="46">遮罩</text>
  </g>
  <rect x="10" y="54" width="40" height="30" rx="5" fill="var(--warm-accent)" fill-opacity=".08" stroke="#b8b8b8"/>
  <rect x="56" y="54" width="84" height="30" rx="5" fill="var(--warm-accent)" fill-opacity=".18" stroke="#b8b8b8"/>
  <rect x="146" y="54" width="84" height="30" rx="5" fill="var(--warm-accent)" fill-opacity=".7" stroke="var(--warm-accent)" stroke-width="2"/>
  <rect x="236" y="54" width="26" height="30" rx="5" fill="var(--warm-accent)" fill-opacity=".05" stroke="#b8b8b8"/>
  <rect x="268" y="54" width="40" height="30" rx="5" fill="var(--warm-accent)" fill-opacity=".12" stroke="var(--primary)" stroke-width="3"/>
  <rect x="314" y="54" width="52" height="30" rx="5" fill="#fff" stroke="#c8c8c8" stroke-dasharray="4 3"/>
  <g text-anchor="middle">
    <text x="30" y="75" fill="var(--text)">我</text><text x="98" y="75" fill="var(--text)">買了一個</text><text x="188" y="75" font-weight="700" fill="var(--text)">行動電源</text><text x="249" y="75" fill="var(--text)">，</text><text x="288" y="75" font-weight="700" fill="var(--primary)">它</text><text x="340" y="75" fill="#b0b0b0">很重</text>
    <text x="288" y="102" style="font-size:13px" fill="var(--primary)">▲ 正在處理「它」</text>
  </g>
  <line x1="374" y1="69" x2="410" y2="69" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#mlp-a)"/>
  <rect x="414" y="36" width="516" height="66" rx="8" fill="var(--soft-amber)" stroke="var(--warm-accent)"/>
  <text x="428" y="60" style="font-size:19px" fill="var(--text)">E′<tspan baseline-shift="sub" style="font-size:13px">它</tspan> ＝ E<tspan baseline-shift="sub" style="font-size:13px">它</tspan> ＋ <tspan font-weight="700">0.85</tspan> V<tspan baseline-shift="sub" style="font-size:13px">行動電源</tspan> ＋ 0.08 V<tspan baseline-shift="sub" style="font-size:13px">買了一個</tspan> ＋ ⋯</text>
  <text x="428" y="95" style="font-size:14px" fill="var(--muted-text)">「它」這支向量裡，現在有了「行動電源」的資訊</text>
  <!-- 下排：MLP 只看這一支 E′ -->
  <text x="10" y="128" style="font-size:15px;font-weight:700" fill="var(--secondary)">再：MLP＝回自己房間想（只看這一支，不再交流）</text>
  <rect x="6" y="150" width="104" height="132" rx="8" fill="var(--soft-amber)" stroke="var(--warm-accent)"/>
  <text x="16" y="200" fill="var(--text)">E′<tspan baseline-shift="sub" style="font-size:12px">它</tspan></text><text x="14" y="230" style="font-size:12px" fill="var(--muted-text)">已含</text><text x="10" y="248" style="font-size:12px" fill="var(--muted-text)">「行動電源」</text>
  <circle cx="96" cy="176" r="4" fill="var(--warm-accent)"/><circle cx="96" cy="198" r="4" fill="var(--warm-accent)"/><circle cx="96" cy="220" r="4" fill="var(--warm-accent)"/><circle cx="96" cy="242" r="4" fill="var(--warm-accent)"/><circle cx="96" cy="264" r="4" fill="var(--warm-accent)"/>
  <g v-click>
    <rect x="118" y="150" width="242" height="132" rx="8" fill="var(--surface)" stroke="#b8b8b8"/>
    <line x1="100" y1="176" x2="165" y2="192" stroke="var(--primary)" stroke-width="1.6"/><line x1="100" y1="198" x2="165" y2="192" stroke="var(--primary)" stroke-width="1.6"/><line x1="100" y1="220" x2="165" y2="192" stroke="var(--primary)" stroke-width="1.6"/><line x1="100" y1="242" x2="165" y2="192" stroke="var(--primary)" stroke-width="1.6"/><line x1="100" y1="264" x2="165" y2="192" stroke="var(--primary)" stroke-width="1.6"/><line x1="100" y1="176" x2="165" y2="222" stroke="#c4c4c4" stroke-width="1"/><line x1="100" y1="198" x2="165" y2="222" stroke="#c4c4c4" stroke-width="1"/><line x1="100" y1="220" x2="165" y2="222" stroke="#c4c4c4" stroke-width="1"/><line x1="100" y1="242" x2="165" y2="222" stroke="#c4c4c4" stroke-width="1"/><line x1="100" y1="264" x2="165" y2="222" stroke="#c4c4c4" stroke-width="1"/><line x1="100" y1="176" x2="165" y2="252" stroke="#c4c4c4" stroke-width="1"/><line x1="100" y1="198" x2="165" y2="252" stroke="#c4c4c4" stroke-width="1"/><line x1="100" y1="220" x2="165" y2="252" stroke="#c4c4c4" stroke-width="1"/><line x1="100" y1="242" x2="165" y2="252" stroke="#c4c4c4" stroke-width="1"/><line x1="100" y1="264" x2="165" y2="252" stroke="#c4c4c4" stroke-width="1"/>
    <circle cx="176" cy="192" r="11" fill="#fff" stroke="var(--primary)" stroke-width="2.5"/><circle cx="176" cy="222" r="11" fill="#fff" stroke="var(--primary)" stroke-width="1.5"/><circle cx="176" cy="252" r="11" fill="#fff" stroke="var(--primary)" stroke-width="1.5"/>
    <text x="128" y="168" style="font-size:14px;font-weight:700" fill="var(--primary)">① 一個感知器＝一個問題</text>
    <text x="194" y="197" style="font-size:15px" fill="var(--text)">是行動電源嗎？</text><text x="322" y="197" font-weight="700" fill="var(--text)">1.0</text>
    <text x="194" y="227" style="font-size:15px" fill="var(--text)">是耳機嗎？</text><text x="314" y="227" fill="var(--text)">−0.8</text>
    <text x="194" y="257" style="font-size:15px" fill="var(--text)">在問保固嗎？</text><text x="314" y="257" fill="var(--text)">−0.3</text>
    <text x="194" y="277" style="font-size:12px" fill="var(--muted-text)">…… 並排 512 個＝一層全連接</text>
  </g>
  <g v-click>
    <line x1="360" y1="216" x2="388" y2="216" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#mlp-a)"/>
    <rect x="392" y="150" width="150" height="132" rx="8" fill="var(--soft-blue)" stroke="var(--primary)"/>
    <text x="402" y="172" style="font-size:14px;font-weight:700" fill="var(--primary)">② ReLU：只留「是」</text>
    <text x="414" y="200" fill="var(--text)">1.0 → <tspan font-weight="700">1.0</tspan></text>
    <text x="414" y="226" fill="var(--muted-text)">−0.8 → 0</text>
    <text x="414" y="252" fill="var(--muted-text)">−0.3 → 0</text>
    <text x="402" y="274" style="font-size:13px" fill="var(--muted-text)">亮著的神經元留下來</text>
  </g>
  <g v-click>
    <line x1="542" y1="216" x2="570" y2="216" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#mlp-a)"/>
    <rect x="574" y="150" width="220" height="132" rx="8" fill="var(--soft-teal)" stroke="var(--secondary)"/>
    <text x="584" y="172" style="font-size:14px;font-weight:700" fill="var(--secondary)">③ 每個「是」加一個方向</text>
    <text x="584" y="200" fill="var(--text)">1.0 × 它連出去的權重</text>
    <text x="584" y="226" fill="var(--text)">＝「20000mAh」</text>
    <text x="584" y="252" fill="var(--text)">　＋「不能托運」的方向</text>
    <text x="584" y="274" style="font-size:13px" fill="var(--muted-text)">＝ ΔE（MLP 給的）</text>
  </g>
  <g v-click>
    <line x1="794" y1="216" x2="842" y2="216" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#mlp-a)"/>
    <circle cx="862" cy="216" r="18" fill="#fff" stroke="var(--primary)" stroke-width="2"/><text x="853" y="223" style="font-size:22px" fill="var(--primary)">＋</text>
    <path d="M51,150 L51,138 L862,138 L862,194" fill="none" stroke="var(--warm-accent)" stroke-width="2.5" stroke-dasharray="6 4" marker-end="url(#mlp-a)"/>
    <text x="604" y="132" style="font-size:14px" fill="var(--warm-accent)">④ E′ 繞過去，加回來：E′ ＋ ΔE</text>
    <text x="846" y="262" style="font-size:14px" fill="var(--text)">輸出</text>
  </g>
  </g>
</svg>

<div class="grid grid-cols-2 gap-4" style="font-size:16px">
<div class="node node--warm"><strong>注意力＝開會：決定「讀什麼」</strong><small>字和字交流，把別人的資訊加到自己身上</small></div>
<div class="node node--secondary"><strong>MLP＝回房間想：決定「怎麼處理」</strong><small>只看自己這一支：Linear → ReLU → Linear</small></div>
</div>

<div class="src">示意：權重和問題都是假設的；真實的神經元很少只管一件事（附錄第 39 頁）。「行動電源容量 20000mAh，可以隨身帶上飛機，但不能托運」在語料裡真的出現 366 次。</div>

<!--
★ MLP（6 分）：先分工，再機制。常見誤解：「MLP 把別的字的資訊加到自己身上」：不對，那是注意力做的。
上排（不用點）：第 8 頁的注意力套在一句話上。「我買了一個行動電源，它很重。」模型處理到「它」時，E_它 本身不知道「它」指誰。注意力讓「它」看前面的字，給「行動電源」0.85，照權重把 V 加起來，E′_它 ＝ E_它 ＋ 0.85 V_行動電源 ＋ ⋯：「它」這支向量裡多了行動電源的資訊。「很重」在後面，遮罩擋住，看不到。比喻：開會，大家給意見，A 講一點、C 講很多，整理進我的筆記。
下排，照 3Blue1Brown DL 第 7 章（S16）6:07 起的講法，一次點一步。比喻：回自己房間，拿會議紀錄出來分析、整理，但不再跟別人說話。
① 一個感知器（DL 課的一個節點）＝一個問題：E′ 的每個元素都用一條線（一個權重）連到它，加權加總（內積），對得上就是正的。並排很多個感知器就是一層全連接（Dense／Linear）；寫成程式時，這些感知器的權重疊起來就是一個矩陣，每個感知器是一列。問一句：「如果沒有上一排的注意力，『它』會答『是行動電源』嗎？」答：不會，這個 1.0 是注意力搬進來的資訊才答得出來。
② ReLU 把負的變 0，只留「是」，留下來的值叫神經元；③ 第二層：每個亮著的感知器連出去的那組權重是一個方向，乘上它的值加進來；④ 加起來的就是 MLP 給的 ΔE，再加回原本的 E′（上面那條繞過去的線）。
一句話收：注意力決定「讀什麼」（像去翻資料、問別人），MLP 決定「怎麼處理」（拿到資料後自己想；也有人說注意力是 memory access、MLP 是 computation）。
3b1b 用「Michael Jordan → basketball」；我們換成語料裡真的有的「行動電源 → 20000mAh、不能托運」。強調「示意」：權重、問題都是假設的，3b1b 也說真實的神經元很少這麼乾淨。第 30 頁會回來：模型寫出 2000mAh，就是這種事實「存了也會用錯」。
-->

---

<GptMap at="block" />

<div class="eyebrow">02 · Open · 一個區塊</div>

# 一個區塊：兩支 ΔE，各自加回去

<div class="grid grid-cols-[1fr_1fr] gap-6 mt-1 items-center">
<div>

<svg viewBox="0 0 420 260" style="width:100%" aria-label="2D 平面上：E 是一支藍色箭頭；接上一支灰色的注意力 ΔE；再接上一支綠色的 MLP ΔE；終點是這一層的輸出，再送進下一層">
  <defs>
    <marker id="blk-b" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--primary)"/></marker>
    <marker id="blk-g" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#8a8f99"/></marker>
    <marker id="blk-t" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--secondary)"/></marker>
  </defs>
  <g style="font-size:16px">
  <line x1="30" y1="230" x2="200" y2="160" stroke="var(--primary)" stroke-width="3.5" marker-end="url(#blk-b)"/>
  <text x="90" y="222" fill="var(--primary)">E（查表＋位置）</text>
  <g v-click><line x1="200" y1="160" x2="290" y2="90" stroke="#8a8f99" stroke-width="3.5" marker-end="url(#blk-g)"/><text x="250" y="140" fill="#5f6570">＋ΔE（注意力）</text></g>
  <g v-click><line x1="290" y1="90" x2="390" y2="60" stroke="var(--secondary)" stroke-width="3.5" marker-end="url(#blk-t)"/><text x="250" y="48" fill="var(--secondary)">＋ΔE（MLP）</text></g>
  <g v-click><circle cx="390" cy="60" r="7" fill="var(--warm-accent)"/><text x="412" y="22" text-anchor="end" fill="var(--warm-accent)">→ 送進下一層（共 24 層）</text></g>
  </g>
</svg>

</div>
<div style="font-size:17px">

```python
x = x + self.attn(self.ln1(x))   # ＋ΔE：向量彼此交流
x = x + self.mlp(self.ln2(x))    # ＋ΔE：每個向量自己問問題
```

- **殘差**＝「加回去」（DL 課的 ResNet skip）；進出形狀一樣，所以能**疊很多層**
- **LayerNorm**（層正規化）：每支向量先拉回差不多的大小，再交給注意力或 MLP

<table style="font-size:15px" class="mt-1">
<thead><tr><th>Qwen2.5-0.5B 的參數</th><th>占比</th></tr></thead>
<tbody><tr><td>MLP</td><td><b>63.5%</b>（313.8 M）</td></tr><tr><td>嵌入／輸出（查表，共用一張）</td><td>27.6%（136.1 M）</td></tr><tr><td>注意力</td><td>8.9%（44.1 M）</td></tr></tbody>
</table>

</div>
</div>

<div class="takeaway mt-1">一個區塊＝兩支 ΔE 各自加回去；GPT 就是很多個區塊疊起來。</div>

<!--
★ 區塊（4 分）：接 L17 的 E′ ＝ E ＋ ΔE：現在每一層有兩支 ΔE。程式兩行由上往下念。殘差是 DL 學過的 ResNet，不重教；LayerNorm 一句話就好。
參數占比是 A3 從 Qwen 數出來的（3b1b 的 GPT-3 是 MLP 約佔 2／3；小模型的詞彙表很大，所以查表那一塊占比比較高）。常見誤解：「每一層把向量換掉」。
-->

---

<GptMap at="attn" />

<div class="eyebrow">02 · Open · 多頭</div>

# 多頭（multi-head）：並排好幾張方格，各給一支 ΔE

<div class="grid grid-cols-[1.25fr_1fr] gap-6 mt-1 items-center">
<div>

<svg viewBox="0 0 480 240" style="width:100%" aria-label="四張小的分數方格並排，每張的點大小不一樣，代表每個頭看不同的字；每張往下各產生一支 ΔE；四支接起來再混合一次，變成這一層注意力的 ΔE">
  <defs><marker id="mh-a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--primary)"/></marker></defs>
  <g style="font-size:15px">
  <g v-for="(h, i) in [[3,1,1,2,4,1,1,1,3,1,2,4],[1,4,1,1,1,4,2,1,1,1,4,1],[2,2,2,2,1,3,1,3,2,1,1,4],[4,1,1,4,1,1,4,1,1,1,1,4]]" :key="i" :transform="`translate(${10 + i * 118},10)`">
    <rect x="0" y="0" width="100" height="100" rx="6" fill="var(--surface)" stroke="#b8b8b8"/>
    <circle v-for="(r, j) in h" :key="j" :cx="18 + (j % 4) * 22" :cy="22 + Math.floor(j / 4) * 28" :r="r * 2.4" fill="var(--primary)" opacity=".75"/>
    <text x="24" y="124" fill="var(--text)">頭 {{ i + 1 }}</text>
    <line x1="50" y1="132" x2="50" y2="160" stroke="var(--primary)" stroke-width="2" marker-end="url(#mh-a)"/>
    <text x="30" y="182" fill="#5f6570">ΔE{{ ['₁','₂','₃','₄'][i] }}</text>
  </g>
  <rect x="10" y="196" width="454" height="36" rx="6" fill="var(--soft-blue)" stroke="var(--primary)"/>
  <text x="24" y="220" fill="var(--text)">接起來（4 × 32 ＝ 128）→ 再混合一次 → 這一層注意力的 ΔE</text>
  </g>
</svg>

</div>
<div style="font-size:17px">

- **一個頭＝一組 W_Q、W_K、W_V＝一張方格**（L17 畫的就是一個頭）
- 每個頭問不同的問題，看不同的字
- 每個頭的維度變小：迷你 GPT 128 ÷ 4 ＝ 32；Qwen 896 ÷ 14 ＝ 64
- Qwen 每層 **14 個頭**

```python
torch.cat([h(x) for h in self.heads], dim=-1)
```

</div>
</div>

<div class="takeaway mt-1">多頭＝同一層並排好幾張方格，各自算一支 ΔE，接起來再混合；不是頭越多越好，總維度是固定的。</div>

<!--
★ 多頭（4 分）：兌現 L17 附錄第 37 頁的「L18 會寫成程式」。方格的點是示意。重點：總維度不變，頭多了，每個頭就變窄；所以「頭越多越好」是誤解。
-->

---

<GptMap at="pos" />

<div class="eyebrow">02 · Open · 位置編碼</div>

# 位置編碼（positional encoding）：注意力也分不出順序

<div class="grid grid-cols-[1fr_1.1fr] gap-6 mt-2 items-center">
<div style="font-size:18px">

- 回想 L17 第 10 頁：只數字的詞袋分不出「先退款再寄回」和「先寄回再退款」
- 注意力也一樣：**打亂字序，每個字拿到的 ΔE 不變**（分數只看 q、k 對不對得上）
- 解法：每個位置加上一條**獨特的條紋**：和 **L11 的時間嵌入**同一個公式，「第幾步」換成「第幾個字」
- Qwen 用的是 **RoPE**（旋轉位置編碼）：把位置「轉」進 q、k（附錄第 38 頁）

</div>
<div>

<svg viewBox="0 0 360 200" style="width:100%" aria-label="三條不同頻率的正弦波，對應向量的不同維度；同一個位置在每一條波上取一個值，組成那個位置的條紋">
  <g fill="none" stroke-width="2">
  <path d="M10,40 Q30,10 50,40 T90,40 T130,40 T170,40 T210,40 T250,40 T290,40 T330,40" stroke="var(--primary)"/>
  <path d="M10,90 Q50,60 90,90 T170,90 T250,90 T330,90" stroke="var(--secondary)"/>
  <path d="M10,140 Q90,110 170,140 T330,140" stroke="var(--warm-accent)"/>
  </g>
  <line x1="130" y1="10" x2="130" y2="165" stroke="#b8b8b8" stroke-dasharray="4 3"/>
  <circle cx="130" cy="40" r="5" fill="var(--primary)"/><circle cx="130" cy="73" r="5" fill="var(--secondary)"/><circle cx="130" cy="126" r="5" fill="var(--warm-accent)"/>
  <text x="70" y="190" style="font-size:16px" fill="var(--muted-text)">第 5 個字：取三個點</text>
  <text x="230" y="190" style="font-size:16px" fill="var(--muted-text)">快 → 慢的條紋</text>
</svg>

</div>
</div>

```python
x = self.tok(idx) + self.pos[:T]     # 查表：「是哪個字」 ＋ 位置：「在第幾個」
```

<div class="takeaway mt-1">嵌入說「是哪個字」，位置說「在哪裡」：相加之後，「先退款再寄回」和「先寄回再退款」才分得開。</div>

<!--
★ 位置編碼（4 分）：動機接回 L17 的詞袋：注意力的分數只看 q、k 對不對得上，所以如果沒有位置資訊，打亂字序結果一樣。指著虛線：第 5 個字在每一條波上各取一個值，組成它專屬的條紋。L11 的時間嵌入用的是同一招。RoPE 只認名字。
-->

---

<div class="eyebrow">02 · Open · 練習</div>

# 練習：形狀走過一個區塊

<div class="grid grid-cols-[1fr_1.6fr] gap-5 mt-1" style="font-size:17px">
<div class="node"><strong>迷你 GPT 的設定</strong><small>一次 1 句（B ＝ 1）、一句 64 個字（T ＝ 64）<br>向量長度 C ＝ 128、4 個頭<br>MLP 中間層 ＝ 4 倍寬<br>字的種類 ＝ 339</small></div>
<div>

<table class="fill tight vlines">
<thead><tr><th style="width:34%">哪一塊</th><th>形狀</th></tr></thead>
<tbody>
<tr><td>嵌入＋位置 E</td><td>[1, 64, 128]</td></tr>
<tr><td>一個頭的 q</td><td class="blank"><FillIn id="shape.q" hint="例：[8, 8, 8]……" /></td></tr>
<tr><td>一個頭的分數方格</td><td class="blank"><FillIn id="shape.att" /></td></tr>
<tr><td>MLP 中間層</td><td class="blank"><FillIn id="shape.mlp" /></td></tr>
<tr><td>區塊輸出</td><td class="blank"><FillIn id="shape.out" /></td></tr>
<tr><td>logits（每個字一個分數）</td><td class="blank"><FillIn id="shape.logits" /></td></tr>
</tbody>
</table>

<FillClear group="shape" />

</div>
</div>

<CellRef id="B1" kind="run">載入語料、建立 <code>MiniGPT</code>（還沒訓練），一句 64 個字走過第一個區塊，印出每一塊的形狀：對答案</CellRef>

<!--
★ 無 AI 檢核點（5 分）：先手寫（3 分），再跑 B1 對答案（1 分）。個人、不收回。關鍵：每個頭的維度 ＝ 128 ÷ 4；分數方格是 T × T；MLP 中間 4 倍寬，出來又回到 128。
學員跟做：B1 跑 1 分。
-->

---
hostOnly: true
---

<div class="eyebrow">02 · Open · 練習解答</div>

# 練習解答：只有分數方格是 T × T

<table class="vlines" style="font-size:19px">
<thead><tr><th style="width:30%">哪一塊</th><th style="width:26%">形狀</th><th>為什麼</th></tr></thead>
<tbody>
<tr><td>一個頭的 q</td><td>[1, 64, 32]</td><td>128 ÷ 4 個頭 ＝ 32</td></tr>
<tr><td>分數方格</td><td>[1, 64, 64]</td><td>每個字對每個字（T × T）；32 被內積吃掉</td></tr>
<tr><td>MLP 中間層</td><td>[1, 64, 512]</td><td>4 × 128：512 個問題</td></tr>
<tr><td>區塊輸出</td><td>[1, 64, 128]</td><td>和輸入一樣，才能疊下一層</td></tr>
<tr><td>logits</td><td>[1, 64, 339]</td><td>每個位置：339 種字各一個分數</td></tr>
</tbody>
</table>

<div class="expect mt-3">B1 講師本機實跑：<code>一個頭的 q (1, 64, 32)</code>　<code>一個頭的分數方格 (1, 64, 64)</code>　<code>MLP 中間層 (1, 64, 512)</code>　<code>區塊輸出 (1, 64, 128)</code>　<code>logits (1, 64, 339)</code></div>

<!--
★ 解答（1 分）：學員常把分數方格寫成 [1, 64, 32]。提醒：q 乘 k 的轉置，32 那一維被內積吃掉了。T × T 就是 L17 第 27 頁「context 變長很貴」的原因。
-->

---

<GptMap at="out" />

<div class="eyebrow">02 · Open · 地圖第 3 塊 · 輸出層</div>

# 最後一支向量 → 每個 token 一個分數（logits）

<div class="unembed mt-2">
  <div class="node node--warm" style="text-align:center"><strong>最後一支向量</strong><small>896 個數字<br>（「我們」那個位置）</small></div>
  <div class="arrow">→</div>
  <div class="node node--primary" style="text-align:center"><strong>× 輸出矩陣</strong><small>151,936 列 × 896 欄<br>每一列＝一個 token</small></div>
  <div class="arrow">→</div>
  <div>
    <table style="font-size:15px">
    <thead><tr><th>token</th><th>分數（logit）</th></tr></thead>
    <tbody><tr><td>可以</td><td>15.15</td></tr><tr><td>需要</td><td>13.93</td></tr><tr><td>的</td><td>13.40</td></tr><tr><td>應該</td><td>13.38</td></tr><tr><td colspan="2" class="muted">…… 共 151,936 個</td></tr></tbody>
    </table>
  </div>
  <div class="arrow">→</div>
  <div class="node" style="text-align:center"><strong>softmax</strong><small>變成機率<br>加起來＝1<br>＝第 5 頁的長條</small></div>
</div>

<div class="mt-3" style="font-size:18px">

- 每一列和最後一支向量做**內積**：對得越上，分數越高（和 MLP 的「問題」同一招）
- **logits**＝還沒變成機率的分數；溫度、top-k、top-p 都作用在這一排上（第 23 頁）
- Qwen 的輸出矩陣和嵌入表**共用同一張**：`tie_word_embeddings = True`

</div>

<div class="takeaway mt-2">模型不是「輸出一個字」，是給每一個 token 一個分數；抽哪一個，是取樣的事。</div>

<!--
★ 輸出層（4 分）：照 3Blue1Brown DL 第 5 章 20:22 的講法（S15）：最後一支向量乘上 unembedding 矩陣，變成一長串分數，每個分數旁邊是一個 token；softmax 變成機率。分數是 A1 的真實 logits。
3b1b 也提到：訓練時每個位置的向量都拿來猜下一個字，比較有效率：這就是第 16 頁。
-->

---
class: manim-page
---

<div class="eyebrow">03 · 怎麼學會的</div>

# 一句話 ＝ 64 道題：每個位置都猜下一個字

<div class="grid grid-cols-[1.1fr_1fr] gap-5 mt-1 items-start">
<div>
<ManimClip scene="ScoreGrid" :from="5" :to="5" height="250px" alt="L17 的影片：分數方格右上三角形的格子標紅、填 −∞；softmax 之後變成 0：每一列只看自己和前面的字" />
<div class="shot-cap">L17 第 21 頁的遮罩：每一列只看得到自己和前面</div>
</div>
<div style="font-size:17px">

<table style="font-size:16px">
<thead><tr><th>看到</th><th>要猜</th></tr></thead>
<tbody><tr><td>定</td><td>已</td></tr><tr><td>定已</td><td>經</td></tr><tr><td>定已經</td><td>幫</td></tr><tr><td>定已經幫</td><td>您</td></tr></tbody>
</table>

- 答案 y ＝ 輸入 x **往右錯開一格**
- 有遮罩，每一列都公平：看不到自己的答案
- 一句 64 個字 ＝ **64 道題同時考**；一批 64 句 ＝ 4,096 題

</div>
</div>

<CellRef id="B2" kind="run"><code>get_batch()</code>：拿一批 64 句，印出輸入和答案</CellRef>

<!--
★ 64 道題（3 分）：L17 的遮罩只用一句帶過（放 L17 影片的遮罩段）。新的是：因為每一列只看前面，同一句話裡每個位置都可以當一道題，一次 forward 全部算完；3Blue1Brown 第 5 章也提到這是訓練有效率的原因。這也是為什麼訓練時一定要有遮罩（第 22 頁會看到拿掉的後果）。
下一頁接著說：有遮罩的叫 Decoder，沒有遮罩的叫 Encoder。
學員跟做：B2 跑不到 1 分。
-->

---

<div class="eyebrow">03 · 怎麼學會的 · 編碼器與解碼器</div>

# Encoder（編碼器）和 Decoder（解碼器）：只差一個遮罩

<div class="grid grid-cols-2 gap-6 mt-2">
<div class="flex gap-3 items-center">
<svg viewBox="0 0 200 200" style="width:180px;flex:none" aria-label="編碼器的注意力方格：定、已、經、幫四個字，每一格都是綠色：每個字都看得到全部的字">
  <g style="font-size:16px" text-anchor="middle" fill="var(--text)">
    <text x="58" y="22">定</text><text x="98" y="22">已</text><text x="138" y="22">經</text><text x="178" y="22">幫</text>
    <text x="18" y="62">定</text><text x="18" y="102">已</text><text x="18" y="142">經</text><text x="18" y="182">幫</text>
  </g>
  <g fill="var(--secondary)" fill-opacity=".55" stroke="#fff" stroke-width="3">
    <rect x="38" y="36" width="40" height="40"/><rect x="78" y="36" width="40" height="40"/><rect x="118" y="36" width="40" height="40"/><rect x="158" y="36" width="40" height="40"/>
    <rect x="38" y="76" width="40" height="40"/><rect x="78" y="76" width="40" height="40"/><rect x="118" y="76" width="40" height="40"/><rect x="158" y="76" width="40" height="40"/>
    <rect x="38" y="116" width="40" height="40"/><rect x="78" y="116" width="40" height="40"/><rect x="118" y="116" width="40" height="40"/><rect x="158" y="116" width="40" height="40"/>
    <rect x="38" y="156" width="40" height="40"/><rect x="78" y="156" width="40" height="40"/><rect x="118" y="156" width="40" height="40"/><rect x="158" y="156" width="40" height="40"/>
  </g>
</svg>
<div class="node node--secondary" style="font-size:17px"><strong>Encoder：沒有遮罩</strong><small>每個字都看得到前後全部的字 → 比較容易<b>讀懂意思</b>（分類、搜尋）</small></div>
</div>
<div class="flex gap-3 items-center">
<svg viewBox="0 0 200 200" style="width:180px;flex:none" aria-label="解碼器的注意力方格：定、已、經、幫四個字，只有左下三角形是藍色；右上三角形是灰色、打叉：每個字只看得到自己和前面的字">
  <g style="font-size:16px" text-anchor="middle" fill="var(--text)">
    <text x="58" y="22">定</text><text x="98" y="22">已</text><text x="138" y="22">經</text><text x="178" y="22">幫</text>
    <text x="18" y="62">定</text><text x="18" y="102">已</text><text x="18" y="142">經</text><text x="18" y="182">幫</text>
  </g>
  <g fill="var(--primary)" fill-opacity=".55" stroke="#fff" stroke-width="3">
    <rect x="38" y="36" width="40" height="40"/>
    <rect x="38" y="76" width="40" height="40"/><rect x="78" y="76" width="40" height="40"/>
    <rect x="38" y="116" width="40" height="40"/><rect x="78" y="116" width="40" height="40"/><rect x="118" y="116" width="40" height="40"/>
    <rect x="38" y="156" width="40" height="40"/><rect x="78" y="156" width="40" height="40"/><rect x="118" y="156" width="40" height="40"/><rect x="158" y="156" width="40" height="40"/>
  </g>
  <g fill="#ececec" stroke="#fff" stroke-width="3">
    <rect x="78" y="36" width="40" height="40"/><rect x="118" y="36" width="40" height="40"/><rect x="158" y="36" width="40" height="40"/>
    <rect x="118" y="76" width="40" height="40"/><rect x="158" y="76" width="40" height="40"/>
    <rect x="158" y="116" width="40" height="40"/>
  </g>
  <g style="font-size:16px" text-anchor="middle" fill="#a0a0a0">
    <text x="98" y="62">×</text><text x="138" y="62">×</text><text x="178" y="62">×</text><text x="138" y="102">×</text><text x="178" y="102">×</text><text x="178" y="142">×</text>
  </g>
</svg>
<div class="node node--primary" style="font-size:17px"><strong>Decoder：有遮罩</strong><small>每個字只看得到自己和前面，看不到後面 → 訓練時每個位置都在<b>猜下一個字</b>，學會「接著寫」</small></div>
</div>
</div>

<div class="grid grid-cols-2 gap-6 mt-2" style="font-size:16px">
<div class="muted">為什麼 Encoder 不拿來猜下一個字？答案就在眼前：看得到後面，等於偷看答案。</div>
<div class="muted">上一頁的 64 道題能成立，就是因為 Decoder 有遮罩。</div>
</div>

<div class="takeaway mt-3">兩種都是同一個區塊（注意力＋MLP）；差別只在注意力有沒有遮罩。</div>

<!--
★ 編碼器與解碼器（3 分）：接上一頁的遮罩。左右兩張方格只差右上三角形：左邊每個字看得到全部（Encoder），右邊只看自己和前面（Decoder）。
Encoder：前後文都看過，最容易讀懂「這句話在講什麼」：分類、找關鍵字、做搜尋用的向量。Decoder：看不到後面，所以每個位置都能當一道「猜下一個字」的題，學會的就是預測、接著寫。
問一句：「如果 Encoder 也用猜下一個字來訓練，會發生什麼？」答：它看得到下一個字，直接抄，學不到東西（第 22 頁拿掉遮罩就是這個結果）。
學員問 Encoder 怎麼訓練：BERT 用「挖空填字」：把幾個字蓋掉，叫它從前後文猜回來。注意：這裡的「蓋掉字」（[MASK]）和注意力的遮罩是兩件事。
-->

---

<div class="eyebrow">03 · 怎麼學會的 · 三種接法</div>

# BERT、T5、GPT：用 Encoder、Decoder 疊出來

<div class="stacks mt-4">
  <div class="nm">BERT</div>
  <div class="row"><span class="b enc">Encoder</span><span class="ar">→</span><span class="b enc">Encoder</span><span class="ar">→</span><span class="b enc">Encoder</span><span class="ar">→</span><span class="b enc">Encoder</span></div>
  <div class="use"><b>讀懂</b>：分類、找關鍵字、做搜尋用的向量（L22）</div>

  <div class="nm">T5</div>
  <div class="row"><span class="b enc">Encoder</span><span class="ar">→</span><span class="b enc">Encoder</span><span class="ar x">→<small>cross-attention</small></span><span class="b dec">Decoder</span><span class="ar">→</span><span class="b dec">Decoder</span></div>
  <div class="use"><b>讀完整句再寫</b>：翻譯、摘要；Whisper（語音轉文字）也是</div>

  <div class="nm">GPT</div>
  <div class="row"><span class="b dec">Decoder</span><span class="ar">→</span><span class="b dec">Decoder</span><span class="ar">→</span><span class="b dec">Decoder</span><span class="ar">→</span><span class="b dec">Decoder</span></div>
  <div class="use"><b>接著寫</b>：今天的迷你 GPT、Qwen、Claude 都是這一種</div>
</div>

<div class="src mt-3">示意：只畫 4 層。真實的層數：BERT-base 12 層、Qwen2.5-0.5B 24 層（A3 讀出）。T5 的 Decoder 用 cross-attention 去查 Encoder 讀完的結果（L17 第 28 頁）。</div>

<div class="takeaway mt-2">看到新模型的名字，先問：它是 Encoder、Decoder，還是兩段都有？</div>

<style>
.stacks { display: grid; grid-template-columns: 70px auto 1fr; gap: 14px 16px; align-items: center; font-size: 17px; }
.stacks .nm { font-size: 22px; font-weight: 700; color: var(--text); }
.stacks .row { display: flex; align-items: center; gap: 6px; }
.stacks .b { border-radius: 6px; padding: 6px 10px; font-weight: 700; font-size: 16px; }
.stacks .enc { background: var(--soft-teal); border: 2px solid var(--secondary); color: var(--secondary); }
.stacks .dec { background: var(--soft-blue); border: 2px solid var(--primary); color: var(--primary); }
.stacks .ar { color: #9aa3b2; }
.stacks .ar.x { display: flex; flex-direction: column; align-items: center; color: var(--warm-accent); line-height: 1; }
.stacks .ar.x small { font-size: 12px; }
.stacks .use { color: var(--muted-text); }
</style>

<!--
★ 三種接法（2 分）：照上一頁的兩種積木，三種模型就是三種疊法。BERT 全是 Encoder：讀懂；GPT 全是 Decoder：接著寫；T5 前半讀、後半寫，中間用 L17 的 cross-attention 接起來：Q 來自寫的那邊，K、V 來自讀的那邊（所以不是單純接在後面）。
看到新模型名字，先問這一句。Whisper（語音轉文字）就是 Encoder－Decoder。
-->

---

<div class="eyebrow">03 · 怎麼學會的 · loss</div>

# 猜下一個字的 cross-entropy ＝ 最大概似

<div class="grid grid-cols-[1.05fr_1fr] gap-6 mt-1 items-center">
<div style="font-size:18px">

<div class="node node--primary" style="text-align:center;font-size:20px"><strong>loss ＝ −log（模型給正確答案的機率）</strong><small>64 × 64 題取平均（DL 第 25–27 頁的 cross-entropy）</small></div>

- 訓練＝讓正確答案的機率越大越好＝**最大概似**（maximum likelihood）
- **亂猜**：339 種字機率都一樣 → −log(1/339) ＝ ln 339 ≈ 5.83
- 第 0 步（還沒學）：5.992 ≈ 亂猜
- 第 2000 步：0.175 → e<sup>−0.175</sup> ≈ **84%**：平均給正確答案這麼多把握

</div>
<div>

<img src="/minigpt_loss.png" alt="迷你 GPT 的 loss 曲線：train 和 val 從約 6 很快掉到 0.4 以下，之後慢慢平到約 0.18；灰色虛線是亂猜的 ln 339；黃色直線標出第 0、100、500、2000 步" style="width:100%;border:1px solid var(--border);border-radius:8px">
<div class="shot-cap">講師本機訓練紀錄（CPU，767 秒）；B4 會畫出同一張</div>

</div>
</div>

<div class="takeaway mt-2">loss 的白話：「平均給正確答案幾成把握」。語料是模板做的，特別好猜；真實文字低不到這麼多。</div>

<!--
★ loss（4 分）：MLE 用白話講就好：「找一組參數，讓訓練資料出現的機率最大」，取 −log 再平均就是 cross-entropy。不推導。
誤解：loss 低＝聰明。我們的語料是模板，loss 才能低到 0.18；第 22 頁會看到 loss 更低、模型卻更爛的例子。
-->

---

<div class="eyebrow">04 · Adapt · 講師權重 · TODO 1</div>

# 寫：遮罩一行

<div style="font-size:17px" class="mt-1">講師的權重是<b>有遮罩</b>訓練的：沒有遮罩，載入後也寫不出字。所以先把遮罩寫好。</div>

<CellRef id="B3" kind="todo" prompt>在 B3 格的 TODO 寫 causal_mask() 裡的一行：把分數方格裡「後面的字」換成 -inf。<br>
1. att：用 masked_fill，把 tril 等於 0 的位置換成 float("-inf")（tril 已經算好：下三角是 1、右上是 0）<br>
規則：只改 B3 的 TODO；只用上面的名稱；不要加 import；這一行上面加一行中文註解。<br>
檢查：印出的 4 × 4 方格每一列加起來是 1，右上三角全是 0；不對就說明錯在哪裡，不要硬改數字。</CellRef>

<div class="expect" style="font-size:15.5px">B3 講師本機實跑：<br><code>tensor([[1.0000, 0.0000, 0.0000, 0.0000],</code><br><code>　　　　[0.5000, 0.5000, 0.0000, 0.0000],</code><br><code>　　　　[0.3333, 0.3333, 0.3333, 0.0000],</code><br><code>　　　　[0.2500, 0.2500, 0.2500, 0.2500]])</code></div>

<div class="takeaway mt-2">第 1 列只看自己（1.0）、第 2 列看兩個（各 0.5）……：就是 L17 第 21 頁的三角形。</div>

<!--
★ TODO 1（6 分）：學員把提示詞交給 agent（或自己打），讀回來的那一行。常見錯誤：寫成 tril == 1（遮住了前面、留下後面）：印出來會是右上有數字，一眼看得出。
`B1` 裡的 `causal_mask` 是空的（什麼都不做）；B3 重新定義之後，模型每一個頭都會用你寫的這一個。
學員跟做：B3 寫 3 分。
-->

---

<div class="eyebrow">04 · Adapt · 講師權重</div>

# 先猜再跑：第 0／100／500／2000 步各寫出什麼？

<div class="node node--warm" style="font-size:16px"><strong>先猜</strong><small>第 0 步（還沒學）會寫出什麼？第 100 步呢？寫在筆記本旁邊再跑</small></div>

<table class="mt-2" style="font-size:15.5px">
<thead><tr><th style="width:9%">步數</th><th style="width:10%">loss</th><th style="width:10%">把握</th><th>「您好，」後面寫 60 個字（T＝1.0）</th></tr></thead>
<tbody><tr><td>0</td><td>5.992</td><td>0%</td><td>您好，先四的錶抱擇日前凍問將動。以供心約再能帳大員填……</td></tr><tr><td>100</td><td>0.367</td><td>69%</td><td>您好，感謝您的來信。非很抱歉讓您以選「約七個帳號碼變更……</td></tr><tr><td>500</td><td>0.192</td><td>83%</td><td>您好，感謝您的來信。非常抱歉，讓您久等了。手機號碼變更……</td></tr><tr><td>2000</td><td>0.175</td><td>84%</td><td>您好，感謝您的來信。非常抱歉，讓您久等了。手機號碼變更……</td></tr></tbody>
</table>

<CellRef id="B4" kind="run">載入講師的 4 個訓練階段，各算驗證 loss、各寫一段；畫 loss 曲線</CellRef>

<div class="shot-cap">B4 講師本機實跑（CPU）。權重：講師用 <code>materials/src/train_checkpoints.py</code> 訓練（同一個 <code>MiniGPT</code>，seed 0）</div>

<div class="takeaway mt-1">寫字是一步一步學出來的：先學會常見的字，再學會詞，最後學會整句的模板。</div>

<!--
★ 講師權重（6 分）：先猜再跑。為什麼用講師的權重：訓練過程的快照沒有人公開（§2.7.5 理由 2），而且不用每個人花 13 分鐘訓練。想自己訓練：附錄第 40 頁的 D1（選修）。
看表：第 0 步是亂碼（每個字機率差不多）；第 100 步已經會「您好，感謝……」這種最常見的片段；之後越來越像完整的模板句。
學員跟做：B4 跑 1 分（下載 4 個約 1.8 MB 的權重檔）。
-->

---

<div class="eyebrow">04 · Adapt · 從輸出回答</div>

# 拿掉遮罩：loss 更低，卻寫不出字

<div class="grid grid-cols-2 gap-5 mt-2" style="font-size:17px">
<div class="node node--primary"><strong>有遮罩（第 2000 步）</strong><small>loss 0.175<br>「您好，感謝您的來信。非常抱歉，讓您久等了。手機號碼變更需要先驗證舊號碼……」</small></div>
<div class="node node--warm"><strong>沒有遮罩（講師另外訓練 300 步）</strong><small>loss <b>0.026</b><br>「您好，感謝您好，擇超商取貨，您可以選擇超商取貨，可以選擇超商取貨，可以選擇超商取貨，到貨，到貨時會收到貨時會收到……」</small></div>
</div>

<CellRef id="B5" kind="run">載入「沒有遮罩」訓練的權重，在沒有遮罩的情況下算 loss、寫一段；最後自動改回</CellRef>

<div class="node mt-3" style="font-size:17px"><strong>從輸出回答</strong><small>為什麼 loss 更低，寫出來的字反而更差？寫在筆記本最後的格子</small></div>

<!--
★ 從輸出回答（5 分）：答案：沒有遮罩時，每個位置都看得到「下一個字」（就是它的答案），所以訓練時只要學會「抄右邊那一格」，loss 就很低。真正寫字時，右邊還沒有字可以抄，它就不會了。
這就是「遮罩讓模型變笨」的反面：遮罩讓考試公平。loss 低不等於會寫字：要看任務本身（第 25 頁的樣本表）。
學員跟做：B5 跑不到 1 分。
-->

---

<div class="eyebrow">05 · Measure · 三個旋鈕</div>

# 溫度、top-k、top-p：都作用在同一排 logits 上

<img src="/qwen_next_token.png" alt="Qwen2.5-0.5B 同一排 logits 在三個溫度下的前 10 名機率：T＝0.5 第一名「可以」很高；T＝1.0 是原本的機率；T＝1.5 長條變得比較平" style="width:86%;margin:0 auto;display:block;border:1px solid var(--border);border-radius:8px">
<div class="shot-cap" style="text-align:center">A1 講師本機實跑：同一排 logits，除以不同的溫度再 softmax</div>

<div class="grid grid-cols-3 gap-3 mt-2" style="font-size:16px">
<div class="node"><strong>溫度 T：變尖或變平</strong><small>logits ÷ T 再 softmax；T → 0 就是永遠選第一名（<code>do_sample=False</code>）</small></div>
<div class="node node--secondary" v-click><strong>top-k：只留前 k 名</strong><small>固定留 k 個，其他換成 −inf</small></div>
<div class="node node--secondary" v-click><strong>top-p：留到加起來超過 p</strong><small>模型很有把握時只留幾個；沒把握時留很多個</small></div>
</div>

<!--
★ 三個旋鈕（4 分）：照 3Blue1Brown DL 第 5 章 22:22 的講法：同一排分數，溫度一拉，長條就變尖或變平；T＝0 永遠選第一名，故事很無聊；T 很大，什麼字都差不多，寫成亂碼。
top-k、top-p 是兩把剪刀，把機率很低的尾巴剪掉，T 調高時能救回一部分。常見誤解：top-k＝top-p：top-k 固定留幾個，top-p 依把握決定留幾個。
-->

---

<div class="eyebrow">05 · Measure · TODO 2</div>

# 寫：top-k 兩行

<CellRef id="C1" kind="todo" prompt>在 C1 格的 TODO 寫 top-k 的兩行：只留分數最高的 top_k 個，其他換成 -inf。<br>
1. kth：logits 裡第 top_k 高的分數（torch.topk(logits, top_k).values 的最後一個）<br>
2. logits：用 masked_fill，把比 kth 小的分數換成 float("-inf")<br>
規則：只改 C1 的 TODO；只用上面的名稱；不要加 import；每行上面加一行中文註解。<br>
檢查：top-k=2 只留下前兩個，而且加起來是 1；不對就說明錯在哪裡，不要硬改數字。</CellRef>

<div class="expect" style="font-size:16px">C1 講師本機實跑：<br><code>top-k=2  留下： tensor([0.7143, 0.2857, 0.0000, 0.0000, 0.0000])</code><br><code>top-p=0.8 留下： tensor([0.5882, 0.2353, 0.1765, 0.0000, 0.0000])</code></div>

<div class="grid grid-cols-2 gap-4 mt-2" style="font-size:17px">
<div class="node"><strong>top-k＝2</strong><small>0.5 和 0.2 留下，重新加總成 1：0.5 ÷ 0.7 ≈ 0.714</small></div>
<div class="node"><strong>top-p＝0.8（已寫好）</strong><small>0.5 → 0.7 → 0.85：加到第 3 個才超過 0.8，留 3 個</small></div>
</div>

<!--
★ TODO 2（5 分）：學員把提示詞交給 agent，讀回來的兩行。用一個假的 5 字分布檢查，比用真模型好對答案。對照 top-p：同一個分布，top-p 留 3 個、top-k=2 留 2 個。
常見錯誤：用 `<=` 把第 k 名也剪掉。學員跟做：C1 寫 3 分。
-->

---

<div class="eyebrow">05 · Measure · 樣本表</div>

# 樣本表：照抄率 × 你的評語

<table style="font-size:15px">
<thead><tr><th style="width:17%">設定</th><th style="width:9%">照抄率</th><th>「您好，」後面寫 60 個字（seed 0）</th></tr></thead>
<tbody><tr><td>T＝0.5</td><td>100%</td><td>您好，了解您的困擾，真的很抱歉。智慧手錶的防水等級是 5ATM，游泳時可以配戴……</td></tr><tr><td>T＝1.0</td><td>99%</td><td>您好，感謝您的來信。非常抱歉，讓您久等了。手機號碼變更需要……</td></tr><tr><td>T＝2.0</td><td>4%</td><td>您好，感謝您錶抱擇超前很問題都。謝您的約七個帳號員點數的到期日……</td></tr><tr><td>T＝2.0＋top-k 5</td><td>64%</td><td>您好，很抱歉讓您遇到這樣的狀況。電熱水壺支援 100 度。電熱水壺支援 iPhone 和 Android……</td></tr><tr><td>T＝2.0＋top-p 0.9</td><td>26%</td><td>您好，感謝您的來信。非常抱歉，讓您久等了。手機號碼變更需要……</td></tr></tbody>
</table>

<CellRef id="C2" kind="run">5 種設定各寫一段，再各抽 20 段量照抄率（寫出的完整句子裡，有幾成和訓練資料一字不差）</CellRef>

<div class="takeaway mt-1">「多保守」用照抄率量，「像不像、對不對」用眼睛看：兩個都要寫進樣本表。</div>

<!--
★ 樣本表（5 分）：照抄率太高＝只會背（T＝0.5）；太低＝亂寫（T＝2.0）。top-k、top-p 把 T＝2.0 救回一部分。請學員在筆記本裡每一列加一句評語：通順嗎？重複嗎？事實對嗎？
客服回覆要保守：通常選低溫度＋top-p。學員跟做：C2 跑 1–2 分。
-->

---

<div class="eyebrow">05 · Measure · 速度</div>

# KV cache：舊字的 K、V 不用重算

<div class="grid grid-cols-[1.1fr_1fr] gap-6 mt-1 items-center">
<div>

<svg viewBox="0 0 400 250" style="width:100%" aria-label="分數方格：已經寫好的 4 個字是下三角，它們的 K、V 欄變灰、標「存起來」；多寫一個新字只多算最下面一列，新的 q 去查所有的 K">
  <g style="font-size:15px">
  <text x="70" y="22" fill="var(--muted-text)">K、V（每個字一欄）</text>
  <g v-for="c in 5" :key="'c' + c"><rect :x="58 + (c - 1) * 46" y="32" width="40" height="22" rx="4" :fill="c < 5 ? '#e5e7eb' : 'var(--soft-amber)'" :stroke="c < 5 ? '#9aa3b2' : 'var(--warm-accent)'"/></g>
  <text x="62" y="48" style="font-size:12px" fill="#5f6570">存</text><text x="108" y="48" style="font-size:12px" fill="#5f6570">存</text><text x="154" y="48" style="font-size:12px" fill="#5f6570">存</text><text x="200" y="48" style="font-size:12px" fill="#5f6570">存</text><text x="246" y="48" style="font-size:12px" fill="var(--warm-accent)">新</text>
  <g v-for="r in 4" :key="'r' + r">
    <g v-for="c in 5" :key="'g' + r + c">
      <rect :x="58 + (c - 1) * 46" :y="60 + (r - 1) * 34" width="40" height="28" fill="#f5f7fa" stroke="#d7dee8"/>
      <circle v-if="c <= r" :cx="78 + (c - 1) * 46" :cy="74 + (r - 1) * 34" r="7" fill="#9aa3b2"/>
    </g>
  </g>
  <g v-click>
    <g v-for="c in 5" :key="'n' + c"><rect :x="58 + (c - 1) * 46" y="196" width="40" height="28" fill="var(--soft-amber)" stroke="var(--warm-accent)"/><circle :cx="78 + (c - 1) * 46" cy="210" r="7" fill="var(--warm-accent)"/></g>
    <text x="10" y="215" fill="var(--warm-accent)">新字</text>
    <text x="290" y="215" fill="var(--warm-accent)">只算這一列</text>
  </g>
  <text x="290" y="120" fill="var(--muted-text)">舊的列</text><text x="290" y="140" fill="var(--muted-text)">不會變</text>
  </g>
</svg>

</div>
<div style="font-size:18px">

- 有遮罩：舊的字**看不到**新的字 → 舊字的 K、V 永遠一樣
- 所以存起來（**KV cache**），每多寫一個字只要算新的那一列
- 代價：快取要放在記憶體裡，context 越長越大（附錄第 37 頁 GQA 就是在省它）

</div>
</div>

<div class="takeaway mt-2">因為有遮罩，舊的列不會變，所以能存；這是遮罩的第二個好處。</div>

<!--
★ KV cache（3 分）：用 L17 方格的畫法：灰色是之前算好的，點一下，新的字只多一列。為什麼可以存：遮罩讓舊的字看不到新的字。代價是記憶體：L19 算 VRAM 時 context 長度會影響，就是這個原因。常見誤解：KV cache 不佔記憶體。
-->

---

<div class="eyebrow">05 · Measure · 速度</div>

# 實測：`use_cache` 開／關

```python
qwen.generate(**q_ids, max_new_tokens=100, do_sample=False, use_cache=True)
```

<CellRef id="C3" kind="run">Qwen 寫 100 個 token：<code>use_cache=True</code> 和 <code>False</code> 各一次，量秒數</CellRef>

<table style="font-size:18px" class="mt-2">
<thead><tr><th>Qwen2.5-0.5B，寫 100 個 token</th><th>講師本機 CPU</th><th>Colab T4</th></tr></thead>
<tbody>
<tr><td>開 KV cache</td><td>8.33 秒</td><td>2.89 秒</td></tr>
<tr><td>關 KV cache</td><td>39.86 秒</td><td>3.94 秒</td></tr>
</tbody>
</table>

<div class="takeaway mt-3">只差一個參數，關掉就變慢：本機 CPU 慢約 4.8 倍、T4 慢約 1.4 倍（倍數因機器而異）。<code>use_cache</code> 預設就是 <code>True</code>，不要關。</div>

<!--
★ 實測（3 分）：do_sample=False（每次選第一名），兩次應該寫出一樣的字；這格只量秒數，沒有比對文字。秒數和倍數都因機器而異：CPU 約 4.8 倍、T4 約 1.4 倍（2026-12-09 實跑）。只寫 100 個 token 時 GPU 重算舊字也很快，所以 T4 差得少；重點是「關掉一定比較慢，沒有理由關」。學員跟做：C3 跑 1 分（關快取那次比較久）。
-->

---

<div class="eyebrow">06 · Ship</div>

# Ship：交給客服主管的樣本表＋建議設定

<div class="grid grid-cols-2 gap-5 mt-2" style="font-size:17px">
<div class="node node--primary"><strong>1　樣本表</strong><small>C2 的 5 種設定：樣本、照抄率、你的一句評語（通順？重複？事實對嗎？）</small></div>
<div class="node node--secondary"><strong>2　建議設定</strong><small>客服回覆要保守、要穩定：寫出你建議的 <code>temperature</code>、<code>top_p</code>（或 <code>do_sample=False</code>），附一句理由</small></div>
</div>

<div class="node mt-3" style="font-size:17px"><strong>帶到 L19</strong><small>明天的分流助理會直接用這組設定呼叫模型（雲端 API 和自架的都有同樣的旋鈕）</small></div>

<!--
★ Ship（2 分）：交付是給主管看的，所以每一列要有評語，不只有數字。建議設定沒有標準答案；合理的例子：do_sample=False（每次一樣、好稽核），或 T 0.7＋top_p 0.9（A2 用的）。
-->

---

<div class="eyebrow">07 · 回到第四天</div>

# DiT：換 Transformer 來畫圖

<svg viewBox="0 0 900 170" style="width:100%" aria-label="雜訊的潛在圖切成小方塊，每塊變成一個 token，和時間步、條件一起送進 Transformer 區塊，輸出每一塊的雜訊預測">
  <defs><marker id="dit-a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--primary)"/></marker></defs>
  <g style="font-size:17px">
  <rect x="10" y="40" width="90" height="90" fill="var(--surface)" stroke="#b8b8b8"/>
  <line x1="40" y1="40" x2="40" y2="130" stroke="#b8b8b8"/><line x1="70" y1="40" x2="70" y2="130" stroke="#b8b8b8"/><line x1="10" y1="70" x2="100" y2="70" stroke="#b8b8b8"/><line x1="10" y1="100" x2="100" y2="100" stroke="#b8b8b8"/>
  <text x="10" y="160" fill="var(--text)">有雜訊的潛在圖</text>
  <rect x="160" y="65" width="170" height="40" rx="6" fill="var(--soft-amber)" stroke="var(--warm-accent)"/><text x="170" y="91" fill="var(--text)">切塊 → 9 個 token</text>
  <rect x="390" y="45" width="210" height="80" rx="8" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="2"/><text x="410" y="80" fill="var(--text)">Transformer 區塊 × N</text><text x="410" y="108" style="font-size:15px" fill="var(--muted-text)">＋ 時間 t ＋ 條件</text>
  <rect x="660" y="65" width="220" height="40" rx="6" fill="var(--soft-amber)" stroke="var(--warm-accent)"/><text x="672" y="91" fill="var(--text)">每一塊的雜訊預測 ε̂</text>
  </g>
  <g stroke="var(--primary)" stroke-width="2.5"><line x1="100" y1="85" x2="156" y2="85" marker-end="url(#dit-a)"/><line x1="330" y1="85" x2="386" y2="85" marker-end="url(#dit-a)"/><line x1="600" y1="85" x2="656" y2="85" marker-end="url(#dit-a)"/></g>
</svg>

<div class="mt-2" style="font-size:18px">

- L14 的 Stable Diffusion 用 U-Net 去噪；DiT 把 U-Net 換成今天的區塊
- 圖切成小方塊，**每一塊當一個 token**；這裡不用遮罩（每一塊都可以看全部）

</div>

<div class="takeaway mt-2">Transformer 不只會寫字：任何東西切成 token，區塊都能處理。</div>

<div class="src">Peebles &amp; Xie, 2023（S6，待確認）</div>

<!--
★ DiT（2 分）：把第四天和第五天接起來：去噪的流程（L11）不變，只換了「誰來預測雜訊」。L21 的 MusicGen 也是：聲音切成 token，交給 Transformer。
-->

---

<div class="eyebrow">08 · 風險（Risk）</div>

# 風險：流暢 ≠ 正確

<div class="grid grid-cols-2 gap-6 mt-3" style="font-size:17px">
<div class="node node--warm"><strong>資料錯：模型照抄</strong><small>語料裡「電熱水壺支援 iPhone 和 Android，安裝 App 後就能設定。」出現 52 次（模板把產品隨機填進句子；電熱水壺其實沒有 App）。模型會流暢地照寫</small></div>
<div class="node node--primary"><strong>幻覺（hallucination）：模型自己拼錯</strong><small>迷你 GPT 寫出「您好，行動電源容量 <b>2000mAh</b>，可以隨身帶掃地機器人的使用說明……」：訓練資料只有 20000mAh（第 9 頁那個事實），這句是它自己拼出來的，語氣通順、數字錯了（C4，T＝1.3，講師本機實跑）</small></div>
</div>

<CellRef id="C4" kind="run">T＝1.3 寫 30 段，列出訓練資料裡沒有的句子；對照筆記本裡的產品規格表，找一句錯的</CellRef>

<div class="takeaway mt-3">模型的目標是「像訓練資料」，不是「說真話」：資料錯它照抄，拼錯它也說得很順。上線前要量（L20）。</div>

<!--
★ 風險（3 分）：左邊是資料錯（模板故意留下的），右邊才是幻覺：模型把片段拼成訓練資料裡沒有的句子。接回第 9 頁：「行動電源 → 20000mAh」這種事實存在 MLP 裡，也會被用錯。真實的大模型也一樣。
學員跟做：C4 跑 1 分。
-->

---

<div class="eyebrow">09 · 解決方案卡</div>

# 解決方案卡：今天這張單

<table class="fill tight mt-1" style="font-size:16px"><thead><tr><th style="width:34%">問題</th><th>你的答案</th></tr></thead><tbody>
<tr><td>1 輸入什麼、輸出什麼？（任務名稱）</td><td class="blank"><FillIn id="card.q1" hint="例：客服單 → 回覆草稿……" /></td></tr>
<tr><td>2 手上有什麼資料？</td><td class="blank"><FillIn id="card.q2" /></td></tr>
<tr><td>3 哪一類模型？</td><td class="blank"><FillIn id="card.q3" /></td></tr>
<tr><td>4 現成工具？T4 跑得動嗎？</td><td class="blank"><FillIn id="card.q4" /></td></tr>
<tr><td>5 在我們的需求上怎麼量？</td><td class="blank"><FillIn id="card.q5" /></td></tr>
<tr><td>6 不夠時：哪個槓桿？要微調嗎？要改結構嗎？</td><td class="blank"><FillIn id="card.q6" hint="例：先調旋鈕 → …" /></td></tr>
</tbody></table>

<FillClear group="card" />

<div class="takeaway mt-2">每一堂都填同一張卡：課程結束時，你有一本自己的「遇到新需求怎麼解」手冊。</div>

<!--
★ 解決方案卡（3 分）：參考答案：1 文字生成（客服單 → 回覆草稿）；2 合成的客服回覆語料、開放模型；3 只有解碼器的 GPT（Qwen2.5-0.5B-Instruct）；4 HF transformers 的 generate()，0.5B 在 CPU、T4 都跑得動；5 樣本表：照抄率＋人工評語（通順、重複、事實）；6 先調旋鈕（溫度、top-p）；語氣、格式、繁中用語不對才微調（L20 QLoRA）；結構不用改。
-->

---

<div class="eyebrow">09 · 遷移練習</div>

# 遷移練習：法務部和行銷部同時來單

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L18-遷移】部門：法務部、行銷部<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>法務部</dt><dd>合約條款要用 LLM 自動補完：<b>不能有創意</b>，同一段開頭每次結果要一樣</dd>
    <dt>行銷部</dt><dd>產品標語要用 LLM 發想：<b>越多樣越好</b>，一次要 20 個不一樣的</dd>
  </dl>
</div>

<div class="muted mt-3" style="font-size:18px">5 分鐘，在解決方案卡上填：兩邊各用什麼 <code>generate()</code> 設定？各怎麼量？要不要訓練？</div>

<!--
★ 遷移練習（5 分）：個人、不收回。參考答案：同一個 generate()：法務 do_sample=False（或很低的溫度），每次一樣、可以稽核；行銷提高溫度＋top-p、num_return_sequences 一次多抽幾個。量法：法務看和範本條款的一致性、每次是否相同；行銷看 20 個裡有幾個重複（照抄率的反面）。兩邊都要人看事實和法律用語對不對（流暢 ≠ 正確）。不用訓練；語氣或格式不對才考慮 L20 的微調。
-->

---

<div class="eyebrow">總整理</div>

# 今天學到的概念鏈

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-4">
  <span class="chip">預測、抽一個、接上去</span><span class="arrow">→</span>
  <span class="chip">嵌入＋位置</span><span class="arrow">→</span>
  <span class="chip">[注意力 ＋ΔE → MLP ＋ΔE] × 24</span><span class="arrow">→</span>
  <span class="chip">每個 token 一個分數</span><span class="arrow">→</span>
  <span class="chip">cross-entropy＝最大概似</span><span class="arrow">→</span>
  <span class="chip">溫度、top-k、top-p</span><span class="arrow">→</span>
  <span class="chip">KV cache</span>
</div>

<div class="takeaway mt-6">GPT ＝ 嵌入 ＋ 很多個「交流一次、自己問問題一次」的區塊 ＋ 每個 token 一個分數；寫字時每次抽一個。</div>

<!--
★ 總整理（2 分）：請學員不看投影片，畫出第 7 頁的地圖，並說出注意力和 MLP 差在哪（誰讓向量彼此交流）。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 1／2（iPAS 題型）：點選答案

<Mcq id="quiz1.q1" :n="1" :answer="2"
  :options="['遮罩讓模型變聰明', '訓練資料比較少', '每個位置都看得到自己的答案（下一個字），只學會抄', 'loss 算錯了']"
  :why="['遮罩不會讓模型變聰明，它讓考試公平。', '兩個模型用的是同一份語料。', '', 'loss 沒有算錯；是考試本身不公平。']"
  explain="沒有遮罩時，每個位置都看得到下一個字（就是答案），訓練只學會抄右邊那一格，loss 很低；真正寫字時右邊沒有字可以抄。">
拿掉遮罩訓練的迷你 GPT，loss 比有遮罩的還低，寫出來的字卻更差。原因是？
</Mcq>

<Mcq id="quiz1.q2" :n="2" :answer="0"
  :options="['T＝0.5 照抄率高，比較保守；T＝2.0 照抄率低，常寫出亂碼', 'T＝0.5 比較有創意', '溫度只影響速度', '兩個溫度寫出來一樣']"
  :why="['', '相反：溫度低，機率更集中在第一名，比較保守。', '溫度改的是機率的形狀，不是速度。', '溫度改了機率，抽出來的字就不同（第 25 頁）。']"
  explain="溫度把同一排 logits 變尖（T 小）或變平（T 大）：T 小只敢寫最常見的字，照抄率高；T 大什麼字都可能被抽到。">
同一個迷你 GPT，溫度 T＝0.5 和 T＝2.0 的差別，哪一個說法正確？
</Mcq>

<FillClear group="quiz1" corner />

<!--
★ 檢核 1／2（2 分）：學員自己點；點錯會出現該選項錯在哪，可再點一次。答案：1 C、2 A。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 2／2（iPAS 題型）：點選答案

<Mcq id="quiz2.q3" :n="3" :answer="1"
  :options="['MLP 讓向量彼此交流，注意力每個向量各做各的', '注意力讓向量彼此交流，MLP 每個向量各做各的', '兩個都讓向量彼此交流', '兩個都不加回原本的向量']"
  :why="['方向反了。', '', 'MLP 裡每個位置各自做，向量之間不交流。', '兩個都加回去：E′ ＝ E ＋ ΔE（殘差）。']"
  explain="注意力把別的字的資訊帶過來；MLP 對每個位置各自「問問題、加方向」。兩個都算出一支 ΔE，加回原本的向量。">
一個 Transformer 區塊裡，注意力和 MLP 的差別是？
</Mcq>

<Mcq id="quiz2.q4" :n="4" :answer="3"
  :options="['因為 GPU 比較快', '因為新的字會改變舊字的 K、V', '因為 KV cache 不佔記憶體', '因為有遮罩，舊的字看不到新的字，它們的 K、V 不會變']"
  :why="['GPU 讓每一步變快，但 KV cache 是「少算」，CPU 上一樣有效。', '相反：有遮罩，新的字改變不了舊字。', 'KV cache 要佔記憶體，context 越長越大。', '']"
  explain="遮罩讓舊的字看不到新的字，所以舊字的 K、V 永遠一樣，可以存起來；每多寫一個字只要算新的那一列。">
為什麼 KV cache 可以把舊字的 K、V 存起來重用？
</Mcq>

<FillClear group="quiz2" corner />

<!--
★ 檢核 2／2（2 分）：答案：3 B、4 D。
全部答案與理由：
1 C：沒有遮罩，每個位置都看得到答案，只學會抄。
2 A：溫度把 logits 變尖或變平。
3 B：注意力讓向量交流；MLP 每個位置各自做。兩個都加回去。
4 D：遮罩讓舊字看不到新字，K、V 不變。
-->

---
hostOnly: true
---

<div class="eyebrow">下一步</div>

# 下一堂 L19：雲端 API 還是自架模型？

<div style="font-size:19px" class="mt-4">

- IT／法務：客服單要交給雲端 API，還是自己架一個開放模型？成本、個資法、延遲
- 今天的 `generate()` 旋鈕和建議設定直接帶過去
- 新東西：量化（每個權重用更少的位元）、JSON 輸出

</div>

<!--
★ 下一步（1 分）：預告。今天的建議設定明天會用到。
-->

---

<div class="eyebrow">附錄 · 只認名字</div>

# GQA：KV cache 太大時，幾個頭共用 K、V

<div class="grid grid-cols-2 gap-6 mt-4" style="font-size:19px">
<div class="node"><strong>KV cache 的大小</strong><small>每一層、每一個頭、每一個字都要存一組 K、V：層數 × 頭數 × context 長度</small></div>
<div class="node node--secondary"><strong>GQA（分組查詢注意力）</strong><small>好幾個 query 頭共用同一組 K、V：Qwen2.5-0.5B 有 14 個 query 頭，K、V 只有 2 組（A3 讀出），快取小 7 倍</small></div>
</div>

<div class="takeaway mt-4">看到模型卡寫 GQA、MQA：知道是「省 KV cache 的做法」就夠了。</div>

<!--
○ 附錄（0 分）：學員問到才講。MQA＝所有頭共用一組 K、V。
-->

---

<div class="eyebrow">附錄 · 選讀</div>

# RoPE（旋轉位置編碼）：把位置「轉」進 q、k

<div class="grid grid-cols-[1fr_1.1fr] gap-6 mt-3 items-center">
<div>

<svg viewBox="0 0 300 220" style="width:100%" aria-label="2D 平面上同一支 q 箭頭，在第 1、2、3 個位置各轉一個角度；兩個字的位置差，變成兩支箭頭的夾角">
  <defs><marker id="rope-a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#d9a400"/></marker></defs>
  <line x1="20" y1="200" x2="290" y2="200" stroke="#b8b8b8"/><line x1="40" y1="210" x2="40" y2="10" stroke="#b8b8b8"/>
  <g stroke="#d9a400" stroke-width="3"><line x1="40" y1="200" x2="230" y2="170" marker-end="url(#rope-a)"/><line x1="40" y1="200" x2="210" y2="100" marker-end="url(#rope-a)" opacity=".75"/><line x1="40" y1="200" x2="150" y2="40" marker-end="url(#rope-a)" opacity=".5"/></g>
  <g style="font-size:15px" fill="var(--text)"><text x="236" y="172">位置 1</text><text x="214" y="98">位置 2</text><text x="156" y="38">位置 3</text></g>
</svg>

</div>
<div style="font-size:18px">

- 不是加一條條紋，而是把 q、k 依位置**轉一個角度**
- 兩個字的內積只和「**相差幾個位置**」有關
- Qwen、Llama 都用它；公式不推

</div>
</div>

<!--
△ 附錄（0 分）：學員問「Qwen 用的位置編碼和迷你 GPT 一樣嗎」時再講。迷你 GPT 用正弦（和 L11 同一個公式），Qwen 用 RoPE。
-->

---

<div class="eyebrow">附錄 · 只認名字</div>

# 一個神經元 ≠ 一個事實（superposition）

<div class="mt-4" style="font-size:19px">

- 第 9 頁的「是行動電源嗎？」是**示意**：真實模型裡，一個事實通常分散在很多個神經元
- 在很高維的空間裡，可以塞進比維度多很多的「幾乎垂直」的方向：叫 **superposition**（疊加）
- 研究者用 sparse autoencoder 等工具把它們拆開來看；這是還在研究中的題目

</div>

<div class="takeaway mt-4">MLP「問問題、加方向」的講法是對的原理，但真實的神經元很少這麼乾淨。</div>

<div class="src">3Blue1Brown, How might LLMs store facts（DL 第 7 章，S16）</div>

<!--
△ 附錄（0 分）：3Blue1Brown 第 7 章 17:04 起的內容，只認名字。
-->

---

<div class="eyebrow">附錄 · 選修格</div>

# 自己訓練迷你 GPT（選修）

```python
for step in range(STEPS + 1):
    x, y = get_batch("train")          # 64 句，每句 64 道題
    _, loss = my_model(x, y)           # cross-entropy
    opt.zero_grad(set_to_none=True)
    loss.backward()
    opt.step()
```

<CellRef id="D1" kind="run">○ 選修：從頭訓練一個新的 <code>my_model</code>（CPU 300 步約 2 分鐘；T4 可以改成 2000 步）</CellRef>

<div class="muted mt-2" style="font-size:17px">講師的權重就是這樣來的（完整版：<code>materials/src/train_checkpoints.py</code>，本機 CPU 2000 步 767 秒）。迴圈就是 L03a 的五行。</div>

<!--
○ 選修（0 分）：有興趣、有時間的學員自己跑。不會動到上課用的 model。
-->
