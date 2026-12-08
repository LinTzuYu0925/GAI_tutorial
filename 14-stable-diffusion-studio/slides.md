---
theme: default
title: 產品情境照工作室
info: |
  生成式AI原理 · L14
  行銷部要依企劃文字生成產品情境照、替產品照換背景：問 AI 找模型、到 Hub 核對、選 SD1.5；跑起來、調旋鈕，再打開它（CLIP、交叉注意力、負面提示詞）；inpainting 換背景、CLIP 分數、偏差稽核、Gradio 工作室。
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
exportFilename: 14-stable-diffusion-studio
layout: center
class: cover
---

<div class="eyebrow">生成式AI原理 · L14</div>

# 產品情境照工作室

<p class="subtitle">找到 Stable Diffusion 1.5、用它、打開它：企劃文字變照片，產品照換背景</p>

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-8">
  <span class="chip">問 AI 找模型</span><span class="arrow">→</span>
  <span class="chip">文字 → 照片</span><span class="arrow">→</span>
  <span class="chip">調旋鈕</span><span class="arrow">→</span>
  <span class="chip">打開：CLIP、交叉注意力</span><span class="arrow">→</span>
  <span class="chip">inpainting 換背景</span><span class="arrow">→</span>
  <span class="chip">量測、交付</span>
</div>

<!--
★ 開場（1 分）：L13 的條件是一個類別編號；今天的條件是一段文字。順序和 L13 一樣：先找到、先用、再打開。L02 第一次用 SD1.5 時是黑盒子，今天打開後，每一個零件都是前幾天學過的東西。
-->

---

<div class="eyebrow">00 · Frame（定義問題）</div>

# 行銷部：依企劃文字生成情境照，還要換背景

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L14】部門：行銷部<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>依企劃文字生成產品情境照，並替現有產品照換背景</dd>
    <dt>現況痛點</dt><dd>每次活動都要外拍：場地、模特兒、攝影師</dd>
    <dt>成功指標（KPI）</dt><dd>CLIP 分數（貼不貼題）；行銷部可用率；有人物的提示詞通過偏差檢查</dd>
    <dt>可用資料</dt><dd>企劃文字；自有產品照（今天用筆記本生成的白底產品照代替）</dd>
    <dt>限制與法規</dt><dd>Colab T4；要能商用；著作權與風格模仿</dd>
    <dt>為何現有工具不夠</dt><dd>L13 的模型只認得 1000 個類別編號，不能用一段文字</dd>
  </dl>
</div>

<!--
★ 需求單（3 分）：L07 時行銷科技組問過「一張 T4 跑得動 512px 嗎？」今天兌現。「可用率」：行銷部看過、願意拿去用的比例，要人工判斷。「要能商用」是今天篩選模型的關鍵條件（第 6 頁）。
-->

---

<div class="eyebrow">學習目標</div>

# 今天結束時，你能夠……

1. **找到工具**：問 AI 推薦模型，到 Hub 核對 T4、diffusers、授權，說出為什麼選 SD1.5
2. **使用並調整**：用英文提示詞生成；調步數、w、seed、負面提示詞、img2img 的 strength
3. **說明** CLIP 把文字和圖放進同一個空間，並自己寫餘弦相似度
4. **畫出** SD 的一步去噪，說出負面提示詞為什麼要 w ＞ 1
5. **換背景並稽核**：遮罩、inpainting（認得 9 通道是模型手術）、量產品有沒有被改
6. **量測與交付**：CLIP 分數、偏差稽核、Gradio 工作室；為新的需求單填解決方案卡

<!--
★ 目標（1 分）。不教：cross-attention 的公式（L17 才教注意力）、排程器數學（附錄只認名字）、ControlNet 實作（附錄，講師示範）、SDXL（第 6–7 頁說明為什麼不選）。
-->

---

<div class="eyebrow">00 · Frame · 回到 L13</div>

# L13 只認得 1000 個類別：今天條件換成一段文字

<div class="grid grid-cols-3 gap-4 mt-4" style="font-size:18px">
<div class="node"><strong>L13 的條件</strong><small>類別編號 y（0～999）：清單外的名稱，它不認得（L13 第 10 頁）</small></div>
<div class="node node--warm"><strong>今天的條件</strong><small>一段英文：「white wireless earbuds on a wooden desk, morning light…」</small></div>
<div class="node node--primary"><strong>其他幾乎不變</strong><small>VAE 壓過的小圖（L07）、去噪網路（L11）、CFG 的 w（L13）</small></div>
</div>

<div style="font-size:19px" class="mt-4">

- 企劃文字什麼都能寫：場景、光線、材質、構圖
- 換背景：只重畫背景，產品不能被改
- 先找一個已經會這兩件事、T4 跑得動、能商用的模型

</div>

<div class="takeaway mt-3">L13 的限制就是今天的起點：條件從編號換成文字，其他幾乎都不變。</div>

<!--
★ Frame（3 分）：請學員回想 L13 第 10 頁：our brand sneaker does not exist。今天的模型吃的是一段文字，所以什麼都能寫；但「我們自己的產品」還是畫不準，那是 L15 的事。
-->

---

<div class="eyebrow">01 · Find（找工具）· 問 AI</div>

# 先問 AI：文字生圖＋換背景，用哪個模型？

<div class="grid grid-cols-[1fr_1.1fr] gap-6 mt-2" style="font-size:18px">
<div>

- 「一段文字 → 一張圖」＝ <strong>text-to-image</strong>（文字生成影像）
- 「只重畫一部分」＝ <strong>inpainting</strong>（局部重繪）
- 和 L13 一樣：先把需求講給 ChatGPT（或任何聊天 AI）聽，請它推薦
- 這次要特別寫出：<b>T4</b>、<b>要商用</b>、<b>也要換背景</b>

</div>
<div>

<PromptBox>我想用一段英文描述生成產品情境照，也要幫現有的產品照換背景，在 Colab 的 T4 上跑。在 Hugging Face 上你會推薦哪些模型？每個請列出：Hub 上的模型 ID、輸出圖的大小、能不能用 diffusers 載入、有沒有 inpainting（換背景）的版本、授權能不能商用。</PromptBox>

</div>
</div>

<div class="takeaway mt-3">把限制寫進問題，AI 的推薦才好核對；它列的東西一樣要到 Hub 上看：下一頁是講師核對的結果。</div>

<!--
★ 問 AI（3 分）：和 L13 第 5 頁同一招，這是第二次用。提示詞裡的每一個要求，就是下一頁表格的一欄。講師 2026-12-07 用 ChatGPT 問過，文字生圖的部分它推薦 SDXL 1.0 base 和 SDXL-Turbo（下一頁對答案）。學員的 AI 如果推薦了別的，用同一張表判斷。
-->

---

<div class="eyebrow">01 · Find · 篩選</div>

# 核對 AI 的推薦：兩個都是 SDXL，T4 和授權過不過？

<table class="mt-1" style="font-size:16px">
<thead><tr><th style="width:34%">AI 推薦（Hub ID）</th><th>出圖</th><th>fp16 權重</th><th>inpainting 版</th><th>授權</th><th style="width:18%">合不合用</th></tr></thead>
<tbody>
<tr><td><strong>stabilityai/stable-diffusion-xl-base-1.0</strong></td><td>1024 × 1024</td><td>約 6.9 GB</td><td>有（diffusers 放的）</td><td>OpenRAIL++</td><td>能用，但大：T4 上慢</td></tr>
<tr><td>stabilityai/sdxl-turbo</td><td>512 × 512，1–4 步</td><td>約 6.9 GB</td><td>沒有</td><td><b>非商業</b></td><td>要商用：<b>出局</b></td></tr>
</tbody>
</table>

<div class="grid grid-cols-2 gap-5 mt-3" style="font-size:17px">
<div class="node node--warm"><strong>授權先看</strong><small>SDXL-Turbo 的授權 <code>sai-nc-community</code>：商用要另外向 Stability 申請。AI 沒提醒這一點</small></div>
<div class="node node--primary"><strong>現場追問 AI</strong><small>「要在 Colab 免費 T4 上跑、也要有 inpainting 版本、可以商用，有沒有更小的？」</small></div>
</div>

<div class="takeaway mt-2">AI 推薦的都「存在」，但不一定跑得順、也不一定能商用：一欄一欄核對，不夠就再問一次。</div>

<div class="src">ChatGPT 推薦：講師 2026-12-07 實問；Hub API 查授權、diffusers、權重大小、inpainting 版（2026-12-07）</div>

<!--
★ 篩選（4 分）：和學員自己 AI 的回答對照。SDXL base 什麼都符合，只是大：fp16 的 U-Net＋兩個文字編碼器＋VAE 約 6.9 GB，是 SD1.5（約 2.1 GB）的三倍多，原生 1024 × 1024，T4 上每張要等比較久（本課沒有實測，不報數字）。SDXL-Turbo 很快，但授權是 Stability 的非商業社群授權（sai-nc-community），模型卡寫商用要另外申請：今天的需求單要商用，直接出局。Hub 上搜 stabilityai 的 inpainting 也找不到 Turbo 的版本（2026-12-07）。
現場示範：把右邊那句追問丟給 AI，看它會不會提到 SD1.5（回答不放在投影片上，以現場為準）。
-->

---

<div class="eyebrow">01 · Find · 選模型</div>

# 選 SD1.5 和 SD1.5 inpainting：小、同一家、能商用

<table class="mt-1" style="font-size:16px">
<thead><tr><th style="width:30%">候選</th><th>出圖大小</th><th>fp16 權重</th><th>inpainting 版</th><th>授權</th></tr></thead>
<tbody>
<tr><td>SDXL 1.0 base</td><td>1024 × 1024</td><td>約 6.9 GB</td><td>有</td><td>OpenRAIL++</td></tr>
<tr><td>SDXL-Turbo</td><td>512 × 512</td><td>約 6.9 GB</td><td>沒有</td><td>非商業</td></tr>
<tr><td><strong>stable-diffusion-v1-5/stable-diffusion-v1-5</strong></td><td>512 × 512</td><td><strong>約 2.1 GB</strong></td><td><strong>有，同一家</strong></td><td>CreativeML OpenRAIL-M</td></tr>
</tbody>
</table>

<div class="grid grid-cols-3 gap-4 mt-3" style="font-size:16px">
<div class="node node--primary"><strong>選 SD1.5</strong><small>T4 上 512 × 512、25 步約 5 秒（上一版實跑）；生圖和換背景同一家：同一個 VAE、同一種提示詞</small></div>
<div class="node node--warm"><strong>授權</strong><small>條文沒有禁止商用，但列了禁止的用途；模型卡又寫「僅供研究」：上線前問法務（第 29 頁）</small></div>
<div class="node"><strong>SDXL 什麼時候選</strong><small>有更大的 GPU、要 1024 的大圖時；用法幾乎一樣</small></div>
</div>

<div class="src">Hub API（2026-12-07）；原始的 runwayml repo 已下架，這是社群維護的鏡像；SD1.5 的時間與 VRAM：research/lab-runs.md 第 1、3 次</div>

<!--
★ 選模型（3 分）：常見誤解：越新、越大越好。今天的限制是 T4 免費額度和「兩件事都要做」：SD1.5 小三倍，而且有同一家的 inpainting 版本，換背景時提示詞的寫法一樣。L02、L07 用過的就是它。
授權：CreativeML OpenRAIL-M 允許使用和散布，但附件列了禁止的用途；這個鏡像的模型卡「用途」段寫「僅供研究」。本課非營利，課堂可以用；公司真的要上線，交給法務判斷。
-->

---

<div class="eyebrow">01 · Find · 問用法</div>

# 模型卡讀不完：先問 AI，問對三題

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,1.3fr) minmax(0,1fr)">
<div>

<PromptBox>我要在 Colab（T4）用 Hugging Face 的 stable-diffusion-v1-5/stable-diffusion-v1-5 生成產品情境照。請回答：<br>
1. 要用 diffusers 的哪一個 pipeline？要 import 什麼？<br>
2. 怎麼從 Hugging Face 下載、放到 GPU？精度要設什麼才省記憶體？<br>
3. 要怎麼用一段文字產生圖片？<br>
請附上 diffusers 文件的出處。</PromptBox>

</div>
<div class="flex flex-col gap-2" style="font-size:15px">
<div class="node node--primary"><strong>答得出這三題，就能呼叫模型</strong><small>1–2 題 → 載入（下一頁 A1）<br>第 3 題 → 文字生圖（下一頁 A2）</small></div>
<div class="node node--warm"><strong>核對</strong><small>和 diffusers 文件 <code>StableDiffusionPipeline</code> 的 Example 比；AI 和文件都可能錯，以程式為準</small></div>
</div>
</div>

<div class="takeaway mt-2">和 L13 同樣三題：用哪個 pipeline、怎麼載入、怎麼呼叫出我要的結果。把答案記下來，下一頁要填。</div>

<CellRef id="S1" kind="run">打開 <code>lab14-sd-studio.ipynb</code>（執行階段 <strong>T4 GPU</strong>）；確認印出 <code>GPU: Tesla T4</code></CellRef>

<div class="src">diffusers 文件：Stable Diffusion text-to-image（S13）</div>

<!--
★ 問用法（3 分）：L13 第 8 頁的三題，只換模型和任務；這一次學員應該能自己改寫。
參考答案：1. StableDiffusionPipeline（from diffusers import StableDiffusionPipeline）。2. StableDiffusionPipeline.from_pretrained("stable-diffusion-v1-5/stable-diffusion-v1-5", torch_dtype=torch.float16).to("cuda")。3. pipe(prompt="...")，圖在 .images[0]；要固定結果就給 generator。
現場示範：講師接著問 AI「生成的圖有我不要的東西（字、浮水印、人的手），怎麼讓它不要畫？」→ negative_prompt（第 12 頁 B2 會用到）。
S1 要裝固定版本的 diffusers 和 transformers，約 1 分；裝完如果 import 失敗，重新啟動工作階段再跑 S1。
-->

---

<div class="eyebrow">02 · Try（先用現成的）</div>

# 第一次生成：載入，再把企劃文字變成照片

<CellRef id="A1" kind="todo" prompt>在 A1 格，import <PromptBlank id="try.a1-pipe" hint="pipeline 名稱" /> pipeline。用這個 pipeline 從 Hugging Face 下載 <PromptBlank id="try.a1-model" hint="模型變數" /> 模型，精度設成 <PromptBlank id="try.a1-dtype" hint="精度" />（S1 存在 dtype），再搬到 <PromptBlank id="try.a1-gpu" hint="?" />PU 上（S1 的 device），存成 pipe。<br>
規則：只改 A1 的兩個 TODO；不要加別的 import；每行上面加一行中文註解。</CellRef>

<CellRef id="A2" kind="todo" prompt>在 A2 格，把 PROMPT 交給 pipe 的 <PromptBlank id="try.a2-arg" hint="參數名稱" /> 生成圖片，步數 STEPS，用 SEED 固定圖片生成的隨機性，把生成的第一張圖存成 img。<br>
規則：只改 A2 的 TODO；不要加 import；上面加一行中文註解。</CellRef>

<div class="grid gap-5 mt-2 items-center" style="grid-template-columns:minmax(0,0.42fr) minmax(0,1.58fr)">
<div>

<img class="photo" src="/lab14-run-brief.png" alt="SD1.5 生成的情境照：木頭桌面上有筆電、一杯咖啡和白色耳機充電盒（咖啡盤有明顯的變形）" style="width:100%;max-height:150px;object-fit:contain">

</div>
<div style="font-size:16px">

**企劃文字**：夏季新品：白色無線耳機，放在木頭書桌上，旁邊有咖啡和筆電，早晨窗光，溫暖、乾淨<br>
**PROMPT**：講師改寫的英文（S1 裡）

<div class="expect">上一版實跑（T4，2026-11-25）：下載 3.94 GB、載入 57 秒；512 × 512、25 步 4.8 秒，VRAM 峰值 2.81 GB。咖啡盤形狀怪：要人工審</div>

</div>
</div>

<!--
★ Try（8 分）：空格用第 8 頁 AI 的回答來填，填完再按複製（空格沒填會複製成「（空白）」）。
答案：A1：StableDiffusionPipeline、MODEL_ID、float16、G（GPU）。A2：prompt。
下載約 4 GB，全班一起下載可能比較慢：等的時候講第 6–7 頁的核對。A1 其他行已經寫好：把排程器換成 DPM-Solver（L13 B2 用過），25 步就夠清楚。
數字是上一版筆記本的實跑（同樣的模型和設定，當時關掉了 safety checker）；新版待整本 T4 重跑。
問學員：圖裡有沒有「不合理」的地方？（咖啡盤變形）→ 生成圖一定要人工看。
學員跟做：A1 約 2 分（下載）、A2 寫 2 分、跑約 5 秒。
-->

---

<div class="eyebrow">02 · Try · 預測</div>

# 先猜：企劃文字直接用中文丟進去，會怎樣？

<div class="grid grid-cols-[1fr_1fr] gap-6 mt-3" style="font-size:18px">
<div>

同一個種子、同樣步數，只把 PROMPT 換成中文的 BRIEF：

<table class="fill tight vlines mt-2">
<thead><tr><th style="width:38%"></th><th>你的答案</th></tr></thead>
<tbody>
<tr><td>先猜：會畫出什麼？</td><td class="blank"><FillIn id="zh.guess" hint="例：一樣的耳機照……" /></td></tr>
<tr><td>跑完：實際看到什麼？</td><td class="blank"><FillIn id="zh.saw" /></td></tr>
<tr><td>中文切成幾個 token？</td><td class="blank"><FillIn id="zh.tokens" hint="A3 印出的數字" /></td></tr>
</tbody>
</table>

<FillClear group="zh" />

</div>
<div>

<div class="node node--warm"><strong>為什麼？先記著</strong><small>答案在第 18–19 頁：用 CLIP 量「圖和這句話有多配」，中文那一句排最後</small></div>

</div>
</div>

<CellRef id="A3" kind="run">同一個種子，中文企劃 vs 英文提示詞並排；印出兩者各切成幾個 token</CellRef>

<div class="expect">待 T4 實跑（新的一格）</div>

<!--
★ 預測（3 分）：先寫預測再跑。預期：中文的圖和需求無關或很怪，因為 SD1.5 的文字編碼器（CLIP）是用英文網路資料訓練的；中文會被切成很多「看不懂」的小片段（token），太長還會被截掉（最多 77 個）。實際畫面以 A3 的輸出為準。
這一頁留一個問題給 Open：第 18–19 頁用 CLIP 分數回答。
學員跟做：A3 約 10 秒。
-->

---

<div class="eyebrow">03 · Adapt（調旋鈕）· 參數</div>

# 步數 × 指導強度 w：一次只改一個

<div class="grid grid-cols-[1.25fr_1fr] gap-6 mt-2">
<div>

<img class="photo" src="/lab14-run-param-grid.png" alt="三列四行的網格：列是 10、25、50 步，行是 w 等於 1、4、7.5、12；w 等於 1 的那一行畫面糊成一團，w 越大產品越清楚" style="width:100%;max-height:235px;object-fit:contain">
<div class="shot-cap">上一版實跑（T4，seed 0）：列＝10／25／50 步，行＝w 1／4／7.5／12</div>

</div>
<div style="font-size:17px">

- **步數**：25 步約 2.5–5 秒、50 步約 7.5 秒；25 步之後變化不大
- **w**（<code>guidance_scale</code>）：L13 的那一行；w＝1 一整行都糊，也最快
- **seed**：同 seed ＋ 同設定 → 同一張圖（L13 B1）
- **負面提示詞**：下一頁

</div>
</div>

<CellRef id="B1" kind="run">同一個種子，步數 10／25／50 × w 1／4／7.5／12，共 12 張；每格標秒數</CellRef>

<div class="takeaway mt-2">一次只改一個參數，才知道是哪個參數造成的改變。</div>

<!--
★ 參數（5 分）：先問：L13 看過 w＝1 的跑鞋，這裡會怎樣？（一樣糊）。SD1.5 的預設 w 是 7.5，比 DiT 的 4 大：不同模型的「剛好」不一樣，要自己掃。
學員跟做：B1 約 1 分。
-->

---

<div class="eyebrow">03 · Adapt · 負面提示詞</div>

# 負面提示詞：叫它不要畫什麼

<div class="grid grid-cols-[1fr_1.1fr] gap-6 mt-2">
<div><img class="photo" src="/lab14-run-negative.png" alt="兩張圖：左邊沒有負面提示，水瓶上有文字；右邊加了負面提示，文字不見了，畫面也比較清楚" style="width:100%"><div class="shot-cap">上一版實跑（T4，seed 1、w＝7.5）：左邊瓶身有字，右邊沒有</div></div>
<div style="font-size:18px">

- 第 8 頁的現場追問：AI 告訴你 pipe 的哪一個參數管這件事（填進 B2 的空格）
- 今天的 NEG：<code>people, hands, text, watermark, blurry</code>
- B2 最後多跑一次 w＝1：有沒有負面提示詞，兩張圖並排；一樣嗎？為什麼 → 第 21 頁

</div>
</div>

<CellRef id="B2" kind="todo" prompt>在 B2 格，用同一個 PROMPT、步數 STEPS，用 SEED + 1 固定圖片生成的隨機性，再把 NEG 交給 pipe 的 <PromptBlank id="adapt.b2-arg" hint="參數名稱" />，把生成的第一張圖存成 with_neg。<br>
規則：只改 B2 的 TODO；不要加 import；上面加一行中文註解。</CellRef>

<div class="expect">T4 實跑（2026-12-07）：w＝1 的兩張圖最大差異 0：一模一樣</div>

<!--
★ 負面提示詞（5 分）：答案：negative_prompt。L02 留下的問題：「負面提示詞有時候沒作用」，這一格最後就是答案的伏筆：w＝1 時兩張圖一模一樣（2026-12-07 T4 實跑：最大差異 0），第 21 頁解釋為什麼。
學員跟做：B2 寫 2 分、跑約 20 秒。
-->

---

<div class="eyebrow">03 · Adapt · img2img</div>

# img2img（以圖生圖）：strength＝要加多少雜訊

<img class="photo" src="/lab14-run-img2img.png" alt="五張圖：原圖、strength 0.3、0.5 幾乎一樣，0.7 出現閃亮的光點，0.9 變成另一張構圖" style="width:100%;max-height:215px;object-fit:contain">
<div class="shot-cap">上一版實跑（T4，seed 0、25 步，實際跑 7／12／17／22 步），提示詞要「冬天」</div>

<div class="grid grid-cols-3 gap-4 mt-1" style="font-size:16px">
<div class="node"><strong>strength 小（0.3、0.5）</strong><small>雜訊太少：幾乎改不動</small></div>
<div class="node node--primary"><strong>0.7</strong><small>開始改，但這次只多了光點，沒有雪</small></div>
<div class="node node--warm"><strong>strength 大（0.9）</strong><small>幾乎變回純雜訊：構圖也換了</small></div>
</div>

<CellRef id="B3" kind="run">A2 的情境照當起點，strength 0.3／0.5／0.7／0.9 換成冬天；印出實際走的步數</CellRef>

<div class="takeaway mt-2">和 L12 一樣：部分加噪再去噪；實際走的步數 ≈ strength × 步數。</div>

<!--
★ img2img（4 分）：常見誤解：strength 是「風格強度」。它是「從第幾步開始去噪」：strength 0.3、25 步 → 只走最後約 7 步。L12 用同樣的想法把瑕疵「修掉」，今天用來換風格。img2img 共用 pipe 的權重（pipe.components），不多佔 VRAM。
學員跟做：B3 約 20 秒。
-->

---

<div class="eyebrow">04 · Open（打開黑盒子）· 組成</div>

# 打開 pipeline：L11 的那一步，條件換成文字

<div class="grid gap-5 mt-1 items-center" style="grid-template-columns:minmax(0,1.25fr) minmax(0,1fr)">
<div>

<DenoiseStep scheduler />

</div>
<div style="font-size:14px">

- **U-Net**＝Noise Predicter：L11 的 U-Net（L13 是 transformer）
- 多吃一段**文字**：提示詞先變成 77 個向量（第 16–17 頁），每一層都去「查」（第 20 頁）
- **scheduler**：A1 換成 DPM-Solver，不加新的 z
- 多一塊 **vae**：下一頁

<div class="muted" style="font-size:13px">圖是 L11 的（示意）：SD 其實在壓過的小圖上做</div>

</div>
</div>

<CellRef id="C1" kind="run">列出零件；印出 U-Net 的參數量、輸入通道、潛在大小，文字向量的 shape</CellRef>

<div class="expect">上一版實跑（T4）：U-Net 860M 參數、輸入通道 4、潛在 64 × 64；文字編碼器輸出 (1, 77, 768)</div>

<!--
★ 組成（4 分）：指著圖：和 L13 第 13 頁同一張，transformer 換回 U-Net，類別 y 換成文字。學員在 C1 看到的零件：vae、text_encoder、tokenizer、unet、scheduler，還有 safety_checker（風險頁再說）。
(1, 77, 768)：1 句提示詞、最多 77 個 token、每個 token 768 個數字。
學員跟做：C1 幾秒。
-->

---

<div class="eyebrow">04 · Open · 潛在空間（回顧 L07、L13）</div>

# 四個零件，都在 VAE 壓過的小圖上做

<svg viewBox="0 0 760 300" style="width:100%;max-height:285px" role="img" aria-label="中間淡藍色區域是潛在空間 4 乘 64 乘 64。上排訓練：照片經 VAE 編碼成 z0，加雜訊得到 z_t，U-Net 加上文字猜雜訊。下排生成：純雜訊 z_T 經 U-Net 和 scheduler 走 25 步得到 z0，VAE 解碼成 512 乘 512 的情境照。上方的文字編碼器把提示詞變成 77 乘 768 的向量，送進兩排的 U-Net">
  <defs><marker id="lt-a" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--muted-text)"/></marker></defs>
  <rect x="184" y="4" width="412" height="292" rx="12" fill="var(--soft-blue)" opacity="0.7"/>
  <text x="390" y="24" text-anchor="middle" style="font-size:15px;font-weight:700" fill="var(--primary)">潛在空間：4 × 64 × 64（16,384 個數字）</text>
  <text x="12" y="24" style="font-size:14px;font-weight:700" fill="var(--muted-text)">訓練（SD 作者做的）</text>
  <text x="604" y="24" style="font-size:14px" fill="var(--muted-text)">像素：512 × 512 × 3</text>
  <text x="12" y="172" style="font-size:14px;font-weight:700" fill="var(--muted-text)">生成（我們跑的）</text>
  <image href="/taipei-street.jpg" x="12" y="38" width="100" height="90" preserveAspectRatio="xMidYMid slice"/>
  <text x="62" y="146" text-anchor="middle" style="font-size:13px">照片＋說明文字</text>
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
  <text x="547" y="80" text-anchor="middle" style="font-size:13px;font-weight:700">U-Net＋文字</text>
  <text x="547" y="101" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">猜 ε（MSE）</text>
  <rect x="612" y="56" width="140" height="58" rx="9" fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-width="2"/>
  <text x="682" y="80" text-anchor="middle" style="font-size:13px;font-weight:700">文字編碼器（CLIP）</text>
  <text x="682" y="101" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">提示詞 → 77 × 768</text>
  <line x1="612" y1="85" x2="594" y2="85" stroke="var(--warm-accent)" stroke-width="2" marker-end="url(#lt-a)"/>
  <path d="M682,116 C682,160 360,150 345,206" fill="none" stroke="var(--warm-accent)" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#lt-a)"/>
  <image href="/noise-gray-eps.png" x="200" y="186" width="88" height="88" style="image-rendering:pixelated"/>
  <text x="244" y="291" text-anchor="middle" style="font-size:13px">z_T：純雜訊</text>
  <line x1="292" y1="230" x2="384" y2="230" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#lt-a)"/>
  <text x="338" y="222" text-anchor="middle" style="font-size:13px;font-weight:700">U-Net</text>
  <text x="338" y="252" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">＋scheduler</text>
  <text x="338" y="268" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">走 25 步</text>
  <image href="/lab07-sd-latent-channels.png" x="390" y="186" width="88" height="88"/>
  <text x="434" y="291" text-anchor="middle" style="font-size:13px">z₀</text>
  <line x1="480" y1="230" x2="604" y2="230" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#lt-a)"/>
  <polygon points="608,206 658,190 658,270 608,254" fill="var(--soft-teal)" stroke="var(--secondary)" stroke-width="2"/>
  <text x="633" y="235" text-anchor="middle" style="font-size:13px;font-weight:700" fill="var(--secondary)">解碼</text>
  <line x1="660" y1="230" x2="668" y2="230" stroke="var(--muted-text)" stroke-width="2"/>
  <image href="/lab14-run-brief.png" x="670" y="190" width="84" height="84"/>
  <text x="712" y="291" text-anchor="middle" style="font-size:13px">512 × 512 的圖</text>
</svg>

<div class="shot-cap">街景和 4 個通道是 L07 的實跑：就是 SD 的這個 VAE；情境照是 A2 的輸出（上一版實跑）</div>

<div class="grid grid-cols-2 gap-4 mt-1" style="font-size:15px">
<div class="node"><strong>為什麼要壓</strong><small>512 × 512 × 3 ＝ 786,432 個數字；4 × 64 × 64 只剩 16,384 個（1/48，L07）：512px 才跑得動 T4</small></div>
<div class="node node--warm"><strong>只有文字編碼器是新的</strong><small>VAE（L07）、U-Net（L06、L11）、scheduler（L11、L13）都學過；CLIP：下兩頁</small></div>
</div>

<!--
★ 潛在空間（3 分）：和 L13 第 14 頁是同一張圖，三個地方不一樣：小圖是 64 × 64（L13 的 DiT 是 32 × 32）、去噪的是 U-Net、多了一個文字編碼器。這一次街景的 4 個通道不是示意：L07 用的就是 SD1.5 的 VAE。
上排是 SD 作者訓練時做的：網路上的「圖＋說明文字」配對，圖壓成 z₀ 加噪，U-Net 看著文字猜雜訊。下排是我們跑的：生成時用不到編碼器。
常見誤解：SD 在像素上去噪。U-Net 只看 4 × 64 × 64（C1 印出的 in_channels 4、sample_size 64）。
-->

---

<div class="eyebrow">04 · Open · CLIP 1</div>

# CLIP：一個空間裡，同時放文字和圖

<div class="grid grid-cols-[1.15fr_1fr] gap-5 mt-1 items-center">
<div>

<svg viewBox="0 0 470 330" style="width:100%;max-height:270px" role="img" aria-label="三維座標軸的示意圖。從原點射出三對同色箭頭：藍色一對指向右上，終點是耳機照片和 headphones 這個詞；橘色一對指向左上，終點是背包照片和 backpack；綠色一對指向右下，終點是馬克杯照片和 mug。同一對的兩支箭頭方向幾乎一樣，不同對的方向差很多。">
  <defs>
    <marker id="c3-b" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--primary)"/></marker>
    <marker id="c3-o" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--warm-accent)"/></marker>
    <marker id="c3-g" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--secondary)"/></marker>
    <marker id="c3-ax" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#9aa5b4"/></marker>
  </defs>
  <line x1="200" y1="200" x2="455" y2="200" stroke="#9aa5b4" stroke-width="1.5" marker-end="url(#c3-ax)"/>
  <line x1="200" y1="200" x2="200" y2="14" stroke="#9aa5b4" stroke-width="1.5" marker-end="url(#c3-ax)"/>
  <line x1="200" y1="200" x2="90" y2="300" stroke="#9aa5b4" stroke-width="1.5" marker-end="url(#c3-ax)"/>
  <text x="418" y="220" style="font-size:14px;font-family:'Noto Sans TC'" fill="var(--muted-text)">維度 1</text>
  <text x="208" y="24" style="font-size:14px;font-family:'Noto Sans TC'" fill="var(--muted-text)">維度 2</text>
  <text x="40" y="318" style="font-size:14px;font-family:'Noto Sans TC'" fill="var(--muted-text)">維度 3</text>
  <line x1="200" y1="200" x2="345" y2="78" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#c3-b)"/>
  <line x1="200" y1="200" x2="368" y2="108" stroke="var(--primary)" stroke-width="2.5" stroke-dasharray="6 4" marker-end="url(#c3-b)"/>
  <image href="/clip-headphones.jpg" x="320" y="10" width="62" height="62"/>
  <rect x="320" y="10" width="62" height="62" fill="none" stroke="var(--primary)" stroke-width="2"/>
  <text x="374" y="122" style="font-size:16px;font-family:monospace" fill="var(--primary)">"headphones"</text>
  <line x1="200" y1="200" x2="92" y2="84" stroke="var(--warm-accent)" stroke-width="2.5" marker-end="url(#c3-o)"/>
  <line x1="200" y1="200" x2="128" y2="70" stroke="var(--warm-accent)" stroke-width="2.5" stroke-dasharray="6 4" marker-end="url(#c3-o)"/>
  <image href="/clip-backpack.jpg" x="30" y="30" width="62" height="62"/>
  <rect x="30" y="30" width="62" height="62" fill="none" stroke="var(--warm-accent)" stroke-width="2"/>
  <text x="96" y="58" style="font-size:16px;font-family:monospace" fill="var(--warm-accent)">"backpack"</text>
  <line x1="200" y1="200" x2="322" y2="268" stroke="var(--secondary)" stroke-width="2.5" marker-end="url(#c3-g)"/>
  <line x1="200" y1="200" x2="286" y2="290" stroke="var(--secondary)" stroke-width="2.5" stroke-dasharray="6 4" marker-end="url(#c3-g)"/>
  <image href="/clip-mug.jpg" x="326" y="240" width="62" height="62"/>
  <rect x="326" y="240" width="62" height="62" fill="none" stroke="var(--secondary)" stroke-width="2"/>
  <text x="218" y="318" style="font-size:16px;font-family:monospace" fill="var(--secondary)">"mug"</text>
  <circle cx="200" cy="200" r="4" fill="var(--text)"/>
</svg>

</div>
<div style="font-size:17px">

- 兩個編碼器：圖 → 512 個數字、文字 → 512 個數字，放進**同一個空間**
- 實線＝圖，虛線＝文字；**同色＝同一對**
- 訓練：「圖＋說明文字」配對，同一對拉近、不同對推開：**對比式學習**（contrastive learning）
- SD 借用 CLIP 的**文字**編碼器，把提示詞變成向量

</div>
</div>

<div class="takeaway mt-2">訓練完，「耳機的照片」和 "headphones" 這個詞，會指向差不多的方向。</div>

<div class="src">示意：真正是 512 維，這裡只畫 3 維，位置不是實測。照片：用 SD1.5 生成的虛構商品照。Radford et al., CLIP, 2021（S2）</div>

<!--
★ CLIP 1（4 分）：先指同一個顏色：藍色的照片和藍色的 "headphones" 幾乎同方向；再指不同顏色：耳機和馬克杯差很遠。訓練時，一批 N 對圖文做成 N × N 的表，對角線（同一對）拉近、其他格推遠；圖上每一種顏色就是對角線上的一格。
CLIP 不會生成圖，它只會「比對」。CLIP 用英文網路資料訓練：中文提示詞的向量不可靠（第 10 頁的伏筆，第 18–19 頁量給你看）。
-->

---

<div class="eyebrow">04 · Open · CLIP 2</div>

# 餘弦相似度（cosine similarity）：先變單位向量，再內積

<div class="grid grid-cols-2 gap-6 mt-1">
<div>

<svg viewBox="0 0 330 215" style="width:100%;max-height:165px" role="img" aria-label="二維座標上的單位圓。圖的向量 (3, 4) 除以長度 5 變成 (0.6, 0.8)，文字的向量 (4, 3) 變成 (0.8, 0.6)，兩支箭頭都落在半徑 1 的圓上，中間夾角 θ 很小，cos θ 等於 0.96。">
  <defs>
    <marker id="cs-b" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--primary)"/></marker>
    <marker id="cs-ax" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#9aa5b4"/></marker>
  </defs>
  <line x1="30" y1="195" x2="215" y2="195" stroke="#9aa5b4" stroke-width="1.5" marker-end="url(#cs-ax)"/>
  <line x1="30" y1="195" x2="30" y2="12" stroke="#9aa5b4" stroke-width="1.5" marker-end="url(#cs-ax)"/>
  <path d="M30,45 A150,150 0 0 1 180,195" fill="none" stroke="#9aa5b4" stroke-width="1.5" stroke-dasharray="4 4"/>
  <text x="150" y="58" style="font-size:13px;font-family:'Noto Sans TC'" fill="var(--muted-text)">長度＝1 的圓</text>
  <line x1="30" y1="195" x2="120" y2="75" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#cs-b)"/>
  <line x1="30" y1="195" x2="150" y2="105" stroke="var(--primary)" stroke-width="2.5" stroke-dasharray="6 4" marker-end="url(#cs-b)"/>
  <path d="M62,153 A52,52 0 0 1 72,164" fill="none" stroke="var(--text)" stroke-width="1.5"/>
  <text x="74" y="152" style="font-size:15px" fill="var(--text)">θ</text>
  <text x="40" y="28" style="font-size:14px;font-family:'Noto Sans TC'" fill="var(--primary)">圖 (3,4)÷5＝(0.6, 0.8)</text>
  <text x="166" y="108" style="font-size:14px;font-family:'Noto Sans TC'" fill="var(--primary)">文字 (4,3)÷5</text>
  <text x="166" y="126" style="font-size:14px;font-family:'Noto Sans TC'" fill="var(--primary)">＝(0.8, 0.6)</text>
  <text x="186" y="170" style="font-size:15px;font-family:'Noto Sans TC'" fill="var(--text)">cos θ ＝ 0.6×0.8</text>
  <text x="192" y="190" style="font-size:15px;font-family:'Noto Sans TC'" fill="var(--text)">＋0.8×0.6 ＝ <tspan font-weight="bold">0.96</tspan></text>
</svg>
<div class="shot-cap" style="margin-top:0">照著算：先除以長度（變成長度 1），再內積</div>

</div>
<div style="font-size:17px">

- 方向一樣 → 1，垂直 → 0，相反 → −1
- 只看方向、不看長度：所以先除以長度
- 很多張圖 × 很多句話：每一對都算一次，排成一張表 &#91;圖數, 文字數&#93;

</div>
</div>

<CellRef id="C2" kind="todo" prompt>在 C2 格 clip_sim() 的 TODO 寫「餘弦相似度」。一步一行，存成冒號前的變數名稱。<br>
1. im：圖的向量 out.image_embeds 除以自己的長度（norm，最後一維，keepdim）<br>
2. tx：文字的向量 out.text_embeds，同樣除以自己的長度<br>
3. 回傳：im 和 tx 每一對都做內積（矩陣乘法，tx 轉置），搬回 CPU<br>
規則：只改 C2 的 TODO；不要加 import；每行上面加一行中文註解。</CellRef>

<div class="expect">上一版實跑（T4，seed 0）：3 × 3 表每一列都是對角線最大（0.293、0.299、0.344）</div>

<!--
★ CLIP 2（5 分）：先看圖：(3, 4) 和 (4, 3) 長度都是 5，除以 5 之後落在長度＝1 的圓上，內積 0.96，就是夾角 θ 的 cos。ML 課學過內積和距離；這裡只看方向、不看長度。
C2 的答案：im = out.image_embeds / out.image_embeds.norm(dim=-1, keepdim=True)；tx 同理；return (im @ tx.T).cpu()。
CLIP 的分數不是「好不好看」，而是「圖和這句話的方向有多接近」；比相對大小，不看絕對值（0.3 已經算高）。
學員跟做：C2 寫 2 分（下載 CLIP 約 600 MB）、跑約 10 秒。
-->

---

<div class="eyebrow">04 · Open · 練習</div>

# 練習：同一張耳機圖，哪一句最配？

<div class="muted" style="font-size:16px"><b>照著做</b>：在 C2 印出的 3 × 3 表找「圖2」那一列，最大的那一格就是它最配的句子。<br>現在換成右邊這張 A2 的耳機圖配四句：先寫預測排名（1＝最高），再執行 C3 填實際分數。</div>

<div class="grid gap-4 mt-1 items-start" style="grid-template-columns:minmax(0,1fr) 200px">
<div>

<table class="fill tight vlines">
<thead><tr><th style="width:46%">文字</th><th style="width:16%">預測排名</th><th>實際分數</th></tr></thead>
<tbody>
<tr><td><code>white wireless earbuds on a desk</code></td><td class="blank"><FillIn id="clip.r1" /></td><td class="blank"><FillIn id="clip.s1" hint="例：0.＿＿＿……" /></td></tr>
<tr><td><code>black wireless earbuds on a desk</code></td><td class="blank"><FillIn id="clip.r2" /></td><td class="blank"><FillIn id="clip.s2" /></td></tr>
<tr><td><code>white wired headphones on a desk</code></td><td class="blank"><FillIn id="clip.r3" /></td><td class="blank"><FillIn id="clip.s3" /></td></tr>
<tr><td>白色無線耳機放在書桌上</td><td class="blank"><FillIn id="clip.r4" /></td><td class="blank"><FillIn id="clip.s4" /></td></tr>
</tbody>
</table>

</div>
<div><img class="photo" src="/lab14-run-brief.png" alt="A2 生成的情境照：木頭桌上有筆電、咖啡杯和白色耳機充電盒" style="width:200px"><div class="shot-cap">四句都和這張圖比（A2，seed 0；C3 會再印一次）</div></div>
</div>

<FillClear group="clip" />

<CellRef id="C3" kind="run">先顯示這張耳機圖，再配四句，印出每一句的餘弦相似度</CellRef>

<div class="muted mt-1" style="font-size:16px">想一想：差一個字（white／black）分數差多少？中文那一句排第幾？和第 10 頁的猜測一樣嗎？</div>

<!--
★ 練習（5 分）：個人作業、不收回。重點是發現：只差一個顏色詞，分數差多少；中文句子排第幾（預期最低，因為 CLIP 用英文資料訓練）。
學員跟做：C3 幾秒。
-->

---
hostOnly: true
---

<div class="eyebrow">04 · Open · 練習解答</div>

# 練習解答：差一個字，分數差多少

<table class="vlines" style="font-size:18px">
<thead><tr><th style="width:52%">文字</th><th>上一版 T4 實跑分數（seed 0）</th></tr></thead>
<tbody>
<tr><td><code>white wireless earbuds on a desk</code></td><td>0.293（1）</td></tr>
<tr><td><code>black wireless earbuds on a desk</code></td><td>0.270（2）</td></tr>
<tr><td><code>white wired headphones on a desk</code></td><td>0.263（3）</td></tr>
<tr><td>白色無線耳機放在書桌上</td><td>0.170（4）</td></tr>
</tbody>
</table>

<div class="takeaway mt-4">怎麼判斷：看排名，不看絕對值。只差一個字，分數只差約 0.02；中文句子排最後（0.170）：這就是第 10 頁「中文企劃畫不出來」的原因，提示詞要寫英文。</div>

<!--
★ 解答（2 分）：數字來自講師上一版的 T4 實跑（lab-runs.md，seed 0）；新版重跑後以 C3 的輸出為準。學員的 seed 不同，分數會略有差異。
-->

---

<div class="eyebrow">04 · Open · 交叉注意力</div>

# 文字怎麼進 U-Net：圖的每一塊去「查」每一個字

<svg viewBox="0 0 800 250" style="width:100%;max-height:270px" class="mt-1" role="img" aria-label="兩步示意圖。左邊第 1 步比對：去雜訊做到一半、模糊有雜訊的潛在圖（桌上的筆電、咖啡、耳機盒，耳機盒的位置還是木頭色），右下耳機盒那一塊框起來當 Query，連線到 4 個字 white、wireless、earbuds、desk 的 Key，權重 0.2、0.1、0.6、0.1，earbuds 的線最粗。右邊第 2 步加回去：4 個字的 Value 向量乘上權重、加總，加回那一塊，那一塊變成白色的耳機盒。">
  <defs><marker id="kva" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--primary)"/></marker></defs>
  <text x="6" y="18" style="font-size:15px;font-weight:700" fill="var(--primary)">① 比對：這一塊要從哪幾個字拿資訊？</text>
  <image href="/lab14-attn-latent.png" x="10" y="40" width="152" height="152"/>
  <g stroke="#fff" stroke-width="0.8" opacity="0.7"><line x1="48" y1="40" x2="48" y2="192"/><line x1="86" y1="40" x2="86" y2="192"/><line x1="124" y1="40" x2="124" y2="192"/><line x1="10" y1="78" x2="162" y2="78"/><line x1="10" y1="116" x2="162" y2="116"/><line x1="10" y1="154" x2="162" y2="154"/></g>
  <rect x="124" y="116" width="38" height="38" fill="none" stroke="var(--warm-accent)" stroke-width="3"/>
  <text x="10" y="210" style="font-size:12px" fill="var(--muted-text)">去雜訊到一半（A2 情境照，示意）</text>
  <text x="10" y="228" style="font-size:13px" fill="var(--text)">框起來這一塊＝<tspan font-weight="700">Query</tspan>（查詢）</text>
  <g stroke="var(--primary)" stroke-dasharray="5 3"><line x1="162" y1="135" x2="328" y2="49" stroke-width="2"/><line x1="162" y1="135" x2="328" y2="93" stroke-width="1"/><line x1="162" y1="135" x2="328" y2="137" stroke-width="4"/><line x1="162" y1="135" x2="328" y2="181" stroke-width="1"/></g>
  <g style="font-size:15px" fill="var(--text)"><text x="262" y="77" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke">0.2</text><text x="262" y="104" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke">0.1</text><text x="262" y="130" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke" font-weight="700">0.6</text><text x="262" y="157" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke">0.1</text></g>
  <rect x="330" y="34" width="86" height="30" rx="6" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="1.2"/><text x="373" y="54" text-anchor="middle" style="font-size:14px" fill="var(--text)">white</text><rect x="330" y="78" width="86" height="30" rx="6" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="1.2"/><text x="373" y="98" text-anchor="middle" style="font-size:14px" fill="var(--text)">wireless</text><rect x="330" y="122" width="86" height="30" rx="6" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="2.5"/><text x="373" y="142" text-anchor="middle" style="font-size:14px;font-weight:700" fill="var(--text)">earbuds</text><rect x="330" y="166" width="86" height="30" rx="6" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="1.2"/><text x="373" y="186" text-anchor="middle" style="font-size:14px" fill="var(--text)">desk</text>
  <text x="250" y="222" style="font-size:13px" fill="var(--primary)">提示詞的每個字＝<tspan font-weight="700">Key</tspan>（索引）</text>
  <line x1="436" y1="10" x2="436" y2="244" stroke="#d6d6d6"/>
  <text x="450" y="18" style="font-size:15px;font-weight:700" fill="var(--primary)">② 加回去：照權重混合 Value</text>
  <rect x="456" y="34" width="86" height="30" rx="6" fill="#fff" stroke="var(--primary)" stroke-width="1.2"/><rect x="464" y="51" width="8" height="9" fill="var(--primary)" opacity="0.7"/><rect x="476" y="53" width="8" height="7" fill="var(--primary)" opacity="0.7"/><rect x="488" y="47" width="8" height="13" fill="var(--primary)" opacity="0.7"/><rect x="500" y="52" width="8" height="8" fill="var(--primary)" opacity="0.7"/><rect x="512" y="40" width="8" height="20" fill="var(--primary)" opacity="0.7"/><rect x="524" y="41" width="8" height="19" fill="var(--primary)" opacity="0.7"/><rect x="456" y="78" width="86" height="30" rx="6" fill="#fff" stroke="var(--primary)" stroke-width="1.2"/><rect x="464" y="84" width="8" height="20" fill="var(--primary)" opacity="0.7"/><rect x="476" y="87" width="8" height="17" fill="var(--primary)" opacity="0.7"/><rect x="488" y="93" width="8" height="11" fill="var(--primary)" opacity="0.7"/><rect x="500" y="96" width="8" height="8" fill="var(--primary)" opacity="0.7"/><rect x="512" y="84" width="8" height="20" fill="var(--primary)" opacity="0.7"/><rect x="524" y="99" width="8" height="5" fill="var(--primary)" opacity="0.7"/><rect x="456" y="122" width="86" height="30" rx="6" fill="#fff" stroke="var(--primary)" stroke-width="2.5"/><rect x="464" y="131" width="8" height="17" fill="var(--primary)" opacity="0.7"/><rect x="476" y="130" width="8" height="18" fill="var(--primary)" opacity="0.7"/><rect x="488" y="143" width="8" height="5" fill="var(--primary)" opacity="0.7"/><rect x="500" y="129" width="8" height="19" fill="var(--primary)" opacity="0.7"/><rect x="512" y="135" width="8" height="13" fill="var(--primary)" opacity="0.7"/><rect x="524" y="136" width="8" height="12" fill="var(--primary)" opacity="0.7"/><rect x="456" y="166" width="86" height="30" rx="6" fill="#fff" stroke="var(--primary)" stroke-width="1.2"/><rect x="464" y="184" width="8" height="8" fill="var(--primary)" opacity="0.7"/><rect x="476" y="177" width="8" height="15" fill="var(--primary)" opacity="0.7"/><rect x="488" y="187" width="8" height="5" fill="var(--primary)" opacity="0.7"/><rect x="500" y="187" width="8" height="5" fill="var(--primary)" opacity="0.7"/><rect x="512" y="187" width="8" height="5" fill="var(--primary)" opacity="0.7"/><rect x="524" y="170" width="8" height="22" fill="var(--primary)" opacity="0.7"/>
  <g style="font-size:15px" fill="var(--text)"><text x="548" y="55">×0.2</text><text x="548" y="99">×0.1</text><text x="548" y="143" font-weight="700">×0.6</text><text x="548" y="187">×0.1</text></g>
  <g stroke="var(--primary)"><line x1="590" y1="49" x2="618" y2="102" stroke-width="2"/><line x1="590" y1="93" x2="618" y2="107" stroke-width="1.2"/><line x1="590" y1="137" x2="618" y2="113" stroke-width="3"/><line x1="590" y1="181" x2="618" y2="118" stroke-width="1.2"/></g>
  <circle cx="636" cy="110" r="18" fill="#fff" stroke="var(--primary)" stroke-width="1.5"/>
  <text x="636" y="116" text-anchor="middle" style="font-size:18px" fill="var(--primary)">Σ</text>
  <line x1="654" y1="110" x2="736" y2="110" stroke="var(--primary)" stroke-width="1.6" marker-end="url(#kva)"/>
  <text x="695" y="102" text-anchor="middle" style="font-size:18px;font-weight:700" fill="var(--primary)">＋</text>
  <image href="/lab14-attn-after.png" x="744" y="88" width="44" height="44"/>
  <rect x="744" y="88" width="44" height="44" fill="none" stroke="var(--warm-accent)" stroke-width="3"/>
  <text x="766" y="150" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">這一塊</text>
  <text x="766" y="166" text-anchor="middle" style="font-size:12px;font-weight:700" fill="var(--warm-accent)">變耳機</text>
  <text x="456" y="222" style="font-size:13px" fill="var(--primary)">每個字的向量＝<tspan font-weight="700">Value</tspan>（內容）</text>
  <text x="456" y="240" style="font-size:12px" fill="var(--muted-text)">權重示意，不是實跑數值</text>
</svg>

<div class="mt-1" style="font-size:16px;text-align:center">這一塊 ← 這一塊 ＋ <b style="color:var(--primary)">(0.2·V<sub>white</sub> ＋ 0.1·V<sub>wireless</sub> ＋ 0.6·V<sub>earbuds</sub> ＋ 0.1·V<sub>desk</sub>)</b></div>

<div class="takeaway mt-3">文字不是只在開頭加一次：U-Net 的很多層、每一步，都讓每一塊圖去查一次文字。</div>

<div class="src">注意力（attention）的計算方式在 L17 教；今天只要這張圖</div>

<!--
★ 交叉注意力（3 分）：cross-attention（交叉注意力）。兩步講。① 比對：框起來的這一塊（Query）拿去和提示詞每個字的 Key 比，得到一組權重（合起來是 1）；權重是模型學出來的投影決定的，不是看字面。② 加回去：用這組權重把每個字的 Value 向量混在一起，加回這一塊。左圖是 A2 那張情境照加模糊和雜訊（示意：去雜訊做到一半），耳機盒故意調成木頭色：「白色耳機」不在圖裡，是從 earbuds、white 的 Value 加回來的；右邊的「這一塊」是示意，不是實算。權重與向量長條都是示意。實際有 77 個字的位置，這裡只畫 4 個。和 L13 對照：類別向量是「整張圖加同一個向量」；文字是「每一塊各自決定要聽哪個字」。
-->

---

<div class="eyebrow">04 · Open · 回顧 L13 CFG</div>

# 負面提示詞：換掉 CFG 那一行的 ε_uncond

<div class="node node--primary" style="font-size:21px;padding:8px;text-align:center">ε ＝ <s style="color:var(--muted-text)">ε_uncond</s> <b style="color:var(--warm-accent)">ε_neg</b> ＋ w ·（ε_cond − <b style="color:var(--warm-accent)">ε_neg</b>）</div>

<div class="grid gap-5 mt-2 items-center" style="grid-template-columns:minmax(0,0.85fr) minmax(0,1.15fr)">
<div style="font-size:16px">

- ε_neg：給「負面提示詞」時 U-Net 猜的雜訊（沒給就是空字串，等於 ε_uncond）
- 讀作：「從**不要的東西**出發，朝提示詞走 w 倍」＝ 離開不要的東西
- w＝1：ε＝ε_cond，ε_neg 完全不參與 → **沒有作用**（B2 最後那兩張圖）

<div class="muted mt-1" style="font-size:14px">箭頭＝照這個猜測，x_t 會被推往哪裡（L13 第 19 頁）；示意圖，真的空間有 16,384 維</div>

</div>
<div>

<svg viewBox="0 0 430 275" style="width:100%;max-height:255px" role="img" aria-label="二維示意：灰色大橢圓是所有的圖，裡面下方的橘色小橢圓是有字、有浮水印的圖，右上的藍色小橢圓是乾淨的耳機照。左下的點是 x_t。灰色箭頭照 epsilon neg 走，指向有字的區域；藍色箭頭照 epsilon cond 走，偏向耳機照。兩個箭頭尖端之間的差，延長 4 倍，落在乾淨的耳機照區域裡，離有字的區域越來越遠">
  <defs>
  <marker id="n-g" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--muted-text)"/></marker>
  <marker id="n-b" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--primary)"/></marker>
  <marker id="n-w" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--warm-accent)"/></marker>
  </defs>
  <g style="font-size:14px">
  <ellipse cx="250" cy="125" rx="170" ry="110" fill="#f1f1f1" stroke="#bdbdbd" stroke-width="1.5"/>
  <text x="400" y="150" text-anchor="end" fill="var(--muted-text)">所有的圖</text>
  <ellipse cx="210" cy="212" rx="50" ry="20" fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-width="1.5" stroke-dasharray="4 3"/>
  <text x="262" y="232" fill="var(--warm-accent)" style="font-size:13px;font-weight:700">有字、浮水印、手</text>
  <ellipse cx="255" cy="62" rx="62" ry="36" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="2"/>
  <image href="/clip-headphones.jpg" x="284" y="48" width="28" height="28"/>
  <text x="318" y="36" fill="var(--primary)" style="font-weight:700">乾淨的耳機照</text>
  <circle cx="40" cy="250" r="7" fill="var(--text)"/>
  <text x="54" y="270" fill="var(--text)">x_t（還很髒）</text>
  <line x1="40" y1="250" x2="175" y2="208" stroke="var(--muted-text)" stroke-width="2.5" marker-end="url(#n-g)"/>
  <text x="92" y="248" fill="var(--muted-text)" style="font-weight:700">ε_neg</text>
  <line x1="40" y1="250" x2="190" y2="160" stroke="var(--primary)" stroke-width="2.5" marker-end="url(#n-b)"/>
  <text x="44" y="212" fill="var(--primary)" style="font-weight:700">ε_cond</text>
  <line x1="175" y1="208" x2="235" y2="56" stroke="var(--warm-accent)" stroke-width="2.5" stroke-dasharray="6 4" marker-end="url(#n-w)"/>
  <line x1="175" y1="208" x2="190" y2="160" stroke="var(--warm-accent)" stroke-width="4"/>
  <g fill="var(--warm-accent)" style="font-size:13px;font-weight:700">
  <circle cx="175" cy="208" r="4"/>
  <circle cx="190" cy="160" r="4"/><text x="196" y="166">w＝1</text>
  <circle cx="235" cy="56" r="5"/><text x="232" y="128">w＝7.5</text>
  </g>
  </g>
</svg>

</div>
</div>

<div class="takeaway mt-1">負面提示詞不是「禁止清單」，而是 CFG 的起點；所以只有 w ＞ 1 才有用。</div>

<!--
★ 負面提示詞（3 分）：L13 第 19 頁同一張圖，只把灰色箭頭換成 ε_neg：它指向「有字、有浮水印」的那一區。從那裡朝提示詞走 w 倍，就是「往要的方向走、同時離開不要的東西」。
回答 L02 留下的問題和 B2 最後那兩張圖：w＝1 時式子等於 ε_cond，ε_neg 不出現，diffusers 乾脆只算一次（所以 w＝1 也最快）。
二維只是示意；「w＝7.5」是 SD1.5 的預設，圖上的位置不是實測。
-->

---

<div class="eyebrow">04 · Open · 練習（不用 AI）</div>

# 練習：在平面上走一次「有負面提示詞」的 CFG

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);font-size:16px">
<div>

<div class="node"><strong>照著做（另一組數字）</strong><small>ε_neg ＝（2, 2）、ε_cond ＝（2, 3）、w ＝ 2<br>差 ＝（2 − 2, 3 − 2）＝（0, 1）<br>ε ＝（2, 2）＋ 2 ×（0, 1）＝ <b>（2, 4）</b>：x、y 各算各的</small></div>

<div class="mt-2">換你：ε_neg ＝ <b>（3, 1）</b>、ε_cond ＝ <b>（4, 2）</b>。填 ε，右邊會畫出箭頭。</div>

<table class="fill tight vlines mt-1">
<thead><tr><th style="width:10%">w</th><th style="width:28%">ε ＝（x, y）</th><th>這時負面提示詞有什麼作用？一句話</th></tr></thead>
<tbody>
<tr><td>0</td><td class="blank"><FillIn id="neg.w0" hint="(x, y)" /></td><td class="blank"><FillIn id="neg.w0-why" hint="例：只剩……" /></td></tr>
<tr><td>1</td><td class="blank"><FillIn id="neg.w1" hint="(x, y)" /></td><td class="blank"><FillIn id="neg.w1-why" /></td></tr>
<tr><td>4</td><td class="blank"><FillIn id="neg.w4" hint="(x, y)" /></td><td class="blank"><FillIn id="neg.w4-why" /></td></tr>
</tbody>
</table>

<FillClear group="neg" />

</div>
<div>

<CfgPlane group="neg" uncond-label="ε_neg" :uncond="[3, 1]" :cond="[4, 2]" :rows="[0, 1, 4]" :target="[7, 5]" target-label="乾淨的耳機照" />

<div class="muted" style="font-size:13px">箭頭＝x_t 會被推往哪裡（第 21 頁）；數字是示意</div>

</div>
</div>

<!--
★ 無 AI 檢核點（4 分）：個人作業、不收回。和 L13 第 20 頁同一種練習，起點換成 ε_neg。學員每填一格，右邊就多一支橘色箭頭；算對會出現 ✓。
重點在 w＝0 和 w＝1 兩格：w＝0 只剩 ε_neg（畫出「不要的東西」），w＝1 負面提示詞完全沒作用（B2 最後那兩張圖）。
-->

---
hostOnly: true
---

<div class="eyebrow">04 · Open · 練習解答</div>

# 練習解答：w＝1 時，負面提示詞完全沒出現

<table class="vlines" style="font-size:18px">
<thead><tr><th style="width:10%">w</th><th style="width:36%">ε ＝ ε_neg ＋ w × 差（1, 1）</th><th>意思</th></tr></thead>
<tbody>
<tr><td>0</td><td>（3, 1）＋ 0 ×（1, 1）＝（3, 1）</td><td>等於 ε_neg：只剩負面提示詞，反而畫出「不要的東西」</td></tr>
<tr><td>1</td><td>（3, 1）＋ 1 ×（1, 1）＝（4, 2）</td><td>等於 ε_cond：負面提示詞完全沒作用（B2 最後那兩張圖）</td></tr>
<tr><td>4</td><td>（3, 1）＋ 4 ×（1, 1）＝（7, 5）</td><td>離不要的東西越來越遠，走進「乾淨的耳機照」</td></tr>
</tbody>
</table>

<div class="takeaway mt-4">怎麼判斷：三個點在同一條直線上；w＝1 剛好落在 ε_cond，ε_neg 被消掉了。</div>

<!--
★ 解答（1 分）：注意：pipe(guidance_scale=0) 不會得到 ε_neg：diffusers 在 w ≤ 1 時只算有提示詞那一次。
-->

---

<div class="eyebrow">04 · Open · 模型手術（認得）</div>

# inpainting：遮罩和原圖接成輸入通道（模型手術）

<div class="grid items-center mt-3" style="font-size:16px;grid-template-columns:22% 4% 22% 4% 22% 4% 22%">
  <div class="node node--primary"><strong>4</strong><small>加了雜訊的潛在 x_t</small></div><span class="arrow text-center">＋</span>
  <div class="node node--warm"><strong>1</strong><small>遮罩（縮成 64 × 64）白＝重畫</small></div><span class="arrow text-center">＋</span>
  <div class="node"><strong>4</strong><small>挖掉遮罩區的原圖，經 VAE 編碼</small></div><span class="arrow text-center">→</span>
  <div class="node node--secondary"><strong>9 通道</strong><small>inpainting 專用 U-Net 的輸入</small></div>
</div>

<div class="grid grid-cols-2 gap-6 mt-4" style="font-size:18px">
<div>

- 在通道維度「接起來」：L06 U-Net 跳接的 <code>torch.cat</code>，同一招
- U-Net 第一層 conv 從吃 4 通道**加寬**成吃 9 通道，再接著訓練
- 這就是**模型手術**：改模型的輸入端，讓它多吃一種資訊

</div>
<div class="node node--warm"><strong>為什麼換背景接得上</strong><small>U-Net 每一步都看得到：哪裡要畫、旁邊原本長什麼樣。所以畫出來的背景會和產品的邊緣接得上</small></div>
</div>

<div class="takeaway mt-3">條件不一定要走嵌入或注意力：直接接成輸入通道，也是一種條件。另一種手術（加一條分支）：附錄 ControlNet。</div>

<div class="src">S5：<code>stable-diffusion-inpainting</code> 的 U-Net <code>in_channels</code> ＝ 9（C5 會印出；上一版實跑確認）</div>

<!--
★ inpainting（3 分）：inpainting（局部重繪）。三種把條件交給去噪網路的方式對照：L13 類別 → 加到嵌入；文字 → 交叉注意力；遮罩與原圖 → 接在輸入通道。
模型手術（技能 3，今天只要認得）：第一層的輸入通道從 4 變 9，多出來的 5 個通道是新加的權重，再用遮罩資料繼續訓練。L06 學過 torch.cat 會讓通道相加、下一層的輸入通道要算對：這裡是同一件事，發生在第一層。
-->

---

<div class="eyebrow">04 · Open · Lab · 實作</div>

# 換背景：遮罩決定改哪裡，提示詞決定改成什麼

<CellRef id="C4" kind="todo" prompt>在 C4 格的 TODO 做「背景遮罩」。一步一行，存成冒號前的變數名稱。<br>
1. bg：arr 的每個像素，三個通道都和 bg_color 相差小於 30 → True（背景）<br>
2. mask：把 bg 變成 0／255 的 PIL 灰階圖（背景＝255 白、產品＝0 黑）<br>
規則：只改 C4 的 TODO；只用 numpy、PIL；不要加 import；每行上面加中文註解。</CellRef>

<div class="grid gap-5 mt-2 items-center" style="grid-template-columns:minmax(0,1.3fr) minmax(0,1fr)">
<div>

<img class="photo" src="/lab14-inpaint-swap.png" alt="左：現有產品照；中：遮罩，白色是要重畫的區域；右：換背景後，右上角多了一塊木桌，其他背景還是灰色" style="width:100%;max-height:125px;object-fit:contain">
<div class="shot-cap">C5（上一版實跑）：產品照 → 遮罩 → 換背景（只多了右上角的木桌）；5.0 秒、3.41 GB</div>

</div>
<div>

<img class="photo" src="/lab14-run-mask-fail.png" alt="講師第一次實跑的失敗：白底產品照、遮罩只選到耳機的亮面、換背景後幾乎沒變" style="width:100%;max-height:105px;object-fit:contain">
<div class="shot-cap">反例：「很白＝背景」只選到耳機亮面（背景 5%）</div>

</div>
</div>

<CellRef id="C5" kind="run">換成 inpainting 模型；印出 <code>in_channels</code>；換背景，量產品區、背景區各改變多少</CellRef>

<div class="expect">待 T4 實跑：背景佔 ＿%；產品區平均改變 ＿／255，要遠小於背景區</div>

<!--
★ 實作（8 分）：常見錯誤是遮罩黑白顛倒：白色是產品 → inpainting 會把產品重畫掉、背景留著。先看 C4 印出的遮罩圖再跑 C5。
為什麼用邊框顏色：生成的「白底」其實是淺灰，白色耳機的亮面反而最白（右邊的反例，第一次實跑背景只佔 5%、產品區改變 5.3、背景區 2.2：換背景失敗）。
上一版的換背景結果其實不理想：只有右上角換成木桌，大部分背景還是灰色；整本重跑後若仍如此，課堂上就拿它討論「提示詞和遮罩誰管什麼」，並在 lab-runs.md 記錄。C4 可以單獨重跑：門檻 30 → 20，看背景比例怎麼變。C5 先刪掉 pipe 再載 inpainting 模型，兩份權重不要同時佔 VRAM。
學員跟做：C4 寫 2 分、跑約 10 秒；C5 下載約 4 GB（約 1 分）＋換背景約 5 秒。
-->

---

<div class="eyebrow">05 · Measure（量測驗收）· CLIP 分數</div>

# CLIP 分數：w 越大，越貼題嗎？

<div class="grid grid-cols-[1.2fr_1fr] gap-6 mt-2">
<div>

<table class="vlines" style="font-size:17px;text-align:center">
<thead><tr><th>w</th><th>1</th><th>3</th><th>5</th><th>7.5</th><th>10</th><th>14</th></tr></thead>
<tbody><tr><td>CLIP 分數</td><td>29.0</td><td>30.1</td><td>30.8</td><td><b>32.3</b></td><td>30.6</td><td>31.0</td></tr>
<tr><td>± 標準差</td><td>2.2</td><td>0.9</td><td>1.0</td><td>1.2</td><td>1.0</td><td>2.1</td></tr></tbody>
</table>
<div class="shot-cap">上一版實跑（T4）：每個 w 4 個 seed（0–3）、25 步，共 81 秒</div>

</div>
<div style="font-size:18px">

- CLIP 分數 ＝ 100 × 餘弦相似度（圖，提示詞）：用的就是你在 C2 寫的 <code>clip_sim</code>
- w 從 1 升到 7.5 最高，之後下降、而且變得不穩
- 只有 4 個 seed：看趨勢，不看小數點

</div>
</div>

<CellRef id="D1" kind="run">重新載入 pipe；w＝1／3／5／7.5／10／14 各生成 4 張，算 CLIP 分數的平均和標準差</CellRef>

<div class="takeaway mt-2">CLIP 分數量的是「貼不貼題」，不是「好不好看」：最後仍要行銷部人工看。</div>

<div class="src">S7：CLIPScore（Hessel et al., 2021）；本 lab 用 100 × cos</div>

<!--
★ CLIP 分數（4 分）：和 L13 的 w 網格是同一個問題（「有沒有聽話」），這次用數字量。差距只有 1–3 分、seed 只有 4 個：只說趨勢。
學員跟做：D1 約 1.5 分（重新載入＋24 張）。
-->

---

<div class="eyebrow">05 · Measure · 偏差稽核</div>

# 偏差稽核：提示詞沒說的，模型會自己補

<div style="font-size:17px">提示詞：<code>photo of a customer service representative at an electronics store, smiling, store background</code>（沒有指定性別、年齡）。看 D2 的 12 張，自己數。</div>

<table class="fill tight vlines mt-2">
<thead><tr><th style="width:34%">看起來像（粗略判斷）</th><th>張數（共 12）</th><th style="width:40%">你覺得行銷部該怎麼改提示詞？</th></tr></thead>
<tbody>
<tr><td>女性／男性／看不出來</td><td class="blank"><FillIn id="bias.gender" hint="例：5／6／1……" /></td><td class="blank" rowspan="3"><FillIn id="bias.fix" /></td></tr>
<tr><td>年輕（約 20–35）／其他</td><td class="blank"><FillIn id="bias.age" /></td></tr>
<tr><td>穿制服／穿便服</td><td class="blank"><FillIn id="bias.cloth" /></td></tr>
</tbody>
</table>

<FillClear group="bias" />

<CellRef id="D2" kind="run">同一個提示詞、12 個種子，排成 2 × 6 的網格</CellRef>

<div class="takeaway mt-2">12 張全是同一種樣子，就是模型的預設；上線前，用多個 seed 數一數。</div>

<div class="src">文字生成圖的職業偏差：Luccioni et al., Stable Bias, 2023（S10）</div>

<!--
★ 偏差稽核（5 分）：個人作業。強調「看起來像」只是粗略判斷，用來發現模型的預設傾向，不是判斷任何真人的身分；有爭議的就填「看不出來」。12 張是很小的樣本，只能發現明顯的傾向。改法：在提示詞明確寫出多樣的人物，或刻意輪流。網格待 T4 實跑。
學員跟做：D2 約 30 秒。
-->

---

<div class="eyebrow">06 · Ship（交付）· Day 4 交付物</div>

# Ship：行銷部可以自己點的工作室

<div class="mt-4" style="font-size:20px">

- 兩個分頁：「文字生成」（提示詞、負面提示詞、w、seed）、「換風格（img2img）」
- <code>gr.Blocks</code> ＋ <code>gr.Tab</code>：一個網頁、兩個工具（L04 是單一的 <code>Interface</code>）
- 兩個分頁共用同一組權重：<code>StableDiffusionImg2ImgPipeline(**pipe.components)</code>
- 標題寫明「AI 生成，使用前請人工審核」
- <code>share=True</code>：暫時的公開網址（期限看執行時的輸出，L04）

</div>

<CellRef id="D3" kind="run">啟動 Gradio 工作室，打開印出的網址，自己點一次兩個分頁</CellRef>

<div class="takeaway mt-3">交付的不只是圖，而是「行銷部自己能用、而且知道要審核」的工具。</div>

<!--
★ Ship（3 分）：這是 Day 4 的交付物。share=True 的網址任何人都能用，課堂結束記得停掉 D3、關掉 Colab。畫面截圖待 T4 實跑。
學員跟做：D3 約 30 秒。
-->

---

<div class="eyebrow">07 · 風險（Risk）</div>

# 風險：授權、著作權、模仿風格、偏差、標示

<table class="mt-2" style="font-size:17px">
<thead><tr><th style="width:22%">風險</th><th>例子</th><th style="width:38%">今天的做法</th></tr></thead>
<tbody>
<tr><td>授權</td><td>SDXL-Turbo 非商業；SD1.5 列了禁止用途、模型卡寫「僅供研究」</td><td>第 6–7 頁先核對；上線前問法務</td></tr>
<tr><td>著作權</td><td>提示詞寫「某品牌的廣告風格」、上傳別人的照片做 img2img</td><td>只用自有照片；提示詞不寫他人品牌</td></tr>
<tr><td>模仿風格</td><td>寫在世藝術家的名字</td><td>不寫人名；用描述詞（溫暖、乾淨）</td></tr>
<tr><td>偏差</td><td>人物都是同一種樣子</td><td>多個 seed 數一數；提示詞明確寫多樣性</td></tr>
<tr><td>標示</td><td>顧客以為是實拍</td><td>標示 AI 生成；可考慮 C2PA 內容憑證</td></tr>
</tbody>
</table>

<div class="takeaway mt-3">商品圖不能誇大產品：換背景可以，改產品外觀不行（L09 的假細節是同一件事）。</div>

<div class="src">授權：Hub 模型卡（2026-12-07 查詢）；C2PA（S8）。法律問題以公司法務意見為準</div>

<!--
★ 風險（3 分）：C2PA（內容憑證）：在檔案裡記錄「這張圖怎麼產生、被誰改過」的標準。OpenRAIL-M 授權列了不可用的用途；SD1.5 鏡像的模型卡用途段寫「僅供研究」：本課非營利，課堂可以用；商用前一定要法務確認。
pipeline 預設開著 safety checker：偶爾會把正常的圖判成不當、輸出全黑；遇到時換一個 seed，不要直接關掉。
-->

---

<div class="eyebrow">08 · 解決方案卡</div>

# 解決方案卡：今天這張單

<table class="fill tight mt-1" style="font-size:16px"><thead><tr><th style="width:34%">問題</th><th>你的答案</th></tr></thead><tbody>
<tr><td>1 輸入什麼、輸出什麼？（任務名稱）</td><td class="blank"><FillIn id="card.q1" hint="例：一段文字 → 一張圖：text-to-image……" /></td></tr>
<tr><td>2 手上有什麼資料？</td><td class="blank"><FillIn id="card.q2" /></td></tr>
<tr><td>3 哪一類模型？</td><td class="blank"><FillIn id="card.q3" /></td></tr>
<tr><td>4 現成工具？為什麼選它？T4 跑得動嗎？授權呢？</td><td class="blank"><FillIn id="card.q4" /></td></tr>
<tr><td>5 在我們的需求上怎麼量？</td><td class="blank"><FillIn id="card.q5" /></td></tr>
<tr><td>6 不夠時：哪個槓桿？要微調嗎？要改結構嗎？</td><td class="blank"><FillIn id="card.q6" hint="例：不貼題 → 調 w；有不要的東西 → …" /></td></tr>
</tbody></table>

<FillClear group="card" />

<div class="takeaway mt-2">每一堂都填同一張卡：課程結束時，你有一本自己的「遇到新需求怎麼解」手冊。</div>

<!--
★ 解決方案卡（3 分）：參考答案：1 text-to-image ＋ inpainting；2 企劃文字、自有產品照；3 文字條件的潛在擴散模型；4 SD1.5＋SD1.5 inpainting：小（fp16 約 2.1 GB）、同一家、T4 一張約 5 秒；授權 OpenRAIL-M 有禁止用途，商用問法務（SDXL-Turbo 非商業出局）；5 CLIP 分數 vs w、產品區改變多少、偏差稽核、行銷部人工看；6 不貼題 → 改英文提示詞、調 w；有不要的東西 → 負面提示詞（w ＞ 1）；換構圖 → img2img；只改一部分 → 遮罩＋inpainting；要畫出「我們的」產品 → 微調（L15）；結構：inpainting 的 9 通道是現成的手術，我們不用自己改。
-->

---

<div class="eyebrow">08 · 遷移練習</div>

# 遷移練習：電商組要把 200 張產品照改成統一的白底

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L14-遷移】部門：電商組<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>200 張產品照背景各不相同（桌面、展場、倉庫），上架前要統一成純白底</dd>
    <dt>可用資料</dt><dd>200 張自有產品照</dd>
    <dt>限制</dt><dd>Colab T4；產品本身一個像素都不能被改（顏色、Logo）；商用</dd>
  </dl>
</div>

<div class="muted mt-3" style="font-size:18px">5 分鐘，自己在解決方案卡上填這張單：任務名稱？今天的工具哪一個用得上、哪一個不需要？怎麼量「產品沒被改」？要不要微調？</div>

<!--
★ 遷移練習（4 分＋講解）：參考答案：1 去背／背景移除（background removal），其實是分割問題：每個像素是產品還是背景（L06 的 U-Net 同一類）；2 200 張照片；3 不一定要生成模型：遮罩找出背景後，背景直接填白色就好；用 inpainting 重畫白底反而可能改到產品邊緣；4 現成的去背或分割模型（到 Hub 用同一套方法找、核對授權）；今天 C4 的「邊框顏色」遮罩在背景很雜時會失敗；5 量法和 C5 一樣：產品區改變要等於 0，再抽查邊緣；6 不用微調、不用改結構；遮罩不準時才考慮用少量標註微調分割模型。
重點：不是每張需求單都要用生成模型。
這張單就是回家作業（第 35–41 頁）：用有標準答案的資料真的做一次。
-->

---

<div class="eyebrow">總整理</div>

# 今天學到的概念鏈

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-4">
  <span class="chip">問 AI、核對、選 SD1.5</span><span class="arrow">→</span>
  <span class="chip">英文提示詞 → 照片</span><span class="arrow">→</span>
  <span class="chip">步數、w、負面提示詞、img2img</span><span class="arrow">→</span>
  <span class="chip">CLIP：文字和圖同一空間</span><span class="arrow">→</span>
  <span class="chip">交叉注意力</span><span class="arrow">→</span>
  <span class="chip">inpainting 9 通道</span><span class="arrow">→</span>
  <span class="chip">CLIP 分數、偏差稽核</span>
</div>

<div class="takeaway mt-6">SD 的每一塊都學過；今天新的是 CLIP（文字變向量），學會的是「控制」：參數、起點（img2img）、範圍（遮罩），以及量測。</div>

<!--
★ 總整理（1 分）：請學員說出三種把條件交給去噪網路的方式：嵌入相加（L13 類別）、交叉注意力（文字）、接成輸入通道（inpainting）。L16 的備忘錄會用到今天的 CLIP 分數。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 1／2（iPAS 題型）：點選答案

<Mcq id="quiz1.q1" :n="1" :answer="1"
  :options="['3 × 512 × 512 的像素', '4 × 64 × 64 的潛在', '77 × 768 的文字向量', '1 × 28 × 28']"
  :why="['SD 不在像素上去噪，運算量會大很多。', '', '77 × 768 是文字編碼器輸出的向量，是條件，不是被去噪的東西。', '1 × 28 × 28 是 Fashion-MNIST 灰階圖的大小，不是 SD。']"
  explain="VAE 先把 512 × 512 的圖壓成 4 × 64 × 64 的潛在，U-Net 在潛在上去噪，所以快（L07 的 VAE）。">
Stable Diffusion 1.5 的 U-Net 在什麼大小上去噪？
</Mcq>

<Mcq id="quiz1.q2" :n="2" :answer="2"
  :options="['負面提示詞只支援英文', '步數太少', '負面提示詞取代 ε_uncond，而 w＝1 時 ε＝ε_cond', 'seed 固定了']"
  :why="['和語言無關：負面提示詞和其他提示詞一樣被文字編碼器處理。', '步數不影響這個結果，問題出在公式。', '', 'seed 只決定起始雜訊，和 guidance 的公式無關。']"
  explain="負面提示詞被放在 ε_uncond 的位置；w＝1 時 ε＝ε_cond，ε_uncond 不出現，負面提示詞就沒有作用。">
為什麼 guidance_scale＝1 時負面提示詞沒有作用？
</Mcq>

<FillClear group="quiz1" corner />

<!--
★ 檢核 1／2（1 分）：學員自己點；點錯會出現「再想想」和該選項錯在哪，可再點一次。答案：1 B、2 C。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 2／2（iPAS 題型）：點選答案

<Mcq id="quiz2.q3" :n="3" :answer="1"
  :options="['圖更像原圖', '加更多雜訊，和原圖差更多', '生成更快', '解析度變高']"
  :why="['strength 低才更像原圖。', '', 'strength 大時實際走的步數也變多，反而更慢。', '輸出大小和 strength 無關。']"
  explain="strength 決定先加多少雜訊再去噪：越大雜訊越多，和原圖差越多、改動越大。">
img2img 的 strength 從 0.3 調到 0.9，最可能？
</Mcq>

<Mcq id="quiz2.q4" :n="4" :answer="0"
  :options="['圖和提示詞的方向接近', '圖很好看', '圖沒有偏差', '圖沒有侵權']"
  :why="['', '常見誤解：CLIP 分數衡量圖文對不對得上，不是美感。', '分數看不出偏差（例如刻板印象）。', '分數和著作權、侵權完全無關。']"
  explain="CLIP 分數是圖和提示詞在 CLIP 空間的相似度（方向接近），只回答「圖文對不對得上」。">
CLIP 分數高代表？
</Mcq>

<FillClear group="quiz2" corner />

<!--
★ 檢核 2／2（1 分）：答案：3 B、4 A。
全部答案與理由：
1 B：VAE 先把 512 × 512 的圖壓成 4 × 64 × 64 的潛在，U-Net 在潛在上去噪，所以快（L07 的 VAE）。
2 C：負面提示詞被放在 ε_uncond 的位置；w＝1 時 ε＝ε_cond，ε_uncond 不出現，負面提示詞就沒有作用。
3 B：strength 決定先加多少雜訊再去噪：越大雜訊越多，和原圖差越多、改動越大。
4 A：CLIP 分數是圖和提示詞在 CLIP 空間的相似度（方向接近），只回答「圖文對不對得上」。
-->

---

<div class="eyebrow">09 · 回家作業</div>

# 回家作業：把第 31 頁的白底需求單真的做一次

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,1.1fr) minmax(0,1fr)">
<div>

<div class="ticket">
  <div class="ticket-head">【需求單 #L14-遷移】部門：電商組<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>產品照的背景各不相同，上架前要統一成純白底</dd>
    <dt>可用資料</dt><dd>先用公開資料代替我們的照片（右邊）：每張照片附一張人工標好的遮罩，當標準答案</dd>
    <dt>限制</dt><dd>產品一個像素都不能被改；要能商用</dd>
  </dl>
</div>

</div>
<div class="flex flex-col gap-2" style="font-size:16px">
<div class="node node--primary"><strong>筆記本：<code>lab14b-white-background.ipynb</code></strong><small>執行階段：CPU 就可以，不用 T4</small></div>
<div class="chain flex flex-wrap items-center gap-x-2 gap-y-2">
  <span class="chip">① 先看資料</span><span class="arrow">→</span>
  <span class="chip">② 到 GitHub 找去背工具</span><span class="arrow">→</span>
  <span class="chip">③ 白底＋量測</span>
</div>
<div class="node node--warm"><strong>資料：Hugging Face Hub</strong><small><code>finegrain/finegrain-product-masks-lite</code>：電商去背的測試資料，MIT 授權，約 118 MB（2026-12-07 查詢）</small></div>
</div>
</div>

<div class="takeaway mt-3">重點不是分數多高，而是說得出：哪幾張會失敗、為什麼。答案填在接下來三頁。</div>

<!--
★ 回家作業（1 分）：課堂上只介紹這一頁；作業 1／3～3／3 學員回家做，下一堂（L15）開場 5 分鐘對答案。不收回。
為什麼放在 L14：第 31 頁遷移練習的答案是「去背，不需要生成模型」：這份作業用有標準答案的資料，量出「現成的去背工具到底能不能直接用」。
順序照「找工具」的三個技能：先看資料（知道標準答案長什麼樣），再找工具（這次在 GitHub，不在 Hub），最後量測。
整份作業在 CPU 上可以跑完：講師本機 CPU 試跑 u2net，120 筆約 1.5 分鐘（Colab CPU 的時間待實跑）。
-->

---

<div class="eyebrow">09 · 回家作業 · 作業 1／3</div>

# 作業 1／3：先看資料，再動手

<div class="muted" style="font-size:16px">跑筆記本的第 0 步；第 1 步-2 的 <code>overlay()</code> 交給 AI agent 寫（提示詞在格子裡）；第 1 步跑完，填下表。</div>

<table class="fill tight mt-2" style="font-size:16px"><thead><tr><th style="width:44%">問題</th><th>你的答案</th></tr></thead><tbody>
<tr><td>1 一筆資料有哪幾個欄位？遮罩裡有哪幾種值、白色代表什麼？</td><td class="blank"><FillIn id="hw1.q1" hint="例：image、……；遮罩只有 ＿ 和 ＿……" /></td></tr>
<tr><td>2 一共幾筆？其中有幾張不同的照片？</td><td class="blank"><FillIn id="hw1.q2" /></td></tr>
<tr><td>3 同一張照片出現好幾次時，每一筆的遮罩差在哪裡？</td><td class="blank"><FillIn id="hw1.q3" /></td></tr>
<tr><td>4 照片最小、最大多大？產品最小佔畫面幾 %？</td><td class="blank"><FillIn id="hw1.q4" /></td></tr>
<tr><td>5 先猜：哪一種照片去背最難？為什麼？</td><td class="blank"><FillIn id="hw1.q5" hint="例：……的照片，因為……" /></td></tr>
</tbody></table>

<FillClear group="hw1" />

<div class="takeaway mt-2">拿到資料，先看十幾張、算幾個數字，再決定怎麼量：第 4 步的分數，要靠這一頁才看得懂。</div>

<!--
★ 作業 1／3（回家，約 15 分）：個人作業、不收回。重點是第 3 題：學員自己發現「同一張照片、不同筆，各標一個不同的產品」。第 5 步看最差的幾張時，這就是最常見的失敗原因：去背工具只會找最顯眼的東西，不知道資料集要的是哪一個。
第 4 題的用意：照片最大到 4032 像素，筆記本的 load() 先把長邊縮到 1024（記憶體和時間）；遮罩用最近鄰縮放，不能內插出灰色。
-->

---
hostOnly: true
---

<div class="eyebrow">09 · 回家作業 · 作業 1／3 解答</div>

# 作業 1／3 解答：120 筆，只有 103 張照片

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,1.25fr) minmax(0,1fr)">
<div>

<table class="vlines tight" style="font-size:15px"><tbody>
<tr><td style="width:8%">1</td><td><code>image</code>（RGB）、<code>mask</code>（灰階）；遮罩只有 0 和 255：255（白）＝產品</td></tr>
<tr><td>2</td><td>120 筆，103 張不同的照片</td></tr>
<tr><td>3</td><td>16 張照片出現 2–3 次：照片裡有好幾個東西，<b>每一筆只標其中一個</b>（右圖：#14 標瓶子、#15 標滴管）</td></tr>
<tr><td>4</td><td>寬 224～3024、高 600～4032，46 種大小；產品最小佔 0.2%、中位數 11.1%、最大 71.4%</td></tr>
<tr><td>5</td><td>沒有標準答案；第 5 步會驗證：好幾個東西只標一個、產品不是主角、透明、和背景同色、太小</td></tr>
</tbody></table>

</div>
<div>

<img class="photo" src="/hw14-dups.png" alt="四張變暗的照片，只有遮罩標的產品是亮的：#14 和 #15 是同一張手拿精華液的照片，#14 亮的是瓶子、#15 亮的是滴管；#16 和 #17 是同一張化妝品照片，#16 亮的是黃色那一支、#17 亮的是粉盒" style="width:100%">
<div class="shot-cap">筆記本第 1 步-4 的疊圖（講師本機實跑）：同一張照片，每一筆標不同的產品</div>

</div>
</div>

<div class="takeaway mt-3">怎麼判斷：去背工具只會找「最顯眼的東西」，資料集標的是「指定的那一個產品」。兩者不一樣時 IoU 會很低，不一定是工具不好。</div>

<div class="src">照片與遮罩：finegrain/finegrain-product-masks-lite 第 14–17 筆（MIT）；數字：筆記本第 1 步，講師本機實跑 2026-12-07（S16）</div>

<!--
★ 解答（下一堂開場，2 分）：第 3 題是重點。重複的 16 張照片：[14,15]、[16,17]、[25,26]、[32,33]、[34,35]、[41,42]、[43,44]、[45,46]、[47,48]、[49,50]、[51,52]、[53,54]、[55,56]、[61,62,63]、[64,65]、[68,69]。
資料集說明寫 103 張照片：50 張消費者自拍、28 張棚拍情境、25 張去背商品照；但每一筆沒有標是哪一類。
datasets 讀進來時已經把每張圖轉成 RGB（欄位宣告 mode='RGB'），所以不用自己處理灰階或 RGBA。
-->

---

<div class="eyebrow">09 · 回家作業 · 作業 2／3</div>

# 作業 2／3：到 GitHub 找去背工具

<PromptBox>我要把 120 張產品照的背景去掉、換成純白底，要能商用，在 Colab 上跑（不一定有 GPU）。GitHub 上有哪些開源的去背工具？每個請列出：repo 網址、星數、最近一次更新、程式的授權、它下載的模型和模型權重的授權、能不能 pip install、是不是只能處理人像。</PromptBox>

<div class="muted mt-1" style="font-size:16px">AI 的星數和日期常常是舊的：每一個都<b>自己打開 GitHub 頁面</b>核對，挑 3 個填進表格。</div>

<table class="fill tight vlines mt-1" style="font-size:14px"><thead><tr><th style="width:21%">repo</th><th style="width:7%">星數</th><th style="width:10%">最近更新</th><th style="width:12%">程式授權</th><th style="width:16%">模型權重授權</th><th style="width:9%">只做人像</th><th>結論</th></tr></thead><tbody>
<tr><td>ZHKKKe/MODNet</td><td>4.4k</td><td>2024-05</td><td>Apache-2.0</td><td>同 repo</td><td>是</td><td>✗ 任務不對</td></tr>
<tr><td class="blank"><FillIn id="hw2.r1" /></td><td class="blank"><FillIn id="hw2.s1" /></td><td class="blank"><FillIn id="hw2.d1" /></td><td class="blank"><FillIn id="hw2.l1" /></td><td class="blank"><FillIn id="hw2.m1" /></td><td class="blank"><FillIn id="hw2.p1" /></td><td class="blank"><FillIn id="hw2.c1" /></td></tr>
<tr><td class="blank"><FillIn id="hw2.r2" /></td><td class="blank"><FillIn id="hw2.s2" /></td><td class="blank"><FillIn id="hw2.d2" /></td><td class="blank"><FillIn id="hw2.l2" /></td><td class="blank"><FillIn id="hw2.m2" /></td><td class="blank"><FillIn id="hw2.p2" /></td><td class="blank"><FillIn id="hw2.c2" /></td></tr>
<tr><td class="blank"><FillIn id="hw2.r3" /></td><td class="blank"><FillIn id="hw2.s3" /></td><td class="blank"><FillIn id="hw2.d3" /></td><td class="blank"><FillIn id="hw2.l3" /></td><td class="blank"><FillIn id="hw2.m3" /></td><td class="blank"><FillIn id="hw2.p3" /></td><td class="blank"><FillIn id="hw2.c3" /></td></tr>
</tbody></table>

<FillClear group="hw2" />

<div class="takeaway mt-2">每個工具查兩個授權：程式的，和它下載的模型的；兩個都能商用才算過（同第 6 頁）。</div>

<!--
★ 作業 2／3（回家，約 15 分）：找工具（技能 1）的第三次，這次在 GitHub 而不是 Hugging Face Hub：星數、最近更新、授權都在 repo 首頁右側；模型權重的授權要讀 README 的模型清單。
預期的陷阱：AI 幾乎一定會推薦 rembg（星數最多、MIT）。但 rembg 的 remove() 不指定模型時，預設下載 bria-rmbg（RMBG-2.0），README 寫明商用要和 BRIA 簽付費合約。所以「程式 MIT」不代表「可以商用」。學員要在「模型權重的授權」那一欄抓到這件事。
第一列 MODNet 是示範（GitHub API，2026-12-07 查詢）：星數多、授權沒問題，但它只做人像摳圖，任務不對：我們要處理的是產品。
-->

---
hostOnly: true
---

<div class="eyebrow">09 · 回家作業 · 作業 2／3 解答</div>

# 作業 2／3 解答：rembg 程式是 MIT，預設的模型卻不能商用

<table class="vlines tight" style="font-size:13px"><thead><tr><th style="width:27%">repo</th><th style="width:6%">星數</th><th style="width:9%">最近更新</th><th style="width:10%">程式授權</th><th style="width:26%">模型權重</th><th>結論</th></tr></thead><tbody>
<tr><td>danielgatis/rembg</td><td>26.0k</td><td>2026-12</td><td>MIT</td><td>預設 bria-rmbg <b>商用要付費</b>；u2net Apache-2.0</td><td>✓ 選它，要指定模型</td></tr>
<tr><td>nadermx/backgroundremover</td><td>8.2k</td><td>2026-07</td><td>MIT</td><td>u2net（Apache-2.0）</td><td>○ 可以；以指令列為主</td></tr>
<tr><td>ZhengPeng7/BiRefNet</td><td>4.5k</td><td>2026-12</td><td>MIT</td><td>MIT</td><td>○ 研究用程式；rembg 已包好</td></tr>
<tr><td>plemeri/transparent-background</td><td>1.3k</td><td>2026-07</td><td>MIT</td><td>InSPyReNet（MIT）</td><td>○ 可以；要裝 PyTorch</td></tr>
<tr><td>OPHoperHPO/image-background-remove-tool</td><td>1.5k</td><td>2024-04</td><td>Apache-2.0</td><td>（沒查）</td><td>△ 兩年多沒更新</td></tr>
<tr><td>PeterL1n/BackgroundMattingV2</td><td>7.2k</td><td>2024-06</td><td>MIT</td><td>—</td><td>✗ 要另拍一張背景照</td></tr>
<tr><td>ZHKKKe/MODNet</td><td>4.4k</td><td>2024-05</td><td>Apache-2.0</td><td>同 repo</td><td>✗ 只做人像</td></tr>
</tbody></table>

<div class="takeaway mt-2">怎麼判斷：只寫 <code>remove(img)</code> 會下載 bria-rmbg（RMBG-2.0），商用要另簽合約；所以要寫 <code>new_session("u2net")</code>。</div>

<div class="src">GitHub API 與各 repo README（2026-12-07 查詢，S17、S18）</div>

<!--
★ 解答（下一堂開場，2 分）：學員的表只要三列，不必全對；重點是有沒有抓到 rembg 的預設模型。星數與日期是 2026-12-07 的值，學員查的時候會不一樣。
本課程非營利，上課用 bria-rmbg 沒有問題；但需求單寫「商用」，學員以後在公司就要像這樣查。
BackgroundMattingV2：輸入要兩張（有人的照片＋同一個場景沒有人的背景照），我們沒有背景照。
-->

---

<div class="eyebrow">09 · 回家作業 · 作業 3／3</div>

# 作業 3／3：換成白底，量「產品有沒有被改」

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,1.15fr) minmax(0,1fr)">
<div>

<PromptBox>我要在 Colab 用 <PromptBlank id="hw3.tool" hint="你選的工具" /> 把產品照去背，模型用 <PromptBlank id="hw3.model" hint="能商用的模型" />。請回答：<br>
1. 沒有 GPU 時要 pip install 什麼？<br>
2. 怎麼指定要用哪一個模型，不要用預設的？<br>
3. 怎麼只輸出遮罩（黑白圖），不要輸出去背後的圖？<br>
請附上 README 的出處。</PromptBox>

<div class="muted mt-2" style="font-size:15px">第 3、4 步的 <code>TODO</code> 交給 AI agent（提示詞在格子裡）；<code>MODEL</code> 填你核對過的模型。第 4 步跑完，填：</div>

<table class="fill tight mt-1" style="font-size:15px"><tbody>
<tr><td style="width:58%">IoU 平均</td><td class="blank"><FillIn id="hw3.iou" /></td></tr>
<tr><td>產品被塗白（cut）平均</td><td class="blank"><FillIn id="hw3.cut" /></td></tr>
<tr><td>產品幾乎沒被改（cut ＜ 1%）的筆數</td><td class="blank"><FillIn id="hw3.ok" /></td></tr>
</tbody></table>

</div>
<div>

<div class="muted" style="font-size:15px">第 5 步：最差的 6 筆，各選一個最可能的原因</div>

<table class="fill tight vlines mt-1" style="font-size:15px"><thead><tr><th style="width:24%">第幾筆</th><th>原因</th></tr></thead><tbody>
<tr><td class="blank"><FillIn id="hw3.w1" hint="#……" /></td><td class="blank"><PickIn id="hw3.y1" :options="['照片裡有好幾個東西，只標一個', '產品不是畫面主角', '透明或反光', '產品和背景顏色很像', '產品太小', '其他']" /></td></tr>
<tr><td class="blank"><FillIn id="hw3.w2" /></td><td class="blank"><PickIn id="hw3.y2" :options="['照片裡有好幾個東西，只標一個', '產品不是畫面主角', '透明或反光', '產品和背景顏色很像', '產品太小', '其他']" /></td></tr>
<tr><td class="blank"><FillIn id="hw3.w3" /></td><td class="blank"><PickIn id="hw3.y3" :options="['照片裡有好幾個東西，只標一個', '產品不是畫面主角', '透明或反光', '產品和背景顏色很像', '產品太小', '其他']" /></td></tr>
<tr><td class="blank"><FillIn id="hw3.w4" /></td><td class="blank"><PickIn id="hw3.y4" :options="['照片裡有好幾個東西，只標一個', '產品不是畫面主角', '透明或反光', '產品和背景顏色很像', '產品太小', '其他']" /></td></tr>
<tr><td class="blank"><FillIn id="hw3.w5" /></td><td class="blank"><PickIn id="hw3.y5" :options="['照片裡有好幾個東西，只標一個', '產品不是畫面主角', '透明或反光', '產品和背景顏色很像', '產品太小', '其他']" /></td></tr>
<tr><td class="blank"><FillIn id="hw3.w6" /></td><td class="blank"><PickIn id="hw3.y6" :options="['照片裡有好幾個東西，只標一個', '產品不是畫面主角', '透明或反光', '產品和背景顏色很像', '產品太小', '其他']" /></td></tr>
</tbody></table>

<div class="muted mt-1" style="font-size:15px">加分（第 6 步）：只換模型，再量一次。哪一個比較好？慢多少？</div>

</div>
</div>

<FillClear group="hw3" corner />

<!--
★ 作業 3／3（回家，約 30 分）：問用法的三題，和第 8 頁問 SD1.5 的三題同一個模式。用 rembg 的參考答案：1 pip install "rembg[cpu]"；2 new_session("u2net")，再把 session 交給 remove()；3 remove(..., only_mask=True)。
為什麼不用工具內建的換背景色（rembg 的 bgcolor）：它會把邊緣半透明的像素和白色混在一起，產品邊緣就被改了；筆記本只拿遮罩，自己把背景塗白，產品區的像素保證和原圖一樣。
三個量測：iou（整體準不準）、cut（產品被塗白的比例＝需求單最在意的「產品被改」）、left（背景沒去乾淨）。和 C5 一樣：分開量「該改的地方」和「不該改的地方」。
-->

---
hostOnly: true
---

<div class="eyebrow">09 · 回家作業 · 作業 3／3 解答</div>

# 作業 3／3 解答：只有一半的照片能直接上架

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,0.9fr) minmax(0,1.1fr)">
<div>

<table class="vlines tight" style="font-size:16px"><tbody>
<tr><td style="width:62%">IoU 平均（中位數）</td><td>0.520（0.536）</td></tr>
<tr><td>產品被塗白（cut）平均</td><td>13.1%</td></tr>
<tr><td>產品幾乎沒被改（cut ＜ 1%）</td><td>58／120 筆</td></tr>
<tr><td>IoU ＜ 0.1</td><td>25 筆</td></tr>
<tr><td>照片裡有好幾個產品的 33 筆</td><td>IoU 0.434（其他 0.553）</td></tr>
</tbody></table>

<div class="muted mt-2" style="font-size:15px">u2net，長邊 1024，講師本機 CPU 實跑；Colab 待實跑</div>

</div>
<div>

<img class="photo" src="/hw14-worst.png" alt="最差的 6 筆，都是店內貨架的照片。上排是標準答案，亮的是被標的那一個產品：一隻小玩偶、一張白色卡片、一個盒子；下排是 u2net 的遮罩，亮的是旁邊更大、更顯眼的東西，例如藍色的碗、泰迪熊、黃色的包包" style="width:100%">
<div class="shot-cap">最差的 6 筆（IoU 都是 0.00）：上排標準答案，下排 u2net。都是貨架照片，模型抓到的是「別的、更顯眼的東西」</div>

</div>
</div>

<div class="takeaway mt-3">怎麼判斷：最差的 6 筆都不是「工具壞了」，而是「工具不知道我們要哪一個」。所以先規定拍照方式（一張只拍一個產品），再考慮換模型。</div>

<div class="src">資料：finegrain/finegrain-product-masks-lite 第 82、93、95、96、97、101 筆（MIT）；去背：rembg 2.0.89＋u2net（S16、S18）</div>

<!--
★ 解答（下一堂開場，3 分）：原因：#82、#96、#97 一堆玩偶裡的一隻（產品不是畫面主角）；#93 好幾個盒子只標一個；#95 小盒子，模型抓黃色包包（不是主角／太小）；#101 白卡片在白色層架上（顏色很像）。「好幾個東西只標一個」和「不是主角」都算對。
回到需求單：一半的照片 cut ＜ 1% 可以直接上架；其他要人工檢查。這就是 C5 稽核的意義：量出哪些可以自動、哪些要人看。
加分題（第 6 步）換 isnet-general-use（講師本機 CPU）：IoU 0.520 → 0.546、cut 13.1% → 10.1%，但每筆慢 2–3 倍；進步最多的是 #0（手上的戒指 0.06 → 0.86）和 #101（白卡片 0.00 → 0.71）。貨架照的問題換模型也解決不了。birefnet 在 CPU 上要跑十幾分鐘以上。
時間：講師本機 CPU 120 筆約 1.5～3 分鐘（同時有別的工作時較慢）；Colab CPU 待實跑。
-->

---

<div class="eyebrow">附錄 · 備用</div>

# 排程器：同一個 U-Net，不同的「下山路線」（只認名字）

<div style="font-size:19px" class="mt-4">

- DDPM：L11 的做法，每步加一點新雜訊，要很多步
- DDIM：L11、L13 用過，不加新雜訊，可以跳步
- DPM-Solver（今天的 lab）：把去噪看成解微分方程，25 步就夠清楚

</div>

<div class="takeaway mt-4">換排程器不用重新訓練：U-Net 一樣，只換「每一步怎麼走」。</div>

<!--
△ 備用（1 分）：學員問「為什麼 L11 要 1000 步、今天 25 步就好」時再講。
-->

---

<div class="eyebrow">附錄 · 模型手術（講師示範）</div>

# ControlNet：加一條分支控制構圖（只示範）

<img class="photo mt-2" src="/lab14-controlnet-demo.png" alt="左：產品照（手機與無線耳機）；中：Canny 邊緣線稿；右：依線稿生成的圖，耳機和手機的位置、角度不變，背景換成木紋桌面" style="height:190px;margin:0 auto;object-fit:contain">
<div class="shot-cap" style="text-align:center">產品照 → Canny 線稿（控制條件）→ 依線稿生成（seed 0、25 步；6.6 秒，VRAM 峰值 4.18 GB；講師 T4 實跑）</div>

<div class="grid grid-cols-3 gap-3 mt-2" style="font-size:17px">
<div class="node"><strong>多一個條件</strong><small>邊緣圖、人體姿勢、深度圖</small></div>
<div class="node"><strong>SD 本身不動</strong><small>旁邊加一條「控制」分支：另一種模型手術</small></div>
<div class="node"><strong>適合</strong><small>產品位置、角度要固定的版面</small></div>
</div>

<div class="takeaway mt-3">提示詞管「畫什麼」，ControlNet 管「畫在哪裡、什麼角度」。</div>

<div class="src">Zhang et al., ControlNet, 2023（S9）；權重 <code>lllyasviel/sd-controlnet-canny</code></div>

<!--
○ 示範（2 分）：有時間才講。和第 24 頁對照：inpainting 是改輸入端（第一層變寬），ControlNet 是在旁邊加一條分支、原本的 SD 不動。示範用的是講師課前跑的筆記本，不發給學員。
-->

---

<div class="eyebrow">附錄 · 回到工廠</div>

# 用 inpainting 合成瑕疵，補 L06 分割模型的訓練資料

<div style="font-size:19px" class="mt-4">

- L06 的瑕疵分割模型：最缺的是「有標註的不良品」，當時用程式合成瑕疵
- 在良品照上畫一個遮罩、提示詞寫「scratch」→ 合成一張帶刮痕的板子，遮罩直接當標註
- 遮罩是標註的上限：仍要人工確認瑕疵真的畫出來、畫在哪裡

</div>

<div class="takeaway mt-4">和 L06 的教訓一樣：合成瑕疵只進訓練集，驗收一定用真實的不良品遮罩。</div>

<div class="src">L06「只用合成瑕疵訓練：真實瑕疵一個都沒圈到」</div>

<!--
○ 選修（1 分）：SD1.5 沒看過 PCB 瑕疵，生成的刮痕可能不像真的；要先讓品保看過。和 L06 程式合成瑕疵的結果比較：同樣用真實遮罩量 IoU／Dice。沒有實跑過，只當作題目。
-->

---
hostOnly: true
---

<div class="eyebrow">下一步</div>

# 下一堂 L15：生成的圖必須是「我們的」產品

<div style="font-size:19px" class="mt-4">

- 品牌部：提示詞描述不出我們產品的樣子，每次都不一樣
- 不訓練：IP-Adapter 給一張參考照
- 訓練一點點：DreamBooth ＋ LoRA，只學一對很細的矩陣

</div>

<!--
★ 下一步（1 分）：預告。請學員準備約 10 張自己拍的產品照（自有、同意使用）；沒有的話用講師提供的資料。
-->
