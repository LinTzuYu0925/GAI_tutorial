---
theme: default
title: 指定生成第 k 類
info: |
  生成式AI原理 · L13
  行銷組要「給類別名稱就出圖」：找到有引導的類別條件擴散模型（DiT-XL/2）、選對權重、調 guidance_scale，再打開它，自己寫取樣迴圈裡的 CFG 那一行。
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
exportFilename: 13-conditional-diffusion-cfg
layout: center
class: cover
---

<div class="eyebrow">生成式AI原理 · L13</div>

# 指定生成第 k 類

<p class="subtitle">找到「聽得懂類別」的擴散模型，選對權重；再打開它，自己寫 CFG 那一行</p>

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-8">
  <span class="chip">取對名字</span><span class="arrow">→</span>
  <span class="chip">找到模型、選權重</span><span class="arrow">→</span>
  <span class="chip">指定類別生成</span><span class="arrow">→</span>
  <span class="chip">調 w</span><span class="arrow">→</span>
  <span class="chip">打開：CFG 那一行</span>
</div>

<!--
★ 開場（2 分）：L11 的 DDPM 畫哪一種是隨機的。今天找一個「聽得懂類別」的現成模型，學會用它；最後在 L11 C5 的迴圈裡多寫一行，就是學習評量（b）「實作條件生成」。
-->

---

<div class="eyebrow">00 · Frame（定義問題）</div>

# 行銷組：給一個類別名稱，就生成那一類的示意圖

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L13】部門：行銷組<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>新品企劃要示意圖：說「背包」就出背包、說「茶壺」就出茶壺</dd>
    <dt>現況痛點</dt><dd>L11 的擴散模型畫哪一類是隨機的，要一張一張挑</dd>
    <dt>成功指標（KPI）</dt><dd>四個類別（背包、咖啡杯、跑鞋、茶壺）各 4 張，一眼看得出是指定的類別；同一類不要每張都一樣</dd>
    <dt>可用資料</dt><dd>不需要資料：用網路上現成的模型與權重</dd>
    <dt>限制與法規</dt><dd>Colab T4；只做內部示意圖，要標示「AI 生成」；先查授權</dd>
    <dt>為何現有工具不夠</dt><dd>L11 的 DDPM 沒有「類別」這個輸入</dd>
  </dl>
</div>

<!--
★ 需求單（3 分）：四個類別剛好都在 ImageNet 的 1000 類裡（第 9 頁會查編號）。今天不用另外的分類器檢查：用眼睛看網格就夠，因為需求是示意圖。
-->

---

<div class="eyebrow">學習目標</div>

# 今天結束時，你能夠……

1. **找到**類別條件的擴散模型，說出為什麼選 DiT-XL/2、為什麼選 256 的權重
2. **照模型卡使用**：用類別名稱查編號、生成；知道它只認得 1000 個類別
3. **調整** guidance_scale（w），說出「像不像」和「彼此多不一樣」的取捨
4. **不靠 AI 口頭解釋** CFG 那一行：ε ＝ ε_uncond ＋ w ·（ε_cond − ε_uncond）
5. **遷移**：為一張沒看過的「指定生成」需求單填解決方案卡

<div class="takeaway mt-4">學習評量（b）「實作條件生成」：今天的筆記本（C2 自己寫的 CFG 那一行）＋第 4 點的口頭說明。</div>

<!--
★ 目標（1 分）。不教：從頭訓練條件模型（第 33 頁選修）、classifier guidance 的實作（第 17 頁只看圖）、Bayes 推導（附錄）、Transformer 內部（L17）、文字當條件（下一堂 L14）。
-->

---

<div class="eyebrow">00 · Frame · 回到 L01</div>

# 條件 p(x｜y)：L01 的那張圖，今天真的用起來

<div class="grid grid-cols-[1fr_1.1fr] gap-6 mt-2 items-center">
<div>

<svg viewBox="0 0 380 230" style="width:100%" aria-label="兩個橢圓：左邊標 y 等於跑鞋、右邊標 y 等於茶壺；同一個模型換條件，抽樣範圍就換了">
  <ellipse cx="115" cy="110" rx="85" ry="60" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="2"/>
  <ellipse cx="270" cy="110" rx="85" ry="60" fill="var(--surface)" stroke="var(--warm-accent)" stroke-width="2" stroke-dasharray="6 4"/>
  <text x="70" y="116" style="font-size:18px" fill="var(--primary)">y＝跑鞋</text>
  <text x="230" y="116" style="font-size:18px" fill="var(--warm-accent)">y＝茶壺</text>
  <text x="40" y="210" style="font-size:17px" fill="var(--muted-text)">同一個模型，換 y，抽樣範圍就換了</text>
</svg>

</div>
<div style="font-size:19px">

- **L11**：p(x)：從雜訊抽出「任何一張」圖
- **今天**：p(x｜y)：先指定 y，再抽 x
- 讀作：「在條件 y 之下，x 出現的機率」（L01 學過）
- 今天的 y 最簡單：**一個類別編號**；明天 L14 換成一段文字

</div>
</div>

<div class="takeaway mt-3">條件生成＝把 y 也交給去噪網路：它要學「在 y 之下，雜訊長什麼樣」。</div>

<!--
★ Frame（3 分）：指著兩個橢圓：同一個模型，換條件 y，就從不同的範圍抽樣。L01 只是概念；今天先找一個已經會這件事的模型。
-->

---

<div class="eyebrow">01 · Find（找工具）· 問 AI</div>

# 先問 AI：它知道業界叫什麼、有哪些模型

<div class="grid grid-cols-[1.1fr_1fr] gap-6 mt-2" style="font-size:18px">
<div>

- 「給一個類別，生成那一類的圖」＝ <strong>class-conditional image generation</strong>（類別條件影像生成）
- 這類模型在 Hugging Face 上<b>沒有任務標籤</b>：L11 那樣用 Tasks 篩選，這次篩不到
- 搜「指定生成 AI」也找不到。比較快的做法：<b>把需求講給 ChatGPT（或任何聊天 AI）聽</b>，請它推薦

</div>
<div>

<PromptBox>我想要做 class-conditional image generation（給一個類別名稱，生成那一類的圖）。在 Hugging Face 上你會推薦哪些模型？每個請列出：Hub 上的模型 ID、輸出圖的大小、用什麼資料集訓練、能不能用 diffusers 載入、授權。</PromptBox>

</div>
</div>

<div class="takeaway mt-3">AI 幫你把需求翻成業界的名字，並列出候選；但它列的東西要到 Hub 上核對：下一頁是講師核對的結果。</div>

<div class="src">Hub API 查 <code>facebook/DiT-XL-2-256</code>：<code>pipeline_tag</code> 是空的（講師 2026-12-06 查詢）</div>

<!--
★ 問 AI（3 分）：和 L11 第 6 頁對照：L11 的 unconditional image generation 是 Hub 的任務標籤，篩一下就有。今天的模型沒有標籤，很多作者沒有填。這時候先問聊天 AI 最快：它知道術語，也知道有哪些論文和模型。提示詞裡要求它列出「模型 ID、大小、資料集、diffusers、授權」，回答才好核對。講師 2026-12-07 用 ChatGPT 問過類似的問題，它推薦 DiT-XL/2、DiffiT、Consistency Models、PixelDiT（下一頁對答案）。
-->

---

<div class="eyebrow">01 · Find · 篩選</div>

# 核對 AI 的推薦：四個候選，只有一個合用

<table class="mt-1" style="font-size:15px">
<thead><tr><th style="width:26%">AI 推薦（Hub ID）</th><th>Hub 上看到的</th><th>diffusers</th><th>授權</th><th style="width:22%">合不合用</th></tr></thead>
<tbody>
<tr><td><strong>facebook/DiT-XL-2-256</strong>（-512）</td><td>ImageNet 1000 類 → 256 × 256；內建 CFG</td><td>有</td><td>CC BY-NC 4.0</td><td><strong>合用</strong></td></tr>
<tr><td>nvidia/DiffiT</td><td>只有兩個權重檔，沒有設定檔</td><td>沒有：要 clone 作者的程式</td><td>NVIDIA 自訂</td><td>能用，但麻煩</td></tr>
<tr><td>openai/diffusers-cd_imagenet64_l2（Consistency Models）</td><td>ImageNet 類別 → <b>64 × 64</b>；1 步就出圖</td><td>有</td><td>MIT</td><td>圖太小，示意圖不夠用</td></tr>
<tr><td>nvidia/PixelDiT-1300M-1024px</td><td>Hub 上的權重是 <b>text-to-image</b>（吃文字）</td><td>沒有</td><td>NVIDIA 自訂</td><td>不是類別條件</td></tr>
</tbody>
</table>

<div class="grid grid-cols-2 gap-5 mt-3" style="font-size:17px">
<div class="node node--primary"><strong>選 DiT-XL/2</strong><small>類別剛好涵蓋需求單的四類；CFG 內建；diffusers 直接用；T4 跑得動（下一頁）</small></div>
<div class="node node--warm"><strong>授權先看</strong><small>NC＝非商業。本課非營利，課堂上可以用；公司產品不能用（第 26 頁）</small></div>
</div>

<div class="src">Hub API 查四個 ID 的檔案、函式庫與授權（講師 2026-12-07 查詢）；推薦清單：講師 2026-12-07 問 ChatGPT；Peebles &amp; Xie, DiT, ICCV 2023（S1）</div>

<!--
★ 篩選（4 分）：和學員的表對答案。四個都「存在」，但只有 DiT 同時符合：吃類別、圖夠大、diffusers 一行載入。PixelDiT 是好例子：論文有類別條件的版本，但 Hub 上放的是文字生圖的權重，AI 沒分清楚。Consistency Models 很快（1 步），但只有 64 × 64。DiffiT 要讀作者的 repo 自己寫載入程式。學員的 AI 如果推薦了別的（例如 openai/guided-diffusion），用同一張檢核表判斷。
-->

---

<div class="eyebrow">01 · Find · 選權重</div>

# 同一個模型，選哪一個權重？256 還是 512

<table class="mt-1" style="font-size:17px">
<thead><tr><th>權重（Hub ID）</th><th>出圖大小</th><th>下載</th><th>T4：1 張 × 25 步</th><th>VRAM</th></tr></thead>
<tbody>
<tr><td><strong>facebook/DiT-XL-2-256</strong></td><td>256 × 256</td><td>3.33 GB</td><td><strong>1.5 秒</strong></td><td>16 張 3.86 GB</td></tr>
<tr><td>facebook/DiT-XL-2-512</td><td>512 × 512</td><td>3.33 GB</td><td>4.3 秒</td><td>1 張 2.19 GB</td></tr>
</tbody>
</table>

<div class="grid grid-cols-2 gap-5 mt-3" style="font-size:17px">
<div class="node node--primary"><strong>選 256</strong><small>兩個都放得進 T4、下載一樣大；差在速度：512 的小圖塊是 256 的 4 倍，每張慢約 3 倍。示意圖用 256 就夠，一次能出 16 張</small></div>
<div class="node"><strong>為什麼一樣大？</strong><small>同一個網路（7.5 億個參數），只是訓練時的圖大小不同；圖越大，每一步要處理的小圖塊越多，就越慢</small></div>
</div>

<div class="takeaway mt-2">和 L11 一樣：權重越大不一定越好；看需求要多大的圖、要幾張、多快。</div>

<div class="src">Hub API（檔案大小）；T4：1 張 × 25 步是講師可行性實跑（DPM-Solver），16 張的 VRAM 是整本實跑 A2（2026-12-06，research/lab-runs.md）</div>

<!--
★ 選權重（3 分）：常見誤解：512 一定放不進 T4。實測 1 張只用 2.19 GB；不選它的理由是速度，不是記憶體。4 倍：256 的圖在 VAE 壓過後是 32 × 32，切成 2 × 2 的小塊有 256 塊；512 是 64 × 64，有 1024 塊。
-->

---

<div class="eyebrow">01 · Find · 問用法</div>

# 模型卡只有摘要：先問 AI，問對問題

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,1.3fr) minmax(0,1fr)">
<div>

<PromptBox>我要在 Colab（T4）用 Hugging Face 的 facebook/DiT-XL-2-256 生成指定類別的圖。請回答：<br>
1. 要用 diffusers 的哪一個 pipeline？要 import 什麼？<br>
2. 怎麼從 Hugging Face 下載、放到 GPU？精度要設什麼才省記憶體？<br>
3. 要怎麼呼叫模型，產生特定類別的圖案？<br>
請附上 diffusers 文件的出處。</PromptBox>

</div>
<div class="flex flex-col gap-2" style="font-size:15px">
<div class="node node--primary"><strong>答得出這三題，就能呼叫模型</strong><small>1–2 題 → 載入（下一頁 A1）<br>第 3 題 → 生成指定類別（下一頁 A2）</small></div>
<div class="node node--warm"><strong>核對</strong><small>和 diffusers 文件 <code>DiTPipeline.__call__</code> 的 Example 比；AI 和文件都可能錯，以程式為準</small></div>
</div>
</div>

<div class="takeaway mt-2">換到任何一個 Hub 模型都先問：用哪個 pipeline、怎麼載入、怎麼呼叫出我要的結果。把答案記下來，下一頁要填。</div>

<CellRef id="S1" kind="run">打開 <code>lab13-cfg.ipynb</code>（執行階段 <strong>T4 GPU</strong>）；確認印出 <code>GPU: Tesla T4</code></CellRef>

<div class="src">Hub：facebook/DiT-XL-2-256 的 README 只有摘要（講師 2026-12-07 查詢）；diffusers <code>pipeline_dit.py</code> 的 Example（S2）</div>

<!--
★ 問用法（4 分）：facebook/DiT-XL-2-256 的模型卡只有論文摘要和授權，學員自己看不出怎麼用，甚至不知道類別要交給 pipe。不要叫學員去翻檔案：先把這三個問題丟給 AI。換到任何一個 Hub 模型都能用（L14 以後再用一次）。
參考答案（用來核對學員 AI 的回答）：
1. DiTPipeline（from diffusers import DiTPipeline）。
2. DiTPipeline.from_pretrained("facebook/DiT-XL-2-256", torch_dtype=torch.float16).to("cuda")。
3. 先用 pipe.get_label_ids(["teapot", ...]) 把「名稱清單」換成 ImageNet 編號，再呼叫 pipe(class_labels=ids, ...)，圖在 .images。
現場示範：講師接著問 AI「怎麼查有哪一些 classes？」→ pipe.labels（第 10 頁 A3 會用到）。旋鈕（guidance_scale、步數）之後第 11、12 頁再教。
文件在 diffusers DiT 頁：上面也只有摘要，往下捲到 DiTPipeline 的 __call__，底下有 Example。文件字串寫「預設 250 步」，但函式的預設值是 50（講師可行性實跑確認）：AI 和文件都可能錯，以程式為準。
載入時會看到的警告都不用處理：沒有 safetensors、改用 .bin；torch_dtype 之後會改名（FutureWarning）；HF_TOKEN 提示；id2label 型別提示。
學員跟做：S1 約 1 分（pip install diffusers）。
-->

---

<div class="eyebrow">02 · Try（先用現成的）</div>

# 第一次生成：先載入，再指定四個類別

<CellRef id="A1" kind="todo" prompt>在 A1 格，import <PromptBlank id="try.a1-pipe" hint="pipeline 名稱" /> pipeline。用這個 pipeline 從 Hugging Face 下載 <PromptBlank id="try.a1-model" hint="模型變數" /> 模型，精度設成 <PromptBlank id="try.a1-dtype" hint="精度" />（S1 存在 dtype），再搬到 <PromptBlank id="try.a1-gpu" hint="?" />PU 上（S1 的 device），存成 pipe。<br>
規則：只改 A1 的兩個 TODO；不要加別的 import；每行上面加一行中文註解。</CellRef>

<CellRef id="A2" kind="todo" prompt>在 A2 格，先用 pipe 的 <PromptBlank id="try.a2-method" hint="方法名稱" /> 把 CLASSES 換成類別編號，存成 ids。再把 labels交給 pipe 的 <PromptBlank id="try.a2-arg" hint="參數名稱" /> 生成，步數 STEPS，用 SEED 固定圖片生成的隨機性，輸出成 numpy 陣列，把生成的圖片存成 imgs。<br>
規則：只改 A2 的兩個 TODO；不要加 import；每行上面加一行中文註解。</CellRef>

<div class="grid gap-5 mt-2 items-center" style="grid-template-columns:minmax(0,0.45fr) minmax(0,1.55fr)">
<div>

<img class="photo" src="/lab13-run-four_classes.png" alt="4 × 4 網格：背包、咖啡杯、跑鞋、茶壺各 4 張，每一列都是指定的商品，顏色和角度各不同" style="width:100%;max-height:120px;object-fit:contain">

</div>
<div>

<div class="shot-cap">A2 的輸出（T4 實跑，seed 0）：編號 [414, 504, 770, 849]。先猜：16 張要幾秒？</div>

<div class="expect">實跑（T4，2026-12-06）：下載＋載入 47.6 秒、VRAM 1.7 GB；16 張 × 50 步 <strong>27.9 秒</strong>、VRAM 3.86 GB</div>

</div>
</div>

<!--
★ Try（7 分）：空格用第 8 頁 AI 的回答來填，填完再按複製（空格沒填會複製成「（空白）」）。
答案：A1：DiTPipeline、MODEL_ID、float16、G（GPU）。A2：get_label_ids、class_labels。
下載 3.3 GB，全班一起下載可能比較慢：等的時候講第 8 頁的核對。
問學員：16 張裡有畫錯類別的嗎？有長得一樣的嗎？
注意看：有些圖上有假的文字、浮水印（ImageNet 是網路照片）：第 26 頁風險會再談。
學員跟做：A1 約 2 分（下載）、A2 寫 2 分、跑約 30 秒。
-->

---

<div class="eyebrow">02 · Try · 限制</div>

# 模型的限制：清單外的名稱，它不認得

```python
pipe.get_label_ids(["our brand sneaker"])  # ValueError: our brand sneaker does not exist.
pipe.get_label_ids("running shoe")         # ValueError: r does not exist.（字串被拆成字母）
```

<div class="grid grid-cols-2 gap-5 mt-2" style="font-size:17px">
<div class="node node--warm"><strong>只認得 1000 個類別</strong><small>名稱要完全一樣：<code>running shoes</code>、<code>Running shoe</code> 都不行；同一類常有好幾個名稱（<code>knapsack</code>＝<code>backpack</code>）</small></div>
<div class="node node--warm"><strong>一定要給「清單」</strong><small>給一個字串會被拆成字母。錯誤訊息只說「不存在」，不告訴你正確的名稱：自己查 <code>pipe.labels</code>（A3 印出含 shoe、mug 的）</small></div>
</div>

<div class="takeaway mt-2">要生成清單外的東西（我們自己的商品）→ 換一種條件：文字（L14）；還不像 → 微調（L15 的 LoRA）。</div>

<CellRef id="A3" kind="run">輸入清單外的名稱，只印錯誤訊息的第一行；列出含 shoe、mug 的名稱</CellRef>

<div class="expect">實跑（Colab T4，2026-12-06，materials/outputs/A3）：<code>ValueError: our brand sneaker does not exist. Please make sure to select one of the following labels:</code>；名稱共 1842 個</div>

<!--
★ 限制（3 分）：這一頁是遷移練習的伏筆：需求單要「我們自己的商品」時，類別條件模型就不夠了。
傳字串會被拆成字母，是 diffusers 的程式寫法（list("abc") 變成 ['a','b','c']）。
diffusers 其實把整個名稱字典接在錯誤訊息的換行後面；A3 只印第一行，所以學員看不到。要找名稱，直接查 pipe.labels 比較好讀。
學員跟做：A3 幾秒。
-->

---

<div class="eyebrow">03 · Adapt（調旋鈕）· guidance_scale</div>

# 調 w：越大越像，但同一類越單調

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,0.8fr) minmax(0,1.2fr)">
<div>

<img class="photo" src="/lab13-run-w_grid.png" alt="4 列跑鞋，每列 4 張，由上到下 w 等於 1、2、4、8。w 等於 1 有一團變形的鞋、穿鞋的腳、雜亂房間裡的一雙；w 等於 4 和 8 都是乾淨的側面跑鞋，8 的顏色更飽和" style="width:100%;max-height:180px;object-fit:contain">
<div class="shot-cap">B1（T4 實跑）：由上到下 w＝1、2、4、8</div>

</div>
<div>

<table class="tight" style="font-size:15px">
<thead><tr><th style="width:10%">w</th><th>看到什麼（4 張跑鞋）</th><th style="width:14%">秒數</th></tr></thead>
<tbody>
<tr><td>1</td><td>一團變形的鞋、穿鞋的腳、雜亂房間裡的一雙：常失敗</td><td>3.8</td></tr>
<tr><td>2</td><td>兩張變乾淨；腳和房間還在</td><td>7.5</td></tr>
<tr><td>4</td><td>四張都是乾淨的側面跑鞋，背景顏色各自保留</td><td>7.8</td></tr>
<tr><td>8</td><td>構圖和 4 一樣，顏色更飽和、彼此更像</td><td>7.9</td></tr>
</tbody>
</table>

</div>
</div>

<CellRef id="B1" kind="todo" prompt>在 B1 格的 TODO 寫「同一個種子，只改 w」。一步一行，存成冒號前的變數名稱。<br>
1. out：用 pipe 生成 shoe，guidance_scale 設成 w、步數 STEPS；每一圈都用 SEED 固定圖片生成的隨機性；輸出成 numpy 陣列，存生成的圖片<br>
規則：只改 B1 的 TODO；不要加 import；上面加一行中文註解，寫為什麼每次都給同一個種子。</CellRef>

<!--
★ 調 w（6 分）：先讓學員猜 w＝1 和 w＝8 差在哪，再跑。同一個種子＝同一個起點雜訊，所以差異只來自 w。
w＝1 只要一半時間：diffusers 在 w ≤ 1 時不算「沒有類別」那一次（第 19 頁會懂為什麼）。
沒有最好的 w：要像 → 大一點；要多樣 → 小一點。預設 4 是 DiT 作者的選擇。
學員跟做：B1 寫 2 分、跑約 30 秒。
-->

---

<div class="eyebrow">03 · Adapt · 其他旋鈕</div>

# 調步數與排程器：快一點，畫的還是同一批

```python
from diffusers import DPMSolverMultistepScheduler
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
imgs = pipe(class_labels=labels, num_inference_steps=25, ...).images
```

<div class="grid gap-6 mt-2" style="grid-template-columns:minmax(0,1.1fr) minmax(0,1fr)">
<div>

<img class="photo" src="/lab13-run-steps.png" alt="兩排背包各 4 張：上排 DDIM 50 步、下排 DPM-Solver 25 步，構圖和顏色相同，只有細節不同" style="width:100%;max-height:170px;object-fit:contain">
<div class="shot-cap">B2 的輸出（T4 實跑）：上 DDIM 50 步、下 DPM-Solver 25 步</div>

</div>
<div style="font-size:18px">

- L11 學過：網路不變，換排程器就能少走幾步
- DiT 預設 DDIM 50 步；文件的範例用 DPM-Solver 25 步
- **種子**：同一個種子＝同一張；換種子＝換一張，也能重現

</div>
</div>

<CellRef id="B2" kind="run">換 DPM-Solver 走 25 步，和 DDIM 50 步比時間與畫面；最後換回 DDIM（C2 要用）</CellRef>

<div class="expect">實跑（Colab T4，2026-12-06，materials/outputs/B2）：<code>DPM-Solver 25 步：16 張 15.5 秒（DDIM 50 步：27.9 秒）</code></div>

<!--
★ 步數（4 分）：回想 L11 A2：換排程器不用重訓。這裡快了將近一倍，畫面幾乎一樣。B2 最後一定要換回 DDIM：C2 要和預設的 pipeline 對答案。
學員跟做：B2 約 30 秒。
-->

---

<div class="eyebrow">04 · Open（打開黑盒子）· 組成</div>

# 打開 pipeline：L11 的那一步，換成 transformer

<div class="grid gap-5 mt-1 items-center" style="grid-template-columns:minmax(0,1.25fr) minmax(0,1fr)">
<div>

<DenoiseStep scheduler />

</div>
<div style="font-size:15px">

- **transformer**＝Noise Predicter（7.5 億個參數）：L11 用 U-Net，這裡換成 Transformer；做的事一樣：猜雜訊。內部 L17 再講
- 多吃一個**類別 y**（第 16 頁）
- **scheduler**：預設 DDIM，c₃＝0，不加新的 z（L11 第 20 頁）
- 多一塊 **vae**：下一頁

<div class="muted" style="font-size:13px">圖是 L11 的（示意）：DiT 其實在壓過的小圖上做</div>

</div>
</div>

<CellRef id="C1" kind="run"><code>print(pipe)</code>；找出類別嵌入的查表和它的大小；印出輸入、輸出通道</CellRef>

<div class="expect">實跑（Colab T4，2026-12-06，materials/outputs/C1）：<code>類別嵌入： transformer_blocks.0.norm1.emb.class_embedder.embedding_table (1001, 1152)</code>（到 27 共 28 行）；輸入 4 通道、輸出 8 通道（後 4 個是變異數，今天不用）</div>

<!--
★ 組成（4 分）：指著圖：和 L11 第 12 頁是同一張，只把 U-Net 換成 transformer、多吃類別 y。學員在 print(pipe) 看到的是 DiTTransformer2DModel、AutoencoderKL、DDIMScheduler。
DDIM 的那一步不加新的 z（L11 第 20 頁「草稿＋跳站」），所以右邊的 z 畫成淡的。
類別從哪裡進去？transformer 的每一個區塊都有一張類別查表（28 張，各 1001 × 1152）；多出來的第 1001 列是什麼，第 18 頁回答。
輸出 8 通道：DiT 另外學了「每一步該灑多少雜訊」（變異數），diffusers 的 DDIM 用不到，只取前 4 個。
學員跟做：C1 幾秒。
-->

---

<div class="eyebrow">04 · Open · 潛在空間（回顧 L07）</div>

# 加噪、去噪，都在 VAE 壓過的小圖上做

<svg viewBox="0 0 760 300" style="width:100%;max-height:285px" role="img" aria-label="中間淡藍色區域是潛在空間 4 乘 32 乘 32。上排訓練：照片經 VAE 編碼成 z0，加雜訊得到 z_t，transformer 猜雜訊。下排生成：純雜訊 z_T 經 transformer 和 scheduler 走 50 步得到 z0，VAE 解碼成 256 乘 256 的跑鞋圖">
  <defs><marker id="lt-a" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--muted-text)"/></marker></defs>
  <rect x="184" y="4" width="412" height="292" rx="12" fill="var(--soft-blue)" opacity="0.7"/>
  <text x="390" y="24" text-anchor="middle" style="font-size:15px;font-weight:700" fill="var(--primary)">潛在空間：4 × 32 × 32（4,096 個數字）</text>
  <text x="12" y="24" style="font-size:14px;font-weight:700" fill="var(--muted-text)">訓練（DiT 作者做的）</text>
  <text x="604" y="24" style="font-size:14px" fill="var(--muted-text)">像素：256 × 256 × 3</text>
  <text x="12" y="172" style="font-size:14px;font-weight:700" fill="var(--muted-text)">生成（我們跑的）</text>
  <image href="/taipei-street.jpg" x="12" y="38" width="100" height="90" preserveAspectRatio="xMidYMid slice"/>
  <text x="62" y="146" text-anchor="middle" style="font-size:13px">照片</text>
  <polygon points="122,46 172,62 172,112 122,128" fill="var(--soft-teal)" stroke="var(--secondary)" stroke-width="2"/>
  <text x="147" y="92" text-anchor="middle" style="font-size:13px;font-weight:700" fill="var(--secondary)">編碼</text>
  <line x1="174" y1="85" x2="196" y2="85" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#lt-a)"/>
  <image href="/lab07-sd-latent-channels.png" x="200" y="40" width="88" height="88"/>
  <text x="244" y="146" text-anchor="middle" style="font-size:13px">z₀</text>
  <line x1="292" y1="85" x2="320" y2="85" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#lt-a)"/>
  <circle cx="340" cy="85" r="16" fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-width="2"/>
  <text x="340" y="92" text-anchor="middle" style="font-size:20px;font-weight:700" fill="var(--warm-accent)">＋</text>
  <text x="340" y="56" text-anchor="middle" style="font-size:13px" fill="var(--warm-accent)">雜訊 ε</text>
  <line x1="358" y1="85" x2="386" y2="85" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#lt-a)"/>
  <image href="/lab07-sd-latent-channels.png" x="390" y="40" width="88" height="88"/>
  <image href="/noise-gray-eps.png" x="390" y="40" width="88" height="88" opacity="0.6" style="image-rendering:pixelated"/>
  <text x="434" y="146" text-anchor="middle" style="font-size:13px">z_t</text>
  <line x1="480" y1="85" x2="500" y2="85" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#lt-a)"/>
  <rect x="503" y="56" width="88" height="58" rx="9" fill="#fff" stroke="var(--primary)" stroke-width="2"/>
  <text x="547" y="80" text-anchor="middle" style="font-size:13px;font-weight:700">transformer</text>
  <text x="547" y="101" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">猜 ε（MSE）</text>
  <image href="/noise-gray-eps.png" x="200" y="186" width="88" height="88" style="image-rendering:pixelated"/>
  <text x="244" y="291" text-anchor="middle" style="font-size:13px">z_T：純雜訊</text>
  <line x1="292" y1="230" x2="384" y2="230" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#lt-a)"/>
  <text x="338" y="214" text-anchor="middle" style="font-size:13px;font-weight:700">transformer</text>
  <text x="338" y="252" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">＋scheduler</text>
  <text x="338" y="268" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">走 50 步</text>
  <image href="/lab07-sd-latent-channels.png" x="390" y="186" width="88" height="88"/>
  <text x="434" y="291" text-anchor="middle" style="font-size:13px">z₀</text>
  <line x1="480" y1="230" x2="604" y2="230" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#lt-a)"/>
  <polygon points="608,206 658,190 658,270 608,254" fill="var(--soft-teal)" stroke="var(--secondary)" stroke-width="2"/>
  <text x="633" y="235" text-anchor="middle" style="font-size:13px;font-weight:700" fill="var(--secondary)">解碼</text>
  <line x1="660" y1="230" x2="668" y2="230" stroke="var(--muted-text)" stroke-width="2"/>
  <image href="/lab13-run-shoe1.png" x="670" y="190" width="84" height="84"/>
  <text x="712" y="291" text-anchor="middle" style="font-size:13px">256 × 256 的圖</text>
</svg>

<div class="shot-cap">街景和 4 個通道是 L07 的實跑（示意：DiT 的小圖是 32 × 32）；跑鞋是 A2 的輸出</div>

<div class="grid grid-cols-2 gap-4 mt-1" style="font-size:15px">
<div class="node"><strong>為什麼要壓</strong><small>一張 256 × 256 × 3 的圖有 196,608 個數字；壓成 4 × 32 × 32 只剩 4,096 個（1/48）：每一步都快很多</small></div>
<div class="node node--secondary"><strong>程式裡看得到</strong><small>C2：起點 <code>torch.randn(B, 4, 32, 32)</code>；50 步都在小圖上；最後 <code>vae.decode(...)</code> 只做一次</small></div>
</div>

<!--
★ 潛在空間（3 分）：回想 L07：Stable Diffusion 的 VAE 把照片壓 48 倍，還原後大部分看起來一樣。DiT 用的就是同一種 VAE（stabilityai/sd-vae-ft-ema）。
上排是 DiT 作者訓練時做的：每張 ImageNet 照片先用編碼器壓成 z₀，往前加噪、讓 transformer 猜雜訊，全部在潛在空間（和 L11 第 14 頁一樣，只是換成小圖）。
下排是我們今天跑的：從潛在空間的純雜訊出發，走 50 步，最後才用解碼器變回 256 × 256。生成時用不到編碼器。
圖中的 4 個通道是 L07 的 512 × 512 街景壓成的 64 × 64；DiT 的 256 × 256 會壓成 32 × 32。明天的 Stable Diffusion（L14）也是這個架構，只是條件換成文字。
-->

---

<div class="eyebrow">04 · Open · 回顧 L11</div>

# 回顧 L11 時間嵌入：去噪網路的「說明書」路線

<div class="grid gap-6 mt-2" style="grid-template-columns:minmax(0,1.15fr) minmax(0,1fr)">
<div>

<img class="photo" src="/lab11-run-time_embedding.png" alt="L11 的時間嵌入熱圖：橫軸 t 從 0 到 999，縱軸 64 個維度；每一半的上方幾維紅藍快速交替，下方幾維幾乎不變" style="width:100%;max-height:190px;object-fit:contain">
<div class="shot-cap">L11 lab：每一直行＝一個 t 的向量</div>

```python
h = h + self.e(e)[:, :, None, None]
```

</div>
<div style="font-size:18px">

- t＝50 只擦一點、t＝900 幾乎重畫：網路要**知道 t**
- t → 不同頻率的 sin、cos → MLP → 一條向量 e
- e 送進**每一個**區塊
- DiT 也一樣，只是向量有 1152 維

</div>
</div>

<div class="takeaway mt-3">網路已經有一條「說明書」的路。類別不用另開一條：把它也變成向量，加在 e 上（下一頁）。</div>

<!--
★ 回顧（2 分）：機制鏈 M11 只放一頁。請學員回想：「為什麼 t 不能直接當一個數字丟進去？」（相近的 t 要得到相近的向量）。
-->

---

<div class="eyebrow">04 · Open · 類別嵌入</div>

# 類別嵌入（class embedding）：編號查表，加到時間向量

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,0.85fr) minmax(0,1.15fr)">
<div class="flex flex-col gap-2" style="font-size:15px">
<div class="node">t（第幾步）→ sin、cos → MLP<small>→ 時間向量（L11 學過）</small></div>
<div class="node node--warm">y＝770 → <b>查表</b>，拿第 770 列<small>→ 類別向量</small></div>
<div class="node node--primary"><strong>e ＝ 時間向量 ＋ 類別向量</strong><small>1152 維，送進每一個區塊：這一步的「說明書」</small></div>
</div>
<div>

<table class="tight emb-table" style="font-size:14px">
<thead><tr><th style="width:13%">編號</th><th style="width:30%">名稱</th><th>這一列：1152 個數字（示意）</th></tr></thead>
<tbody>
<tr><td>0</td><td>tench</td><td style="font-family:var(--font-mono);font-size:13px">0.12　−0.80　0.33　…　0.05</td></tr>
<tr><td>⋮</td><td></td><td></td></tr>
<tr><td>414</td><td>backpack</td><td style="font-family:var(--font-mono);font-size:13px">−0.41　0.27　0.90　…　−0.16</td></tr>
<tr style="background:var(--soft-amber)"><td><b>770</b></td><td><b>running shoe</b></td><td style="font-family:var(--font-mono);font-size:13px"><b>0.08　0.63　−0.22　…　0.71</b></td></tr>
<tr><td>849</td><td>teapot</td><td style="font-family:var(--font-mono);font-size:13px">0.55　−0.09　−0.38　…　0.20</td></tr>
<tr><td>⋮</td><td></td><td></td></tr>
<tr><td>1000</td><td>（沒有類別）</td><td style="font-family:var(--font-mono);font-size:13px">−0.13　0.02　0.47　…　−0.66</td></tr>
</tbody>
</table>

<div class="muted" style="font-size:14px">1001 列 × 1152 個數字 ≈ 115 萬個參數（每個區塊各一張）</div>

</div>
</div>

<div class="grid grid-cols-2 gap-4 mt-2" style="font-size:15px">
<div class="node"><strong>時間：公式算的</strong><small>sin、cos 那一段是固定的公式，不用學；t 是有大小的數字，相近的 t 要得到相近的向量</small></div>
<div class="node node--warm"><strong>類別：表裡的數字是學出來的</strong><small>一開始是亂數；訓練時和其他權重一起被梯度下降調整。類別沒有大小：770 號不比 504 號「大」</small></div>
</div>

<div class="src">Peebles &amp; Xie, 2023（S1）；diffusers <code>DiTTransformer2DModel</code>（S2）；表中的數字是示意，沒有讀真的權重</div>

<!--
★ 類別嵌入（4 分）：embedding（嵌入）讀作「把一個編號換成表裡的一列數字」。nn.Embedding 等於 one-hot 再乘一個矩陣：那個矩陣就是這張表，表裡每一格都是參數。
和時間嵌入對照：t 用 sin、cos 公式（固定的），後面才接可學的 MLP；類別的表從頭到尾都是學出來的。訓練時跑鞋的圖看多了，第 770 列就被推到「讓去噪網路畫出跑鞋」的位置。
表中的數字是示意；真的值可以用 pipe.transformer 的 embedding_table 印出來（C1 找到的那一張）。
多出的第 1001 列（編號 1000）是「沒有類別」：下下一頁 label dropout 會解釋。
-->

---

<div class="eyebrow">04 · Open · 另一種做法（選修）</div>

# Classifier guidance：外部分類器在旁邊推

<div class="grid gap-4 mt-1 items-center" style="grid-template-columns:minmax(0,1.3fr) minmax(0,0.9fr)">
<div>

<svg viewBox="0 0 470 235" style="width:100%" role="img" aria-label="去噪器輸出 x_t；分類器看 x_t 猜跑鞋 30%；和正確答案跑鞋比較算出 loss；loss 的梯度沿虛線回到 x_t，告訴它往哪裡改；推過的 x_t 再交給下一步去噪">
  <defs><marker id="cg-m" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--muted-text)"/></marker>
  <marker id="cg-w" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--warm-accent)"/></marker></defs>
  <g style="font-size:14px" fill="var(--text)">
  <rect x="6" y="40" width="92" height="50" rx="9" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="2"/>
  <text x="52" y="70" text-anchor="middle" style="font-weight:700">去噪器</text>
  <line x1="100" y1="65" x2="126" y2="65" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#cg-m)"/>
  <image href="/lab13-run-shoe2.png" x="130" y="25" width="80" height="80"/>
  <image href="/noise-gray-eps.png" x="130" y="25" width="80" height="80" opacity="0.55" style="image-rendering:pixelated"/>
  <text x="170" y="14" text-anchor="middle" style="font-size:13px">x_t：這一步的輸出</text>
  <line x1="212" y1="65" x2="246" y2="65" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#cg-m)"/>
  <rect x="250" y="40" width="96" height="50" rx="9" fill="#fff" stroke="var(--muted-text)" stroke-width="2"/>
  <text x="298" y="62" text-anchor="middle" style="font-weight:700">分類器</text>
  <text x="298" y="80" text-anchor="middle" style="font-size:11px" fill="var(--muted-text)">看得懂雜訊圖</text>
  <line x1="348" y1="65" x2="370" y2="65" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#cg-m)"/>
  <text x="374" y="58" style="font-size:13px">猜：跑鞋 30%</text>
  <text x="374" y="78" style="font-size:13px" fill="var(--primary)">答案：跑鞋</text>
  <line x1="410" y1="86" x2="410" y2="118" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#cg-m)"/>
  <rect x="362" y="122" width="96" height="38" rx="9" fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-width="2"/>
  <text x="410" y="146" text-anchor="middle" style="font-weight:700" fill="var(--warm-accent)">loss</text>
  <path d="M362,141 C260,141 180,150 172,110" fill="none" stroke="var(--warm-accent)" stroke-width="2.5" stroke-dasharray="6 4" marker-end="url(#cg-w)"/>
  <text x="270" y="165" text-anchor="middle" style="font-size:13px" fill="var(--warm-accent)">梯度：x_t 往哪裡改，loss 會變小</text>
  <text x="270" y="182" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">（只改 x_t，不改任何權重）</text>
  <line x1="150" y1="108" x2="150" y2="200" stroke="var(--warm-accent)" stroke-width="2" marker-end="url(#cg-w)"/>
  <text x="160" y="222" style="font-size:13px">推一下，再交給下一步的去噪器</text>
  </g>
</svg>

</div>
<div>

<svg viewBox="0 0 320 220" style="width:100%" aria-label="一個雜訊點沿著去噪路徑移動，每一步旁邊有一個小箭頭把它推向跑鞋的區域">
  <defs><marker id="cg-a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--warm-accent)"/></marker>
  <marker id="cg-b" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--primary)"/></marker></defs>
  <ellipse cx="250" cy="60" rx="58" ry="38" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="2"/>
  <text x="222" y="66" style="font-size:16px" fill="var(--primary)">跑鞋</text>
  <path d="M30,190 C80,170 110,140 150,120 C180,105 200,90 225,72" stroke="var(--primary)" stroke-width="2.5" fill="none" marker-end="url(#cg-b)"/>
  <line x1="80" y1="170" x2="100" y2="148" stroke="var(--warm-accent)" stroke-width="2" marker-end="url(#cg-a)"/>
  <line x1="150" y1="120" x2="172" y2="100" stroke="var(--warm-accent)" stroke-width="2" marker-end="url(#cg-a)"/>
  <circle cx="30" cy="190" r="6" fill="var(--muted-text)"/>
  <text x="12" y="214" style="font-size:16px" fill="var(--muted-text)">x_T（純雜訊）</text>
  <text x="175" y="122" style="font-size:16px" fill="var(--warm-accent)">← 分類器的推力</text>
</svg>

<div class="shot-cap">每一步都推一下：整條路就彎向跑鞋</div>

</div>
</div>

<div class="muted mt-1" style="font-size:15px">缺點：多訓練、多維護一個「看雜訊圖也能分類」的模型（例如 openai/guided-diffusion 要多下載一個分類器）。</div>

<div class="takeaway mt-2">想法：去噪時「推向指定類別」。CFG 做一樣的事，但推力由同一個模型自己算（下兩頁）。</div>

<div class="src">Dhariwal &amp; Nichol, 2021, Algorithm 2（S3）；圖片：A2 的跑鞋疊上雜訊（示意）</div>

<!--
○ 選修（2 分）：先看左圖：分類器看去噪器這一步的輸出 x_t，猜它是跑鞋的機率；和正確答案比，得到 loss（DL 課的交叉熵）。反向傳播一路算回輸入 x_t：「x_t 的每個數字往哪裡改，loss 會變小」。這就是推力；只改 x_t，不改分類器、也不改去噪器的權重。
再看右圖：每一步都推一下，整條去噪路徑就彎向跑鞋。
分類器要能看「很吵的 x_t」，所以不能直接用一般的分類器，要另外訓練。這是今天主角名字的由來：classifier-free＝不需要分類器。
-->

---

<div class="eyebrow">04 · Open · label dropout</div>

# label dropout（標籤丟棄）：訓練時偶爾藏起類別

<div class="flex gap-2 mt-2 justify-center" style="font-size:16px">
  <div class="node" style="width:12%">跑鞋<small>y＝770</small></div>
  <div class="node" style="width:12%">茶壺<small>y＝849</small></div>
  <div class="node node--dashed" style="width:12%"><strong>？</strong><small>y＝1000</small></div>
  <div class="node" style="width:12%">背包<small>y＝414</small></div>
  <div class="node" style="width:12%">咖啡杯<small>y＝504</small></div>
  <div class="node node--dashed" style="width:12%"><strong>？</strong><small>y＝1000</small></div>
  <div class="node" style="width:12%">跑鞋<small>y＝770</small></div>
</div>
<div class="muted mt-1" style="font-size:15px;text-align:center">DiT 訓練時：每張圖有 10% 的機率，類別被換成「沒有類別」（編號 1000）；圖本身不變</div>

<svg viewBox="0 0 720 190" style="width:100%;max-height:200px" class="mt-1" role="img" aria-label="同一張 x_t 和 t，配上 y 等於 770 或 y 等於 1000，送進同一個 transformer，分別得到 epsilon cond 和 epsilon uncond 兩張雜訊預測">
  <defs><marker id="ld-a" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--muted-text)"/></marker></defs>
  <g style="font-size:15px" fill="var(--text)">
  <image href="/lab13-run-shoe2.png" x="20" y="45" width="90" height="90"/>
  <image href="/noise-gray-eps.png" x="20" y="45" width="90" height="90" opacity="0.55" style="image-rendering:pixelated"/>
  <text x="65" y="158" text-anchor="middle" style="font-size:14px">同一張 x_t、同一個 t</text>
  <line x1="114" y1="75" x2="300" y2="75" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#ld-a)"/>
  <line x1="114" y1="110" x2="300" y2="110" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#ld-a)"/>
  <rect x="150" y="56" width="128" height="30" rx="7" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="2"/>
  <text x="214" y="77" text-anchor="middle" fill="var(--primary)" style="font-weight:700">y＝770（跑鞋）</text>
  <rect x="150" y="98" width="128" height="30" rx="7" fill="#fff" stroke="var(--muted-text)" stroke-width="2" stroke-dasharray="5 4"/>
  <text x="214" y="119" text-anchor="middle" fill="var(--muted-text)" style="font-weight:700">y＝1000（沒有）</text>
  <rect x="304" y="40" width="150" height="110" rx="12" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="2"/>
  <text x="379" y="88" text-anchor="middle" style="font-weight:700">transformer</text>
  <text x="379" y="110" text-anchor="middle" style="font-size:13px" fill="var(--muted-text)">同一組權重</text>
  <line x1="456" y1="75" x2="530" y2="50" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#ld-a)"/>
  <line x1="456" y1="115" x2="530" y2="140" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#ld-a)"/>
  <image href="/noise-gray-pred.png" x="536" y="18" width="62" height="62" style="image-rendering:pixelated"/>
  <text x="606" y="44" style="font-weight:700" fill="var(--primary)">ε_cond</text>
  <text x="606" y="64" style="font-size:13px" fill="var(--muted-text)">有條件的猜測</text>
  <image href="/noise-gray-eps.png" x="536" y="110" width="62" height="62" style="image-rendering:pixelated"/>
  <text x="606" y="136" style="font-weight:700" fill="var(--muted-text)">ε_uncond</text>
  <text x="606" y="156" style="font-size:13px" fill="var(--muted-text)">沒條件的猜測</text>
  </g>
</svg>

<div class="takeaway mt-1">一個模型、一次訓練，學會兩種預測。查表多出的第 1001 列，就是這個「沒有類別」。</div>

<div class="src">Ho &amp; Salimans, 2022（S4）；Peebles &amp; Xie, 2023 §3（S1）：類別丟棄率 0.1；圖片示意</div>

<!--
★ label dropout（4 分）：訓練是 DiT 作者做的，我們不用訓練；但要知道為什麼它「會」沒條件的預測。90% 有類別的圖教它 ε_cond；10% 藏起來的圖教它 ε_uncond，就像 L11 的模型。
指著下圖：取樣時同一張 x_t 送兩次，只換類別，就拿到兩種猜測。C2 的程式就是這樣寫的：torch.cat([x, x]) 配 class_labels＝[y, 1000]，一次算兩份。
和 DL 學過的 dropout（丟掉神經元）不同，只是名字像：這裡丟的是「標籤」。
常見誤解：藏標籤會讓模型變差。90% 的時間還是有標籤；藏起來的 10% 是 CFG 的前提。
-->

---

<div class="eyebrow">04 · Open · 今天的主角</div>

# Classifier-free guidance（CFG，無分類器引導）的那一行

<div class="node node--primary" style="font-size:22px;padding:8px;text-align:center">ε ＝ ε_uncond ＋ w ·（ε_cond − ε_uncond）</div>

<div class="grid gap-5 mt-2 items-center" style="grid-template-columns:minmax(0,0.85fr) minmax(0,1.15fr)">
<div>

<table class="tight" style="font-size:14px">
<tbody>
<tr><td style="width:40%"><b>ε_uncond</b></td><td>給編號 1000：沒條件的雜訊預測</td></tr>
<tr><td><b>ε_cond</b></td><td>給 y＝770：有條件的雜訊預測</td></tr>
<tr><td><b>ε_cond − ε_uncond</b></td><td>「知道類別」多出來的方向</td></tr>
<tr><td><b>w</b></td><td><code>guidance_scale</code>：走幾倍</td></tr>
</tbody>
</table>

<div class="muted mt-1" style="font-size:14px">箭頭畫的是「照這個猜測，x_t 會被推往哪裡」（扣掉 ε 的方向）；示意圖，真的空間有 4,096 維</div>

</div>
<div>

<svg viewBox="0 0 430 275" style="width:100%;max-height:255px" role="img" aria-label="二維示意：灰色大橢圓是所有的圖，裡面右上的藍色小橢圓是跑鞋的圖。左下的點是 x_t。灰色箭頭照 epsilon uncond 走，指向所有的圖的中間；藍色箭頭照 epsilon cond 走，稍微偏向跑鞋。兩個箭頭尖端之間的橘色短箭頭是兩者的差，沿著它延長 4 倍，落在跑鞋區域裡">
  <defs>
  <marker id="v-g" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--muted-text)"/></marker>
  <marker id="v-b" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--primary)"/></marker>
  <marker id="v-w" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--warm-accent)"/></marker>
  </defs>
  <g style="font-size:14px">
  <ellipse cx="250" cy="125" rx="170" ry="110" fill="#f1f1f1" stroke="#bdbdbd" stroke-width="1.5"/>
  <text x="188" y="142" text-anchor="end" fill="var(--muted-text)">所有的圖</text>
  <ellipse cx="255" cy="62" rx="62" ry="36" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="2"/>
  <image href="/lab13-run-shoe1.png" x="284" y="50" width="28" height="28"/>
  <text x="330" y="40" fill="var(--primary)" style="font-weight:700">跑鞋的圖</text>
  <circle cx="40" cy="250" r="7" fill="var(--text)"/>
  <text x="54" y="270" fill="var(--text)">x_t（還很髒）</text>
  <line x1="40" y1="250" x2="175" y2="195" stroke="var(--muted-text)" stroke-width="2.5" marker-end="url(#v-g)"/>
  <text x="100" y="248" fill="var(--muted-text)" style="font-weight:700">ε_uncond</text>
  <line x1="40" y1="250" x2="190" y2="160" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#v-b)"/>
  <text x="44" y="212" fill="var(--primary)" style="font-weight:700">ε_cond</text>
  <line x1="175" y1="195" x2="235" y2="55" stroke="var(--warm-accent)" stroke-width="2.5" stroke-dasharray="6 4" marker-end="url(#v-w)"/>
  <line x1="175" y1="195" x2="190" y2="160" stroke="var(--warm-accent)" stroke-width="4"/>
  <text x="196" y="203" fill="var(--warm-accent)" style="font-size:13px;font-weight:700">差（走 w 倍）</text>
  <g fill="var(--warm-accent)" style="font-size:13px;font-weight:700">
  <circle cx="175" cy="195" r="4"/>
  <circle cx="190" cy="160" r="4"/><text x="196" y="166">w＝1</text>
  <circle cx="205" cy="125" r="4"/><text x="211" y="131">w＝2</text>
  <circle cx="235" cy="55" r="5"/><text x="243" y="60">w＝4</text>
  </g>
  </g>
</svg>

</div>
</div>

<div class="takeaway mt-1">讀作：「從沒條件的猜測出發，朝『知道類別多出來的方向』走 w 倍」。每一步網路要猜兩次。</div>

<div class="src">Ho &amp; Salimans, 2022（S4）：論文的 w 比本課的小 1；diffusers 的 <code>guidance_scale</code> 用本課寫法（w＝1 只算有條件那一次，講師可行性實跑確認）</div>

<!--
★ CFG（6 分）：這一行就是學習評量口試要講的。請學員跟著念一次，再指著圖講：
① 從 x_t 出發，只看沒條件的猜測（灰）：往「隨便一張圖」走，落在所有的圖的中間。
② 有條件的猜測（藍）：偏向跑鞋一點，但還沒進去（第 11 頁 w＝1 常失敗）。
③ 兩個箭頭尖端的差（橘）就是「知道類別多出來的方向」；從灰色的尖端沿著它走 w 倍：w＝0 是灰色、w＝1 剛好是藍色、w＝4 走進跑鞋的範圍。
箭頭畫的是 x_t 會被推去的方向（排程器會扣掉 ε），和 ε 本身差一個負號；二維只是示意。
回答第 11 頁的伏筆：w＝1 時式子等於 ε_cond，不需要 ε_uncond，所以 diffusers 只算一次，時間少一半。
L02 的 guidance_scale 就是這個 w；L14 會說明負面提示其實是換掉 ε_uncond。
-->

---

<div class="eyebrow">04 · Open · 練習（不用 AI）</div>

# 練習：在平面上走一次 CFG 那一行

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);font-size:16px">
<div>

<div class="node"><strong>照著做（另一組數字）</strong><small>ε_uncond ＝（1, 2）、ε_cond ＝（2, 2）、w ＝ 2<br>差 ＝（2 − 1, 2 − 2）＝（1, 0）<br>ε ＝（1, 2）＋ 2 ×（1, 0）＝ <b>（3, 2）</b>：x、y 各算各的</small></div>

<div class="mt-2">換你：ε_uncond ＝ <b>（2, 1）</b>、ε_cond ＝ <b>（3, 2）</b>。填 ε，右邊會畫出箭頭。</div>

<table class="fill tight vlines mt-1">
<thead><tr><th style="width:10%">w</th><th style="width:28%">ε ＝（x, y）</th><th>這時模型「聽不聽話」？一句話</th></tr></thead>
<tbody>
<tr><td>0</td><td class="blank"><FillIn id="cfg.w0" hint="(x, y)" /></td><td class="blank"><FillIn id="cfg.w0-why" hint="例：完全不看……" /></td></tr>
<tr><td>1</td><td class="blank"><FillIn id="cfg.w1" hint="(x, y)" /></td><td class="blank"><FillIn id="cfg.w1-why" /></td></tr>
<tr><td>4</td><td class="blank"><FillIn id="cfg.w4" hint="(x, y)" /></td><td class="blank"><FillIn id="cfg.w4-why" /></td></tr>
</tbody>
</table>

<FillClear group="cfg" />

</div>
<div>

<CfgPlane />

<div class="muted" style="font-size:13px">箭頭＝x_t 會被推往哪裡（第 19 頁）；數字是示意</div>

</div>
</div>

<!--
★ 無 AI 檢核點（6 分）：個人作業、不收回，是學習評量口試的演練。先自己算，再用一句話描述。
二維和一維一樣：x、y 各算各的。學員每填一格，右邊就多一支橘色箭頭；算對會出現 ✓。三支箭頭的尖端會排成一直線（沿著「差」的方向），w＝4 走進跑鞋的範圍：這就是第 19 頁那張圖。
做完後對照第 11 頁的網格：w＝1 和 w＝4 的差別，符合你寫的句子嗎？
-->
---
hostOnly: true
---

<div class="eyebrow">04 · Open · 練習解答</div>

# 練習解答：w 決定「多聽話」

<table class="vlines" style="font-size:18px">
<thead><tr><th style="width:10%">w</th><th style="width:36%">ε ＝ ε_uncond ＋ w × 差（1, 1）</th><th>意思</th></tr></thead>
<tbody>
<tr><td>0</td><td>（2, 1）＋ 0 ×（1, 1）＝（2, 1）</td><td>等於 ε_uncond：完全不看類別，畫出隨機的東西</td></tr>
<tr><td>1</td><td>（2, 1）＋ 1 ×（1, 1）＝（3, 2）</td><td>等於 ε_cond：一般的條件模型（第 11 頁 w＝1：常失敗）</td></tr>
<tr><td>4</td><td>（2, 1）＋ 4 ×（1, 1）＝（6, 5）</td><td>遠超過 ε_cond，走進跑鞋的範圍：很像指定類別，但同類彼此更像</td></tr>
</tbody>
</table>

<div class="takeaway mt-4">怎麼判斷：三個點都在同一條直線上；w＝0 和 w＝1 剛好是兩個端點，w＞1 一定比 ε_cond 走得更遠。</div>

<!--
★ 解答（2 分）：注意：pipe(guidance_scale=0) 不會得到 ε_uncond：diffusers 在 w ≤ 1 時只算有條件那一次。想看 w＝0，要用 C2 自己的迴圈：my_sample(ids, w=0)（課後可以試）。
-->

---

<div class="eyebrow">04 · Open · Lab L4-1 · 實作</div>

# 自己寫那一行：結果要和 pipeline 一模一樣

```python
x = torch.randn(B, 4, 32, 32, generator=torch.manual_seed(seed), dtype=tr.dtype).to(device)
for t in sch.timesteps:                                   # L11 C5 的迴圈（先 set_timesteps）
    out = tr(torch.cat([x, x]), timestep=t.expand(2 * B).to(device),
             class_labels=torch.cat([y, y_null])).sample  # 一次猜兩個：有類別、編號 1000
    eps_c, eps_u = out[:, :4].chunk(2)                    # 前 4 個通道是雜訊
    eps = eps_u + w * (eps_c - eps_u)                     # ← 你寫：CFG 那一行
    x = sch.step(eps, t, x).prev_sample                   # 走一步
img = vae.decode(x / vae.config.scaling_factor).sample   # 解碼回 256 × 256
```

<CellRef id="C2" kind="todo" prompt>在 C2 格 my_sample() 的 TODO 寫「CFG 那一行」。一步一行，存成冒號前的變數名稱。<br>
1. eps：從沒條件的猜測 eps_u 出發，朝「知道類別多出來的方向」（eps_c 減 eps_u）走 w 倍<br>
規則：只改 C2 的 TODO；不要加 import；上面加一行中文註解，寫 eps_u、eps_c、w 各是什麼。不是「最大差異 0.0」就說明錯在哪裡。</CellRef>

<div class="expect">實跑（T4，2026-12-06，C2）：<code>自己的 CFG 迴圈 vs pipe(...)：最大差異 0.0</code>（DDIM 50 步）</div>

<!--
★ 實作（8 分）：這就是學習評量（b）的「實作」：在取樣迴圈裡自己寫出 CFG。迴圈其他部分已經寫好（L11 C5 練過）。
常見錯誤：寫成 eps_c + w * (eps_c - eps_u)：起點錯了，最大差異不會是 0。
要一模一樣的條件：同一個種子、有類別在前、B2 已經換回 DDIM。CPU 上不會剛好 0.0（約 1e-5），只差在浮點數的捨入。
學員跟做：C2 寫 2 分、跑約 10 秒。
-->

---

<div class="eyebrow">05 · Measure · 概念</div>

# FID／KID：論文怎麼量「像不像、夠不夠多樣」

<div class="grid grid-cols-[1fr_1.2fr] gap-6 mt-1 items-center">
<div>

<svg viewBox="0 40 260 170" style="width:100%;min-width:300px" aria-label="兩團點：藍色是真實圖的特徵，橘色是生成圖的特徵；兩個平均位置之間有雙箭頭；橘色那團比較擠">
  <defs><marker id="fid-a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#444"/></marker>
  <marker id="fid-b" markerWidth="8" markerHeight="8" refX="1" refY="4" orient="auto"><path d="M8,0 L0,4 L8,8 z" fill="#444"/></marker></defs>
  <g fill="var(--primary)" opacity="0.75">
    <circle cx="60" cy="80" r="5"/><circle cx="85" cy="60" r="5"/><circle cx="110" cy="95" r="5"/><circle cx="70" cy="120" r="5"/><circle cx="100" cy="135" r="5"/><circle cx="45" cy="105" r="5"/><circle cx="125" cy="70" r="5"/><circle cx="90" cy="105" r="5"/>
  </g>
  <g fill="var(--warm-accent)" opacity="0.85">
    <rect x="195" y="95" width="9" height="9"/><rect x="210" y="105" width="9" height="9"/><rect x="200" y="115" width="9" height="9"/><rect x="220" y="95" width="9" height="9"/><rect x="215" y="120" width="9" height="9"/><rect x="190" y="108" width="9" height="9"/>
  </g>
  <line x1="95" y1="100" x2="200" y2="110" stroke="#444" stroke-width="1.5" marker-end="url(#fid-a)" marker-start="url(#fid-b)"/>
  <text x="15" y="178" style="font-size:17px" fill="var(--primary)">● 真實（散開）</text>
  <text x="15" y="200" style="font-size:17px" fill="var(--warm-accent)">■ 生成（擠在一起）</text>
  <text x="110" y="148" style="font-size:17px" fill="var(--text)">平均差多遠</text>
</svg>

</div>
<div style="font-size:18px">

1. 每張圖丟進一個分類網路，取倒數第二層的特徵
2. **FID**：兩團的平均差多遠 ＋ 散佈的形狀差多少；越小越好
3. **KID**：多次抽小樣本比較再平均；樣本少時比較穩
4. 生成圖「全擠在一起」時，即使每張都像，FID 也會變大
5. DiT 論文就用 FID 挑 w

</div>
</div>

<div class="takeaway mt-2">今天的需求是示意圖：用眼睛看同一個種子的 w 網格就夠。FID 數字只能和「同樣的特徵網路、同樣張數」比，不能跨論文比。</div>

<div class="src">FID：Heusel et al., 2017（S5）；KID：Bińkowski et al., 2018（S6）；Peebles &amp; Xie, 2023（S1）</div>

<!--
★ FID／KID（4 分）：只講概念，不算。ML 課學過「兩點之間的距離」；這裡是「兩團點之間的距離」。要量 FID 得生成幾千張、還要真實圖當參考：今天的需求單用不到。
-->

---

<div class="eyebrow">06 · Ship</div>

# 交給行銷組：建議的 w 與一張網格

<div class="grid grid-cols-[1.2fr_1fr] gap-6 mt-2">
<div>

<img class="photo" src="/lab13-run-ship.png" alt="4 × 4 網格：背包、咖啡杯、跑鞋、茶壺各 4 張，用自己的 CFG 迴圈、w 等於 4 生成" style="width:100%;max-height:250px;object-fit:contain">
<div class="shot-cap">D1 的輸出（T4 實跑，w＝4，自己的迴圈；和 A2 同一個種子，所以圖一樣）</div>

</div>
<div style="font-size:17px">

<table class="fill tight"><tbody>
<tr><td style="width:30%">建議的 w</td><td class="blank"><FillIn id="ship.w" /></td></tr>
<tr><td>理由</td><td class="blank"><FillIn id="ship.why" hint="例：w＝1 常失敗；w＝8 每張都很像……" /></td></tr>
<tr><td>16 張要幾秒</td><td class="blank"><FillIn id="ship.sec" /></td></tr>
</tbody></table>

<FillClear group="ship" />

</div>
</div>

<CellRef id="D1" kind="run">把 D1 第一行的 <code>W_SHIP</code> 改成你建議的 w，用自己的迴圈生成四類 × 4 張，存 <code>ship.png</code>、<code>results.json</code></CellRef>

<!--
★ Ship（4 分）：沒有唯一正確的 w。講師的例子：w＝4（預設），w＝1 有失敗，w＝8 太像、顏色過飽和。要更多變化可以退到 3。用自己的迴圈生成，等於用自己寫的 CFG 交件。
學員跟做：D1 約 30 秒。
-->

---

<div class="eyebrow">07 · 學習評量</div>

# 學習評量（b）「實作條件生成」：要交什麼

<div class="grid grid-cols-2 gap-6 mt-3" style="font-size:18px">
<div class="node node--primary"><strong>筆記本</strong><small>你的 <code>lab13-cfg.ipynb</code>：從頭跑完、輸出保留；C2 的 CFG 那一行自己寫，和 pipeline 的最大差異是 0.0；D1 寫你建議的 w 和一句理由</small></div>
<div class="node node--warm"><strong>口頭說明（不用 AI）</strong><small>講師指著你的 CFG 那一行，你要說出：ε_uncond、ε_cond、w 各是什麼；w＝0、1、大於 1 各會怎樣；為什麼模型會「沒有類別」的預測（label dropout）</small></div>
</div>

<div class="muted mt-3" style="font-size:17px">另一半（a）「說明 Diffusion vs GAN」是 L16 的備忘錄，會用到 L11 的生成三難表。</div>

<div class="takeaway mt-3">能用自己的話講清楚那一行，才算「實作」：程式可以請 Agent 幫忙，說明不行。</div>

<!--
★ 學習評量（3 分）：繳交方式與口試時間由講師宣布（outline §9 待決定）。口試約 2 分鐘一人，題目就是第 20 頁的練習。想挑戰從頭訓練的人：第 33 頁的選修。
-->

---

<div class="eyebrow">08 · 風險（Risk）</div>

# 風險：授權、浮水印、偏差

<div class="grid grid-cols-3 gap-4 mt-3" style="font-size:17px">
<div class="node node--warm"><strong>授權：CC BY-NC 4.0</strong><small>NC＝非商業。本課非營利，課堂上可以用；你們之後在公司<b>不能拿來做產品或廣告</b>。開源 ≠ 可以商用</small></div>
<div class="node node--warm"><strong>假文字、假商標</strong><small>ImageNet 是網路照片：生成圖常有扭曲的浮水印、像某品牌的標誌（講師實跑的跑鞋就有）。對外使用前要檢查</small></div>
<div class="node node--warm"><strong>類別背後的偏差</strong><small>模型只會畫 ImageNet 照片裡常見的樣子（顏色、場景、款式）；要「我們的」樣子，類別條件給不了</small></div>
</div>

<div class="takeaway mt-4">用之前三問：授權允許嗎？圖上有不該有的東西嗎？它畫的是誰的「典型」？生成圖一律標示「AI 生成」。</div>

<!--
★ 風險（3 分）：CC BY-NC 4.0 允許非商業使用並註明出處。本課是非營利課程，所以課堂可用；但同一份權重放到公司的商品頁就違反授權。這是找工具時一定要看授權的原因（第 6 頁）。
-->

---

<div class="eyebrow">09 · 解決方案卡</div>

# 解決方案卡：今天這張單

<table class="fill tight mt-1" style="font-size:16px"><thead><tr><th style="width:34%">問題</th><th>你的答案</th></tr></thead><tbody>
<tr><td>1 輸入什麼、輸出什麼？（任務名稱）</td><td class="blank"><FillIn id="card.q1" hint="例：一個類別名稱 → 一張圖：class-conditional image generation" /></td></tr>
<tr><td>2 手上有什麼資料？</td><td class="blank"><FillIn id="card.q2" /></td></tr>
<tr><td>3 哪一類模型？</td><td class="blank"><FillIn id="card.q3" /></td></tr>
<tr><td>4 現成工具？選哪個權重？T4 跑得動嗎？</td><td class="blank"><FillIn id="card.q4" /></td></tr>
<tr><td>5 在我們的需求上怎麼量？</td><td class="blank"><FillIn id="card.q5" /></td></tr>
<tr><td>6 不夠時：哪個槓桿？要微調嗎？要改結構嗎？</td><td class="blank"><FillIn id="card.q6" hint="例：不夠像 → 調 w；類別不在清單 → …" /></td></tr>
</tbody></table>

<FillClear group="card" />

<div class="takeaway mt-2">每一堂都填同一張卡：課程結束時，你有一本自己的「遇到新需求怎麼解」手冊。</div>

<!--
★ 解決方案卡（4 分）：參考答案：1 class-conditional image generation；2 不需要資料；3 有 CFG 的類別條件擴散模型；4 facebook/DiT-XL-2-256，T4 16 張 27 秒（DPM 25 步 15 秒）；5 同一個種子的 w 網格＋秒數；6 不夠像或太單調 → 調 w、換排程器（不用重訓）；不用微調、不用改結構（四類都在清單裡）。
-->

---

<div class="eyebrow">09 · 遷移練習</div>

# 遷移練習：品牌組要「我們自己的商品」

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L13-遷移】部門：品牌組<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>想要自家的「曜嶼藍牙耳機」各種角度的示意圖</dd>
    <dt>可用資料</dt><dd>30 張產品照；一份產品描述</dd>
    <dt>限制</dt><dd>Colab T4；要能放在官網（商用）</dd>
  </dl>
</div>

<div class="muted mt-3" style="font-size:18px">5 分鐘，自己在解決方案卡上填這張單：任務名稱？DiT 還能用嗎？要不要微調？授權呢？</div>

<!--
★ 遷移練習（4 分＋講解）：參考答案：1 「我們的商品」不在 ImageNet 1000 類裡 → 類別條件不夠 → 任務換成 text-to-image（L14）；2 30 張產品照＋描述；3 文字條件的擴散模型（Stable Diffusion 一類）；4 要看授權允許商用的權重（DiT 的 NC 不行）；5 和產品照比像不像、品牌組看；6 現成的不認得「曜嶼耳機」→ 用 30 張照片微調（L15 的 LoRA，技能 2）；不用改結構。
注意授權陷阱：這張單是商用，DiT 直接出局。
-->

---

<div class="eyebrow">總整理</div>

# 今天學到的概念鏈

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-4">
  <span class="chip">取對名字</span><span class="arrow">→</span>
  <span class="chip">找到 DiT、選 256</span><span class="arrow">→</span>
  <span class="chip">讀模型卡</span><span class="arrow">→</span>
  <span class="chip">指定類別生成</span><span class="arrow">→</span>
  <span class="chip">調 w</span><span class="arrow">→</span>
  <span class="chip">類別嵌入＋label dropout</span><span class="arrow">→</span>
  <span class="chip">ε_uncond ＋ w·(ε_cond − ε_uncond)</span>
</div>

<div class="takeaway mt-6">一個模型、訓練時偶爾藏起類別；取樣時把「有條件」和「沒條件」的差放大 w 倍。你在 L11 的迴圈裡多寫一行，就做到了。</div>

<div class="muted mt-3" style="font-size:17px">下一堂把「類別編號」換成「一段文字」：Stable Diffusion 的 guidance_scale 就是今天的 w。</div>

<!--
★ 總整理（2 分）：請學員不看投影片，念一次 CFG 那一行的讀法。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 1／2（iPAS 題型）：點選答案

<Mcq id="quiz1.q1" :n="1" :answer="0"
  :options="['facebook/DiT-XL-2-256', 'facebook/DiT-XL-2-512', '256x256_diffusion_uncond.pt', '只下載分類器的權重']"
  :why="['', '同一個模型，但小圖塊多 4 倍、每張慢約 3 倍；示意圖用不到這麼大。', 'uncond＝unconditional：不能指定類別。', '分類器只會辨認，不會生成。']"
  explain="DiT-XL-2-256 是類別條件、內建 CFG、diffusers 直接用，而且在 T4 上快。">
T4 上要快速生成「指定類別」的示意圖，哪一個權重最合適？
</Mcq>

<Mcq id="quiz1.q2" :n="2" :answer="1"
  :options="['防止過度擬合', '讓同一個模型也學會沒條件的預測', '加快訓練', '減少 VRAM']"
  :why="['防止過度擬合是 DL 課 dropout 的目的；label dropout 名字像，目的不同。', '', '每一步的計算量不變，不會加快訓練。', '模型大小不變，VRAM 也不變。']"
  explain="有時不給類別，同一個網路就同時學會有條件和沒條件的預測，CFG 才有 ε_uncond 可以用。">
DiT 訓練時把 10% 的類別換成「沒有類別」，目的是？
</Mcq>

<FillClear group="quiz1" corner />

<!--
★ 檢核 1／2（2 分）：學員自己點；點錯會出現「再想想」和該選項錯在哪。答案：1 A、2 B。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 2／2（iPAS 題型）：點選答案

<Mcq id="quiz2.q3" :n="3" :answer="3"
  :options="['ε_uncond', '0', '兩者平均', 'ε_cond']"
  :why="['w＝0 才等於 ε_uncond。', '0 不是雜訊預測；w＝1 時式子化簡後是 ε_cond。', '兩者平均要 w＝0.5。', '']"
  explain="代入 w＝1：ε_uncond ＋ ε_cond − ε_uncond ＝ ε_cond，也就是不額外加引導。">
ε ＝ ε_uncond ＋ w·(ε_cond − ε_uncond) 中，w＝1 時等於？
</Mcq>

<Mcq id="quiz2.q4" :n="4" :answer="0"
  :options="['更像指定類別，但同類更單調', '更多樣，但類別更亂', '取樣變快 8 倍', '可以生成清單外的類別']"
  :why="['', 'w 大是更聽話、類別更不亂，多樣性反而下降。', 'w 只改混合比例；w＞1 時每一步都要猜兩次，不會變快。', '類別仍然只能從 1000 類裡選；要新類別得換條件或微調。']"
  explain="w 越大越用力往指定類別推，更像該類，但同類的樣子更單調（多樣性下降）。">
把 w 從 1 調到 8，最可能的結果？
</Mcq>

<FillClear group="quiz2" corner />

<!--
★ 檢核 2／2（2 分）：答案：3 D、4 A。
全部答案與理由：
1 A：DiT-XL-2-256 是類別條件、內建 CFG、diffusers 直接用，而且在 T4 上快。
2 B：有時不給類別，同一個網路就同時學會有條件和沒條件的預測，CFG 才有 ε_uncond 可以用。
3 D：代入 w＝1：ε_uncond ＋ ε_cond − ε_uncond ＝ ε_cond，也就是不額外加引導。
4 A：w 越大越用力往指定類別推，更像該類，但同類的樣子更單調（多樣性下降）。
-->

---

<div class="eyebrow">附錄 · 備用</div>

# 為什麼 CFG 有效：用 Bayes 拆開（選讀）

<div style="font-size:19px" class="mt-3">

1. Bayes：p(x_t｜y) ∝ p(x_t) · p(y｜x_t)（∝ 讀作「正比於」）
2. 取 log 再對 x_t 微分（∇ 讀作「往哪個方向改會變大」）：∇log p(x_t｜y) ＝ ∇log p(x_t) ＋ ∇log p(y｜x_t)
3. 擴散模型預測的雜訊 ≈ −σ_t · ∇log p(x_t)，所以「ε_cond − ε_uncond」≈「−σ_t · ∇log p(y｜x_t)」：一個**隱含的分類器**
4. 乘上 w：把這個隱含分類器的推力放大 w 倍

</div>

<div class="takeaway mt-3">CFG 沒有拿掉分類器，而是讓同一個模型「自己當分類器」：有條件減沒條件，就是分類器的推力。</div>

<div class="src">Ho &amp; Salimans, 2022（S4）；σ_t ＝ √(1−ᾱ_t)，即 L11 一步加噪公式裡雜訊前面的係數</div>

<!--
△ 附錄（2 分）：學員問「為什麼相減就有用」時再講。第 3 行是 score matching 的結論（L11 附錄），不推導。
-->

---

<div class="eyebrow">附錄 · 選修</div>

# 從頭訓練一個小的條件模型（課後選修）

<div class="grid grid-cols-[1.1fr_1fr] gap-6 mt-2">
<div>

<img class="photo" src="/lab13-run-cfg-grid.png" alt="四個網格，w 等於 0、1、3、7；每一列是一個 Fashion-MNIST 類別的 8 張圖。w 等於 0 時每列類別混雜，w 越大每列越整齊、8 張越像" style="width:100%">
<div class="shot-cap">舊版 lab 的 Colab T4 實跑（2026-11-25）：由左到右 w＝0、1、3、7；每一列是 Fashion-MNIST 的一類</div>

</div>
<div style="font-size:18px">

- 筆記本：<code>lab13b-cfg-from-scratch.ipynb</code>
- 把 L11 的 TinyUNet 加上類別嵌入：<code>nn.Embedding(11, 128)</code>（10 類＋沒有類別）
- 訓練迴圈加 label dropout 兩行
- T4 訓練 10 個 epoch 約 6 分鐘；四個 w 的量測約 15 分鐘

</div>
</div>

<div class="takeaway mt-2">今天用的 DiT 也是這樣訓練出來的，只是網路大得多、在 ImageNet 的 1000 類上訓練了很久。</div>

<!--
○ 選修：給想自己訓練的人。舊版的程式與 T4 實跑數字都保留（research/lab-runs.md 的 lab13 舊版）。若艾鍗要求「實作」必須包含訓練，這一頁改成必交作業。
-->

---
hostOnly: true
---

<div class="eyebrow">下一步</div>

# 下一堂 L14：依企劃文字生成產品情境照

<div style="font-size:19px" class="mt-4">

- 行銷部：每次活動都要外拍，能不能用一段企劃文字直接生成？
- 條件從「類別編號」換成「一段文字」：CLIP 把文字變成向量
- Stable Diffusion ＝ L07 的 VAE ＋ 條件去噪網路 ＋ 文字編碼器 ＋ 排程器；guidance_scale 就是今天的 w

</div>

<!--
★ 下一步（1 分）：預告。提醒學員把今天的筆記本跑完、存到雲端硬碟：學習評量要交。
-->
