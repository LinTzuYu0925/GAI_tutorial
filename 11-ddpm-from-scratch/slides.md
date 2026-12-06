---
theme: default
title: GAN 一直畫一樣的圖？先用現成的擴散模型
info: |
  生成式AI原理 · L11
  行銷部嫌 GAN 的型錄縮圖變化不夠。先用現成的 DDPM 生成、調步數，再打開它：模型怎麼一步一步去噪、怎麼學會猜雜訊；寫出訓練與取樣的關鍵幾行，最後用 DDIM 解決「太慢」。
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
exportFilename: 11-ddpm-from-scratch
layout: center
class: cover
---

<div class="eyebrow">生成式AI原理 · L11</div>

# GAN 一直畫一樣的圖？先用現成的擴散模型

<p class="subtitle">先生成、調步數；再打開它，看懂它怎麼去噪、怎麼學；最後用 DDIM 變快</p>

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-8">
  <span class="chip">現成 DDPM 生成</span><span class="arrow">→</span>
  <span class="chip">一步一步去噪</span><span class="arrow">→</span>
  <span class="chip">猜雜訊、扣掉</span><span class="arrow">→</span>
  <span class="chip">怎麼學會猜</span><span class="arrow">→</span>
  <span class="chip">DDIM 跳著走</span><span class="arrow">→</span>
  <span class="chip">和 GAN 並排比</span>
</div>

<!--
★ 開場（2 分）：今天的故事線：DDPM 是地基（往前加噪、往回去噪、網路學猜雜訊）→ 1000 步太慢 → DDIM 跳著走 → 之後 L13 的 DiT、L14 的 Stable Diffusion 都是同一個地基上蓋的。順序和業界一樣：先用現成的跑起來，再打開它。
-->

---

<div class="eyebrow">00 · Frame（定義問題）</div>

# 行銷部：GAN 畫的型錄縮圖，變化不夠

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L11】部門：行銷部<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>GAN 生成器畫出來的圖常常差不多（L09 學過的 mode collapse），要不要改用擴散模型？</dd>
    <dt>現況痛點</dt><dd>型錄縮圖缺乏變化，設計師要一張一張手動挑</dd>
    <dt>成功指標（KPI）</dt><dd>和 L09 的 DCGAN 並排比，變化看得出比較多；記下畫一批要幾秒</dd>
    <dt>可用資料</dt><dd>Fashion-MNIST（和 L09 一樣，代替商品縮圖）</dd>
    <dt>限制與法規</dt><dd>Colab T4；32 × 32 小圖、小模型</dd>
    <dt>為何現有工具不夠</dt><dd>GAN 的多樣性沒有保證：沒有任何一項損失在要求「畫得多樣」</dd>
  </dl>
</div>

<!--
★ 需求單（2 分）：今天的問題是「要不要換工具」。答案不是「擴散比較新所以比較好」，而是用同一份資料並排比出來，也要說清楚代價（慢）。
-->

---

<div class="eyebrow">學習目標</div>

# 今天結束時，你能夠……

1. **使用**現成的 DDPM：用種子生成、存圖，改步數，說出步數對時間和畫質的影響
2. **說明**生成的一步：Noise Predicter 猜出雜訊 → 扣掉 → 再加回一點新的雜訊 z
3. **說明**它怎麼學：往前加噪出題目，損失＝猜的雜訊和真的雜訊的 MSE；t 告訴網路「現在多髒」
4. **寫出**關鍵幾行：訓練的一步、取樣的一步；再把現成模型的零件**自己串成迴圈**
5. **說明** DDIM 怎麼少走幾步，並把擴散模型放上生成三難

<!--
★ 目標（2 分）。第 4 個目標的「自己串迴圈」是 L13 的預演：L13 會在同一個迴圈裡多寫一行。不教：分數匹配與 ELBO 的推導（△ 附錄只認名字）、條件式生成（L13）、潛在擴散／Stable Diffusion（L13、L14）。
-->

---

<div class="eyebrow">00 · Frame · 回到 L09 的三角形</div>

# 生成三難：GAN 快又清楚，但多樣性沒保證

<div class="grid grid-cols-[1fr_1.15fr] gap-6 mt-1 items-center">
<div>

<svg viewBox="0 0 320 260" style="width:100%;max-height:260px" aria-label="三角形，三個角是品質、多樣性、速度；GAN 放在品質和速度那一邊，多樣性那一角打上問號">
  <polygon points="160,25 30,230 290,230" fill="var(--surface)" stroke="var(--muted-text)" stroke-width="2"/>
  <text x="160" y="18" text-anchor="middle" style="font-size:18px" fill="var(--text)">品質</text>
  <text x="22" y="252" style="font-size:18px" fill="var(--text)">多樣性 ？</text>
  <text x="262" y="252" style="font-size:18px" fill="var(--text)">速度</text>
  <circle cx="210" cy="120" r="12" fill="var(--warm-accent)"/>
  <text x="228" y="126" style="font-size:18px" fill="var(--warm-accent)">GAN</text>
</svg>

</div>
<div style="font-size:18px">

| L09 的 DCGAN（講師 T4 實跑） | |
|---|---|
| 品質 | 看得出衣物 |
| 速度 | 一次前向就畫完 |
| 多樣性 | 這次沒有崩塌，但**沒有保證** |

<div class="muted mt-2" style="font-size:16px">GAN 沒有任何一項損失在要求「畫得多樣」：換資料、換參數，就可能崩塌（L09 第 16 頁）。</div>

</div>
</div>

<div class="takeaway mt-2">今天的量法：同一份資料，DCGAN 和擴散模型的網格並排比；再記下各要幾秒。</div>

<div class="src">DCGAN：lab09 講師 Colab T4 實跑（SEED 0，20 epochs）；生成三難：Xiao et al., ICLR 2022（S3）</div>

<!--
★ Frame（3 分）：誠實面對 L09 的結果：我們那次沒有崩塌。行銷部的抱怨來自真實商品圖（更複雜的資料、更大的模型），GAN 在那裡比較容易崩塌；Xiao et al. 也寫 GAN「mode coverage 差」。所以今天不是要證明 GAN 一定崩塌，而是看擴散模型為什麼比較有保證、代價是什麼。
-->

---

<div class="eyebrow">01 · Lab L3-3 · 跟著做</div>

# 跟著投影片，一格一格做

<div class="grid grid-cols-2 gap-6" style="font-size:18px">
<div>

**開始前**
1. Open in Colab：`lab11-ddpm.ipynb`
2. 執行階段類型 → **T4 GPU**
3. 找格子左上角的 `# ▶ 代號`

**今天要回答**：現成的擴散模型怎麼用？它怎麼一步一步畫出來、怎麼學會的？1000 步太慢，怎麼辦？

</div>
<div>

**Specify**
- 【目標】現成 DDPM 生成、調步數；小 DDPM 畫衣物，和 DCGAN 並排比
- 【限制】T4；32 × 32；網路預測的是雜訊
- 【驗收】每頁的「實跑」方塊；自己的迴圈＝pipeline（差異 0.0）

</div>
</div>

<div class="muted mt-1" style="font-size:16px">「寫」的格只有 C2、C4、C5：複製提示框給 AI agent，寫完逐行讀懂；卡住開 <code>-solution.ipynb</code>。</div>

<CellRef id="S1" kind="run">環境：確認印出 <code>GPU: Tesla T4</code></CellRef>

<div class="expect">實跑（Colab T4，2026-12-06，materials/outputs/S1）：<code>GPU: Tesla T4 | 可用 VRAM 15.5 / 15.6 GB</code></div>

<!--
★ 開始（4 分）：先確認每位學員都看到 T4，再講三個「寫」的格（C2 訓練的一步、C4 取樣的一步、C5 自己串迴圈）。提示框的寫法：每一步先寫白話、箭頭後面才是程式，先讀懂白話再交給 agent。
沒有 GPU → S1 的 EPOCHS＝1、TRAIN_SUBSET＝5000、TRY_STEPS＝50。
學員跟做：S1 約 2 分（pip install diffusers）。
-->

---

<div class="eyebrow">02 · Find（找工具）</div>

# Hub 上的「無條件生成」：每個模型在畫什麼？

<div class="grid grid-cols-[1.25fr_1fr] gap-5 mt-1">
<div>

<img class="photo" src="/hub-unconditional-task.png" alt="Hugging Face 模型頁：左邊 Tasks 選了 Unconditional Image Generation，右邊依下載數排序：Comfy-Org/RelayVSR、google/ddpm-cifar10-32、google/ncsnpp-celebahq-256、google/ddpm-celebahq-256、CompVis/ldm-celebahq-256、google/ncsnpp-ffhq-256、google/ddpm-ema-celebahq-256" style="width:100%;max-height:290px;object-fit:contain">
<div class="shot-cap">左邊 Tasks 選 <strong>Unconditional Image Generation</strong>，排序 Most downloads（2026-12-06 截圖）</div>

</div>
<div>

<table class="tight" style="font-size:15px">
<thead><tr><th>模型</th><th>畫什麼</th></tr></thead>
<tbody>
<tr><td><strong>ddpm-cifar10-32</strong></td><td>32 × 32 小照片（飛機、車、動物）</td></tr>
<tr><td>ddpm-celebahq／church／bedroom／cat-256</td><td>256 × 256 名人臉、教堂、臥室、貓</td></tr>
<tr><td>ncsnpp-*</td><td>同一家的另一種擴散模型（分數模型）</td></tr>
<tr><td>ldm-celebahq-256</td><td>在壓縮後的小圖上做擴散（L13、L14 的做法）</td></tr>
<tr><td>RelayVSR</td><td>影片放大，標籤放錯了：不是這個任務</td></tr>
</tbody>
</table>

</div>
</div>

<div class="takeaway mt-2">這些是 2020 年的研究權重。今天用 <code>ddpm-cifar10-32</code>：小、快，只為了看懂機制；能用在商品上的後代是 L13 的 DiT、L14 的 Stable Diffusion。</div>

<div class="src">Hub 截圖與 API（2026-12-06）；google/ddpm-*：Apache-2.0；Ho et al., 2020（S1）</div>

<!--
★ Find（4 分）：任務名稱是 unconditional image generation（不給任何條件，直接生成圖）。這個選項在 Hub 左邊 Tasks 的 Computer Vision 底下，有時要按「+ more」才看得到；直接在搜尋框打字只會找模型名稱，找不到（講師自己試過）。
一句話帶過每個模型就好。RelayVSR 是故意留著的：任務標籤是上傳的人自己填的，下載數第一名也可能放錯分類，要點進模型卡看。
256 的權重：講師可行性實跑，1 張 × 1000 步就要 132.8 秒（research/lab-runs.md），16 張約半小時，所以今天不用。
-->

---

<div class="eyebrow">03 · Try（先用現成的）</div>

# 一次畫一張：換一個種子，就是另一張圖

<div class="grid grid-cols-[1.3fr_1fr] gap-6 mt-2">
<div>

<img class="photo" src="/lab11-run-try_seeds.png" alt="三張 32×32 生成圖：seed 0 是一隻青蛙、seed 1 是一隻白色的動物、seed 2 是草地上的馬；每張約 20 秒" style="width:100%;max-height:230px;object-fit:contain">
<div class="shot-cap">seed 0、1、2，各 1000 步（A1 的輸出，講師 T4 實跑）</div>

</div>
<div style="font-size:18px">

- 載入：<code>DDPMPipeline.from_pretrained(MODEL_ID)</code>
- 每張圖存成 <code>generated/seed0.png</code>…；想存到雲端硬碟，照 A1 上方說明改 <code>SAVE_DIR</code>
- **種子決定起點的那張雜訊**：同一個種子 → 同一張圖；換種子 → 換一張
- 一張 1000 步：T4 約 **20 秒**

</div>
</div>

<CellRef id="A1" kind="run">一次畫一張，<code>SEEDS = [0, 1, 2]</code>；每張存成 PNG。再改成你自己的種子跑一次</CellRef>

<div class="expect">實跑（Colab T4，2026-12-06，materials/outputs/A1）：<code>seed 0：1000 步 22.5 秒</code>、seed 1 20.3 秒、seed 2 21.1 秒；VRAM 0.17 GB（HF_TOKEN 的提示不是錯誤）</div>

<div class="src">google/ddpm-cifar10-32，Apache-2.0（S4）；Ho et al., DDPM, NeurIPS 2020（S1）</div>

<!--
★ Try（5 分）：請學員把種子改成自己的生日之類的數字，再跑一次，和隔壁比：種子一樣，圖就一樣。種子這件事等一下會用到：模型一開始要「抽一張雜訊」當起點，種子就是決定那張雜訊的號碼。
DDPM（Denoising Diffusion Probabilistic Models，去噪擴散機率模型）是論文名稱，今天就叫它 DDPM。
A1 會印出「unauthenticated requests，請設 HF_TOKEN」：只是提示，不用處理。
學員跟做：A1 約 2 分（下載＋三張各 20 秒）。
-->

---

<div class="eyebrow">03 · Try · 它怎麼畫出來的？</div>

# 從一張純雜訊開始，一步一步去噪

<div class="flex items-center justify-between mt-4" style="font-size:15px">
  <div class="text-center"><img src="/lab11-run-rev-t999.png" style="width:118px;image-rendering:pixelated" alt="t＝999：純雜訊"><div>t＝999</div></div>
  <div class="node node--primary" style="width:9%;padding:6px 2px">去噪<small>×399</small></div>
  <div class="text-center"><img src="/lab11-run-rev-t600.png" style="width:118px;image-rendering:pixelated" alt="t＝600：還是雜訊"><div>t＝600</div></div>
  <div class="node node--primary" style="width:9%;padding:6px 2px">去噪<small>×400</small></div>
  <div class="text-center"><img src="/lab11-run-rev-t200.png" style="width:118px;image-rendering:pixelated" alt="t＝200：隱約有形狀"><div>t＝200</div></div>
  <div class="node node--primary" style="width:9%;padding:6px 2px">去噪<small>×150</small></div>
  <div class="text-center"><img src="/lab11-run-rev-t50.png" style="width:118px;image-rendering:pixelated" alt="t＝50：看得出一隻青蛙，還有雜點"><div>t＝50</div></div>
  <div class="node node--primary" style="width:9%;padding:6px 2px">去噪<small>×50</small></div>
  <div class="text-center"><img src="/lab11-run-rev-t0.png" style="width:118px;image-rendering:pixelated" alt="t＝0：清楚的青蛙"><div>t＝0</div></div>
</div>
<div class="shot-cap mt-2">seed 0 那一張的途中（A2 的輸出，講師 T4 實跑）：每個藍色方塊是「去噪」做很多次</div>

<div class="grid grid-cols-2 gap-5 mt-3" style="font-size:18px">
<div class="node"><strong>每一次「去噪」</strong><small>看著現在這張圖，去掉一點雜訊：圖就清楚一點點</small></div>
<div class="node node--warm"><strong>一共 1000 次</strong><small>t 從 999 數到 0；前面幾百步看起來都還是雜訊，最後一兩百步圖才出來</small></div>
</div>

<CellRef id="A2" kind="run">同一個種子，把途中 7 個 t 的圖記下來＝上面這排（怎麼記的不用看懂，C5 你會自己寫這個迴圈）</CellRef>

<!--
★ 往回走（4 分）：reverse process（往回去噪）。這就是生成：從純雜訊開始，一次去掉一點，1000 次之後是一張圖。問學員：「t＝600 和 t＝999 看起來差不多，那前面 400 步在做什麼？」（雜訊裡的大結構在慢慢成形，只是人眼還看不出來）。
「去噪」方塊裡面是什麼，第 11 頁打開。
學員跟做：A2 約 30 秒。
-->

---

<div class="eyebrow">04 · Adapt（調旋鈕）· 步數</div>

# 步數是一個旋鈕：少走幾步，會怎樣？

<img class="photo mt-1" src="/lab11-run-steps_knob_wide.png" alt="六組各 4 張圖，N 從 10 到 1000：N＝10、20 幾乎全是彩色雜點；N＝50 很多雜點；N＝100 還看得出卡車和馬；N＝250、1000 是清楚的青蛙、馬、汽車、卡車" style="width:100%;max-height:135px;object-fit:contain">
<div class="shot-cap">同一個種子，只改 <code>num_inference_steps</code>（講師 T4 實跑；左到右重新排成 10 → 1000）</div>

<table class="tight mt-2" style="font-size:16px">
<thead><tr><th style="width:16%">N（步數）</th><th>10</th><th>20</th><th>50</th><th>100</th><th>250</th><th>1000</th></tr></thead>
<tbody>
<tr><td>4 張的秒數</td><td>0.26</td><td class="blank"><FillIn id="knob.s20" /></td><td class="blank"><FillIn id="knob.s50" /></td><td class="blank"><FillIn id="knob.s100" /></td><td class="blank"><FillIn id="knob.s250" /></td><td>24.45</td></tr>
<tr><td>看得出來？</td><td class="blank"><FillIn id="knob.10" /></td><td class="blank"><FillIn id="knob.20" /></td><td class="blank"><FillIn id="knob.50" /></td><td class="blank"><FillIn id="knob.100" /></td><td class="blank"><FillIn id="knob.250" /></td><td class="blank"><FillIn id="knob.1000" /></td></tr>
</tbody></table>

<table class="fill tight mt-1" style="font-size:16px"><tbody>
<tr><td style="width:42%">從 N＝多少開始，看得出是一張真的照片？</td><td class="blank"><FillIn id="knob.ans" /></td></tr>
</tbody></table>

<FillClear group="knob" />

<CellRef id="A3" kind="run">筆記本只給 <code>N_LIST = [10, 1000]</code>：在中間加上你想試的步數（例如 20、50、100、250），跑完把秒數填進上表</CellRef>

<!--
重點：時間和步數成正比；但 DDPM 少走幾步，圖會變成雜點。第 20 頁的 DDIM 解決這件事。
★ 步數（6 分，含練習）：學員自己在 N_LIST 中間加步數、跑 A3，把秒數和「看得出來嗎」填進表，不用 AI。表上 10、1000 的秒數和上圖是講師實跑（2026-12-06，materials/outputs/A3；當時是 1000 → 10 的順序，圖重新排成 10 → 1000），講師的其他秒數：20 步 0.49、50 步 1.21、100 步 2.43、250 步 6.38；學員的會差一點。注意：每一排的圖不一樣，因為步數不同，中間抽的隨機雜訊順序也不同。
答案在下一頁（hostOnly）。這頁留一個伏筆：DDPM 少走幾步會壞，第 20 頁換 DDIM 走 20 步卻是清楚的。
學員跟做：A3 約 40 秒。
-->

---
hostOnly: true
---

<div class="eyebrow">04 · Adapt · 練習解答</div>

# 練習解答：100～250 步開始看得出來

<div class="grid grid-cols-2 gap-6 mt-3" style="font-size:19px">
<div>

- **1000、250 步**：清楚（青蛙、馬、汽車、卡車）
- **100 步**：看得出卡車、馬，雜點變多
- **50 步**：輪廓還在，雜點很多
- **20、10 步**：幾乎都是彩色雜點

</div>
<div>

- 時間：1000 步 24.45 秒 → 10 步 0.26 秒，和步數成正比
- 答案落在 100～250 都算對：「看得出來」每個人標準不同
- 下一個問題：每一步到底在做什麼，為什麼不能一次跳很大步？

</div>
</div>

<div class="src">講師 T4 實跑 2026-12-06（materials/outputs/A3）</div>

<!--
★ 解答（2 分）：學員的答案只要說得出理由就對。重點是第二欄最後一行：把學員帶到下一頁「打開去噪方塊」。
-->

---

<div class="eyebrow">05 · Open（打開黑盒子）· 去噪的一步</div>

# 一個「去噪」方塊裡面：猜雜訊、扣掉、再加回一點 z

<div class="grid grid-cols-[1.5fr_1fr] gap-5 mt-1 items-center">
<div>

<DenoiseStep />

</div>
<div class="flex flex-col gap-2" style="font-size:16px">
<div class="node node--primary"><strong>1 猜</strong><small>Noise Predicter 看 x_t 和 t，輸出「這張圖裡的雜訊長這樣」</small></div>
<div class="node"><strong>2 扣掉</strong><small>猜到的雜訊 × c₁，從 x_t 扣掉，再 ÷ c₂：圖清楚一點</small></div>
<div class="node node--warm"><strong>3 加回一點 z</strong><small>新的隨機雜訊 × c₃ 加回去（最後一步不加）。少了它會怎樣？C4 寫完就看得到</small></div>
<div class="muted" style="font-size:14px">c₁、c₂、c₃ 是跟著 t 變的係數：誰算的？下一頁</div>
</div>
</div>

<div class="takeaway mt-2">網路不直接畫圖：它只猜雜訊。圖是「扣掉雜訊」一步一步算出來的。</div>

<div class="src">圖中的照片是 A2 途中的真實輸出，雜訊方塊是示意；Ho et al., 2020 Algorithm 2（S1）</div>

<!--
★ 去噪的一步（5 分）：從左到右讀：x_t 往下送進藍色的 Noise Predicter（還有 t，現在是第幾步）；它輸出一張雜訊（不是貓、不是青蛙）；雜訊乘上 c₁、從 x_t 扣掉，再除以 c₂，得到稍微乾淨的圖；稍微乾淨的圖和乘上 c₃ 的新雜訊 z 一起進「＋」，得到 x_{t−1}。這就是第 8 頁每個方塊裡做一次的事。
三個係數不用背：c₁＝betas[t]／sqrt_1mab[t]、c₂＝√alphas[t]、c₃＝√betas[t]，C4 的提示框會給；下一頁說它們是排程器算的。
z 為什麼要加：先讓學員猜。C4 會實際跑一次「不加 z」：講師實跑 8 張全部變成一片黑（第 18 頁）。
常見誤解：網路直接吐出乾淨的圖。DDPM 論文發現預測雜訊的樣本比較好（S1 §3.4）。
-->

---

<div class="eyebrow">05 · Open · 組成</div>

# 打開 pipeline：一個 Noise Predicter＋一個排程器

<div class="grid grid-cols-[1.5fr_1fr] gap-5 mt-1 items-center">
<div>

<DenoiseStep scheduler />

</div>
<div style="font-size:17px">

- `print(pipe)`：只有 `unet` 和 `scheduler` 兩塊
- `unet`＝上一頁的 Noise Predicter：3,574 萬個參數，要訓練的是它
- `scheduler`＝那三個係數 c₁ c₂ c₃ 的規則：**沒有參數**，跟著 t 算出來
- pipeline 就是從純雜訊開始，把這張圖重複 1000 次

</div>
</div>

<CellRef id="A4" kind="run"><code>print(pipe)</code>；印出 unet 的參數量和排程器的設定</CellRef>

<div class="expect">實跑（Colab T4，2026-12-06，materials/outputs/A4）：<code>unet 參數 35,746,307</code>；<code>排程器： DDPMScheduler | 訓練步數 1000 | β 0.0001 → 0.02 linear</code></div>

<!--
★ 組成（3 分）：和上一頁同一張圖，只是標出哪一塊是哪個零件：藍色的 unet 猜雜訊；綠色的 scheduler 不猜任何東西，只負責 c₁、c₂、c₃。用 A4 印出的東西對照圖。接下來換成自己的小 U-Net（Fashion-MNIST），看它怎麼學會猜雜訊；最後在 C5 把現成的這兩塊自己串起來。β（beta）0.0001 → 0.02 是「每一步加多少雜訊」的設定，等一下 B1 用同一組數字，不用背。換成自己的小模型，是因為要和 L09 的 DCGAN 用同一份資料比；現成模型最後在 C5 回來。
學員跟做：A4 幾秒。
-->

---

<div class="eyebrow">05 · Open · 往前加噪</div>

# Noise Predicter 怎麼知道要猜什麼？先自己出題目

<img class="photo mt-1" src="/lab11-run-forward_strip.png" alt="一隻短靴在 t＝0、50、100、250、500、750、999 加噪後的樣子；t＝500 起已經看不出短靴" style="width:100%;max-height:110px;object-fit:contain">
<div class="shot-cap">同一隻短靴，t＝0 → 999（B1 的輸出，講師 T4 實跑）</div>

<div class="grid grid-cols-[1.2fr_1fr] gap-5 mt-1" style="font-size:17px">
<div>

- **往前加噪**：拿一張乾淨的圖，一步加一小把雜訊，加 1000 步
- 很多小把雜訊加起來＝一次加一大把，大小事先算得出來 → **可以一次跳到第 t 步**：

<div class="node node--primary mt-1" style="font-size:18px">x_t ＝ <code>sab[t]</code> × 原圖 ＋ <code>s1mab[t]</code> × 雜訊</div>

</div>
<div>

<table class="tight" style="font-size:14px">
<thead><tr><th>t</th><th>0</th><th>250</th><th>500</th><th>999</th></tr></thead>
<tbody>
<tr><td>sab（原圖留下）</td><td>1.000</td><td>0.722</td><td>0.279</td><td>0.006</td></tr>
<tr><td>s1mab（雜訊佔）</td><td>0.010</td><td>0.692</td><td>0.960</td><td>1.000</td></tr>
</tbody>
</table>

</div>
</div>

<div class="takeaway mt-2">雜訊是我們自己加的，所以「正確答案」已知：這就是給 Noise Predicter 的考題。</div>

<CellRef id="B1" kind="run">換成自己的小資料：下載 Fashion-MNIST，把第 0 張短靴一次跳到 7 個 t，印出兩個比例</CellRef>

<!--
來源：往前加噪（forward process）：Ho et al., 2020 §2（S1）；DL 課 pp.85–87 介紹過概念，沒有寫程式。
★ 往前加噪（5 分）：forward process（往前加噪）。這一半沒有任何參數，是固定公式。「一次跳到第 t 步」的白話理由：很多小把隨機雜訊加起來，還是一把隨機雜訊，只是比較大把，而且大小算得出來（sab、s1mab 就是那兩個比例）。這樣訓練時不用真的加 250 次，一行就做出第 250 步的題目。
sab、s1mab 是程式裡的變數名稱（sqrt alpha bar、sqrt one minus alpha bar），不用記全名。
學員跟做：B1 約 1 分（下載約 30 MB）。
-->

---

<div class="eyebrow">05 · Open · 訓練</div>

# 訓練：考 Noise Predicter「第 t 步加了什麼雜訊」

<svg viewBox="0 0 700 302" style="width:100%;max-height:255px" role="img" aria-label="上排：x_{t-1} 加上題目雜訊 eps 變成 x_t；下排：同一張 x_t 和 t 送進 Noise Predicter，輸出預測雜訊 eps_pred；兩張雜訊上下比 MSE">
  <defs><marker id="tr-arr" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="var(--muted-text)"/></marker></defs>
  <g style="font-size:15px" fill="var(--text)">
    <text x="22" y="72" text-anchor="middle" style="font-size:22px">…</text>
    <line x1="40" y1="65" x2="82" y2="65" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#tr-arr)"/>
    <image href="/lab11-train-xtm1.png" x="88" y="20" width="90" height="90"/>
    <text x="133" y="130" text-anchor="middle">x<tspan dy="4" style="font-size:11px">t−1</tspan></text>
    <line x1="182" y1="65" x2="220" y2="65" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#tr-arr)"/>
    <rect x="226" y="14" width="124" height="102" rx="10" fill="var(--soft-amber)" stroke="var(--warm-accent)" stroke-width="2"/>
    <text x="244" y="74" text-anchor="middle" style="font-size:26px;font-weight:700" fill="var(--warm-accent)">＋</text>
    <image href="/noise-gray-eps.png" x="266" y="30" width="70" height="70" style="image-rendering:pixelated"/>
    <text x="288" y="134" text-anchor="middle" fill="var(--warm-accent)" style="font-weight:700">題目：雜訊 eps</text>
    <line x1="354" y1="65" x2="394" y2="65" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#tr-arr)"/>
    <image href="/lab11-train-xt.png" x="400" y="20" width="90" height="90"/>
    <text x="445" y="130" text-anchor="middle">x_t</text>
    <line x1="494" y1="65" x2="534" y2="65" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#tr-arr)"/>
    <text x="556" y="72" text-anchor="middle" style="font-size:22px">…</text>
    <line x1="288" y1="142" x2="288" y2="186" stroke="var(--secondary)" stroke-width="3" stroke-dasharray="6 4"/>
    <text x="276" y="160" text-anchor="end" fill="var(--secondary)" style="font-weight:700">loss ＝ MSE(eps_pred, eps)</text>
    <text x="276" y="180" text-anchor="end" style="font-size:13px" fill="var(--muted-text)">兩張雜訊，每個像素差多少</text>
    <image href="/noise-gray-pred.png" x="253" y="190" width="70" height="70" style="image-rendering:pixelated"/>
    <text x="288" y="282" text-anchor="middle" fill="var(--primary)" style="font-weight:700">預測：eps_pred</text>
    <rect x="372" y="193" width="140" height="64" rx="10" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="2"/>
    <text x="442" y="220" text-anchor="middle" style="font-weight:700">Noise Predicter</text>
    <text x="442" y="243" text-anchor="middle" style="font-size:13px" fill="var(--muted-text)">看 x_t 和 t</text>
    <line x1="372" y1="225" x2="329" y2="225" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#tr-arr)"/>
    <image href="/lab11-train-xt.png" x="560" y="190" width="70" height="70"/>
    <text x="595" y="282" text-anchor="middle">同一張 x_t</text>
    <line x1="556" y1="225" x2="518" y2="225" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#tr-arr)"/>
    <line x1="470" y1="136" x2="568" y2="184" stroke="var(--muted-text)" stroke-width="2" stroke-dasharray="4 4" marker-end="url(#tr-arr)"/>
    <text x="684" y="230" text-anchor="middle" style="font-weight:700">t</text>
    <path d="M684,240 L684,296 L442,296 L442,262" fill="none" stroke="var(--muted-text)" stroke-width="2" marker-end="url(#tr-arr)"/>
  </g>
</svg>
<div class="shot-cap">題目和答案都是程式自己出的（不用標註）；每張圖隨機挑一個 t。短靴取自 B1 的輸出（t＝50、100），雜訊方塊是示意</div>

<div class="takeaway mt-1">訓練＝很普通的迴歸：輸入髒圖和 t，輸出雜訊，損失是 DL 課的 MSE。</div>

<CellRef id="C1" kind="read">小 U-Net 已經寫好：執行後對照 shape，x_t 和 out 都是 <code>(8, 1, 32, 32)</code></CellRef>

<div class="expect">實跑（Colab T4，materials/outputs/C1）：<code>參數 1,981,921</code>；out 和 x_t 一樣大</div>

<!--
★ 訓練（5 分）：上排是我們自己出題：在 x_{t−1} 上再加一把雜訊 eps，得到 x_t（實際寫程式時用第 13 頁的式子，從乾淨圖一次跳到 x_t）。下排是考試：同一張 x_t 和 t 交給 Noise Predicter，它交出 eps_pred。上下兩張雜訊比 MSE，就是損失。對應下一頁提示框的五步。強調網路猜的是雜訊、不是乾淨的圖（常見誤解：F.mse_loss(model(x_t, t), x0)）。
C1 先跑過就好，網路的細節（t 怎麼進去）第 16–17 頁再看。
學員跟做：C1 幾秒。
-->

---

<div class="eyebrow">05 · Open · Lab L3-3 · 部分實作</div>

# 寫 C2：訓練的一步，只訓練 2 個 epoch

<CellRef id="C2" kind="todo" prompt>在 C2 格的 TODO 寫「訓練的一步」：出一題考題，看模型猜得多準。一步一行，存成冒號前的變數名稱。<br>
1. t：每張圖隨機挑一個步數，0～T−1 的整數（torch.randint，放在 device 上）<br>
2. eps：和 x0 一樣大的隨機雜訊（torch.randn_like）<br>
3. x_t：照第 13 頁的式子把 eps 一次加進 x0：sab[t] × x0 ＋ s1mab[t] × eps（sab[t]、s1mab[t] 先 .view(-1, 1, 1, 1)，才能和整張圖相乘）<br>
4. eps_pred：把 x_t 和 t 交給 model，猜第 t 步加了什麼雜訊<br>
5. loss：eps_pred 和 eps 的 MSE（F.mse_loss）<br>
規則：只改 C2 的 TODO；只用上面的變數名稱；不要加 import；每行上面加一行中文註解，寫這個變數的意思和 shape（B＝128）。</CellRef>

<div class="muted mt-1" style="font-size:16px">對的話：loss 一路往下（不像 L09 的 GAN 亂跳）。注意第 3 步：雜訊的比例 <code>s1mab&#91;t&#93;</code> 跟著 t 變，下一頁會用到。</div>

<CellRef id="C3" kind="run">載入講師用<strong>同一份程式</strong>訓練 20 個 epoch 的檢查點（4 MB）；你的 2-epoch 模型留著，等一下一起畫</CellRef>

<div class="expect">實跑（Colab T4，2026-12-06，materials/outputs/C2）：<code>epoch 1 loss 0.1197 (23s)</code>、<code>epoch 2 loss 0.0550 (45s)</code>；訓練 VRAM 峰值 1.22 GB</div>

<!--
★ 寫 C2（7 分，含 C3）：先請學員把提示框的白話部分讀一遍（蓋住箭頭後面），能說出每一步在做什麼，再交給 agent。B1、C1 要先跑過（sab、model 在那裡）。只訓練 2 個 epoch：目的是看到「猜雜訊的 MSE」往下走；要訓練到好用需要 20 個 epoch（約 8 分鐘），所以 C3 載入講師用同一份程式訓練好的檢查點。課後想自己訓練：附錄（EPOCHS＝20、USE_CKPT＝False）。
最常見錯誤：拿 x0 當答案；model(x0, t)（把乾淨圖丟進去）。這兩個講師沒有實跑，不要描述得太肯定。t 少了 device＝device → RuntimeError（裝置不一致）。
學員跟做：C2 寫約 4 分、跑約 45 秒；C3 幾秒。
-->

---

<div class="eyebrow">05 · Open · 時間嵌入</div>

# 為什麼要把 t 告訴網路？同一張髒圖，雜訊的份量不一樣

<div class="grid grid-cols-[1.2fr_1fr] gap-6 mt-2">
<div>

<img class="photo" src="/lab11-run-time_embedding.png" alt="時間嵌入熱圖：橫軸 t 從 0 到 999，縱軸 64 個維度；每一半的上方幾維紅藍快速交替，下方幾維幾乎不變" style="width:100%;max-height:200px;object-fit:contain">
<div class="shot-cap">每一直行＝一個 t 變成的 64 個數（C1 的輸出）</div>

</div>
<div style="font-size:18px">

- C2 第 3 步：雜訊佔多少是 <code>s1mab&#91;t&#93;</code>，**跟著 t 變**
- t＝50：只要擦一點；t＝900：幾乎要重畫 → **網路要知道現在第幾步，才知道要猜多大的雜訊**
- t 先變成一條 64 個數的向量（**時間嵌入**，time embedding）：不同頻率的 sin、cos
- 相近的 t → 相近的向量

</div>
</div>

<div class="takeaway mt-2">t 告訴 U-Net「現在有多髒、該去掉多少」：同一個網路，靠 t 做不同份量的事。</div>

<div class="src">Ho et al., 2020 §4：Transformer 的 sinusoidal position embedding（S1）；L18 的 Transformer 會再看到它</div>

<!--
★ 時間嵌入（4 分）：embedding（嵌入）：把一個東西變成一串數字。接著 C2 第 3 步講：雜訊的比例 s1mab[t] 跟著 t 變，所以網路不知道 t 就不知道該猜多大的雜訊。為什麼不直接丟一個數字 t？一個數字太單薄，變成很多個不同頻率的 sin、cos，網路比較容易分辨「t＝100 和 t＝110 很像、和 t＝900 很不像」。這個做法來自 Transformer 的位置編碼，L18 會說「L11 看過」。
-->

---

<div class="eyebrow">05 · Open · 去噪網路</div>

# Noise Predicter＝L06 的 U-Net：t 加進每個區塊

<div class="flex items-center justify-center gap-2 mt-2" style="font-size:17px">
  <div class="node" style="width:15%">x_t<small class="nw">&#91;B,1,32,32&#93;</small></div><span class="arrow">→</span>
  <div class="node node--primary" style="width:17%"><strong>往下</strong><small>三次池化，32 → 4</small></div><span class="arrow">→</span>
  <div class="node node--warm" style="width:15%"><strong>瓶頸</strong><small class="nw">&#91;B,256,4,4&#93;</small></div><span class="arrow">→</span>
  <div class="node node--secondary" style="width:17%"><strong>往上</strong><small>三次放大，4 → 32</small></div><span class="arrow">→</span>
  <div class="node" style="width:15%">eps_pred<small class="nw">&#91;B,1,32,32&#93;</small></div>
</div>

<svg viewBox="0 0 900 60" style="width:100%;height:46px" aria-label="跳接箭頭從往下那一側連到往上那一側">
  <path d="M250,6 C330,52 570,52 650,6" fill="none" stroke="var(--primary)" stroke-width="3" marker-end="url(#sk11)"/>
  <defs><marker id="sk11" markerWidth="10" markerHeight="10" refX="7" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--primary)"/></marker></defs>
  <text x="450" y="56" text-anchor="middle" style="font-size:17px" fill="var(--primary)">跳接：和 L06 一樣，用 torch.cat 接起來</text>
</svg>

```python
h = self.conv1(x)                            # 特徵圖 [B, C, H, W]
h = h + self.time(temb)[:, :, None, None]    # t → 每個通道一個數，加到每個像素
```

<div class="flex justify-center gap-3 mt-2" style="font-size:16px">
<div class="node" style="width:31%">t 的向量經過一層 Linear<small>變成<strong>每個通道一個數</strong></small></div>
<div class="node node--primary" style="width:31%">這個數<strong>加</strong>到那個通道的每個像素<small>不是接在圖片旁邊（不是 concat）</small></div>
<div class="node" style="width:31%">每個區塊都加一次<small>現成的 <code>pipe.unet</code> 也是這樣</small></div>
</div>

<div class="takeaway mt-2">U-Net 本體和 L06 一樣；多出來的只有一件事：每個區塊都把「現在第幾步」加進特徵圖。</div>

<div class="src">L06 第 6 頁；Ho et al., 2020 §4 用 U-Net 當去噪網路（S1）；diffusers <code>UNet2DModel</code> 的 ResNet 區塊同樣把時間向量加進特徵圖</div>

<!--
★ U-Net（4 分）：學員應該能自己說出 shape：32 → 16 → 8 → 4。[:, :, None, None] 讀作「多兩個長度 1 的維度，好加到每個像素上」。參數 1,981,921（C1 印出）。現成模型的 unet 有 3,574 萬個參數，是同一種想法的大版本。
-->

---

<div class="eyebrow">05 · Open · Lab L3-3 · 取樣</div>

# 寫 C4：取樣的一步＝第 11 頁那張圖

<CellRef id="C4" kind="todo" prompt>在 C4 格 sample() 的 TODO 寫「取樣的一步」：第 11 頁那張圖。一步一行，存成冒號前的變數名稱。<br>
1. eps_pred：把 x 和 tt 交給 net，猜這張圖的雜訊<br>
2. x：扣掉猜到的雜訊再除：(x − c₁ × eps_pred) ÷ c₂，其中 c₁ ＝ betas[t] / sqrt_1mab[t]、c₂ ＝ alphas[t].sqrt()<br>
3. x：只有 t > 0 而且 add_z 為 True 時，加回 c₃ × z：c₃ ＝ betas[t].sqrt()，z 是和 x 一樣大的新雜訊（torch.randn，傳 device=device、generator=g）<br>
規則：只改 C4 的 TODO；只用上面的變數名稱；不要加 import；每行上面加一行中文註解，說明這行是第 11 頁的「猜」「扣掉」還是「加回 z」。</CellRef>

<div class="grid grid-cols-[1.35fr_1fr] gap-5 mt-2">
<div>

<img class="photo" src="/lab11-run-sample_rows.png" alt="三排各 8 張：你的 2 個 epoch 已經畫得出鞋子、褲子，但粗糙；講師檢查點加 z 是清楚的鞋子、褲子；同一個起點不加 z，8 張全部是一片黑" style="width:100%;max-height:150px;object-fit:contain">
<div class="shot-cap">上：你的 2 epochs；中：講師檢查點；下：<strong>不加 z</strong></div>

</div>
<div style="font-size:16px">

- 2 個 epoch：粗糙，但已經是衣物
- **不加 z：8 張全黑**，只扣不加
- z 是刻意加的，不是「沒去乾淨」

<div class="expect" style="font-size:15px">實跑（T4，C4）：講師檢查點 <code>64 張 × 1000 步：6.4 秒</code>、VRAM 0.52 GB</div>

</div>
</div>

<!--
★ 寫 C4（7 分）：提示框的三步就是第 11 頁的三個方塊。係數（betas、sqrt_1mab、alphas）是排程器的規則，不用背。
不加 z 的那一排是講師實跑的結果：DDPM 的每一步是設計成「扣一點、再加一點」一起用的，拿掉加的那一半，圖一路被扣成全黑（這份資料的背景是黑的）。不要延伸成「不加 z 一定全黑」：換一種走法（DDIM，第 20 頁）就可以不加 z，因為它扣的方式不一樣。
學員跟做：C4 寫約 3 分、跑約 10 秒。
-->

---

<div class="eyebrow">05 · Open · 預演 L13</div>

# 自己串迴圈：結果要和 pipeline 一模一樣

```python
x = randn_tensor((n, 3, 32, 32), generator=g, device=device)  # 起點：純雜訊
for t in scheduler.timesteps:                        # 999, 998, …, 0（set_timesteps 設好）
    eps_pred = unet(x, t).sample                     # 猜       ← 你寫
    x = scheduler.step(eps_pred, t, x, generator=g).prev_sample   # 扣掉＋加回 z  ← 你寫
```

<div class="node node--secondary mt-1" style="font-size:15px"><strong><code>scheduler.step(...)</code> ＝ 你在 C4 寫的那一步：c₁ c₂ c₃ 它幫你算好</strong><small><code>x = (x - betas&#91;t&#93; / sqrt_1mab&#91;t&#93; * eps_pred) / alphas&#91;t&#93;.sqrt()</code>，t &gt; 0 時再加回 <code>betas&#91;t&#93;.sqrt() * z</code></small></div>

<CellRef id="C5" kind="todo" prompt>在 C5 格 my_loop() 的 TODO 寫「迴圈的一步」。一步一行，存成冒號前的變數名稱。<br>
1. eps_pred：把 x 和 t 交給 unet 猜雜訊，取出 .sample<br>
2. x：把 eps_pred、t、x 交給 scheduler.step 走一步（傳 generator=g），取出 .prev_sample<br>
規則：只改 C5 的 TODO；只用上面的變數名稱；不要加 import；每行上面加一行中文註解，說明這行是第 12 頁的 unet 還是 scheduler。</CellRef>

<div class="expect">實跑（Colab T4，2026-12-06，materials/outputs/C5）：<code>自己的迴圈 vs pipe(...)：最大差異 0.0</code>（4 張 × 1000 步）</div>

<!--
★ 預演（7 分）：這頁把今天的兩半接起來：上半場用的 pipeline，就是下半場寫的「猜＋走一步」。綠色框：scheduler.step 做的就是學員在 C4 寫的那一行（再加 z）；唯一差別：這個現成模型的設定 clip_sample＝True，會把中間算出的完成圖夾在 −1～1；diffusers 的寫法是先算出完成圖（第 20 頁的「草稿」），夾在 −1～1，再算出 x_{t−1}，不夾的話和 C4 的式子在數學上一樣。這個模型的設定 variance_type＝fixed_large，所以加回的 z 也是 √β 倍，和 C4 一樣。L13 的預演：換成可以指定類別的模型，迴圈不變，每一步猜兩次、多寫一行（CFG）。generator＝g 一定要傳：每走一步都會從同一個 generator 抽新的 z，順序一樣，結果才會一模一樣。
為什麼要學這個？L13 的現成模型（DiT）不改迴圈也能用；但學習評量「實作條件生成」要你在這個迴圈裡自己寫出那一行。
學員跟做：C5 寫約 3 分；比對要跑兩次 4 張 × 1000 步，約 1 分鐘。
-->

---

<div class="eyebrow">06 · Adapt · DDIM</div>

# 1000 步太慢：DDIM 怎麼「跳」？

<img class="photo" src="/lab11-run-ddim_drafts.png" alt="上排是 DDIM 的停靠站 t＝980、880、780、580、380、0 和最後的圖，前幾站看起來都是雜訊；下排是每一站的草稿：從一團色塊，慢慢變成一匹棕色的馬" style="width:100%;max-height:150px;object-fit:contain">
<div class="shot-cap">上：DDIM 50 站中的幾站；下：每一站猜出的「完成圖草稿」（D1 的輸出，講師 T4 實跑）</div>

<div class="grid grid-cols-3 gap-4 mt-2" style="font-size:16px">
<div class="node node--primary"><strong>1 只停 50 站</strong><small>訓練時每個 t 都考過，所以網路在任何一站都會猜：999、979、959…</small></div>
<div class="node"><strong>2 先打草稿</strong><small>用猜到的雜訊<strong>一次扣光</strong>（第 13 頁那條式子倒過來用）→ 完成圖的草稿</small></div>
<div class="node node--warm"><strong>3 再弄髒到下一站</strong><small>用同一條式子，把草稿加噪到下一站的程度；不抽新的 z</small></div>
</div>

<div class="takeaway mt-2">每一站先打草稿、再弄髒到下一站；不抽新的 z → 同一個種子畫出同一張。</div>

<CellRef id="D1" kind="run">同一個網路，只換成 <code>DDIMScheduler</code>，走 50 站；記下每一站的圖和草稿＝上圖</CellRef>

<!--
來源：Song et al., DDIM, ICLR 2021 §4.1（S2）；diffusers DDIMScheduler.step 的 pred_original_sample（S6）。
★ DDIM（6 分）：先回到第 9 頁：DDPM 少走幾步會變雜點，因為它每一步只扣一點點、又加回新的 z，步子一大就對不上。DDIM 換一種走法：
1. 網路在任何 t 都會猜（訓練時 t 是隨機挑的，0～999 都考過），所以可以只停幾站。
2. 每一站把猜到的雜訊一次扣光，得到「完成圖的草稿」：x_t ＝ sab×原圖 ＋ s1mab×雜訊，原圖不知道、雜訊猜到了，就能倒推出原圖的草稿。
3. 再用同一條式子，把草稿加噪到下一站的程度，繼續。
下排草稿從一團色塊慢慢變成一匹馬：越後面的站，雜訊越少、草稿越準。上排前幾站看起來都還是雜訊，這和第 8 頁一樣。
DDIM 不抽新的 z（eta＝0），所以同一個種子、不管走幾步，畫出來的都是同一張（下一頁看得到）。比喻：每一站先打一張完成圖的草稿，再把草稿塗髒到下一站的程度，繼續修。
學員跟做：D1 約 5 秒。
-->

---

<div class="eyebrow">06 · Adapt · DDIM</div>

# 換排程器：同一個網路，20 步就畫得清楚

```python
from diffusers import DDIMScheduler
ddim_pipe = DDPMPipeline(unet=pipe.unet,                                    # 網路不變
                         scheduler=DDIMScheduler.from_config(pipe.scheduler.config))  # 只換走法
imgs = ddim_pipe(batch_size=8, num_inference_steps=20, generator=g).images
```

<div class="grid grid-cols-[1.4fr_1fr] gap-5 mt-1">
<div>

<img class="photo" src="/lab11-run-ddim_pretrained.png" alt="四排各 8 張：DDPM 1000 步是青蛙、馬、汽車等；DDIM 250、50、20 步三排幾乎一模一樣，都是清楚的馬、車、狗、鴕鳥" style="width:100%;max-height:200px;object-fit:contain">

</div>
<div>

<table class="tight" style="font-size:16px">
<thead><tr><th>8 張</th><th>秒數（T4）</th></tr></thead>
<tbody>
<tr><td>DDPM 1000 步</td><td>36.11</td></tr>
<tr><td>DDIM 250 步</td><td>9.05</td></tr>
<tr><td>DDIM 50 步</td><td>1.82</td></tr>
<tr><td>DDIM 20 步</td><td><strong>0.76</strong></td></tr>
</tbody>
</table>

<div class="muted mt-2" style="font-size:15px">第 9 頁的 DDPM 20 步是一片雜點；DDIM 20 步是清楚的。DDIM 三排幾乎一樣：同一個起點，不抽新的 z。</div>

</div>
</div>

<CellRef id="D2" kind="run">同一個種子：DDPM 1000 步 vs DDIM 250／50／20 步，看時間也看圖</CellRef>

<!--
來源：Song et al., 2021（S2）；講師 T4 實跑 2026-12-06（materials/outputs/D2）。
★ 換排程器（4 分）：這是今天第二個不用訓練的旋鈕：網路不變，只換走法。20 步比 1000 步快約 47 倍。DDPM 1000 步那一排的圖和 DDIM 不一樣，因為 DDPM 每一步都抽新的 z，走的路不同；DDIM 三排一樣，因為起點一樣、不抽新的 z。
L13 的 DiT、L14 的 Stable Diffusion 預設也都不走 1000 步，用的就是這類排程器。
學員跟做：D2 約 50 秒（DDPM 1000 步占大部分）。
-->

---

<div class="eyebrow">07 · Measure · 和 DCGAN 並排比</div>

# 同一份資料，並排看：哪一邊變化比較多？

<div class="mt-2" style="font-size:16px"><strong>L09 的 DCGAN</strong>（20 epochs）</div>
<img class="photo" src="/lab09-run-dcgan-epoch20.png" alt="DCGAN 的 16 張衣物：短靴、上衣、褲子、球鞋、洋裝等" style="width:100%;max-height:62px;object-fit:contain">

<div class="mt-2" style="font-size:16px"><strong>今天的 DDPM</strong>（講師檢查點，1000 步）</div>
<img class="photo" src="/lab11-run-ddpm-row16.png" alt="DDPM 的 16 張衣物：球鞋、涼鞋、褲子、短靴、上衣、洋裝等" style="width:100%;max-height:62px;object-fit:contain">

<div class="grid grid-cols-[1fr_1.2fr] gap-5 mt-3">
<div style="font-size:17px">

1. 兩排各數得出幾種衣物？
2. 哪一排比較清楚？哪一排比較細、比較暗？
3. 用 DDIM 20 步，圖會變差嗎？（右圖）

</div>
<div>

<img class="photo" src="/lab11-run-small_ddim_grids.png" alt="小模型三個 64 張網格：DDPM 1000 步、DDIM 50 步、DDIM 20 步；三個都是各種衣物，DDIM 兩個幾乎一樣" style="width:100%;max-height:125px;object-fit:contain">

</div>
</div>

<CellRef id="D3" kind="run">自己的小模型用 DDIM 50、20 步各畫 64 張，計時＝右圖</CellRef>

<div class="expect">實跑（T4，D3）：<code>DDIM 50 步：64 張 0.31 秒</code>、<code>20 步：0.13 秒</code>（DDPM 1000 步 6.4 秒）</div>

<!--
來源：DCGAN：lab09 講師 T4 實跑；DDPM：C4 的輸出（講師檢查點，seed 0）。
★ 並排比（5 分）：只用眼睛比，不算數字（講師決定）。常見答案：兩邊都看得出很多種衣物；DDPM 的圖比較細、比較暗，有些比較「花」；DCGAN 比較平滑。這次 DCGAN 沒有崩塌，所以結論要誠實：在這份小資料上兩邊都有變化；擴散的好處是「不用擔心崩塌」（沒有對手、損失只要求猜準雜訊），代價是慢；DDIM 把代價縮小很多。
學員跟做：D3 約 5 秒。
-->

---

<div class="eyebrow">07 · Measure · 生成三難</div>

# 生成三難第二列：擴散模型

<div class="grid grid-cols-[0.75fr_1.45fr] gap-6 mt-1 items-center">
<div>

<svg viewBox="0 0 320 260" style="width:100%;max-height:260px" aria-label="三角形，三個角是品質、多樣性、速度；GAN 在品質和速度那一邊，擴散在品質和多樣性那一邊">
  <polygon points="160,25 30,230 290,230" fill="var(--surface)" stroke="var(--muted-text)" stroke-width="2"/>
  <text x="160" y="18" text-anchor="middle" style="font-size:18px" fill="var(--text)">品質</text>
  <text x="22" y="252" style="font-size:18px" fill="var(--text)">多樣性</text>
  <text x="262" y="252" style="font-size:18px" fill="var(--text)">速度</text>
  <circle cx="210" cy="120" r="12" fill="var(--warm-accent)"/>
  <text x="228" y="126" style="font-size:18px" fill="var(--warm-accent)">GAN</text>
  <circle cx="110" cy="120" r="12" fill="var(--primary)"/>
  <text x="36" y="110" style="font-size:18px" fill="var(--primary)">擴散</text>
</svg>

</div>
<div style="font-size:17px">

| | GAN（L09） | 擴散（今天） |
|---|---|---|
| 品質 | ✓ | ✓ |
| 多樣性 | 沒有保證（可能崩塌） | ✓ 損失只要求猜準雜訊，沒有崩塌的問題 |
| 速度 | ✓ 1 次前向 | ✗ DDPM 1000 次：6.4 秒／64 張；DDIM 20 次：0.13 秒 |

<table class="fill tight mt-1"><tbody>
<tr><td style="width:34%">你並排看到的差別</td><td class="blank"><FillIn id="tri.div" /></td></tr>
<tr><td>你的 DDIM 20 步秒數</td><td class="blank"><FillIn id="tri.sec" /></td></tr>
</tbody></table>

<FillClear group="tri" />

</div>
</div>

<div class="takeaway mt-2">擴散用「慢」換「好訓練、不怕崩塌」；DDIM 用較少步數把速度拉回來。</div>

<div class="src">Xiao et al., 2022：GAN 快但 mode coverage 差、擴散要數千次網路運算（S3）；秒數：講師 T4 實跑 2026-12-06</div>

<!--
★ 三難（3 分）：學員把自己的觀察和秒數填進表格。這張表第四天變成學習評量「Diffusion vs GAN」的備忘錄。文獻說擴散的 mode coverage 比 GAN 好（S3）；我們這次是用眼睛並排看，不要說成「量出來比較好」。
-->

---

<div class="eyebrow">08 · Ship</div>

# Ship：交給行銷部的對照表

<table class="mt-2" style="font-size:17px">
<thead><tr><th style="width:30%">做法</th><th>64 張的秒數（T4）</th><th>網路跑幾次</th><th>看圖</th></tr></thead>
<tbody>
<tr><td>L09 DCGAN（20 epochs）</td><td>沒有量（一次前向）</td><td>1</td><td>清楚、平滑；多樣性沒有保證</td></tr>
<tr><td>DDPM 1000 步</td><td>6.4</td><td>1000</td><td>各種衣物；比較細、比較暗</td></tr>
<tr><td>DDIM 50 步</td><td>0.31</td><td>50</td><td>和 20 步幾乎一樣</td></tr>
<tr><td>DDIM 20 步</td><td>0.13</td><td>20</td><td>各種衣物</td></tr>
</tbody>
</table>

<table class="fill tight mt-3"><tbody>
<tr><td style="width:24%">你的建議（附理由）</td><td class="blank"><FillIn id="ship.rec" hint="例：型錄縮圖改用……，因為……；用 DDIM ……步，每 64 張……秒" /></td></tr>
</tbody></table>

<FillClear group="ship" />

<CellRef id="D4" kind="run">存成 <code>results.json</code>、打包 <code>lab11_outputs.zip</code>（表上的數字和 A1 存的圖都在裡面）</CellRef>

<div class="src">DCGAN：lab09 講師 T4 實跑；其餘：lab11 講師 T4 實跑 2026-12-06（research/lab-runs.md）</div>

<!--
★ Ship（4 分）：這張表要原樣交給行銷部，再由他們決定（L16 的備忘錄會再用）。誠實面對：多樣性是並排用眼睛看的，不是量出來的；DCGAN 這次沒有崩塌。
D4 的 files.download 在 Edge 可能存成沒有名字的 .tmp（講師實跑遇過）：改用 Colab 左側的檔案瀏覽器下載 lab11_outputs.zip。
學員跟做：D4 幾秒。
-->

---

<div class="eyebrow">09 · 解決方案卡</div>

# 解決方案卡：今天這張單

<table class="fill tight mt-1" style="font-size:16px"><thead><tr><th style="width:34%">問題</th><th>你的答案</th></tr></thead><tbody>
<tr><td>1 輸入什麼、輸出什麼？（任務名稱）</td><td class="blank"><FillIn id="card.q1" hint="例：沒有輸入（只有隨機雜訊）→ 一張圖：unconditional image generation" /></td></tr>
<tr><td>2 手上有什麼資料？</td><td class="blank"><FillIn id="card.q2" /></td></tr>
<tr><td>3 哪一類模型？</td><td class="blank"><FillIn id="card.q3" /></td></tr>
<tr><td>4 現成工具？T4 跑得動嗎？</td><td class="blank"><FillIn id="card.q4" /></td></tr>
<tr><td>5 在我們的資料上怎麼量？</td><td class="blank"><FillIn id="card.q5" /></td></tr>
<tr><td>6 不夠時：哪個槓桿？要微調嗎？要改結構嗎？</td><td class="blank"><FillIn id="card.q6" hint="例：太慢 → 換排程器（不用重訓）；要畫我們的商品 → …" /></td></tr>
</tbody></table>

<FillClear group="card" />

<div class="takeaway mt-2">每一堂都填同一張卡：課程結束時，你有一本自己的「遇到新需求怎麼解」手冊。</div>

<!--
★ 解決方案卡（4 分）：參考答案：1 unconditional image generation；2 大量商品縮圖、不需要標籤；3 擴散模型（或 GAN，三難取捨）；4 google/ddpm-cifar10-32，T4 一張 20 秒、DDIM 更快；5 和 DCGAN 並排看網格、記秒數；6 太慢 → 換 DDIM、少走幾步（不用重訓）；要畫「我們的」商品 → 現成模型沒看過 → 微調（之後 L15 的 LoRA 會做）；不用改結構（輸入輸出都對得上）。
-->

---

<div class="eyebrow">09 · 遷移練習</div>

# 遷移練習：品保要更多「正常板子」的影像

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L11-遷移】部門：品保部<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>L05 的檢測模型只用良品訓練；良品照片只有 200 張，想多生成一些「看起來正常」的板子</dd>
    <dt>可用資料</dt><dd>200 張良品 PCB 照片（沒有標籤）</dd>
    <dt>限制</dt><dd>Colab T4；生成圖不能有瑕疵</dd>
  </dl>
</div>

<div class="muted mt-3" style="font-size:18px">5 分鐘，自己在解決方案卡上填這張單：任務名稱？有現成的嗎？要不要微調？怎麼驗收「看起來正常」？</div>

<!--
★ 遷移練習（4 分＋講解）：參考答案：1 同今天：unconditional image generation；2 200 張良品、沒有標籤；3 擴散模型；4 Hub 上的 DDPM 都沒看過 PCB（cifar、臉、教堂…）→ 現成的不能直接用；5 用 L05 的檢測模型量生成圖的分數（應該像良品）、和 200 張並排看（不能是翻版）；6 槓桿：微調現成的 DDPM（diffusers 有官方訓練腳本）→ 技能 2 的決定，今天不跑。不用改結構（輸入輸出一樣是圖）。這也是無條件生成在業界真正的用法：用自己的圖訓練，多生成一些資料。
下一堂 L12 用同一個想法反過來：擴散模型學過良品，就能把有瑕疵的板子「修」回良品。
-->

---

<div class="eyebrow">總整理</div>

# 今天學到的概念鏈

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-4">
  <span class="chip">種子 → 起點雜訊</span><span class="arrow">→</span>
  <span class="chip">一步一步去噪</span><span class="arrow">→</span>
  <span class="chip">猜雜訊、扣掉、加回 z</span><span class="arrow">→</span>
  <span class="chip">往前加噪出題目</span><span class="arrow">→</span>
  <span class="chip">MSE 學猜雜訊</span><span class="arrow">→</span>
  <span class="chip">t 告訴網路多髒</span><span class="arrow">→</span>
  <span class="chip">DDIM：草稿＋跳站</span>
</div>

<div class="takeaway mt-6">擴散模型＝學會「猜雜訊」的 U-Net，加上一個一步一步扣掉雜訊的迴圈；DDIM 換一種走法，少走很多步。</div>

<div class="muted mt-3" style="font-size:17px">接下來：L13 的 DiT、L14 的 Stable Diffusion 都是同一個地基，加上「條件」和「在壓縮後的小圖上做」；L13 會在 C5 的迴圈裡加上條件那一行。</div>

<!--
★ 總整理（2 分）：請學員用一句話回答「網路在猜什麼？」（雜訊）、「要快一點，先動哪裡？」（換 DDIM、少走幾步，不用重訓）。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 1／2（iPAS 題型）：點選答案

<Mcq id="quiz1.q1" :n="1" :answer="1"
  :options="['原圖 x₀', '加進去的雜訊 ε', '鑑別器的分數', '類別標籤']"
  :why="['有些模型改成預測 x₀，但標準 DDPM（也是本課 lab 的做法）預測的是 ε。這是常見誤解。', '', 'DDPM 沒有鑑別器，那是 GAN。', '類別標籤是條件，不是要預測的目標。']"
  explain="加進去的雜訊是自己抽的，答案已知：網路看 x_t 和 t 猜出 ε，和真的 ε 比 MSE。">
DDPM 訓練時，網路的輸出要和什麼比 MSE？
</Mcq>

<Mcq id="quiz1.q2" :n="2" :answer="2"
  :options="['重新訓練一個小一點的模型', '換成 256 × 256 的權重', '換成 DDIM 排程器', '把 batch 調大']"
  :why="['重新訓練很花時間，也不會讓每張圖少走幾步。', '解析度越大越慢。', '', 'batch 調大是一次多畫幾張，每一張還是要走 1000 步。']"
  explain="網路不變、只換走法：DDIM 每一站先猜完成圖的草稿再跳到下一站，20 步就清楚（講師實跑：8 張 0.76 秒）。">
DDPM 走 1000 步太慢，只走 20 步又變成雜點。最先該做什麼？
</Mcq>

<FillClear group="quiz1" corner />

<!--
★ 檢核 1／2（2 分）：學員自己點；點錯會出現「再想想」和那個選項錯在哪，可以再點一次。答案：1 B、2 C。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 2／2（iPAS 題型）：點選答案

<Mcq id="quiz2.q3" :n="3" :answer="0"
  :options="['讓網路知道現在的圖有多髒', '讓訓練更快', '讓輸出變成彩色', '取代跳接']"
  :why="['', '時間嵌入是為了猜得準，不是為了速度。', '顏色由輸出通道數決定。', '時間嵌入和跳接各管各的，U-Net 兩個都要。']"
  explain="雜訊的份量跟著 t 變（s1mab[t]）；告訴網路 t，它才知道該猜多大的雜訊。">
去噪網路為什麼需要時間嵌入？
</Mcq>

<Mcq id="quiz2.q4" :n="4" :answer="1"
  :options="['多樣性差', '要重複執行網路很多次，比較慢', '一定要成對資料', '損失震盪']"
  :why="['多樣性差是 GAN 的 mode collapse 的問題；文獻上擴散的模式涵蓋較好（S3）。', '', '成對資料是 pix2pix 的要求，擴散不需要。', '損失震盪是 GAN 對抗訓練的問題；擴散的 MSE 損失很穩。']"
  explain="GAN 一次前向就出圖；擴散要從雜訊一步步去噪，網路要跑幾十到上千次。">
和 GAN 比，擴散模型取樣最主要的缺點？
</Mcq>

<FillClear group="quiz2" corner />

<!--
★ 檢核 2／2（1 分）。答案：3 A、4 B。
全部答案與理由：1 B（A 是常見誤解）、2 C、3 A、4 B（A、D 是 GAN 的問題）。
-->

---

<div class="eyebrow">附錄 · 選讀</div>

# 為什麼擴散模型比 GAN 好訓練？

<div class="grid grid-cols-2 gap-6 mt-2">
<div>

<img class="photo" src="/lab09-run-loss.png" alt="L09 的 GAN 損失曲線：D 和 G 的損失整段上下劇烈跳動" style="width:100%;max-height:200px;object-fit:contain">
<div class="shot-cap">L09 的 GAN：兩個損失一直搶（講師 T4 實跑）</div>

</div>
<div>

<img class="photo" src="/lab11-run-loss.png" alt="DDPM 訓練 2 個 epoch 的損失：從約 0.6 很快降到 0.1 以下，之後慢慢往下，沒有劇烈震盪" style="width:100%;max-height:200px;object-fit:contain">
<div class="shot-cap">C2 訓練 2 個 epoch：每個 epoch 平均 0.1197 → 0.0550，一路往下（講師 T4 實跑）</div>

</div>
</div>

<div class="grid grid-cols-2 gap-6 mt-2" style="font-size:17px">
<div class="node"><strong>GAN</strong><small>兩個網路互相比賽；loss 下降 ≠ 圖變好</small></div>
<div class="node node--primary"><strong>擴散</strong><small>一個網路、一個 MSE；loss 下降 ≈ 猜雜訊猜得更準</small></div>
</div>

<div class="takeaway mt-2">沒有對手，就沒有「誰贏誰輸」的震盪：損失會穩定下降，但品質還是要看樣本網格。</div>

<!--
○ 選讀：左圖是 L09 的 lab09 實跑；右圖是今天 C2 的 loss（講師 2026-12-06 實跑）。提醒：擴散模型的 loss 很早就變平，但樣本還在進步，所以最後一樣要看樣本網格。
-->

---

<div class="eyebrow">附錄 · 選修</div>

# 自己訓練 20 個 epoch（課後選修）

<div style="font-size:19px" class="mt-4">

- S1 改兩個設定：`EPOCHS = 20`、`USE_CKPT = False`，從頭執行
- 和講師檢查點是**同一份程式**：T4 約 8 分鐘（每個 epoch 約 23 秒）
- 比一比：你的樣本和第 22 頁的講師網格，差多少？

</div>

<div class="takeaway mt-4">檢查點不是魔法：同一份程式、跑久一點而已。</div>

<!--
○ 選修：課堂上不跑。講師檢查點就是用這個設定（SEED＝0、20 個 epoch）在 T4 訓練的（舊版 lab 第二次實跑，470 秒）。
-->

---

<div class="eyebrow">附錄 · 備用</div>

# 另外兩種看法：分數匹配、ELBO（只認名字）

<div style="font-size:19px" class="mt-4">

- **分數匹配**（score matching）：猜雜訊的方向，等於猜「往資料比較多的方向走」；Hub 上的 `ncsnpp-*` 就是這一派
- **ELBO**（L07 學過的證據下界）：DDPM 的 MSE 損失，是 ELBO 拿掉權重後的簡化版
- 兩條路推到最後，訓練程式都長得像今天這幾行

</div>

<div class="takeaway mt-4">看到 score-based model、variational bound，知道說的是同一種模型。</div>

<div class="src">Ho et al., 2020 §3.4（L_simple 是加權版的變分下界）（S1）</div>

<!--
△ 備用（2 分）：學員問「為什麼猜雜訊就能生成」時再講。推導不在本課範圍（CLAUDE.md：數學只在需要時講，推導放附錄）。
-->

---
hostOnly: true
---

<div class="eyebrow">下一步</div>

# 下一堂 L12：AE 熱圖太模糊？用擴散模型「修好」板子

<div style="font-size:19px" class="mt-4">

- 品保部回來了：L05 的 AE 重建太模糊，細紋路一直被判成瑕疵
- 不從純雜訊開始：把板子**加噪到一半**再擦回來 → 一張「正常版」的板子
- 和 AE 比 AUROC、過殺、每張幾毫秒；用今天的 DDIM 加速

</div>

<!--
★ 下一步（1 分）：預告。今天的「加噪、去噪」原封不動用在檢測上，只是起點不是純雜訊。
-->
