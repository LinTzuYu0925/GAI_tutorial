---
theme: default
title: 我們的產品、我們的風格
info: |
  生成式AI原理 · L15
  品牌部要生成的圖必須是「我們的」產品：槓桿階梯由便宜的先試；問 AI 找方法、到 Hub 核對；IP-Adapter 不訓練；不夠再用官方腳本訓練 DreamBooth-LoRA，並量測像不像產品、聽不聽提示詞、有沒有背下訓練照。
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
exportFilename: 15-lora-brand
layout: center
class: cover
---

<div class="eyebrow">生成式AI原理 · L15</div>

# 我們的產品、我們的風格

<p class="subtitle">便宜的先試：IP-Adapter 不訓練；不夠，再用官方腳本訓練一小塊 LoRA</p>

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-8">
  <span class="chip">提示詞不夠</span><span class="arrow">→</span>
  <span class="chip">問 AI、核對</span><span class="arrow">→</span>
  <span class="chip">IP-Adapter</span><span class="arrow">→</span>
  <span class="chip">W ＋ B·A</span><span class="arrow">→</span>
  <span class="chip">README → 配方卡</span><span class="arrow">→</span>
  <span class="chip">像不像 × 聽不聽</span>
</div>

<!--
★ 開場（1 分）：L14 的 SD 會畫「一個背包」，但不會畫「我們的那個背包」。今天讓它認識我們的產品：先試不用訓練的，不夠才訓練。
-->

---

<div class="eyebrow">00 · Frame（定義問題）</div>

# 品牌部：生成的圖必須是「我們的」產品

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L15】部門：品牌部<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>生成的圖必須是「我們的」產品、品牌一致的風格</dd>
    <dt>現況痛點</dt><dd>提示詞描述不出產品外觀，每次生成都不一樣</dd>
    <dt>成功指標（KPI）</dt><dd>產品認得出來；場景照提示詞換得過去；沒有背下訓練照（姿勢、背景都一樣）</dd>
    <dt>可用資料</dt><dd>6～10 張自有產品照（今天用 6 張背包照代替，Unsplash 授權）</dd>
    <dt>限制與法規</dt><dd>Colab T4；訓練照的授權與同意；要能商用</dd>
    <dt>為何現有工具不夠</dt><dd>只靠提示詞，無法描述「這一個」產品</dd>
  </dl>
</div>

<!--
★ 需求單（3 分）：曜嶼電子是電子與生活用品公司，背包是生活用品線的產品（找不到授權清楚、同一件電子產品多角度的公開照片）。帶了自己產品照的學員，S1 的 RAW_DIR 可以換掉。KPI 有兩個方向：「像產品」和「場景換得過去」會互相拉扯，第 28 頁畫成一張 2D 圖。
-->

---

<div class="eyebrow">學習目標</div>

# 今天結束時，你能夠……

1. **用槓桿階梯決定**要不要微調：先試提示詞、參考照，用 KPI 說出為什麼還要往上一階
2. **找到工具**：問 AI 推薦方法，到 Hub 核對要不要訓練、T4、授權
3. **讀 README 跑官方訓練腳本**：問 AI 找到腳本；請 AI 翻譯 README，把參數分進配方卡，再寫成腳本的參數
4. **畫出** W ＋ B·A，算出 LoRA 的參數量，說出它插在 U-Net 的哪些層
5. **說明** DreamBooth 的識別字；認得 IP-Adapter 是「加一條分支」
6. **量測與交付**：像不像產品 × 聽不聽提示詞、有沒有背下來；交出 LoRA 檔與說明

<!--
★ 目標（1 分）。不教：注意力的計算（L17）、textual inversion 的訓練（附錄只認名字）、rank／alpha 的數學（附錄）、prior preservation 的實作（只講概念）、SDXL LoRA。
-->

---

<div class="eyebrow">00 · Frame · 第一階：提示詞</div>

# 盡力描述，畫出來的還是「別人的背包」

<div class="grid grid-cols-2 gap-4 mt-1">
<div><img class="photo" src="/lab15-train-photos.png" alt="6 張訓練照：同一個桃紅色背包，不同的場景和角度" style="width:100%"><div class="shot-cap">6 張產品照（我們的背包）</div></div>
<div><img class="photo" src="/lab15-a1-prompt-only.png" alt="A1 實跑：只用提示詞生成的 4 張桃紅色背包，每張的款式、口袋、徽章都不一樣" style="width:100%"><div class="shot-cap">A1 實跑（T4）：只用提示詞的 4 張（seed 0–3）</div></div>
</div>

<div style="font-size:16px" class="mt-1">提示詞：<code style="font-size:14px">a photo of a pinkish-red backpack with small round patches on the front pocket, on a wooden bench in a park</code></div>

<CellRef id="S1" kind="run">打開 <code>lab15-lora.ipynb</code>（執行階段 <strong>T4 GPU</strong>）；安裝套件、下載 6 張產品照</CellRef>

<CellRef id="A1" kind="run">只用提示詞生成 4 張：顏色、前口袋、小徽章、背帶，和產品照一樣嗎？</CellRef>

<div class="takeaway mt-2">提示詞描述的是一個類別；品牌要的是一個特定的東西。</div>

<!--
★ Frame（4 分）：請學員找三個「不一樣的地方」。A1 實跑（2026-12-07，T4）：顏色都是桃紅色，但 4 個 seed 畫出 4 個不同的背包：有的有大側袋、有的滿身圓點、徽章位置和圖案都不同；這就是需求單的痛點。
學員跟做：S1 約 1 分（安裝、下載）；A1 下載 SD1.5 約 1 分，生成 4 張 17 秒（VRAM 峰值 3.42 GB）。
-->

---

<div class="eyebrow">00 · Frame · 決定方法</div>

# 槓桿階梯：便宜的先試，夠了就停

<div class="steps mt-3" style="font-size:18px">
  <div><span class="num">1</span><strong>提示詞、旋鈕</strong>：不用任何資料 → 第 4 頁：畫不出我們的背包 ✗</div>
  <div><span class="num">2</span><strong>條件或參考照</strong>：給一張產品照，不訓練 → <b>IP-Adapter</b>（第 9–13 頁）</div>
  <div><span class="num">3</span><strong>更多、更好的資料</strong>：多拍幾張、換角度 → 我們只有 6 張</div>
  <div><span class="num">4</span><strong>微調</strong>：用我們的照片訓練一小塊 → <b>DreamBooth-LoRA</b>（第 14 頁起）</div>
  <div><span class="num">5</span><strong>從頭訓練</strong>：L11 做過；6 張照片不可能</div>
</div>

<div class="takeaway mt-4">每往上一階，都更貴（時間、GPU、資料）：每一階都用 KPI 檢查，達到就停。</div>

<!--
★ 槓桿階梯（3 分）：這張圖之後每一堂都會用：遇到「模型不夠好」，先問自己在第幾階、下一階要付出什麼。今天實際爬第 2 階和第 4 階；第 3 階（更多資料）在需求單的限制下做不到，只提。和 L14 的遷移練習（去背不需要生成）同一個習慣：不要一開始就拿最貴的工具。
-->

---

<div class="eyebrow">01 · Find（找工具）· 問 AI</div>

# 先問 AI：只有幾張產品照，怎麼讓 SD 畫出它？

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,1.25fr) minmax(0,1fr)">
<div>

<PromptBox>我們公司有一個自己的產品（一個背包），手上只有 6～10 張不同角度的產品照。我想用 Stable Diffusion 生成這個產品出現在不同場景的圖，而且要看得出是「我們的」這一個，不是隨便一個背包。限制：在 Colab 的免費 T4（16 GB）上跑、用 Hugging Face 的 diffusers、產生的圖要能商用。請列出你會推薦的方法，每個請說明：要不要訓練、大概要幾張照片、Hub 上的模型或程式在哪裡（ID 或網址）、T4 放不放得下、授權能不能商用。</PromptBox>

</div>
<div class="flex flex-col gap-2" style="font-size:15px">
<div class="node"><strong>A　IP-Adapter</strong><small>不用訓練，最快上手</small></div>
<div class="node node--primary"><strong>B　DreamBooth LoRA（最推薦）</strong><small>6～10 張照片訓練；產品取一個專屬的識別字；比 IP-Adapter 更適合反覆生成同一款產品</small></div>
<div class="node node--warm"><strong>C　DreamBooth 全部微調</strong><small>不建議 T4：VRAM、成本、過度擬合的風險都高</small></div>
<div class="shot-cap">右邊：講師 2026-12-07 實問 ChatGPT 的回答（摘要）</div>
</div>
</div>

<div class="takeaway mt-2">把限制（張數、T4、商用）寫進問題；AI 的回答一樣要到 Hub 上核對：下一頁。</div>

<!--
★ 問 AI（3 分）：第三次用這一招（L13、L14 之後）。請學員用自己的 AI 問同一段，和右邊對照；回答不同也沒關係，用下一頁的表判斷。講師的原文記在 research/sources.md S8；投影片只放摘要。
-->

---

<div class="eyebrow">01 · Find · 篩選</div>

# 核對 AI 的推薦：它沒回答的欄位，自己補

<table class="mt-1" style="font-size:15px">
<thead><tr><th style="width:18%">AI 推薦</th><th style="width:36%">Hub／GitHub 上在哪（AI 沒給）</th><th style="width:12%">要訓練嗎</th><th>T4</th><th style="width:14%">授權</th></tr></thead>
<tbody>
<tr><td><strong>A IP-Adapter</strong></td><td><code>h94/IP-Adapter</code>（<code>ip-adapter_sd15.bin</code>）</td><td>不用</td><td>✓ 生成 4.73 GB</td><td>Apache-2.0</td></tr>
<tr><td><strong>B DreamBooth LoRA</strong></td><td>diffusers 官方 <code>train_dreambooth_lora.py</code></td><td>要：約 4 分鐘</td><td>✓ 訓練 4.42 GB</td><td>Apache-2.0</td></tr>
<tr><td>C 全部微調</td><td>diffusers 官方 <code>train_dreambooth.py</code></td><td>要</td><td>README：要 8-bit 優化器才擠得下</td><td>Apache-2.0</td></tr>
</tbody>
</table>

<div class="grid grid-cols-2 gap-5 mt-3" style="font-size:16px">
<div class="node node--warm"><strong>AI 漏掉的</strong><small>提示詞問了 Hub 位置、T4、授權，AI 都沒有逐項回答：這幾欄要自己查</small></div>
<div class="node node--primary"><strong>決定</strong><small>三個都用 L14 的 SD1.5（生成的圖、LoRA 都跟著 OpenRAIL-M）；先試 A，不夠再做 B；C 不選</small></div>
</div>

<div class="src">Hub API（2026-12-07）；diffusers dreambooth README（S9）；GB、分鐘：本筆記本 A3、B2 實跑（T4，research/lab-runs.md）</div>

<!--
★ 篩選（4 分）：重點是第一個框：AI 的回答看起來很完整，但提示詞要求的欄位它沒填。和 L14 一樣，一欄一欄核對。
T4 欄的數字是講師 2026-12-07 實跑本筆記本：A3 生成 9 張時 VRAM 峰值 4.73 GB；B2 官方腳本訓練 400 步 3 分 43 秒，nvidia-smi 看到最高 4.42 GB（16 GB 的 T4 都很寬鬆）。課堂上學員要等自己跑到才知道，這裡先給講師的數字當核對結果。全部微調要更新 860M 個參數，README 說要靠 8-bit Adam 才放得進 16 GB，而且 6 張照片很容易背下來：不選。
-->

---

<div class="eyebrow">01 · Find · 問用法</div>

# 先試不訓練的：問 AI 三題 IP-Adapter 的用法

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,1.3fr) minmax(0,1fr)">
<div>

<PromptBox>我在 Colab（T4）已經用 diffusers 載入了 stable-diffusion-v1-5/stable-diffusion-v1-5，存成 pipe。我想加上 h94/IP-Adapter，用一張產品照當參考。請回答：<br>
1. 怎麼把 IP-Adapter 載入這個 pipe？（SD1.5 要用哪個子資料夾、哪個權重檔）<br>
2. 生成時，參考照要用哪個參數交給 pipe？<br>
3. 怎麼控制「多像參考照」？要調整哪個參數？數字大小代表什麼？<br>
請附上 diffusers 文件的出處。</PromptBox>

</div>
<div class="flex flex-col gap-2" style="font-size:15px">
<div class="node"><strong>Adapter（轉接器）＝模型的外掛</strong><small>SD 本體不動，另外掛上一小包權重，多一個本事：看參考照；不要了就卸下（A3 最後）</small></div>
<div class="node node--primary"><strong>答得出這三題，就能寫 A2</strong><small>第 1、3 題 → 載入、設份量<br>第 2 題 → 生成</small></div>
<div class="node node--warm"><strong>核對</strong><small>和 diffusers 文件的 IP-Adapter 頁比；AI 和文件都可能錯，以跑出來的結果為準</small></div>
</div>
</div>

<div class="takeaway mt-2">和 L13、L14 同樣三題：怎麼載入、怎麼交資料、哪個旋鈕控制我要的效果。把答案記下來，下一頁要填。</div>

<!--
★ 問用法（3 分）：先講右上角：Adapter 就像瀏覽器的外掛、遊戲的模組，本體不用重裝，裝上就多一個功能，拔掉就回到原樣；所以第 1 題問的是「怎麼掛上去」，A3 最後的 unload_ip_adapter 就是拔掉。後面的 LoRA 也是同一種外掛，只是那一小包權重要自己訓練。
參考答案：1. pipe.load_ip_adapter("h94/IP-Adapter", subfolder="models", weight_name="ip-adapter_sd15.bin")；2. pipe(prompt, ip_adapter_image=參考照)；3. pipe.set_ip_adapter_scale(0.6)：0 等於只聽文字，越大越像參考照（也越會照抄）。
diffusers 文件 IP-Adapter 頁待講師核對網址（S4）。
-->

---

<div class="eyebrow">02 · Try（先用現成的）· 第二階</div>

# IP-Adapter：給一張參考照，不用訓練

<CellRef id="A2" kind="todo" prompt>在 A2 格，用 pipe 的 <PromptBlank id="try.a2-load" hint="函式名稱" /> 從 Hugging Face 載入 IP-Adapter：h94/IP-Adapter，子資料夾 models，權重檔 ip-adapter_sd15.bin；再用 <PromptBlank id="try.a2-scale" hint="函式名稱" /> 把參考照的份量設成 0.6。接著用 A1 的 gen 把 SCENE 交給 pipe 生成，參考照 REF 用 <PromptBlank id="try.a2-arg" hint="參數名稱" /> 這個參數交進去，存成 img_ip。<br>
規則：只改 A2 的兩個 TODO；不要加 import；每行上面加一行中文註解。</CellRef>

<div class="grid gap-5 mt-3 items-center" style="grid-template-columns:minmax(0,1fr) minmax(0,1.2fr)">
<div style="font-size:17px">

- **REF**：第 1 張產品照（S1 的 <code>photos&#91;0&#93;</code>）
- **SCENE**：<code>a backpack on a snowy mountain</code>
- 提示詞裡**沒有**描述背包的樣子：樣子全部來自參考照

</div>
<div>

<img class="photo" src="/lab15-a2-snow.png" alt="A2 實跑：左邊參考照（一位背著桃紅色背包的人，背景是天空）；右邊 IP-Adapter scale 0.6、提示詞雪山：桃紅色背包很像，但背景是天空和雲，人也畫進來，看不到雪山" style="width:100%;max-height:205px;object-fit:contain"><div class="shot-cap">A2 實跑（T4）：參考照 → scale 0.6、雪山</div>

</div>
</div>

<!--
★ Try（6 分）：空格用上一頁 AI 的回答填，填完再按複製。答案：load_ip_adapter、set_ip_adapter_scale、ip_adapter_image。
gen 是 A1 寫好的小函式：步數、w、seed 都設好了，多給的參數會直接交給 pipe。
A2 實跑（2026-12-07）：背包的顏色、形狀很像參考照，但雪山不見了，背景是參考照的天空，人也畫進來：先不要解釋，下一頁讓學員猜 scale 的影響。
學員跟做：A2 寫 2 分；下載 IP-Adapter 與影像編碼器、生成，約 1 分。
-->

---

<div class="eyebrow">02 · Try · 預測</div>

# 先猜：scale 越大，越像產品，還是越聽提示詞？

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,1fr) minmax(0,1.15fr)">
<div>

<table class="fill tight vlines" style="font-size:16px">
<thead><tr><th style="width:52%">問題</th><th>你猜 scale 幾？</th></tr></thead>
<tbody>
<tr><td>背包最像我們的</td><td class="blank"><FillIn id="ipa.like" hint="0.3／0.6／0.9" /></td></tr>
<tr><td>場景最聽提示詞（雪山、辦公室）</td><td class="blank"><FillIn id="ipa.follow" /></td></tr>
<tr><td>參考照裡不是背包的東西也跑進來</td><td class="blank"><FillIn id="ipa.copy" /></td></tr>
</tbody>
</table>

<FillClear group="ipa" />

</div>
<div>
<div class="flex gap-3 items-center"><img class="photo" src="/lab15-ref-large.png" alt="參考照：一位背著桃紅色背包的人，背景是天空和雲" style="width:48%"><div style="font-size:16px">參考照裡不只有背包：<br>· 一個人<br>· 天空和雲<br><span class="muted">A2 的 0.6 已經看過一張；0.3、0.9 會怎樣？</span></div></div><div class="shot-cap">參考照（S1 的 <code>photos&#91;0&#93;</code>）</div>
</div>
</div>

<CellRef id="A3" kind="run">scale 0.3／0.6／0.9 × 公園、雪山、辦公室，共 9 張；最後卸下 IP-Adapter</CellRef>

<!--
★ 預測（4 分）：先填再跑；右邊只放參考照，不放答案（A3 的 9 張在第 13 頁）。A3 實跑（2026-12-07）：0.3 場景換得過去（長椅、雪山、辦公室），但雪山、辦公室已經出現人；0.6、0.9 背包更像，但背景都變成天空和樹，每張都有人。
第三列的答案就是一個風險：參考照裡有人，就可能把人畫進來（第 32 頁同意的問題）。
學員跟做：A3 9 張 36 秒（VRAM 峰值 4.73 GB）。
-->

---

<div class="eyebrow">02 · Try · 模型手術（認得）</div>

# IP-Adapter 怎麼看參考照：圖的每一塊，也去查參考照

<svg viewBox="0 0 800 250" style="width:100%;max-height:270px" class="mt-1" role="img" aria-label="兩步示意圖。左邊第 1 步比對：生成到一半、還很模糊有雜訊的潛在圖（公園長椅上一個灰色的背包），背包那一塊標亮，當 Query；參考照切成小塊，挑出 4 塊當 Key：頭髮、桃紅色背包、背帶、牛仔褲，權重 0.1、0.6、0.2、0.1，背包那塊線最粗。右邊第 2 步加回去：同樣 4 塊的 Value 乘上權重、加總、乘上 scale，加回背包那一塊，那一塊變成桃紅色。">
  <defs><marker id="kva" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--warm-accent)"/></marker></defs>
  <text x="6" y="18" style="font-size:15px;font-weight:700" fill="var(--primary)">① 比對：這一塊要從參考照的哪幾塊拿資訊？</text>
  <image href="/lab15-attn-latent.png" x="10" y="40" width="152" height="152"/>
  <g stroke="#fff" stroke-width="0.8" opacity="0.7"><line x1="48" y1="40" x2="48" y2="192"/><line x1="86" y1="40" x2="86" y2="192"/><line x1="124" y1="40" x2="124" y2="192"/><line x1="10" y1="78" x2="162" y2="78"/><line x1="10" y1="116" x2="162" y2="116"/><line x1="10" y1="154" x2="162" y2="154"/></g>
  <rect x="86" y="116" width="38" height="38" fill="none" stroke="var(--warm-accent)" stroke-width="3"/>
  <text x="10" y="210" style="font-size:12px" fill="var(--muted-text)">去雜訊到一半（A3 長椅，示意）</text>
  <text x="10" y="228" style="font-size:13px" fill="var(--text)">框起來這一塊＝<tspan font-weight="700">Query</tspan>（查詢）</text>
  <g stroke="var(--warm-accent)" stroke-dasharray="5 3"><line x1="124" y1="135" x2="348" y2="51" stroke-width="1"/><line x1="124" y1="135" x2="348" y2="95" stroke-width="4"/><line x1="124" y1="135" x2="348" y2="139" stroke-width="2"/><line x1="124" y1="135" x2="348" y2="183" stroke-width="1"/></g>
  <image href="/lab15-attn-p1.png" x="350" y="34" width="34" height="34"/><rect x="350" y="34" width="34" height="34" fill="none" stroke="var(--warm-accent)" stroke-width="1.5"/><image href="/lab15-attn-p2.png" x="350" y="78" width="34" height="34"/><rect x="350" y="78" width="34" height="34" fill="none" stroke="var(--warm-accent)" stroke-width="3"/><image href="/lab15-attn-p3.png" x="350" y="122" width="34" height="34"/><rect x="350" y="122" width="34" height="34" fill="none" stroke="var(--warm-accent)" stroke-width="1.5"/><image href="/lab15-attn-p4.png" x="350" y="166" width="34" height="34"/><rect x="350" y="166" width="34" height="34" fill="none" stroke="var(--warm-accent)" stroke-width="1.5"/>
  <g style="font-size:15px" fill="var(--text)"><text x="263" y="77" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke">0.1</text><text x="263" y="104" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke" font-weight="700">0.6</text><text x="263" y="131" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke">0.2</text><text x="263" y="159" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke">0.1</text></g>
  
  <text x="250" y="222" style="font-size:13px" fill="var(--warm-accent)">切出來的小塊＝<tspan font-weight="700">Key</tspan>（索引）</text>
  <line x1="436" y1="10" x2="436" y2="244" stroke="#d6d6d6"/>
  <text x="450" y="18" style="font-size:15px;font-weight:700" fill="var(--primary)">② 加回去：照權重混合 Value</text>
  <image href="/lab15-attn-p1.png" x="456" y="34" width="34" height="34"/><rect x="456" y="34" width="34" height="34" fill="none" stroke="var(--warm-accent)" stroke-width="1.5"/><image href="/lab15-attn-p2.png" x="456" y="78" width="34" height="34"/><rect x="456" y="78" width="34" height="34" fill="none" stroke="var(--warm-accent)" stroke-width="3"/><image href="/lab15-attn-p3.png" x="456" y="122" width="34" height="34"/><rect x="456" y="122" width="34" height="34" fill="none" stroke="var(--warm-accent)" stroke-width="1.5"/><image href="/lab15-attn-p4.png" x="456" y="166" width="34" height="34"/><rect x="456" y="166" width="34" height="34" fill="none" stroke="var(--warm-accent)" stroke-width="1.5"/>
  <g style="font-size:15px" fill="var(--text)"><text x="496" y="57">×0.1</text><text x="496" y="101" font-weight="700">×0.6</text><text x="496" y="145">×0.2</text><text x="496" y="189">×0.1</text></g>
  <g stroke="var(--warm-accent)"><line x1="538" y1="51" x2="578" y2="102" stroke-width="1.2"/><line x1="538" y1="95" x2="578" y2="107" stroke-width="3"/><line x1="538" y1="139" x2="578" y2="113" stroke-width="2"/><line x1="538" y1="183" x2="578" y2="118" stroke-width="1.2"/></g>
  <circle cx="596" cy="110" r="18" fill="#fff" stroke="var(--warm-accent)" stroke-width="1.5"/>
  <text x="596" y="116" text-anchor="middle" style="font-size:18px" fill="var(--warm-accent)">Σ</text>
  <line x1="614" y1="110" x2="632" y2="110" stroke="var(--warm-accent)" stroke-width="1.6" marker-end="url(#kva)"/>
  <rect x="634" y="94" width="68" height="32" rx="6" fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-width="1.5"/>
  <text x="668" y="115" text-anchor="middle" style="font-size:14px;font-weight:700" fill="var(--text)">× scale</text>
  <line x1="702" y1="110" x2="740" y2="110" stroke="var(--warm-accent)" stroke-width="1.6" marker-end="url(#kva)"/>
  <text x="720" y="102" text-anchor="middle" style="font-size:18px;font-weight:700" fill="var(--warm-accent)">＋</text>
  <image href="/lab15-attn-after.png" x="744" y="88" width="44" height="44"/>
  <rect x="744" y="88" width="44" height="44" fill="none" stroke="var(--warm-accent)" stroke-width="3"/>
  <text x="766" y="150" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">這一塊</text><text x="766" y="166" text-anchor="middle" style="font-size:12px;font-weight:700" fill="var(--warm-accent)">變桃紅</text>
  <text x="456" y="222" style="font-size:13px" fill="var(--warm-accent)">同樣的小塊＝<tspan font-weight="700">Value</tspan>（內容）：顏色、樣子</text>
</svg>

<div class="formula mt-1" style="font-size:16px;text-align:center">這一塊 ← 這一塊 ＋ 查文字的結果（L14，不動） ＋ <b style="color:var(--warm-accent)">scale × (0.1·V₁ ＋ 0.6·V₂ ＋ 0.2·V₃ ＋ 0.1·V₄)</b></div>

<div class="takeaway mt-2">IP-Adapter 不改 SD1.5，只在旁邊多接一組「查參考照」的連線；所以參考照每次都要給，它不會記住產品。</div>

<div class="src">Ye et al., IP-Adapter, 2023（S4，機制待確認）；注意力怎麼計算在 L17 教，今天只要這張圖</div>

<!--
★ 分支（3 分）：兩步講。① 比對：標亮的這一塊拿去和參考照每一小塊的 Key 比，越像權重越大（合起來是 1），就像 L14 第 20 頁查字的那組連線。左邊是 A3 公園長椅那張加上模糊和雜訊（示意：去雜訊做到一半的樣子），框起來的是背包那一塊；背包故意調成灰色：顏色不是提示詞給的，是從參考照的 Value 加回來的，加完那一塊變桃紅（右邊的「這一塊」是示意，不是實算）。參考照挑出頭髮、背包、背帶、牛仔褲 4 塊；權重不是「長得像」直接算的，是模型學出來的投影決定的：這一塊要的是背包的顏色和樣子，所以背包那塊（2 號）權重最大。Key 和 Value 都從同一小塊來，只是各經過一個不同的投影（L17 再講）。② 加回去：用這組權重把每一小塊的 Value（內容）混在一起，乘上 scale，加回這一塊；scale 0 就等於沒加。文字那條照舊，所以是兩份結果相加。權重是示意，不是實際數值；Query／Key／Value 怎麼算在 L17。

講師補充（不用講給學員）：論文叫 decoupled cross-attention：文字和影像各有一組 key／value 投影，結果相加；scale 乘在影像那一組上。參考照先經過 CLIP 的影像編碼器（L14 第 16 頁的另一半）。
常見誤解：IP-Adapter 會記住產品。它什麼都沒學，每次生成都要再給參考照。
-->

---

<div class="eyebrow">02 · Try · 模型手術（認得）</div>

# 新的那條路是學出來的：作者訓練好了

<svg viewBox="0 0 760 330" style="width:100%;max-height:262px" role="img" aria-label="IP-Adapter 的架構（依論文圖 1 重畫）：參考照經過凍結的影像編碼器、訓練過的投影，變成參考照的小塊；文字經過凍結的文字編碼器變成文字的小塊；U-Net 每一組注意力裡有兩條查的路：原本凍結的查文字、新加且訓練過的查參考照；兩條路都接到 U-Net 的 7 段">
  <defs>
    <marker id="ipw" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--warm-accent)"/></marker>
    <marker id="ipb" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--primary)"/></marker>
    <marker id="ipg" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--muted-text)"/></marker>
  </defs>
  <g style="font-size:14px" fill="var(--text)">
    <image href="/lab15-ref-photo.png" x="6" y="18" width="62" height="62"/>
    <text x="37" y="98" text-anchor="middle" style="font-size:13px" fill="var(--muted-text)">參考照</text>
    <line x1="70" y1="49" x2="90" y2="49" stroke="var(--warm-accent)" stroke-width="1.6" marker-end="url(#ipw)"/>
    <rect x="92" y="26" width="116" height="46" rx="8" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="1.2"/>
    <text x="150" y="46" text-anchor="middle">❄ 影像編碼器</text><text x="150" y="64" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">CLIP（L14）</text>
    <line x1="208" y1="49" x2="226" y2="49" stroke="var(--warm-accent)" stroke-width="1.6" marker-end="url(#ipw)"/>
    <rect x="228" y="26" width="72" height="46" rx="8" fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-width="1.5"/>
    <text x="264" y="54" text-anchor="middle">🔥 投影</text>
    <line x1="300" y1="49" x2="318" y2="49" stroke="var(--warm-accent)" stroke-width="1.6" marker-end="url(#ipw)"/>
    <text x="360" y="32" text-anchor="middle" style="font-size:12px" fill="var(--warm-accent)">參考照的小塊</text>
    <g fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-width="1.2"><rect x="320" y="40" width="20" height="20"/><rect x="340" y="40" width="20" height="20"/><rect x="360" y="40" width="20" height="20"/><rect x="380" y="40" width="20" height="20"/></g>
    <line x1="402" y1="50" x2="448" y2="50" stroke="var(--warm-accent)" stroke-width="1.6" marker-end="url(#ipw)"/>
    <rect x="436" y="4" width="318" height="92" rx="10" fill="none" stroke="var(--warm-accent)" stroke-width="1.5" stroke-dasharray="6 4"/>
    <text x="595" y="22" text-anchor="middle" style="font-size:13px;font-weight:700" fill="var(--warm-accent)">每一組注意力裡：兩條「查」的路</text>
    <rect x="450" y="32" width="140" height="52" rx="8" fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-width="1.5"/>
    <text x="520" y="54" text-anchor="middle" style="font-weight:700">🔥 查參考照</text><text x="520" y="73" text-anchor="middle" style="font-size:12px" fill="var(--warm-accent)">新加的分支</text>
    <rect x="602" y="32" width="140" height="52" rx="8" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="1.2"/>
    <text x="672" y="54" text-anchor="middle" style="font-weight:700">❄ 查文字</text><text x="672" y="73" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">原本的（L14）</text>
    <path d="M520,84 V110 H190" fill="none" stroke="var(--warm-accent)" stroke-width="1.6"/>
    <path d="M672,84 V118 H180" fill="none" stroke="var(--primary)" stroke-width="1.6"/>
    <polygon points="160,132 380,152 600,132 600,268 380,248 160,268" fill="var(--soft-blue)" opacity="0.7"/>
    <g fill="#8fb0e0">
      <rect x="183" y="150" width="22" height="104"/><rect x="243" y="160" width="22" height="84"/><rect x="303" y="170" width="22" height="64"/><rect x="369" y="176" width="22" height="52"/><rect x="435" y="170" width="22" height="64"/><rect x="495" y="160" width="22" height="84"/><rect x="555" y="150" width="22" height="104"/>
    </g>
    <g stroke="var(--primary)" stroke-width="1.3" marker-end="url(#ipb)"><line x1="189" y1="118" x2="189" y2="148"/><line x1="249" y1="118" x2="249" y2="158"/><line x1="309" y1="118" x2="309" y2="168"/><line x1="375" y1="118" x2="375" y2="174"/><line x1="441" y1="118" x2="441" y2="168"/><line x1="501" y1="118" x2="501" y2="158"/><line x1="561" y1="118" x2="561" y2="148"/></g>
    <g stroke="var(--warm-accent)" stroke-width="1.3" marker-end="url(#ipw)"><line x1="199" y1="110" x2="199" y2="148"/><line x1="259" y1="110" x2="259" y2="158"/><line x1="319" y1="110" x2="319" y2="168"/><line x1="385" y1="110" x2="385" y2="174"/><line x1="451" y1="110" x2="451" y2="168"/><line x1="511" y1="110" x2="511" y2="158"/><line x1="571" y1="110" x2="571" y2="148"/></g>
    <text x="380" y="288" text-anchor="middle" style="font-weight:700">❄ U-Net（SD1.5 的 7 段，共 16 組注意力，第 26 頁）</text>
    <rect x="62" y="166" width="50" height="62" rx="4" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="1.2"/>
    <text x="87" y="246" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">有雜訊的潛在圖</text>
    <line x1="114" y1="197" x2="156" y2="197" stroke="var(--muted-text)" stroke-width="1.6" marker-end="url(#ipg)"/>
    <line x1="604" y1="197" x2="640" y2="197" stroke="var(--muted-text)" stroke-width="1.6" marker-end="url(#ipg)"/>
    <rect x="644" y="166" width="50" height="62" rx="4" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="1.2"/>
    <text x="669" y="246" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">少一點雜訊</text>
    <text x="6" y="318" style="font-size:13px;font-family:var(--font-mono, monospace)" fill="var(--muted-text)">a backpack on a snowy mountain</text>
    <line x1="252" y1="314" x2="270" y2="314" stroke="var(--primary)" stroke-width="1.6" marker-end="url(#ipb)"/>
    <rect x="272" y="296" width="110" height="34" rx="8" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="1.2"/>
    <text x="327" y="318" text-anchor="middle">❄ 文字編碼器</text>
    <line x1="382" y1="314" x2="400" y2="314" stroke="var(--primary)" stroke-width="1.6" marker-end="url(#ipb)"/>
    <g fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="1.1"><rect x="402" y="304" width="20" height="20"/><rect x="422" y="304" width="20" height="20"/><rect x="442" y="304" width="20" height="20"/><rect x="462" y="304" width="20" height="20"/><rect x="482" y="304" width="20" height="20"/></g>
    <path d="M504,314 H752 V60 H746" fill="none" stroke="var(--primary)" stroke-width="1.6" marker-end="url(#ipb)"/>
  </g>
</svg>

<div class="muted mt-2" style="font-size:16px;text-align:center"><strong>❄ 凍結</strong>：SD1.5 的 U-Net、兩個編碼器　　<strong style="color:var(--warm-accent)">🔥 作者訓練的</strong>：投影＋「查參考照」，我們直接下載</div>

<div class="takeaway mt-2">不用訓練，是因為作者已經訓練好這條路；等一下 LoRA 的 🔥 要自己訓練。</div>

<div class="src">依 Ye et al., IP-Adapter, 2023 圖 1 重畫（S4）</div>

<!--
★ 學出來的分支（2 分）：上一頁說「多一組連線去查參考照」；這頁回答「這組連線哪裡來的？」：IP-Adapter 的作者凍結整個 SD1.5，只訓練兩塊（🔥）：把影像編碼器的輸出變成參考照小塊的投影，和每組注意力裡新加的「查參考照」。訓練一次，之後換任何參考照都能用，所以我們站在第二階、不用訓練。
講師補充（不用講給學員）：論文說可訓練的參數約 22M，用約 1,000 萬組圖文（LAION-2B、COYO-700M 的子集）訓練；待講師對照論文確認（S4）。投影是 Linear＋LayerNorm；新加的是每個 attn2 裡的 to_k_ip、to_v_ip，結果和原本查文字的結果相加，scale 乘在新的那邊。
❄／🔥 這兩個記號第 23 頁（全部微調 vs LoRA）和第 26 頁（LoRA 插在哪裡）會再用。
-->

---

<div class="eyebrow">02 · Try · 決定</div>

# 夠了嗎？用 KPI 決定要不要往上一階

<div class="grid gap-5 mt-1 items-start" style="grid-template-columns:minmax(0,1.25fr) minmax(0,1fr)">
<div>
<img class="photo" src="/lab15-a3-grid.png" alt="A3 實跑：左欄是參考照（一位背著桃紅色背包的人）；scale 0.3 的三張場景照提示詞換成公園長椅、雪山、辦公室，背包款式不一；scale 0.6、0.9 的背景都變成參考照的天空和樹，連人也畫進來" style="width:100%;max-height:330px;object-fit:contain"><div class="shot-cap">A3 實跑（T4）：scale 0.3／0.6／0.9 × 公園長椅、雪山、辦公室</div>
</div>
<div style="font-size:17px">

**看左邊 9 張，對照需求單的 KPI：**

1. 產品認得出來嗎？（顏色、前口袋、徽章）
2. 場景照提示詞換得過去嗎？
3. 同一個產品，每張都一樣嗎？

<div class="node mt-3" style="font-size:15px"><strong>夠了 → 停</strong><small>交出「參考照＋scale」的用法，不用訓練</small></div>
<div class="node node--primary mt-2" style="font-size:15px"><strong>不夠 → 往上一階</strong><small>第 3 階（更多資料）做不到；第 4 階：用 6 張照片微調</small></div>

</div>
</div>

<!--
★ 決定（2 分）：問題讓學員口頭回答，不用填。A3 實跑（2026-12-07，T4，9 張 36 秒、VRAM 峰值 4.73 GB）：
1. scale 0.3：背包是桃紅色，但款式、口袋每張不一樣，徽章幾乎沒有；scale 0.9：徽章、口袋都對了。
2. scale 0.3：公園長椅、雪山、辦公室都有（但雪山、辦公室已經多了一個人）；scale 0.6、0.9：背景都變成參考照的天空和樹，雪山和辦公室不見了，連參考照裡的人、捲髮都畫進來。
3. 都不一樣：每張的款式隨 scale 和場景變。
結論：0.3 場景換得過去，但每張的背包不一樣、還多出人；0.6、0.9 背包像了，場景不見。沒有一個 scale 三題都做到，所以往上一階。第 28 頁的 2D 圖會量成數字（D1：0.9 是 0.952／26.9，拉扯很明顯；但 0.3 的 0.897／34.2 兩個都不低：第 3 題「每張都一樣嗎」和「多出人」，這兩個數字量不到，要看圖）。
-->

---

<div class="eyebrow">03 · Adapt（調整）· 問 AI</div>

# 再問 AI：DreamBooth LoRA 怎麼訓練、怎麼用？

<div class="grid gap-5 mt-1" style="grid-template-columns:minmax(0,1.2fr) minmax(0,1fr)">
<div>

<PromptBox>我在 Colab（T4）已經用 diffusers 載入了 stable-diffusion-v1-5/stable-diffusion-v1-5，存成 pipe。我想用 DreamBooth LoRA，讓它認得我們的產品（一個背包，6 張照片）。請回答：怎麼訓練 LoRA，並使用訓練過後的權重？<br>
請附上 diffusers 文件的出處。</PromptBox>

<div class="node node--warm mt-3" style="font-size:15px"><strong>核對：它的數字是它的起點，不是我們的</strong><small>600 步、rank 8、8-bit Adam、從 GitHub 裝最新版 diffusers：都要回到 README 和實跑確認（第 17 頁）</small></div>

</div>
<div class="flex flex-col gap-2" style="font-size:15px">
<div class="node node--primary"><strong>訓練：官方腳本</strong><small><code>train_dreambooth_lora.py</code>＋一串參數：照片、識別字、步數、rank…</small></div>
<div class="node"><strong>結果：一個小檔案</strong><small><code>pytorch_lora_weights.safetensors</code>：不是完整的模型，是加在 SD1.5 上的一小塊</small></div>
<div class="node"><strong>使用：掛回原本的 SD</strong><small><code>pipe.load_lora_weights(資料夾)</code>；可以調份量、開關、卸下</small></div>
<div class="shot-cap">講師 2026-12-08 實問 ChatGPT 的回答（摘要）</div>
</div>
</div>

<div class="takeaway mt-2">AI 給了方向和名字；接下來兩頁先懂這些名字，再讀 README。</div>

<!--
★ 問 AI（4 分）：第 6 頁問「有哪些方法」，第 8 頁問 IP-Adapter「怎麼用」；這頁是同一招，問第二個方法 DreamBooth LoRA 怎麼訓練、怎麼用。請學員用自己的 AI 問，和右邊對照。
回答裡的新名字：識別字（第 15 頁）、rank（第 16 頁）、腳本的參數（第 17 頁讀 README）、load_lora_weights（C1）。
核對的重點（左下框）：ChatGPT 建議 600 步、rank 8、8-bit Adam、git clone 最新版 diffusers 再 pip install -e。我們用 400 步、rank 4、不用 8-bit Adam（T4 只用到 4.42 GB），而且下載和已安裝 diffusers 同版本的腳本，不裝最新版（版本不合會出錯）。它也正確提醒了：訓練前要把 pipe 移出 GPU（B2 也這樣做）。講師的原文摘要記在 research/sources.md S10。
-->
---

<div class="eyebrow">03 · Adapt · DreamBooth</div>

# DreamBooth：給產品取一個罕見的名字

<div class="node" style="font-size:17px"><strong>DreamBooth＝一種微調（fine-tuning）方法</strong><small>用幾張產品照繼續訓練 SD，教它一個新名字。今天搭配 LoRA：只訓練外掛的一小塊（下一頁）</small></div>

<div class="grid grid-cols-[1fr_1fr] gap-6 mt-3" style="font-size:18px">
<div>

<div class="node node--primary" style="font-size:22px;text-align:center;padding:14px">a photo of <span style="color:var(--warm-accent)"><b>sks</b></span> <b>backpack</b></div>

- **sks**：識別字（identifier），一個很少見、意思很少的字 → 學成「這一個背包」
- **backpack**：類別詞（class noun），讓模型從「已經會畫的背包」出發

</div>
<div>

- 訓練：6 張照片，提示詞都是同一句
- 使用：<code>a photo of sks backpack on a snowy mountain</code> → 我們的背包，新的場景
- 名字不一定要 sks：重點是「少見」

</div>
</div>

<div class="takeaway mt-3">提示詞描述不出來的東西，就給它一個名字，用照片教它那個名字是什麼。</div>

<div class="src">Ruiz et al., DreamBooth, 2023（S3，待確認）</div>

<!--
★ DreamBooth（4 分）：先講上面那一行：DreamBooth 是「怎麼微調」的方法（幾張照片＋一個罕見名字）；LoRA 是「訓練哪些權重」（只訓練外掛的一小塊）。今天兩個一起用，所以官方腳本叫 train_dreambooth_lora.py。為什麼不用「our backpack」？our 是常見字，已經有意思了；sks 少見，比較不會干擾。常見誤解：要很多照片。論文用 3～5 張；重點是角度、背景要不同（不然連背景都背下來，第 29 頁）。
-->

---

<div class="eyebrow">03 · Adapt · LoRA</div>

# LoRA：W 不動，旁邊加兩個很細的矩陣

<div class="grid grid-cols-[1.1fr_1fr] gap-6 mt-2 items-center">
<div>

<svg viewBox="0 0 340 240" style="width:100%;max-height:250px" aria-label="輸入 x 分成兩條路：上面經過大方塊 W（凍結），下面先經過扁平的 A 再經過細長的 B（要訓練）；兩條路在加號相加成為輸出">
  <defs><marker id="lora-a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="var(--muted-text)"/></marker></defs>
  <text x="4" y="118" style="font-size:18px" fill="var(--text)">x</text>
  <path d="M20,112 L40,112 L40,55 L70,55" stroke="var(--muted-text)" stroke-width="1.5" fill="none" marker-end="url(#lora-a)"/>
  <path d="M40,112 L40,170 L70,170" stroke="var(--muted-text)" stroke-width="1.5" fill="none" marker-end="url(#lora-a)"/>
  <rect x="72" y="15" width="90" height="80" fill="var(--surface)" stroke="#b8b8b8" stroke-width="2"/>
  <text x="105" y="62" style="font-size:22px" fill="var(--muted-text)">W</text>
  <text x="74" y="110" style="font-size:14px" fill="var(--muted-text)">d × d，凍結</text>
  <rect x="72" y="160" width="70" height="20" fill="var(--warm-accent)" fill-opacity="0.25" stroke="var(--warm-accent)" stroke-width="2"/>
  <text x="100" y="175" style="font-size:15px" fill="var(--warm-accent)">A</text>
  <path d="M142,170 L160,170" stroke="var(--muted-text)" stroke-width="1.5" fill="none" marker-end="url(#lora-a)"/>
  <rect x="162" y="135" width="18" height="70" fill="var(--warm-accent)" fill-opacity="0.25" stroke="var(--warm-accent)" stroke-width="2"/>
  <text x="166" y="175" style="font-size:15px" fill="var(--warm-accent)">B</text>
  <text x="40" y="232" style="font-size:14px" fill="var(--warm-accent)">A：r × d、B：d × r，要訓練</text>
  <path d="M162,55 L240,55 L240,98" stroke="var(--muted-text)" stroke-width="1.5" fill="none" marker-end="url(#lora-a)"/>
  <path d="M180,170 L240,170 L240,126" stroke="var(--muted-text)" stroke-width="1.5" fill="none" marker-end="url(#lora-a)"/>
  <circle cx="240" cy="112" r="13" fill="#fff" stroke="var(--primary)" stroke-width="2"/>
  <text x="232" y="119" style="font-size:20px" fill="var(--primary)">+</text>
  <path d="M253,112 L285,112" stroke="var(--muted-text)" stroke-width="1.5" fill="none" marker-end="url(#lora-a)"/>
  <text x="288" y="118" style="font-size:16px" fill="var(--text)">輸出</text>
</svg>

</div>
<div style="font-size:18px">

- W 就是 U-Net 裡的一個 Linear（03a 的 <code>nn.Linear</code>）；插在哪幾層：第 26 頁
- 輸出 ＝ W·x ＋ B·(A·x)
- r（秩）很小：4、8、16
- B 一開始是 0 → 訓練前和原模型一模一樣
- **照著算**：320 × 320 的層，r＝4<br>全部：320 × 320 ＝ 102,400<br>LoRA：2 × 320 × 4 ＝ **2,560**（2.5%）

</div>
</div>

<div class="takeaway mt-2">讀作：「原本的答案不動，再加一個『只有 r 個方向』的小修正」。</div>

<div class="src">Hu et al., 2022 §4.1（S2，待確認）；320 是 SD1.5 U-Net 第一層的通道數</div>

<!--
★ LoRA（5 分）：LoRA（Low-Rank Adaptation，低秩適應）。這頁接在 DreamBooth 後面：DreamBooth 是「怎麼教」，這頁是「訓練哪些權重」；為什麼不全部微調，第 23 頁再對照。r 讀作「秩」：這個小修正最多只能往 r 個方向改。B 初始化為 0 很重要：一開始 B·A＝0，模型和原本完全一樣，訓練只會慢慢加上修正。
常見誤解：LoRA 是另一個模型。它是一小塊「差值」，要加在原本的 SD1.5 上才能用。
-->

---

<div class="eyebrow">03 · Adapt · 讀 README</div>

# 讀 README：貼給 AI，請它翻譯、照我們的資料調參數

<div style="font-size:15px">README 的 LoRA 那一節：<a href="https://github.com/huggingface/diffusers/tree/v0.43.0/examples/dreambooth#training-with-low-rank-adaptation-of-large-language-models-lora" target="_blank">github.com/huggingface/diffusers/…/dreambooth#training-with-low-rank-adaptation…</a></div>

<div class="mt-2">

<PromptBox>我想用 diffusers 官方的 train_dreambooth_lora.py 訓練 LoRA，讓 Stable Diffusion 1.5 認得我們的產品。下面是它 README 裡「Training with LoRA」那一節：
<PromptPaste id="adapt.readme" hint="把 README 的「Training with Low-Rank Adaptation of Large Language Models (LoRA)」整節貼在這裡" />
請用繁體中文回答：<br>
1. 範例指令的每個參數，各用一句話說明它在做什麼。<br>
2. 我們的資料：6 張同一個背包的產品照（不同角度、不同背景），放在一個資料夾；想用「a photo of sks backpack」叫出它。在 Colab 免費的 T4（16 GB）上訓練，希望幾分鐘內跑完。<br>
3. 照我們的資料，參數要怎麼調？哪些照範例、哪些要改、哪些可以拿掉？</PromptBox>

</div>

<div class="takeaway mt-2">AI 回答完：下一頁把它建議的值填進表格。數字和 AI 不一樣沒關係，先照它的說明理解每個參數在做什麼。</div>

<!--
★ README（5 分）：先示範一次：點連結打開 README，從「Training with Low-Rank Adaptation of Large Language Models (LoRA)」標題選到下一個同級標題（Training with Flax/JAX）之前，整節複製，貼進左邊的框，按「複製」貼給 AI。英文看不懂沒關係，讓 AI 翻譯，再照我們的資料（第 2 題）調參數。
學員不需要事先知道要問哪些項目：AI 回答完，下一頁的表把答案整理成配方卡，每一次微調都問這幾件事：資料、訓練哪裡、loss、設定、量測、存檔（L20 微調 LLM 也用同一張）。拿 AI 的回答和第 19 頁的解答對照：AI 可能建議 rank 8、600 步、8-bit Adam（第 14 頁），都不是錯，但我們實跑用的是解答那一組。README 範例本來就寫 --lr_warmup_steps=0；如果 AI 把它拿掉，預設 500 步比整個訓練還長。範例沒有、我們加上的：--rank、--gradient_checkpointing、--mixed_precision（T4 省記憶體，第 22 頁）。
業界最常見的微調方式：迴圈別人寫好了，你用參數決定資料、訓練哪裡、怎麼訓練。三種跑微調的方式：自己寫迴圈（L11 那種）、函式庫的訓練器、官方腳本＋README。今天是第三種，也是業界最常見的。
學員常問：參數那麼多怎麼知道哪些要設？答：先看 README 的範例，範例沒有的就用預設值；有疑問就看 python train_dreambooth_lora.py --help 或問 AI。
lr_warmup_steps 的預設值 500 步，比我們整個訓練（400 步）還多，所以要設成 0。push_to_hub 會上傳到 Hub、wandb 要登入、validation_prompt 會在訓練中生成圖，三個都拿掉。這個預設值在腳本的參數說明裡查到（S9），這就是「讀 README 和 --help」的價值。
-->

---

<div class="eyebrow">03 · Adapt · 練習</div>

# 把 AI 的回答填成表格：每個參數要設多少？

<table class="fill tight vlines mt-2" style="font-size:16px">
<thead><tr><th style="width:27%">參數</th><th style="width:23%">值</th><th style="width:27%">參數</th><th>值</th></tr></thead>
<tbody>
<tr><td><code>--instance_prompt</code></td><td colspan="3" class="blank"><FillIn id="readme.prompt" hint="叫出產品的那句話" /></td></tr>
<tr><td><code>--rank</code></td><td class="blank"><FillIn id="readme.rank" hint="數字" /></td><td><code>--resolution</code></td><td class="blank"><FillIn id="readme.res" hint="數字" /></td></tr>
<tr><td><code>--train_batch_size</code></td><td class="blank"><FillIn id="readme.batch" hint="一次幾張" /></td><td><code>--max_train_steps</code></td><td class="blank"><FillIn id="readme.steps" hint="步數" /></td></tr>
<tr><td><code>--learning_rate</code></td><td class="blank"><FillIn id="readme.lr" hint="數字" /></td><td><code>--lr_scheduler</code></td><td class="blank"><FillIn id="readme.sched" hint="名稱" /></td></tr>
<tr><td><code>--lr_warmup_steps</code></td><td class="blank"><FillIn id="readme.warmup" hint="步數" /></td><td><code>--mixed_precision</code></td><td class="blank"><FillIn id="readme.prec" hint="精度" /></td></tr>
<tr><td><code>--gradient_checkpointing</code></td><td class="blank"><FillIn id="readme.gc" check /></td><td colspan="2"><small>打勾＝要打開</small></td></tr>
</tbody>
</table>

<div class="muted mt-2" style="font-size:15px">已給：照片 <code>PHOTO_DIR</code>、存檔 <code>LORA_DIR</code>。這張表就是配方卡的「資料、訓練哪裡、設定」。</div>

<FillClear group="readme" />

<!--
★ 填表（4 分）：個人練習、不收回。照上一頁 AI 的回答填；AI 沒提到的（例如 rank、gradient_checkpointing），請學員再問 AI 一句「這個參數在我們的情況要設多少？」。填的值會自動帶進第 20 頁 B1 的提示詞。
這張表就是配方卡的「資料、訓練哪裡、設定」三格；loss 腳本寫好了，量測在 C1、D 段，存檔已給 LORA_DIR。
-->
---
hostOnly: true
---

<div class="eyebrow">03 · Adapt · 練習解答</div>

# 練習解答：我們的參數，和為什麼

<table class="vlines tight" style="font-size:13px;line-height:1.25">
<thead><tr><th style="width:10%">配方卡</th><th style="width:33%">參數</th><th style="width:17%">值</th><th>為什麼</th></tr></thead>
<tbody>
<tr><td>資料</td><td><code>--instance_prompt</code></td><td>a photo of sks backpack</td><td>識別字＋類別詞（第 15 頁）</td></tr>
<tr><td>訓練哪裡</td><td><code>--rank</code></td><td>4</td><td>範例沒寫（預設 4）；小的就夠，檔案約 3 MB</td></tr>
<tr><td rowspan="5">設定</td><td><code>--resolution</code>、<code>--train_batch_size</code></td><td>512、1</td><td>README 範例；SD1.5 是 512 × 512</td></tr>
<tr><td><code>--max_train_steps</code></td><td>400</td><td>範例 500；照片少，T4 實跑 3 分 43 秒</td></tr>
<tr><td><code>--learning_rate</code></td><td>1e-4</td><td>README：LoRA 可比全部微調（2e-6）大很多</td></tr>
<tr><td><code>--lr_scheduler</code>、<code>--lr_warmup_steps</code></td><td>constant、0</td><td>範例；不寫會暖身 500 步，比整個訓練長</td></tr>
<tr><td><code>--mixed_precision</code><br><code>--gradient_checkpointing</code></td><td>fp16、打開</td><td>範例沒寫；T4 省記憶體（第 22 頁）</td></tr>
<tr><td>存檔</td><td><code>--output_dir</code></td><td><code>LORA_DIR</code></td><td>LoRA 檔存在 lora_sks_backpack</td></tr>
<tr><td>拿掉</td><td colspan="2"><code>--push_to_hub</code>、<code>--report_to</code>、<code>--validation_prompt</code></td><td>要帳號；訓練中生成圖很花時間</td></tr>
</tbody>
</table>

<!--
★ 解答（1 分）：重點：AI 給的數字不一樣也沒關係；今天全班用這一組，結果才能和講師的實跑比。AI 常給 rank 8、600 步、8-bit Adam（第 14 頁）：不是錯，是另一組起點。今天用這一組，因為 C1、D 段的圖和數字是用它實跑的（2026-12-07，research/lab-runs.md）。loss 腳本寫好了（和 L11 一樣比雜訊的 MSE），量測在 C1、D 段，所以表上沒有這兩格。
-->

---

<div class="eyebrow">03 · Adapt · 實作</div>

# 寫出訓練參數，按下訓練

<CellRef id="B1" kind="todo" prompt>在 B1 格的 TODO（上面下載官方腳本的幾行已經寫好），把第 18 頁表格裡的設定寫成 train_dreambooth_lora.py 的參數清單 ARGS，一個參數一個字串：基礎模型 MODEL、照片資料夾 PHOTO_DIR、輸出資料夾 LORA_DIR、提示詞「<PromptBlank id="readme.prompt" hint="叫出產品的那句話" />」、解析度 <PromptBlank id="readme.res" hint="數字" />、一次 <PromptBlank id="readme.batch" hint="張數" /> 張、打開梯度檢查點、混合精度 <PromptBlank id="readme.prec" hint="精度" />、學習率 <PromptBlank id="readme.lr" hint="數字" />、學習率排程 <PromptBlank id="readme.sched" hint="名稱" />、暖身 <PromptBlank id="readme.warmup" hint="步數" /> 步、訓練 <PromptBlank id="readme.steps" hint="步數" /> 步、rank <PromptBlank id="readme.rank" hint="數字" />、seed 0。<br>
規則：不要上傳到 Hub、不要用 wandb、訓練中不要生成圖；只改 B1 的 TODO；每個參數後面加一行中文註解，寫它在做什麼。</CellRef>

<CellRef id="B2" kind="run">先把 pipe 搬到 CPU，再 <code>accelerate launch</code> 官方腳本；跑的時候我們繼續上課</CellRef>

<div class="grid grid-cols-2 gap-5 mt-2" style="font-size:16px">
<div class="expect">B2 實跑（T4）最後兩行：<br><code>訓練（含載入模型）288s | nvidia-smi 看到的 GPU 用量最高 4.42 GB</code><br><code>LoRA 檔：256 個矩陣（A、B 各一半）、797,184 個參數、3.2 MB</code></div>
<div class="node node--warm"><strong>斷線或來不及</strong><small>用講師訓練好的 <code>lora_sks_backpack</code>（共用雲端硬碟），放進筆記本旁邊，跳到 C1</small></div>
</div>

<!--
★ 實作（4 分）：空格和第 18 頁的表是同一組答案：學員在第 18 頁填過，這裡會自動帶進來，只要檢查、按複製。答案（照提示詞的順序）：a photo of sks backpack、512、1、fp16、1e-4、constant、0、400、4。學員不用知道指令怎麼寫：值都決定好了，剩下「排成一行一個參數」交給 AI。
B1 先下載官方腳本（和已安裝的 diffusers 同版本），再把參數排成清單，印出來就是 README 那種一行一個參數的指令；B2 才真的訓練。跑完 B1 可以打開左邊「檔案」面板裡的 train_dreambooth_lora.py 捲一下：B2 執行的就是這個檔案，不是黑盒子。B2 先把 pipe 搬到 CPU：訓練腳本是另一個程式，要自己載入一份 SD1.5，GPU 要讓出來。
B2 實跑（2026-12-07）：進度列 400 步 3 分 43 秒（1.79 it/s），最後 loss 0.193；含載入模型共 288 秒。輸出很長（下載、警告訊息），請學員只看最後兩行。
學員跟做：B1 檢查、複製、執行約 1 分（下載一個檔案幾秒）；B2 按下去後接著講第 21–26 頁。
-->

---

<div class="eyebrow">03 · Adapt · 打開腳本</div>

# 腳本裡面在做什麼：就是 L11 的那個迴圈

<svg viewBox="0 0 720 250" style="width:100%;max-height:250px" role="img" aria-label="訓練的一步：照片經 VAE 編碼成潛在 x0，加上雜訊 eps 得到 x_t；x_t、t 和文字 a photo of sks backpack 送進 U-Net（凍結）加 LoRA，預測雜訊；預測和真的雜訊比 MSE；只更新 LoRA 的 A、B">
  <defs><marker id="sc-a" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--muted-text)"/></marker></defs>
  <g style="font-size:15px" fill="var(--text)">
    <rect x="10" y="30" width="90" height="56" rx="8" fill="var(--surface)" stroke="#b8b8b8" stroke-width="1.5"/><text x="55" y="63" text-anchor="middle">一張照片</text>
    <line x1="100" y1="58" x2="128" y2="58" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#sc-a)"/>
    <rect x="132" y="30" width="110" height="56" rx="8" fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-width="2"/><text x="187" y="55" text-anchor="middle" fill="var(--warm-accent)" style="font-weight:700">① VAE 編碼</text><text x="187" y="75" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">4 × 64 × 64 的潛在</text>
    <line x1="242" y1="58" x2="270" y2="58" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#sc-a)"/>
    <text x="290" y="63" text-anchor="middle">x0</text>
    <line x1="306" y1="58" x2="334" y2="58" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#sc-a)"/>
    <rect x="338" y="30" width="118" height="56" rx="8" fill="var(--surface)" stroke="#b8b8b8" stroke-width="1.5"/><text x="397" y="55" text-anchor="middle">＋ 雜訊 eps</text><text x="397" y="75" text-anchor="middle" style="font-size:12px" fill="var(--muted-text)">隨機挑第 t 步</text>
    <line x1="456" y1="58" x2="484" y2="58" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#sc-a)"/>
    <text x="502" y="63" text-anchor="middle">x_t</text>
    <line x1="502" y1="72" x2="502" y2="140" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#sc-a)"/>
    <rect x="420" y="146" width="170" height="64" rx="10" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="2"/><text x="505" y="172" text-anchor="middle" style="font-weight:700">U-Net（凍結）</text><text x="505" y="195" text-anchor="middle" fill="var(--warm-accent)" style="font-weight:700">③ ＋ LoRA 的 A、B</text>
    <rect x="606" y="140" width="108" height="76" rx="8" fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-width="2"/><text x="660" y="164" text-anchor="middle" fill="var(--warm-accent)" style="font-weight:700">② 條件</text><text x="660" y="184" text-anchor="middle" style="font-size:12px">a photo of</text><text x="660" y="200" text-anchor="middle" style="font-size:12px">sks backpack</text>
    <line x1="606" y1="178" x2="594" y2="178" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#sc-a)"/>
    <text x="560" y="135" style="font-size:13px" fill="var(--muted-text)">＋ t</text>
    <line x1="420" y1="178" x2="330" y2="178" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#sc-a)"/>
    <text x="270" y="183" text-anchor="middle" fill="var(--primary)" style="font-weight:700">預測 eps_pred</text>
    <line x1="397" y1="90" x2="300" y2="160" stroke="var(--secondary)" stroke-width="2" stroke-dasharray="6 4"/>
    <text x="90" y="150" fill="var(--secondary)" style="font-weight:700">loss ＝ MSE(eps_pred, eps)</text>
    <text x="90" y="230" fill="var(--warm-accent)" style="font-weight:700">反向傳播：只有 A、B 被更新，U-Net 本身不動</text>
  </g>
</svg>

<div class="grid grid-cols-3 gap-4 mt-1" style="font-size:15px">
<div class="node node--warm"><strong>① 在潛在上</strong><small>照片先經過 VAE（L07），在 4 × 64 × 64 上加雜訊</small></div>
<div class="node node--warm"><strong>② 條件是一句話</strong><small>每一步都配「a photo of sks backpack」（L14 的文字條件）</small></div>
<div class="node node--warm"><strong>③ 只更新 A、B</strong><small>U-Net 凍結；梯度只流到 LoRA（下兩頁）</small></div>
</div>

<div class="takeaway mt-2">和 L11 第 14 頁同一個迴圈：加雜訊 → 預測雜訊 → MSE；只差這三處。</div>

<!--
★ 打開腳本（4 分）：B2 正在跑的就是這個迴圈。對照 L11 第 14 頁：L11 是在 32 × 32 的小圖上、沒有條件、整個網路都更新；今天三處不同。
想看程式的學員：筆記本最後的附錄有手寫的精簡版，和腳本做同一件事（第 38 頁）。
-->

---

<div class="eyebrow">03 · Adapt · T4 設定</div>

# 在一張 T4 上訓練：省記憶體的四個設定

<table class="mt-2" style="font-size:17px">
<thead><tr><th style="width:26%">設定（B1 的參數）</th><th>做什麼</th><th style="width:30%">代價</th></tr></thead>
<tbody>
<tr><td>512px、一次一張</td><td>SD1.5 原本的大小；batch＝1</td><td>每步只看一張，loss 跳動大</td></tr>
<tr><td>fp16 混合精度</td><td>U-Net 用 fp16 算，只有 LoRA 的 A、B 用 fp32 更新（L02、L04 學過 fp16）</td><td>幾乎沒有</td></tr>
<tr><td>梯度檢查點</td><td>反向傳播時才重算中間結果，不全部存（gradient checkpointing）</td><td>慢一些</td></tr>
<tr><td>只訓練 LoRA</td><td>優化器只要記 A、B 的狀態；不用 8-bit 優化器</td><td>能學的東西比全部微調少</td></tr>
</tbody>
</table>

<div class="takeaway mt-3">VRAM 不夠時，用時間換記憶體；有這四個設定，B2 訓練最高只用 4.42 GB。</div>

<div class="src">B2 實跑（T4，2026-12-07）：nvidia-smi 最高 4.42 GB、400 步 3 分 43 秒；README 的全部微調要 8-bit 優化器（bitsandbytes）才擠得進 16 GB</div>

<!--
★ T4 設定（3 分）：8-bit 優化器把優化器的狀態壓成 8 位元，全部微調時很有用；只訓練 LoRA 時狀態本來就很小，所以不用（少一個相依套件）。腳本的 GPU 用量是 nvidia-smi 看到的整張卡用量，和上一版筆記本（自己寫的迴圈，2026-11-27）用的 max_memory_allocated 不是同一種量法（上一版 6.98 GB），不能直接比大小；學員問起再講。
-->

---

<div class="eyebrow">04 · Open（打開黑盒子）· 兩種做法</div>

# 全部微調 vs LoRA

<div class="grid grid-cols-2 gap-6 mt-3" style="font-size:18px">
<div class="node"><strong>全部微調（DL 課學過）</strong><small>U-Net 約 860M 個參數全部更新：<br>· 每個參數都要存梯度和優化器狀態 → T4 很吃緊<br>· 6 張照片、860M 個參數 → 很容易背下來<br>· 存一份新模型 ≈ 幾 GB</small></div>
<div class="node node--primary"><strong>LoRA（低秩適應）</strong><small>原本的權重 W 凍結，旁邊加一小塊 B·A：<br>· 只訓練 U-Net 的 0.09%（797,184 個，B2 實跑）<br>· T4 跑得動<br>· 存下來只有幾 MB，可以隨時開關</small></div>
</div>

<div class="takeaway mt-4">和 DL 課的遷移學習同一個想法：大部分凍結；LoRA 連一層都不解凍，只在旁邊加一小塊。</div>

<div class="src">DL 課 pp.56–66（遷移學習、凍結）；Hu et al., LoRA, 2022（S2，待確認）；797,184：B2 實跑；860M：上一版實跑印出的 U-Net 參數量（research/lab-runs.md）</div>

<!--
★ 全部 vs LoRA（3 分）：LoRA（Low-Rank Adaptation，低秩適應）。「秩」第 16 頁已經用圖講過，這頁回頭和全部微調對照，不講線性代數。
-->

---

<div class="eyebrow">04 · Open · 練習（不用 AI）</div>

# 練習：一個 768 × 768 的層，LoRA 要學幾個數字？

<div class="muted" style="font-size:17px">照第 16 頁「照著算」的方法。比例＝LoRA ÷ 全部（768 × 768 ＝ 589,824）。</div>

<table class="fill tight vlines mt-2">
<thead><tr><th style="width:14%">r</th><th>LoRA 參數（2 × 768 × r）</th><th>佔全部的比例</th></tr></thead>
<tbody>
<tr><td>4</td><td class="blank"><FillIn id="lora.p4" hint="例：2,560……" /></td><td class="blank"><FillIn id="lora.f4" /></td></tr>
<tr><td>8</td><td class="blank"><FillIn id="lora.p8" /></td><td class="blank"><FillIn id="lora.f8" /></td></tr>
<tr><td>16</td><td class="blank"><FillIn id="lora.p16" /></td><td class="blank"><FillIn id="lora.f16" /></td></tr>
</tbody>
</table>

<FillClear group="lora" />

<div class="muted mt-2" style="font-size:16px">再想：r 加倍，LoRA 檔案大約變幾倍？（B2 印出的檔案大小是 r＝4 的）</div>

<!--
★ 無 AI 檢核點（5 分）：個人作業、不收回。768 是 SD1.5 文字向量的寬度，也是 U-Net 部分層的寬度。這時候 B2 應該還在訓練。
-->

---
hostOnly: true
---

<div class="eyebrow">04 · Open · 練習解答</div>

# 練習解答：r 加倍，參數就加倍

<table class="vlines" style="font-size:18px">
<thead><tr><th style="width:14%">r</th><th>LoRA 參數</th><th>比例</th></tr></thead>
<tbody>
<tr><td>4</td><td>2 × 768 × 4 ＝ 6,144</td><td>1.04%</td></tr>
<tr><td>8</td><td>12,288</td><td>2.08%</td></tr>
<tr><td>16</td><td>24,576</td><td>4.17%</td></tr>
</tbody>
</table>

<div class="takeaway mt-4">怎麼判斷：參數和 r 成正比；即使 r＝16，也不到全部的 5%。檔案大小同樣約和 r 成正比。</div>

<!--
★ 解答（2 分）：固定公式，不是模型輸出。
-->

---

<div class="eyebrow">04 · Open · 插在哪裡</div>

# LoRA 插在哪裡：U-Net 裡負責「查」的那些層

<svg viewBox="0 -22 720 272" style="width:100%;max-height:265px" role="img" aria-label="上排：U-Net 的 7 段，有注意力的段標出注意力層數（2、2、2、1、3、3、3，共 16）；下排放大其中一個：兩層注意力，圖的每一塊互相查、圖的每一塊查文字，每層裡 4 個 Linear，旁邊各掛一對 A、B；查文字那層多一組查參考照的虛線（IP-Adapter）">
  <g style="font-size:13px" fill="var(--text)">
    <text x="360" y="-6" text-anchor="middle" fill="var(--muted-text)">U-Net 的 7 段；× 數字＝這一段有幾組注意力，共 16 組（其他是卷積，不加 LoRA）</text>
    <g fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="1.5">
      <rect x="20" y="20" width="80" height="44" rx="6"/><rect x="115" y="20" width="80" height="44" rx="6"/><rect x="210" y="20" width="80" height="44" rx="6"/><rect x="320" y="20" width="80" height="44" rx="6"/><rect x="430" y="20" width="80" height="44" rx="6"/><rect x="525" y="20" width="80" height="44" rx="6"/><rect x="620" y="20" width="80" height="44" rx="6"/>
    </g>
    <text x="60" y="38" text-anchor="middle">下 320</text><text x="155" y="38" text-anchor="middle">下 640</text><text x="250" y="38" text-anchor="middle">下 1280</text><text x="360" y="38" text-anchor="middle">中 1280</text><text x="470" y="38" text-anchor="middle">上 1280</text><text x="565" y="38" text-anchor="middle">上 640</text><text x="660" y="38" text-anchor="middle">上 320</text>
    <g fill="var(--warm-accent)"><text x="60" y="56" text-anchor="middle">× 2</text><text x="155" y="56" text-anchor="middle">× 2</text><text x="250" y="56" text-anchor="middle">× 2</text><text x="360" y="56" text-anchor="middle">× 1</text><text x="470" y="56" text-anchor="middle">× 3</text><text x="565" y="56" text-anchor="middle">× 3</text><text x="660" y="56" text-anchor="middle">× 3</text></g>
    <path d="M250,64 L120,104" stroke="var(--muted-text)" stroke-dasharray="4 3" fill="none"/><path d="M250,64 L600,104" stroke="var(--muted-text)" stroke-dasharray="4 3" fill="none"/>
    <rect x="20" y="104" width="680" height="140" rx="10" fill="#ffffff" stroke="#b8b8b8"/>
    <text x="40" y="130" style="font-weight:700">一組注意力（放大）＝ 兩層</text>
    <rect x="40" y="142" width="300" height="88" rx="8" fill="var(--surface)" stroke="#b8b8b8"/>
    <text x="54" y="162">圖的每一塊互相查</text>
    <rect x="380" y="142" width="300" height="88" rx="8" fill="var(--surface)" stroke="#b8b8b8"/>
    <text x="394" y="162">圖的每一塊查文字（L14）</text>
    <g fill="#ffffff" stroke="var(--primary)" stroke-width="1.2">
      <rect x="54" y="176" width="58" height="26" rx="4"/><rect x="124" y="176" width="58" height="26" rx="4"/><rect x="194" y="176" width="58" height="26" rx="4"/><rect x="264" y="176" width="58" height="26" rx="4"/>
      <rect x="394" y="176" width="58" height="26" rx="4"/><rect x="464" y="176" width="58" height="26" rx="4"/><rect x="534" y="176" width="58" height="26" rx="4"/><rect x="604" y="176" width="58" height="26" rx="4"/>
    </g>
    <g text-anchor="middle" style="font-size:12px"><text x="83" y="194">Linear</text><text x="153" y="194">Linear</text><text x="223" y="194">Linear</text><text x="293" y="194">Linear</text><text x="423" y="194">Linear</text><text x="493" y="194">Linear</text><text x="563" y="194">Linear</text><text x="633" y="194">Linear</text></g>
    <g fill="var(--warm-accent)" text-anchor="middle" style="font-size:12px;font-weight:700"><text x="83" y="220">A·B</text><text x="153" y="220">A·B</text><text x="223" y="220">A·B</text><text x="293" y="220">A·B</text><text x="423" y="220">A·B</text><text x="493" y="220">A·B</text><text x="563" y="220">A·B</text><text x="633" y="220">A·B</text></g>
    <rect x="588" y="148" width="86" height="20" rx="5" fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-dasharray="5 3"/>
    <text x="631" y="162" text-anchor="middle" style="font-size:12px" fill="var(--warm-accent)">＋IP-Adapter</text>
  </g>
</svg>

<div style="font-size:17px" class="mt-1">16 組 × 2 層 × 4 個 Linear ＝ <b>128 對 A·B</b>；r＝4 時加總 <b>797,184</b> 個參數（B2 實跑印出：256 個矩陣）</div>

<div class="takeaway mt-2">插的動作不用自己做：<code>load_ip_adapter</code> 已經幫我們插好 IP-Adapter，<code>load_lora_weights</code> 也一樣，原本的 W 都不動。</div>

<!--
★ 插在哪裡（3 分）：學員還沒學注意力的細節（L17），所以只說「負責查的那些層，每層裡 4 個 Linear」。
講師備註（精確名稱，不用講）：官方腳本的 target_modules 是 to_q、to_k、to_v、to_out.0（還有 add_k_proj、add_v_proj，SD1.5 沒有這兩種層）；attn1 是自注意力，attn2 是交叉注意力，attn2 的 to_k、to_v 輸入是文字的 768 維。797,184 逐層算過：d＝320、640、1280 各 5、5、6 組，每組 56d ＋ 6,144（r＝4）。
怎麼插：diffusers 透過 PEFT 管理 LoRA，原本的 nn.Linear 被包起來變成 base_layer（權重不動、不複製），旁邊掛 lora_A、lora_B；所以可以 disable_lora／enable_lora 開關、unload_lora_weights 卸下、set_adapters 同時用好幾個；要部署也可以 fuse_lora 把 B·A 直接加進 W。IP-Adapter 在 diffusers 是換掉 attn2 的注意力處理器，加一組 to_k_ip、to_v_ip（待對照文件）。
-->

---

<div class="eyebrow">05 · Measure（量測驗收）· 前後對照</div>

# 前後對照：同一個 seed，只差 LoRA 開關

<div class="grid grid-cols-[1.25fr_1fr] gap-6 mt-1">
<div>
<img class="photo" src="/lab15-c1-before-after.png" alt="C1 實跑：上排 LoRA 關，公園是深藍背包、雪山是藍綠背包、辦公室是咖啡色背包；下排 LoRA 開，公園和辦公室變成桃紅色背包，雪山還是藍綠色背包" style="height:250px;margin:0 auto;object-fit:contain"><div class="shot-cap" style="text-align:center">C1 實跑（官方腳本，T4）：LoRA 關（上）／開（下）</div>
</div>
<div style="font-size:17px">

- **LoRA 關**：「sks backpack」對原本的 SD1.5 沒有意義 → 一般的背包
- **LoRA 開**：三個場景，背包像我們的嗎？背景換了嗎？
- **稽核**：載入 LoRA 前畫一張，關掉 LoRA 再畫一次：最大像素差應該是 0

</div>
</div>

<CellRef id="C1" kind="run">pipe 搬回 GPU；載入 LoRA；三個場景各畫「關」和「開」；印出稽核的最大像素差</CellRef>

<div class="expect">C1 實跑：<code>稽核：LoRA 關掉後 vs 載入 LoRA 前，最大像素差 0（0＝原本的 SD1.5 沒被改）</code></div>

<!--
★ 前後對照（4 分）：C1 實跑（2026-12-07，官方腳本）：公園和辦公室的背包從深藍、咖啡色變成桃紅色，形狀也像我們的；雪山那張 LoRA 開了還是藍綠色的背包（只多了兩個小徽章）：一個場景沒學到。上一版（自己寫的迴圈，2026-11-27）也是雪山沒學到。請學員看自己的結果，不要預設 LoRA 一定成功。
最大像素差 0：LoRA 是包在原本的層旁邊，關掉就完全回到原本的 SD1.5（第 26 頁）。
學員跟做：C1 7 張約 40 秒（估計：C1 沒有印時間）。
-->

---

<div class="eyebrow">05 · Measure · 2D</div>

# 像不像產品 × 聽不聽提示詞：三種方法放同一張圖

<div class="grid grid-cols-[1fr_1.1fr] gap-6 mt-0 items-center">
<div style="font-size:16px">

- **x 軸：像不像我們的產品**：和 6 張訓練照比 CLIP 影像相似度，取最像的那張
- **y 軸：聽不聽提示詞**：CLIP 分數（L14 第 26 頁），圖和「a photo of a backpack ＋ 場景」比
- 每一點＝一張圖；大點＝平均
- KPI 要**兩個都高**：右上角

</div>
<div>

<img class="photo" src="/lab15-d1-2d.png" alt="D1 實跑的 2D 圖：x 軸像不像產品、y 軸聽不聽提示詞；只用提示詞在左邊中間，IP-Adapter 0.3 在右上，0.6 和 0.9 在最右下靠近參考線，LoRA 在中間偏上" style="width:100%;max-height:228px;object-fit:contain"><div class="shot-cap">D1 實跑（T4）：大點＝三個場景的平均；虛線＝參考線 0.954</div>

</div>
</div>

<CellRef id="D1" kind="run">畫 2D 圖，印出每個方法的兩個平均和每張的值</CellRef>

<div class="takeaway mt-2">只看一個數字會被騙：IP-Adapter 0.9 最像（0.952），卻最不聽提示詞（26.9）。</div>

<!--
★ 2D 量測（5 分）：請學員先猜三個方法會落在哪一區，再看 D1。分數的絕對值不重要，看相對位置（L14 的 CLIP 分數也是這樣）。
D1 實跑（2026-12-07），像不像／聽不聽：只用提示詞 0.811／31.4；IP-Adapter 0.3 0.897／34.2、0.6 0.942／27.5、0.9 0.952／26.9；LoRA 0.856／33.9。
要誠實講的一點：這次 IP-Adapter 0.3 兩個數字都比 LoRA 高。可是第 13 頁的圖裡，0.3 的背包款式每張不一樣，雪山、辦公室還多了一個人。講師判讀：x 軸量的是整張圖和訓練照的相似度，訓練照裡有人、有天空，畫進人和天空也會加分；所以數字要和圖一起看，這正是 takeaway 的意思。LoRA 的三張裡雪山沒學到（第 27 頁），也把平均拉低。
學員跟做：D1 下載 CLIP（約 600 MB）＋生成，約 1 分（估計：D1 沒有印時間）。
-->

---

<div class="eyebrow">05 · Measure · 過度擬合</div>

# 過度擬合：每張都長得像某一張訓練照？

<div class="grid grid-cols-[1fr_1fr] gap-6 mt-0" style="font-size:16px">
<div>

- **好**：產品認得出來，場景照提示詞換掉
- **背下來**：每張都是訓練照的姿勢和背景，「雪山」也變成訓練照的地點
- **量法**：和最像的訓練照並排，看相似度
- **參考線 0.954**：訓練照彼此最像的平均（D1）；生成圖比它還高 → 懷疑背下來

<div class="node node--primary mt-1" style="font-size:15px"><strong>prior preservation（先驗保留）</strong><small>同時用「一般背包」的圖一起訓練，不要忘記背包本來的樣子；腳本有這個參數，今天只講概念</small></div>

</div>
<div>

<img class="photo" src="/lab15-d2-nearest.png" alt="D2 實跑：上排三張 LoRA 生成圖（公園長椅 0.885、雪山 0.835、辦公室 0.848），下排各自最像的訓練照；姿勢和背景都不一樣" style="width:100%;max-height:265px;object-fit:contain"><div class="shot-cap">D2 實跑（T4）：上排 LoRA 生成、下排最像的訓練照</div>

</div>
</div>

<CellRef id="D2" kind="run">每張 LoRA 圖和最像的訓練照並排，標出相似度</CellRef>

<div class="takeaway mt-2">loss 低不等於成功：要看「場景換不換得過去」。</div>

<!--
★ 過度擬合（4 分）：D2 實跑（2026-12-07）：公園 0.885、雪山 0.835、辦公室 0.848，平均 0.856，都低於參考線 0.954；並排看，姿勢和背景都和訓練照不同：沒有背下來的跡象（但只有三張）。公園和辦公室最像的都是第 1 張（有人背著的那張）。上一版（自己寫的迴圈）平均 0.857，幾乎一樣。常見誤解：loss 越低越好：DreamBooth 的 loss 本來就跳動很大，不太能拿來判斷。
學員跟做：D2 幾秒。
-->

---

<div class="eyebrow">05 · Measure · 延伸</div>

# 一次只改一件事：步數 400 → 1200

<div class="grid grid-cols-2 gap-6 mt-3" style="font-size:17px">
<div>

1. B1 把 <code>--max_train_steps</code> 改成 1200，重跑 B1、B2、C1、D1、D2
2. 預測：x 軸（像不像）會變大還是變小？y 軸（聽不聽）呢？
3. 雪山的背景，會不會變成訓練照的地點？

</div>
<div>

<div class="node node--warm"><strong>其他可以試的</strong><small>· <code>--rank</code> 4 → 16：檔案多大？效果有差嗎？<br>· 換成你自己的產品照（6～10 張、不同角度、不同背景）</small></div>

</div>
</div>

<div class="takeaway mt-4">一次只改一個參數，才知道是哪個參數造成的改變（L14 同一個原則）。</div>

<!--
○ 延伸（1 分）：課堂時間不夠就當回家作業。400 步 3 分 43 秒（B2 實跑），1200 步估計約 11 分鐘（沒有實跑過）。
-->

---

<div class="eyebrow">06 · Ship（交付）</div>

# Ship：LoRA 檔＋使用說明＋配方卡

<div class="grid grid-cols-3 gap-4 mt-3" style="font-size:16px">
<div class="node node--primary"><strong>LoRA 檔</strong><small><code>lora_sks_backpack/</code> 裡的一個 <code>.safetensors</code> 檔：只有 A、B，幾 MB；要加在 SD1.5 上才能用</small></div>
<div class="node node--primary"><strong>使用說明</strong><small>D3 寫成 <code>README.md</code>：基礎模型、提示詞要寫 sks backpack、訓練設定、驗收結果、限制</small></div>
<div class="node node--primary"><strong>配方卡</strong><small>第 18 頁的表：別人要重新訓練（換新產品）時照著做</small></div>
</div>

<CellRef id="D3" kind="run">寫使用說明；刪掉 pipe，從頭建一個新的 pipeline 載入 LoRA，畫「海灘上的 sks backpack」</CellRef>

<div class="flex gap-4 items-center mt-1"><img class="photo" src="/lab15-d3-beach.png" alt="D3 實跑：新 pipeline 加 LoRA 畫的海灘，背包是藍綠色，不是我們的桃紅色" style="height:150px"><div class="expect" style="flex:1">D3 實跑：<br><code>lora_sks_backpack/README.md  0.00 MB</code><br><code>lora_sks_backpack/pytorch_lora_weights.safetensors  3.23 MB</code><br>海灘圖的背包是<b>藍綠色</b>：這個場景沒學到 → 寫進使用說明的「限制」</div></div>

<div class="takeaway mt-2">交付前在「乾淨」的地方重新載入一次：品牌部拿到的只有這個資料夾。</div>

<!--
★ Ship（3 分）：D3 是在同一個工作階段裡新建 pipeline，模擬品牌部；真正的乾淨測試是重新啟動執行階段後只跑 S1 再載入（筆記本延伸題 4）。
D3 實跑（2026-12-07）：LoRA 檔 3.23 MB；但海灘圖的背包是藍綠色，和第 27 頁雪山一樣沒學到。這正是重新載入測試的價值：交付前就發現，寫進 README 的「限制」，或回到配方卡（步數、更多不同背景的照片，第 30 頁）。
學員跟做：D3 約 1 分（重新載入 SD1.5）。
-->

---

<div class="eyebrow">07 · 風險（Risk）</div>

# 風險：照片的同意、智慧財產、模仿別的品牌

<div class="grid grid-cols-3 gap-4 mt-3" style="font-size:17px">
<div class="node node--warm"><strong>只用自有的照片</strong><small>產品照要是公司拍的、或有授權；照片裡有人（今天的第 1 張有人背著背包），要有本人同意；IP-Adapter 的 scale 大時，連人都會畫進來（第 13 頁）</small></div>
<div class="node node--warm"><strong>不訓練別人的產品</strong><small>拿競爭對手的產品、他人的作品訓練 LoRA，可能侵害商標、著作權</small></div>
<div class="node node--warm"><strong>LoRA 檔也是資產</strong><small>它記住了產品的樣子：和原始照片一樣要管控，不要隨便上傳到公開網站（所以 B1 不用 <code>--push_to_hub</code>）</small></div>
</div>

<div class="takeaway mt-4">LoRA 學得越像，越要確定「它學的東西你有權使用」。</div>

<div class="src">今天的背包照：Unsplash 授權（S1、S6，待確認）。法律問題以公司法務意見為準</div>

<!--
★ 風險（3 分）：用真人的臉訓練 LoRA（換臉）也是同一個技術，和 L10 的 deepfake 風險連起來。
-->

---

<div class="eyebrow">08 · 解決方案卡</div>

# 解決方案卡：今天這張單

<table class="fill tight mt-1" style="font-size:16px"><thead><tr><th style="width:34%">問題</th><th>你的答案</th></tr></thead><tbody>
<tr><td>1 輸入什麼、輸出什麼？（任務名稱）</td><td class="blank"><FillIn id="card.q1" hint="例：幾張產品照＋一段文字 → 新場景的產品圖……" /></td></tr>
<tr><td>2 手上有什麼資料？</td><td class="blank"><FillIn id="card.q2" /></td></tr>
<tr><td>3 哪一類模型？</td><td class="blank"><FillIn id="card.q3" /></td></tr>
<tr><td>4 現成工具？為什麼選它？T4 跑得動嗎？授權呢？</td><td class="blank"><FillIn id="card.q4" /></td></tr>
<tr><td>5 在我們的需求上怎麼量？</td><td class="blank"><FillIn id="card.q5" /></td></tr>
<tr><td>6 不夠時：哪個槓桿？要微調嗎？要改結構嗎？</td><td class="blank"><FillIn id="card.q6" hint="例：第 2 階 IP-Adapter → …" /></td></tr>
</tbody></table>

<FillClear group="card" />

<div class="takeaway mt-2">每一堂都填同一張卡：課程結束時，你有一本自己的「遇到新需求怎麼解」手冊。</div>

<!--
★ 解決方案卡（3 分）：參考答案：1 主體驅動生成（subject-driven generation）：幾張產品照＋文字 → 新場景裡的同一個產品；2 6～10 張自有產品照；3 文字條件的潛在擴散模型（SD1.5）＋參考照條件或 LoRA；4 先 IP-Adapter（Apache-2.0、不訓練），不夠再用 diffusers 官方 DreamBooth-LoRA 腳本（T4 放得下、檔案幾 MB）；全部微調不選；5 同一個 seed 開關 LoRA、像不像 × 聽不聽（2D）、和最像訓練照比；6 槓桿階梯：提示詞 → IP-Adapter → LoRA 微調（今天停在這）；結構：IP-Adapter 和 LoRA 都是 diffusers 幫我們插好的分支，不用自己改。
-->

---

<div class="eyebrow">08 · 遷移練習</div>

# 遷移練習：電商組要所有商品圖都是同一種色調

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L15-遷移】部門：電商組<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>商品圖來自不同攝影師，色調不一；要統一成「溫暖、低飽和」的品牌色調</dd>
    <dt>可用資料</dt><dd>300 張商品照；品牌手冊的色調範例 3 張</dd>
    <dt>限制</dt><dd>Colab T4；產品的形狀、Logo 不能被改；下週上架</dd>
  </dl>
</div>

<div class="muted mt-3" style="font-size:18px">5 分鐘，在解決方案卡上填這張單：要不要訓練 LoRA？槓桿階梯爬到第幾階就夠？怎麼量「產品沒被改」？</div>

<!--
★ 遷移練習（5 分＋講解）：參考答案：1 影像調色／色彩風格統一（color grading），不是生成任務；2 300 張照片、3 張範例；3 不一定要模型：第 1 階就夠：固定的調色設定（色彩查找表 LUT、白平衡、飽和度）批次套用；4 影像處理套件（Pillow、OpenCV）或攝影軟體的預設；要用 SD 的話 img2img 或 IP-Adapter 都會改到產品；5 和 L14 C5 一樣量產品區改變多少、和品牌範例比色彩分布、人工抽查；6 不用微調、不用改結構：訓練 LoRA 反而會讓產品形狀被改，而且下週就要上架。
重點：今天學了 LoRA，不代表每張單都要訓練；槓桿階梯在第 1 階就停。和 L14 的去背遷移練習同一個套路。
-->

---

<div class="eyebrow">總整理</div>

# 今天學到的概念鏈

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-4">
  <span class="chip">提示詞不夠</span><span class="arrow">→</span>
  <span class="chip">槓桿階梯</span><span class="arrow">→</span>
  <span class="chip">IP-Adapter（加一條分支）</span><span class="arrow">→</span>
  <span class="chip">W ＋ B·A</span><span class="arrow">→</span>
  <span class="chip">README → 配方卡</span><span class="arrow">→</span>
  <span class="chip">官方腳本＝L11 的迴圈 ＋ 三處不同</span><span class="arrow">→</span>
  <span class="chip">插進 128 對</span><span class="arrow">→</span>
  <span class="chip">像不像 × 聽不聽、背下來了沒</span>
</div>

<div class="takeaway mt-6">讓模型認識一個特定的東西：先試不訓練的，再訓練一小塊；最後確認它沒有背下來。</div>

<!--
★ 總整理（1 分）：請學員用一句話說出 LoRA 為什麼能在 T4 上訓練（凍結 W，只訓練很細的 A、B）。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 1／2（iPAS 題型）：點選答案

<Mcq id="quiz1.q1" :n="1" :answer="1"
  :options="['全部更新', '凍結不動，只訓練 B 和 A', '刪掉', '換成 8 位元']"
  :why="['全部更新是完整微調，不是 LoRA，T4 也放不下。', '', '刪掉原權重，模型就沒有東西可用了。', '換成 8 位元是量化，另一種省記憶體的方法，不是 LoRA 的做法。']"
  explain="LoRA 凍結 W，只訓練很細的 B 和 A，用的時候加上 BA；所以參數少、檔案小。">
LoRA 訓練時，原本的權重 W？
</Mcq>

<Mcq id="quiz1.q2" :n="2" :answer="2"
  :options="['589,824', '6,144', '12,288', '64']"
  :why="['589,824 ＝ 768 × 768，是整層的參數，完整微調才要訓練這麼多。', '6,144 是 r＝4 的結果（2 × 768 × 4），這題 r＝8。', '', '64 是 r × r，不是矩陣大小。']"
  explain="B 是 768 × 8，A 是 8 × 768，合計 2 × 768 × 8 ＝ 12,288，約為原層的 2%。">
768 × 768 的層加 r＝8 的 LoRA，要訓練幾個參數？
</Mcq>

<FillClear group="quiz1" corner />

<!--
★ 檢核 1／2（1 分）：學員自己點；點錯會出現「再想想」和該選項錯在哪，可再點一次。答案：1 B、2 C。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 2／2（iPAS 題型）：點選答案

<Mcq id="quiz2.q3" :n="3" :answer="1"
  :options="['IP-Adapter 0.9', '先試不訓練的；KPI 不夠才訓練 LoRA', '直接全部微調', '多寫幾句提示詞就好']"
  :why="['scale 越大越像，但場景會被參考照帶走，也不一定達到 KPI。', '', '6 張照片全部微調很容易背下來，T4 也很吃緊。', '第 4 頁：提示詞描述的是類別，畫不出「這一個」產品。']"
  explain="槓桿階梯：便宜的先試，每一階用 KPI 檢查，達到就停；不夠才往上爬到微調。">
品牌部只有 6 張產品照，要 SD 畫出「我們的」產品，第一步應該？
</Mcq>

<Mcq id="quiz2.q4" :n="4" :answer="0"
  :options="['過度擬合，背下了訓練照', 'r 太小', '指導強度太低', 'VAE 壞了']"
  :why="['', 'r 太小是學不夠像產品，不是把背景背下來。', '指導強度低是圖不聽提示詞，不是背景一模一樣。', 'VAE 壞了會色偏或破碎，不是背景相同。']"
  explain="訓練太久或訓練照的背景太單一，LoRA 連背景都背下來，這叫過度擬合；換背景提示詞也沒用。">
生成的「雪山上的背包」背景和訓練照一模一樣，最可能是？
</Mcq>

<FillClear group="quiz2" corner />

<!--
★ 檢核 2／2（1 分）：答案：3 B、4 A。
全部答案與理由：
1 B：LoRA 凍結 W，只訓練很細的 B 和 A，用的時候加上 BA；所以參數少、檔案小。
2 C：B 是 768 × 8，A 是 8 × 768，合計 2 × 768 × 8 ＝ 12,288，約為原層的 2%。
3 B：槓桿階梯：便宜的先試，每一階用 KPI 檢查，達到就停；不夠才往上爬到微調。
4 A：訓練太久或訓練照的背景太單一，LoRA 連背景都背下來，這叫過度擬合；換背景提示詞也沒用。
-->

---

<div class="eyebrow">附錄 · 選修</div>

# 自己寫一次：腳本裡的迴圈（精簡版）

```python
# ① latents：6 張照片先用 VAE 編碼好　② text_emb：「a photo of sks backpack」
cfg = LoraConfig(r=4, lora_alpha=4,
                 target_modules=["to_q", "to_k", "to_v", "to_out.0"])
unet.add_adapter(cfg)                       # ③ 掛上 A、B
opt = torch.optim.AdamW([p for p in unet.parameters() if p.requires_grad], lr=1e-4)
for step in range(400):
    x0 = latents[torch.randint(0, len(latents), (1,))]   # 隨機挑一張照片
    noise = torch.randn_like(x0)                         # 題目：雜訊
    t = torch.randint(0, 1000, (1,), device=device)      # 隨機挑一個時間步
    xt = noise_sched.add_noise(x0, noise, t)             # 加雜訊
    pred = unet(xt, t, encoder_hidden_states=text_emb).sample
    loss = F.mse_loss(pred.float(), noise.float())       # 和 L11 一樣的 MSE
    opt.zero_grad(); loss.backward(); opt.step()         # 只更新 A、B
```

<div class="takeaway mt-2">和第 21 頁的圖一一對應；腳本多做的是讀資料夾、混合精度、存檔、記錄。</div>

<!--
○ 選修（1 分）：想知道腳本細節的學員看。精簡版：省略了 VAE 編碼與文字編碼那兩行（在 no_grad 裡先算好）、GradScaler（fp16 的梯度縮放）和翻轉增強。
來源：筆記本最後的附錄（只看不跑）；上一版筆記本的完整版本在 git 歷史（2026-11-27 實跑：174 秒、6.98 GB）。
-->

---

<div class="eyebrow">附錄</div>

# Textual inversion：只學一個新字（只認名字）

<div style="font-size:19px" class="mt-4">

- 模型完全不動，只學一個新字（例如 <code>&lt;our-bag&gt;</code>）的嵌入向量（L13 的嵌入）
- 檔案很小（只有一個向量）；但能學到的細節比 LoRA 少
- AI 這次沒有推薦它；看到 Civitai 等網站上的 embedding 檔，就是這個

</div>

<div class="takeaway mt-4">三種「讓模型認識我們產品」的方法：IP-Adapter（不訓練）、textual inversion（只學一個字）、LoRA（學一小塊權重）。</div>

<div class="src">Gal et al., 2023（S5，待確認）</div>

<!--
○ 選修（1 分）：只認名字。
-->

---

<div class="eyebrow">附錄 · 備用</div>

# rank 和 alpha（選讀）

<div style="font-size:19px" class="mt-4">

- 實際加上的修正 ＝ (α ／ r) · B·A
- α（alpha）是縮放係數；官方腳本設 α＝r，所以係數是 1
- 換 r 時若固定 α，修正的大小就會跟著變：調 r 時記得一起看 α
- 部署時可以把 (α ／ r) · B·A 直接加進 W（<code>fuse_lora</code>），之後就分不開了

</div>

<div class="takeaway mt-4">r 決定「能改多少方向」，α／r 決定「改多大力」。</div>

<!--
△ 附錄（1 分）：學員問 lora_alpha 是什麼時再講。官方腳本 v0.43.0 的 LoraConfig 是 r＝args.rank、lora_alpha＝args.rank（S9；腳本第 939–945 行）。
-->

---
hostOnly: true
---

<div class="eyebrow">下一步</div>

# 下一堂 L16：GAN 還是擴散？公司標準選哪個？

<div style="font-size:19px" class="mt-4">

- 技術長室：季節性產品照編修要定一個公司標準
- 同一張照片、三種方法：CycleGAN、InstructPix2Pix、SD ＋ LCM-LoRA（又一個 LoRA！）
- 學習評量（a）：寫一頁備忘錄，用自己的證據說明 GAN vs 擴散

</div>

<!--
★ 下一步（1 分）：預告。LCM-LoRA 是把「少步數生成」的能力做成一個 LoRA，今天的 load_lora_weights 明天會再用到。
-->
