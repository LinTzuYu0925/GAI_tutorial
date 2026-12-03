---
theme: default
title: GAN 一直畫一樣的圖？從零寫一個擴散模型
info: |
  生成式AI原理 · L11
  行銷部嫌 GAN 的型錄縮圖變化不夠。把圖一步一步弄髒，再訓練網路一步一步「猜出雜訊、扣掉雜訊」：從零寫一個小 DDPM，和 L09 的 DCGAN 比多樣性與速度。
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

# GAN 一直畫一樣的圖？從零寫一個擴散模型

<p class="subtitle">先把圖弄髒，再學會一步一步擦乾淨：自己寫一個小 DDPM，和 L09 的 GAN 比一比</p>

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-8">
  <span class="chip">多樣性不夠</span><span class="arrow">→</span>
  <span class="chip">往前加噪</span><span class="arrow">→</span>
  <span class="chip">預測雜訊</span><span class="arrow">→</span>
  <span class="chip">U-Net ＋ 時間</span><span class="arrow">→</span>
  <span class="chip">走 1000 步回來</span><span class="arrow">→</span>
  <span class="chip">生成三難第二列</span>
</div>

<!--
★ 開場（2 分）：L09 的 GAN 一次就畫完，很快；今天的擴散模型要走很多步，慢，但多樣性好。今天要用自己的數字說「好多少、慢多少」。
-->

---

<div class="eyebrow">00 · Frame（定義問題）</div>

# 行銷部：GAN 畫的型錄縮圖，變化不夠

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L11】部門：行銷部<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>GAN 生成器畫出來的圖常常差不多（L09 學過的 mode collapse），要不要改用擴散模型？</dd>
    <dt>現況痛點</dt><dd>型錄縮圖缺乏變化，設計師要一張一張手動挑</dd>
    <dt>成功指標（KPI）</dt><dd>樣本多樣性不低於 DCGAN（用 L09 同一個量法）；記下取樣時間和步數的關係</dd>
    <dt>可用資料</dt><dd>Fashion-MNIST（和 L09 一樣，代替商品縮圖）</dd>
    <dt>限制與法規</dt><dd>Colab T4；32 × 32 小圖、小模型；生成圖不能是訓練圖的翻版</dd>
    <dt>為何現有工具不夠</dt><dd>GAN 的多樣性沒有保證：L09 要另外量，才知道有沒有崩塌</dd>
  </dl>
</div>

<!--
★ 需求單（2 分）：今天的問題是「要不要換工具」。答案不是「擴散比較新所以比較好」，而是拿 L09 同一個量法、同一份資料比出來。
-->

---

<div class="eyebrow">學習目標</div>

# 今天結束時，你能夠……

1. **畫出**往前加噪的一排圖：x₀ → x_t → x_T
2. **讀懂**「一行跳到第 t 步」的公式，說出每個符號
3. **說明**訓練時網路在猜什麼：**雜訊**，不是原圖
4. **讀懂**時間嵌入，**寫出**訓練迴圈和 1000 步的取樣迴圈（Colab T4）
5. **把擴散模型放上生成三難**：用自己量到的多樣性和秒數

<!--
★ 目標（2 分）。不教：分數匹配（score matching）與 ELBO 的推導（△ 附錄只認名字）、條件式生成（L13）、潛在擴散／Stable Diffusion（L14）。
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
| 多樣性 | 這次**沒有**崩塌：兩兩距離 22.08（真圖 22.90） |

<div class="muted mt-2" style="font-size:16px">但 GAN 沒有任何一項損失在要求「畫得多樣」：換資料、換參數，就可能崩塌（L09 第 16 頁）。</div>

</div>
</div>

<div class="takeaway mt-2">換工具之前先定好量法：今天用 L09 同一個「兩兩距離」，和 DCGAN 比。</div>

<div class="src">DCGAN 數字：lab09 講師 Colab T4 實跑（SEED 0，20 epochs）；生成三難：Xiao et al., ICLR 2022（S3）</div>

<!--
★ Frame（4 分）：誠實面對 L09 的結果：我們那次沒有崩塌。行銷部的抱怨來自真實商品圖（更複雜的資料、更大的模型），GAN 在那裡比較容易崩塌；Xiao et al. 也寫 GAN「mode coverage 差」。所以今天不是要證明 GAN 一定崩塌，而是看擴散模型的多樣性有沒有「保證」得比較好，代價是什麼。
兩兩距離：32 張圖兩兩之間的平均像素距離，越小代表越常畫同樣的東西（L09 第 16 頁）。
-->

---

<div class="eyebrow">01 · Try · Lab L3-3 · 跟著做</div>

# 跟著投影片，一格一格做

<div class="grid grid-cols-2 gap-6" style="font-size:18px">
<div>

**開始前**
1. Open in Colab：`lab11-ddpm.ipynb`
2. 執行階段類型 → **T4 GPU**
3. 找格子左上角的 `# ▶ 代號`

**今天要回答**：比 DCGAN 多樣嗎？1000 步要幾秒？生成的圖是新的，還是背下來的？

</div>
<div>

**Specify**
- 【目標】小 DDPM 畫 64 張衣物，和 DCGAN 比多樣性與速度
- 【限制】T4；32 × 32；不改模型、排程和 epochs；網路預測的是雜訊
- 【驗收】每頁的「實跑」方塊；多樣性要三個證據：網格、兩兩距離（DCGAN 22.08）、類別數

</div>
</div>

<div class="muted mt-1" style="font-size:16px">「寫」的格只有 C1、C2：複製提示框給 AI agent，寫完逐行讀懂；卡住開 <code>-solution.ipynb</code>。</div>

<CellRef id="S1" kind="run">環境：確認印出 <code>GPU: Tesla T4</code></CellRef>

<div class="expect">實跑（Colab T4，2026-11-25，materials/outputs/S1）：<code>GPU: Tesla T4 | 可用 VRAM 15.5 / 15.6 GB</code></div>

<!--
★ 開始（4 分）：先確認每位學員都看到 T4，再講兩個「寫」的格（C1 訓練、C2 取樣）。跟著做的規則：一頁一格，做完再翻頁。
限制的理由：大家設定一樣，才能和隔壁、和 L09 的 DCGAN 比。驗收的 22.08 是 L09 講師實跑的數字；多樣性故意要三個證據：講師第一次實跑發現，只看兩兩距離會誤判（圖比較細、比較暗，距離也會變小）。
講師 T4：整本約 11 分鐘，其中 C1 訓練 470 秒（research/lab-runs.md 第二次實跑）。沒有 GPU → S1 的 EPOCHS＝1、TRAIN_SUBSET＝5000、TRY_STEPS＝50；斷線 → USE_CKPT＝True 下載講師的檢查點。
學員跟做：S1 約 2 分（pip install diffusers）。
-->

---

<div class="eyebrow">01 · Try（先看結果）</div>

# 現成的擴散模型：16 張都不一樣，但要走 1000 步

<div class="grid grid-cols-[1.4fr_1fr] gap-6 mt-2">
<div>

<img class="photo" src="/lab11-run-try_pretrained.png" alt="google/ddpm-cifar10-32 生成的 16 張 32×32 小照片：青蛙、馬、汽車、卡車、船、狗、鹿等，沒有兩張一樣" style="width:100%;max-height:230px;object-fit:contain">
<div class="shot-cap">16 張都不一樣：青蛙、馬、汽車、卡車、船、狗……（講師 T4 實跑，seed 0）</div>

</div>
<div style="font-size:18px">

- 擴散模型（diffusion model）：DDPM 論文作者在 CIFAR-10 上訓練的
- 一行就能用：<code>DDPMPipeline.from_pretrained(...)</code>
- 16 張 × 1000 步：T4 上 **57.2 秒**

</div>
</div>

<div class="takeaway mt-2">先猜：同一個網路要跑 1000 次才畫完一張，會比 GAN 慢幾倍？</div>

<CellRef id="A1" kind="run">下載現成 DDPM，畫 16 張、計時；等待時先寫下你的猜測</CellRef>

<div class="expect">實跑（Colab T4，2026-11-25，materials/outputs/A1）：<code>16 張 × 1000 步：57.2 秒</code>（只有 HF_TOKEN 的提示，不是錯誤）</div>

<div class="src">google/ddpm-cifar10-32，Apache-2.0（S4）；Ho et al., DDPM, NeurIPS 2020（S1）</div>

<!--
★ Try（5 分）：學員一起跑 A1。問學員：「16 張裡有長得一樣的嗎？」再問：「GAN 畫 16 張要多久？」（一次前向，幾乎是瞬間）。DDPM（Denoising Diffusion Probabilistic Models，去噪擴散機率模型）是論文名稱，今天就叫它 DDPM。
A1 會印出「unauthenticated requests，請設 HF_TOKEN」：只是提示，不用處理。
學員跟做：A1 約 2 分（下載＋57 秒取樣）。
-->

---

<div class="eyebrow">02 · Open（打開黑盒子）· 往前加噪</div>

# 先把圖弄髒：一步加一點雜訊，加 1000 步

<img class="photo mt-1" src="/lab11-run-forward_strip.png" alt="一隻短靴在 t＝0、50、100、250、500、750、999 加噪後的樣子；t＝500 起已經看不出短靴" style="width:100%;max-height:145px;object-fit:contain">
<div class="shot-cap">同一隻短靴，t＝0 → 999（A2 的輸出，講師 T4 實跑）</div>

<div class="grid grid-cols-3 gap-4 mt-2" style="font-size:17px">
<div class="node"><strong>x₀</strong><small>原圖（t＝0）</small></div>
<div class="node node--warm"><strong>x_t</strong><small>第 t 步：原圖 ＋ 一些雜訊</small></div>
<div class="node"><strong>x_T</strong><small>T＝1000 步後：幾乎是純雜訊</small></div>
</div>

<div class="takeaway mt-2">弄髒很簡單，不用學；要學的是反過來：從雜訊一步一步擦回衣服。</div>

<CellRef id="A2" kind="run">下載 Fashion-MNIST，把第 0 張短靴加噪到 7 個 t，印出兩個比例</CellRef>

<div class="expect">實跑（Colab T4，2026-11-25，materials/outputs/A2）：<code>訓練圖 60000 張；一張 (1, 32, 32)</code>＋上面這排圖</div>

<div class="src">往前加噪（forward process）：Ho et al., 2020 §2（S1）；DL 課 pp.85–87 介紹過概念，沒有寫程式</div>

<!--
★ 往前加噪（4 分）：forward process（往前加噪）。DL 課 pp.85–87 看過「加噪、去噪」的示意圖；今天第一次寫成程式。強調：往前這一半沒有任何參數，是固定公式；整個模型只學「往回」那一半。
上面那排圖就是 A2 的輸出；A2 裡的 q_sample 就是第 9 頁那一行公式。
學員跟做：A2 約 1 分（下載約 30 MB）。
-->

---

<div class="eyebrow">02 · Open · 往回走</div>

# 往回走：把剛才的過程倒過來看

<img class="photo mt-1" src="/lab11-forward_strip-reversed.png" alt="同一隻短靴的七張圖，順序倒過來：從 t＝999 的純雜訊，到 750、500、250、100、50，最後 t＝0 的清楚短靴" style="width:100%;max-height:175px;object-fit:contain">
<div class="shot-cap">就是上一頁那七張圖，順序倒過來（往前加噪的圖左右對調，沒有重新生成）</div>

<div class="grid grid-cols-2 gap-5 mt-3" style="font-size:18px">
<div class="node"><strong>往前（forward）：每一步，有人灑了一把雜訊</strong><small>靴子一步比一步髒。這一半是固定的規則，不用學</small></div>
<div class="node node--primary"><strong>往回（backward）：猜剛才灑了什麼雜訊，把它擦掉</strong><small>每一步都不是「憑空畫一張圖」，只是「猜出那把雜訊、擦掉一點」。擦 1000 次，靴子就回來了</small></div>
</div>

<div class="takeaway mt-3">把加噪的影片倒著播，就是生成。模型只需要學：「現在這張髒圖，剛才被灑了什麼雜訊？」</div>

<div class="src">Ho et al., 2020 §2（S1）；倒序圖由上一頁的 A2 輸出重新排列</div>

<!--
★ 往回走（4 分）：科普講法。想像有一段影片：一隻乾淨的靴子，每過一格就被灑一把沙（雜訊），1000 格後只剩一堆沙。生成就是把這段影片倒著播：每一格，我們要知道「剛才灑下去的是哪些沙」，才能把它拿掉。
重點：模型猜的是「雜訊」不是「乾淨的圖」（第 14 頁會用圖解釋）。起點是一堆全新的、隨機的沙（純雜訊），所以每次畫出的靴子都不一樣。
倒序圖是上一頁同一張圖的七格重新排列，不是模型從頭生成的；真正的生成過程在取樣那頁（C2）。
-->

---

<div class="eyebrow">02 · Open · 一行跳到第 t 步</div>

# 不用真的加 250 次：一行直接算出第 t 步

<div style="font-size:24px" class="mt-2 text-center">

$$x_t = \sqrt{\bar\alpha_t}\; x_0 \;+\; \sqrt{1-\bar\alpha_t}\;\varepsilon$$

</div>

<table class="mt-2" style="font-size:17px">
<thead><tr><th style="width:24%">符號</th><th>讀作</th></tr></thead>
<tbody>
<tr><td>x₀、x_t</td><td>原圖；第 t 步的髒圖（t 從 0 到 999）</td></tr>
<tr><td>ε（epsilon）</td><td>一張和圖一樣大的隨機雜訊（標準常態，<code>torch.randn_like(x0)</code>）</td></tr>
<tr><td>ᾱ_t（alpha bar）</td><td>到第 t 步為止，原圖還「留下」多少：t＝0 時是 1，越後面越接近 0</td></tr>
<tr><td>例：t＝250</td><td>√ᾱ ＝ 0.72、√(1−ᾱ) ＝ 0.69 → x₂₅₀ ＝ 0.72 × 短靴 ＋ 0.69 × 雜訊</td></tr>
</tbody>
</table>

```python
x_t = sqrt_ab[t] * x0 + sqrt_1mab[t] * eps     # 原圖乘一個數，加上雜訊乘一個數
```

<div class="takeaway mt-2">第 t 步的髒圖 ＝ 原圖「打幾折」＋ 雜訊「放多少」：訓練時可以隨便挑一個 t，一行做出題目。</div>

<!--
★ 一行公式（5 分）：這是今天唯一要讀懂的公式。讀法：「原圖乘上根號 alpha bar，加上雜訊乘上根號一減 alpha bar」。兩個係數的平方加起來是 1：圖越淡，雜訊越濃。
例子 0.72、0.69 由固定的排程公式算出（A2 印出來的表，任何機器都一樣）。
為什麼能一行跳：每一步加的都是常態雜訊，很多個常態雜訊加起來還是一個常態雜訊（Ho et al. 式 4）。不用推導。
-->

---

<div class="eyebrow">02 · Open · 雜訊排程</div>

# 雜訊排程：每一步加多少，事先定好

<div class="grid grid-cols-[1.3fr_1fr] gap-6 mt-2">
<div>

<img class="photo" src="/lab11-run-schedule.png" alt="線性排程：藍線 √ᾱ_t 從 1 降到 0，橘線 √(1−ᾱ_t) 從 0 升到 1，兩線在 t 約 259 交叉；綠色虛線 β_t 線性上升" style="width:100%;max-height:250px;object-fit:contain">
<div class="shot-cap">藍：原圖佔多少；橘：雜訊佔多少；綠虛線：β_t（A3 的輸出）</div>

</div>
<div style="font-size:18px">

- β_t（beta）：第 t 步**加**的雜訊量，從 0.0001 線性增加到 0.02
- ᾱ_t：把每一步「留下的 1 − β」全部乘起來 → 越乘越小
- t＝259 之後，雜訊就比原圖多

```python
betas = torch.linspace(1e-4, 0.02, 1000)
alpha_bar = torch.cumprod(1 - betas, 0)
```

</div>
</div>

<div class="takeaway mt-2">排程是寫死的兩行：β_t 越來越大，ᾱ_t 就越來越小。</div>

<CellRef id="A3" kind="run">畫出排程的三條線，找出雜訊開始多於原圖的 t</CellRef>

<div class="expect">實跑（Colab T4，2026-11-25，materials/outputs/A3）：<code>從 t＝259 開始，雜訊的比例就大於原圖</code>＝左圖</div>

<div class="src">線性排程 β₁＝10⁻⁴ 到 β_T＝0.02、T＝1000：Ho et al., 2020 §4（S1）</div>

<!--
★ 排程（3 分）：noise schedule（雜訊排程）。cumprod 讀作「累乘」：第 t 個數＝前面全部乘起來。t＝259 是 A3 印出來的交叉點（固定公式，任何機器都一樣）。
學員跟做：A3 不到 1 分。
-->

---

<div class="eyebrow">02 · Open · 練習</div>

# 練習：第幾步就認不出來了？

<div class="muted" style="font-size:17px">不用 AI。① 先在「先猜」欄寫「看得出／看不出」② 在 A4 改 <code>t</code>、執行 ③ 填 √ᾱ_t（圖的標題上有）。第一列已填好。</div>

<table class="fill tight vlines mt-1">
<thead><tr><th style="width:12%">t</th><th style="width:30%">先猜：看得出是短靴嗎？</th><th style="width:28%">執行後：看得出嗎？</th><th>√ᾱ_t（原圖佔）</th></tr></thead>
<tbody>
<tr><td>50</td><td>看得出</td><td>看得出，有一點雜點</td><td>0.985</td></tr>
<tr><td>150</td><td class="blank"><FillIn id="strip.p150" /></td><td class="blank"><FillIn id="strip.r150" /></td><td class="blank"><FillIn id="strip.a150" /></td></tr>
<tr><td>300</td><td class="blank"><FillIn id="strip.p300" /></td><td class="blank"><FillIn id="strip.r300" /></td><td class="blank"><FillIn id="strip.a300" /></td></tr>
<tr><td>400</td><td class="blank"><FillIn id="strip.p400" /></td><td class="blank"><FillIn id="strip.r400" /></td><td class="blank"><FillIn id="strip.a400" /></td></tr>
<tr><td colspan="2">「已經認不出來」的最小 t 大約是？</td><td class="blank" colspan="2"><FillIn id="strip.first" hint="例：t＝……，√ᾱ 大約……" /></td></tr>
</tbody>
</table>

<FillClear group="strip" />

<CellRef id="A4" kind="run">改第一行的 <code>t</code>（0～999），再執行；一個 t 填一列</CellRef>

<!--
★ 無 AI 檢核點（6 分）：個人作業，不收回。讓學員自己發現：1000 步裡，後面好幾百步其實「已經看不出來」。這會在取樣頁的迴圈用到：取樣時前面幾百步，網路是在「從一片雜訊裡決定要畫什麼」。
A4 用的是 A2 的同一隻短靴、同一組雜訊，所以每個人在同一個 t 看到的圖一樣，只有「看不看得出」的判斷不同。
學員跟做：A4 約 5 分（含填表）。
-->

---
hostOnly: true
---

<div class="eyebrow">02 · Open · 練習解答</div>

# 練習解答：一半的步數還沒走完，短靴就不見了

<table class="vlines" style="font-size:18px">
<thead><tr><th style="width:12%">t</th><th style="width:40%">看得出是短靴嗎？</th><th>√ᾱ_t（原圖佔）</th></tr></thead>
<tbody>
<tr><td>150</td><td>多數人看得出：雜點變多</td><td>0.887</td></tr>
<tr><td>300</td><td>勉強看得出輪廓（各人判斷）</td><td>0.628</td></tr>
<tr><td>400</td><td>多數人已看不出</td><td>0.440</td></tr>
<tr><td colspan="2">「已經認不出來」的最小 t</td><td>約 300～450（各人判斷）；參考：t＝259 起雜訊多於原圖</td></tr>
</tbody>
</table>

<div class="takeaway mt-4">還不到第 500 步就認不出來：線性排程的後半段幾乎都是雜訊。</div>

<!--
★ 解答（2 分）：√ᾱ 是固定公式算出的，每個人一樣（0.887、0.628、0.440 由線性排程直接算出）。「看得出嗎」每個人判斷不同，t 落在 300～450 之間都合理。練習故意不用第 7 頁圖上已有的 t（250、500、750）。延伸（不考）：Nichol & Dhariwal（2021）指出線性排程「太快把資訊破壞掉」，改用 cosine 排程（S5）。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">02 · Open · 訓練</div>

# 訓練：給網路一張髒圖，叫它猜「加了什麼雜訊」

<div class="grid grid-cols-[1.15fr_1fr] gap-6 mt-2">
<div>

```python
t   = torch.randint(0, T, (B,))       # 每張圖隨機挑一個步數
eps = torch.randn_like(x0)            # 隨機雜訊（正確答案）
x_t = sab[t].view(-1,1,1,1)*x0 + s1mab[t].view(-1,1,1,1)*eps  # 一行做出題目
eps_hat = model(x_t, t)               # 網路猜雜訊
loss = F.mse_loss(eps_hat, eps)       # 猜得多準？MSE
opt.zero_grad(); loss.backward(); opt.step()
```

</div>
<div style="font-size:18px">

- 題目和答案都是**程式自己出的**：不用標註
- 損失就是 DL 課的 **MSE**：每個像素「猜的雜訊 − 真的雜訊」的平方，再平均
- 最後一行和 L03 的訓練迴圈一模一樣

</div>
</div>

<div class="takeaway mt-3">擴散模型的訓練＝一個很普通的迴歸問題：輸入髒圖和 t，輸出雜訊。</div>

<div class="src">預測雜訊與簡化損失 L_simple：Ho et al., 2020 §3.2、§3.4 式 14（S1）</div>

<!--
★ 訓練（5 分）：逐行用中文讀。強調第一行：每張圖的 t 都不一樣，同一個 batch 裡有乾淨的、也有幾乎全是雜訊的，網路要全部都會。最後一行就是 L03 的三行，學員已經寫過。
這頁的程式是 C1 的解答，鎖住不能複製；C1 在網路介紹完之後才寫（第 18 頁），學員要用提示框請 agent 寫，再對照這頁逐行讀懂。
-->

---

<div class="eyebrow">02 · Open · 常見誤解</div>

# 網路猜的是「雜訊」，不是「乾淨的圖」

<img class="photo mt-1" src="/remove-one-noise.png" alt="去噪方塊示意：左邊是髒圖（一隻貓，蓋著雜訊）和步數 999，一起進入 Noise Predicter；它輸出一張純雜訊圖，從髒圖扣掉（減號）之後，右邊得到雜訊少了一點的貓" style="width:100%;max-height:150px;object-fit:contain">
<div class="shot-cap">一個「去噪」方塊：髒圖＋步數 → <strong>Noise Predicter</strong> 猜出雜訊 → 用髒圖<strong>扣掉</strong>它 → 稍微乾淨的圖</div>

<div class="grid grid-cols-2 gap-5 mt-2" style="font-size:17px">
<div class="node node--warm"><strong>常見誤解</strong><small>「model(x_t, t) 會直接吐出一張乾淨的衣服」→ 寫成 <code>F.mse_loss(model(x_t, t), x0)</code></small></div>
<div class="node node--primary"><strong>DDPM 的做法</strong><small>model(x_t, t) 吐出 ε̂：「這張圖裡的雜訊長這樣」。乾淨的圖是用 x_t <strong>扣掉</strong> ε̂ 算出來的</small></div>
</div>

<div class="takeaway mt-2">每一步只扣掉一點點，要扣 1000 次；而且<strong>取樣時每步扣完還會再灑回一小把新的隨機雜訊</strong>（取樣頁會看到，DDIM 也會提到）。</div>

<div class="src">Ho et al., 2020 §3.2（S1）；示意圖：轉載（S11，僅供教學引用）</div>

<!--
★ 誤解（4 分）：先看圖，從左讀到右：髒圖和「999」（現在是第幾步）一起送進綠色的 Noise Predicter；它不輸出貓，輸出一張雜訊；再用原本的髒圖減掉這張雜訊，得到「雜訊少一點的貓」。
這是 lab 最常見的錯誤（第 25 頁的稽核會再查一次）。「也可以預測 x₀ 嗎？」可以，有的論文這樣做，但 DDPM 論文發現預測雜訊的樣本品質比較好（S1 §3.4）。今天統一預測雜訊。
★ 伏筆：去噪時每一步還會「加回」一點隨機雜訊。學員常以為「去噪＝只減不加」，之後談 DDIM（把它拿掉）、CFG 時會一再回頭用到，所以在這裡先說一次，取樣頁再看程式。
圖上的貓照片是示意圖，不是我們模型的輸出。
-->

---

<div class="eyebrow">02 · Open · 去噪網路</div>

# 去噪網路就是 L06 的 U-Net，多一個輸入 t

<div class="flex items-center justify-center gap-2" style="font-size:15px">
  <div class="node" style="width:22%">髒圖 x_t ＋ 步數 t</div><span class="arrow">→</span>
  <div class="node node--primary" style="width:30%"><strong>Noise Predicter＝U-Net</strong><small>上一頁圖裡的綠色方塊</small></div><span class="arrow">→</span>
  <div class="node" style="width:15%">ε̂<small>預測的雜訊</small></div><span class="arrow">→</span>
  <div class="node" style="width:22%">x_t − ε̂<small>稍微乾淨的圖</small></div>
</div>

<div class="flex items-center justify-center gap-2 mt-3" style="font-size:17px">
  <div class="node" style="width:15%">x_t<small class="nw">&#91;B,1,32,32&#93;</small></div><span class="arrow">→</span>
  <div class="node node--primary" style="width:17%"><strong>往下</strong><small>三次池化，32 → 4</small></div><span class="arrow">→</span>
  <div class="node node--warm" style="width:15%"><strong>瓶頸</strong><small class="nw">&#91;B,256,4,4&#93;</small></div><span class="arrow">→</span>
  <div class="node node--secondary" style="width:17%"><strong>往上</strong><small>三次放大，4 → 32</small></div><span class="arrow">→</span>
  <div class="node" style="width:15%">ε̂<small class="nw">&#91;B,1,32,32&#93;</small></div>
</div>

<svg viewBox="0 0 900 70" style="width:100%;height:52px" aria-label="跳接箭頭從往下那一側連到往上那一側">
  <path d="M250,8 C330,60 570,60 650,8" fill="none" stroke="var(--primary)" stroke-width="3" marker-end="url(#sk11)"/>
  <defs><marker id="sk11" markerWidth="10" markerHeight="10" refX="7" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="var(--primary)"/></marker></defs>
  <text x="450" y="64" text-anchor="middle" style="font-size:18px" fill="var(--primary)">跳接：和 L06 一樣，用 torch.cat 接起來</text>
</svg>

<div class="grid grid-cols-2 gap-6 mt-1" style="font-size:18px">
<div class="node"><strong>L06 U-Net</strong><small>PCB 影像 → 每個像素「是不是瑕疵」&#91;B,1,H,W&#93;</small></div>
<div class="node node--primary"><strong>今天的 TinyUNet</strong><small>髒圖 x_t ＋ 步數 t → 每個像素「雜訊是多少」&#91;B,1,32,32&#93;；參數約 198 萬</small></div>
</div>

<div class="takeaway" style="margin-top:2px;font-size:20px">上一頁的 Noise Predicter 就是這個 U-Net；只差要告訴它「現在第幾步」。</div>

<div class="src">L06 第 6 頁（同一張圖）；Ho et al., 2020 §4 用 U-Net 當去噪網路（S1）</div>

<!--
★ U-Net（4 分）：先指著最上面一排：這就是上一頁圖的「去噪」方塊，綠色的 Noise Predicter 現在打開來看，裡面就是 L06 的 U-Net。直接拿 L06 的主角圖。學員應該能自己說出 shape：32 → 16 → 8 → 4。參數 1,981,921 是 TinyUNet 的架構固定值（下一頁 B1 印出）。
-->


---

<div class="eyebrow">02 · Open · 時間嵌入</div>

# 時間嵌入：讓網路知道「現在有多髒」

<div class="grid grid-cols-[1.25fr_1fr] gap-6 mt-2">
<div>

<img class="photo" src="/lab11-run-time_embedding.png" alt="時間嵌入熱圖：橫軸 t 從 0 到 999，縱軸 64 個維度；每一半的上方幾維紅藍快速交替，下方幾維幾乎不變" style="width:100%;max-height:190px;object-fit:contain">
<div class="shot-cap">每一直行＝一個 t 的 64 個數：上方幾維變得快、下方幾維變得慢（B2 的輸出）</div>

```python
h = self.conv1(x)
h = h + self.time(temb)[:, :, None, None]   # 每個通道加一個數
```

</div>
<div style="font-size:18px">

- t＝50 的圖只要擦一點；t＝900 的圖幾乎要重畫：**同一個網路，要做不同的事**
- 把 t 變成一條 64 個數的向量：不同頻率的 sin、cos（**時間嵌入**，time embedding）
- 每一個區塊都把它加進特徵圖

</div>
</div>

<div class="takeaway mt-2">t 不能只當一個數字丟進去：變成 sin／cos 向量，相近的 t 得到相近的向量。</div>

<div class="src">Ho et al., 2020 §4：Transformer 的 sinusoidal position embedding（S1）；L18 的 Transformer 會再看到它</div>

<!--
★ 時間嵌入（4 分）：embedding（嵌入）：把一個東西變成一串數字。這個 sin／cos 的做法來自 Transformer 的「位置編碼」，L18 會再看到，到時候說「L11 看過」。[:, :, None, None] 讀作「多兩個長度 1 的維度，好加到每個像素上」。
-->

---

<div class="eyebrow">02 · Open · Lab L3-3 · 去噪網路</div>

# 跑 B1、B2：TinyUNet 的 shape 對得上嗎？

<div class="grid grid-cols-[1.35fr_1fr] gap-6 mt-1">
<div>

<table style="font-size:16px">
<thead><tr><th>B1 印出的</th><th>shape</th><th>對照</th></tr></thead>
<tbody>
<tr><td>x_t</td><td class="nw"><code>(8, 1, 32, 32)</code></td><td>8 張髒圖</td></tr>
<tr><td>time_embedding</td><td class="nw"><code>(8, 64)</code></td><td>64 維</td></tr>
<tr><td>e1 → e2 → e3</td><td>32 → 16 → 8</td><td>往下</td></tr>
<tr><td>b（瓶頸）</td><td class="nw"><code>(8, 256, 4, 4)</code></td><td>第 15 頁</td></tr>
<tr><td>out＝預測的雜訊</td><td class="nw"><code>(8, 1, 32, 32)</code></td><td>和 x_t 一樣大</td></tr>
</tbody>
</table>

</div>
<div style="font-size:18px">

- 「看」的格：讀懂再執行，不用寫
- <code>Block.forward</code>：時間加進特徵圖的那一行（上一頁）
- <code>TinyUNet.forward</code>：三個 <code>torch.cat</code>＝L06 的跳接

</div>
</div>

<CellRef id="B1" kind="read"><code>time_embedding</code>、<code>Block</code>、<code>TinyUNet</code>；執行後對照左表</CellRef>
<CellRef id="B2" kind="run">把 t＝0～999 的時間嵌入畫成熱圖＝上一頁的圖</CellRef>

<div class="expect">實跑（Colab T4，2026-11-25，materials/outputs/B1）＝左表；<code>參數 1,981,921</code></div>

<!--
★ 對照 shape（3 分）：驗收第一項：out 和 x_t 一樣大，網路才能「逐像素」回答雜訊是多少。左表是 B1 實跑印出的（materials/outputs/B1），任何機器都一樣（架構固定）。
問學員：time_embedding 只有 [8, 64]，怎麼加到 [8, 32, 32, 32] 的特徵圖上？（self.time 先變成 [8, 32]，再補兩個長度 1 的維度）。
學員跟做：B1 讀 2 分、跑幾秒；B2 不到 1 分。
-->

---

<div class="eyebrow">02 · Open · Lab L3-3 · 訓練</div>

# 寫 C1：訓練迴圈，跑 20 個 epoch

<div class="muted" style="font-size:17px">第 13 頁的四行就是 C1 的 TODO：出題（t、ε、x_t），再叫網路猜雜訊、算 MSE。</div>

<CellRef id="C1" kind="todo" prompt>在 C1 格訓練迴圈的 TODO 寫四行：t = torch.randint(0, T, (len(x0),), device=device)；eps = torch.randn_like(x0)；x_t = sab[t].view(-1, 1, 1, 1) * x0 + s1mab[t].view(-1, 1, 1, 1) * eps；loss = F.mse_loss(model(x_t, t), eps)。只改 C1 的 TODO，逐行用中文註解每個變數的 shape（B＝128）和它是公式裡的哪個符號。</CellRef>

<table class="mt-1" style="font-size:17px">
<thead><tr><th style="width:18%">看輸出的哪裡</th><th>應該是</th></tr></thead>
<tbody>
<tr><td>loss</td><td>epoch 1 約 0.12，之後一路往下、慢慢變平（不像 L09 的 GAN 亂跳）</td></tr>
<tr><td>時間</td><td>T4 每個 epoch 約 23 秒；整段約 8 分鐘</td></tr>
</tbody>
</table>

<div class="node node--warm mt-2" style="font-size:15px"><strong>常見錯誤</strong><small><code>F.mse_loss(model(x_t, t), x0)</code>：網路改學「猜原圖」，C2 的取樣公式就對不上（示意，未實測）</small></div>

<div class="expect">實跑（Colab T4，2026-11-25，materials/outputs/C1）：<code>epoch  1  loss 0.1196  (23s)</code> … <code>epoch 20  loss 0.0334  (470s)</code>；<code>訓練 VRAM 峰值 1.07 GB</code></div>

<!--
★ 寫 C1（4 分）＋等待訓練（約 8 分）：A2、B1 要先跑過（sab、model 在那裡）。按下執行後，**先翻下兩頁講取樣、寫 C2**，C1 跑完再跑 C2。
最常見錯誤就是第 14 頁的誤解（拿 x0 當答案）。第二常見：model(x0, t)（把乾淨圖丟進去）：網路沒看到雜訊，學不到要猜什麼。這兩個錯誤講師都沒有實跑，結果長怎樣不要描述得太肯定，請學員自己看 loss 和樣本。
t 少了 device＝device → RuntimeError（裝置不一致），這是好的提醒。
學員跟做：C1 寫約 4 分；跑 470 秒（講師 T4），和下一頁重疊。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">02 · Open · 取樣</div>

# 取樣：從純雜訊出發，走 1000 步回來

```python
x = torch.randn(n, 1, 32, 32)              # x_T：純雜訊
for t in reversed(range(1000)):            # 999, 998, …, 0
    eps_hat = model(x, torch.full((n,), t))  # 猜這張圖的雜訊
    mean = (x - betas[t]/sqrt_1mab[t]*eps_hat) / alphas[t].sqrt()
    x = mean + betas[t].sqrt()*torch.randn_like(x) if t > 0 else mean
```

<div class="grid grid-cols-[1fr_1.15fr] gap-5 mt-2 items-center">
<div style="font-size:17px">

- 第 4 行：**扣掉一點**猜到的雜訊，再除以 √α_t（α_t ＝ 1 − β_t）
- 第 5 行：最後一步以外，**再灑回一小把新的隨機雜訊**（前面說過會出現的那一行）
- 起點雜訊不同 → 畫出不同的衣服

</div>
<div>

<img class="photo" src="/lab11-run-reverse_strip_rows12.png" alt="兩張樣本從 t＝999 的純雜訊，經過 750、500、250、100，到 t＝0 變成一雙球鞋和一隻短靴" style="width:100%;max-height:185px;object-fit:contain">
<div class="shot-cap">兩張樣本：t＝999 → 0（C2 的輸出，seed 0，講師 T4 實跑）</div>

</div>
</div>

<div class="takeaway mt-2">1000 步＝網路跑 1000 次：這就是擴散模型慢的原因。</div>

<div class="src">Ho et al., 2020 Algorithm 2（σ_t² ＝ β_t）（S1）</div>

<!--
★ 取樣（5 分）：sampling（取樣）。不用背係數，讀法是「扣掉一小部分雜訊，再加一點新的隨機」。為什麼要加回雜訊？它不是「去噪沒去乾淨」，是刻意的：每一步都留一點隨機性，結果才會多樣；DDIM（D1）把它拿掉，可以跳著走。
這頁的程式是 C2 的解答，鎖住不能複製；下一頁用提示框寫。
-->

---

<div class="eyebrow">02 · Open · Lab L3-3 · 取樣</div>

# 寫 C2：取樣的一步，扣掉雜訊、再灑回一點

<div class="muted" style="font-size:17px">上一頁第 4、5 行就是 C2 的 TODO。C1 還在訓練也可以先寫；<strong>C1 跑完再執行 C2</strong>。</div>

<CellRef id="C2" kind="todo" prompt>在 C2 格 sample() 的 TODO 寫兩行：mean = (x - betas[t] / sqrt_1mab[t] * eps_hat) / alphas[t].sqrt()；t > 0 時 x = mean + betas[t].sqrt() * torch.randn(x.shape, device=device, generator=g)，t == 0 時 x = mean。只改 C2 的 TODO，用中文註解哪一項是「扣掉雜訊」、哪一項是「加回新的雜訊」。</CellRef>

<table class="mt-1" style="font-size:17px">
<thead><tr><th style="width:18%">看輸出的哪裡</th><th>應該是</th></tr></thead>
<tbody>
<tr><td>樣本網格</td><td>64 張看得出衣物：鞋、褲子、上衣、包包……（下一頁對照）</td></tr>
<tr><td>倒序圖</td><td>t＝999 全是雜訊，越接近 t＝0 越清楚＝上一頁的圖</td></tr>
<tr><td>時間</td><td>64 張 × 1000 步：T4 幾秒鐘（網路跑 1000 次）</td></tr>
</tbody>
</table>

<div class="node node--warm mt-2" style="font-size:15px"><strong>常見錯誤</strong><small>t＝0 也加雜訊（少了 <code>if t &gt; 0</code>）：最後一步又灑上一把雜點；除號寫成乘號：數值越走越大（示意，未實測）</small></div>

<div class="expect">實跑（Colab T4，2026-11-25，materials/outputs/C2）：<code>64 張 × 1000 步：6.7 秒</code>；VRAM 峰值 0.36 GB</div>

<!--
★ 寫 C2（3 分）：C1 訓練的 8 分鐘裡寫 C2；C1 跑完再執行 C2。用 generator＝g 是為了和講師同一個 seed，畫出一樣的起點雜訊（GPU 不同，結果仍可能略有差異）。
常見錯誤是講師推論的，沒有實跑，描述不要太肯定，請學員看自己的網格。
學員跟做：C2 寫約 3 分、跑 7 秒（講師 T4）。
-->

---

<div class="eyebrow">03 · Measure · 多樣性</div>

# 看樣本：比 DCGAN 多樣嗎？

<img class="photo" src="/lab11-run-samples.png" alt="講師實跑的 64 張 DDPM 樣本：球鞋、涼鞋、褲子、上衣、洋裝、包包等，沒有兩張一樣，但很多張比較細、比較暗" style="width:100%;max-height:230px;object-fit:contain">
<div class="shot-cap">講師的 DDPM：64 張，1000 步，seed 0（C2 的輸出，T4 實跑）；你的網格會不一樣</div>

<div style="font-size:19px" class="mt-3">

1. 64 張裡，數得出幾種衣物？有沒有兩張幾乎一樣？
2. 和 L09 的 DCGAN 網格比：哪一個比較清楚？哪一個比較「瘦、暗」？

</div>

<div class="takeaway mt-3">先用眼睛看網格，再看數字：下一頁的兩個數字都要和網格對得上。</div>

<!--
★ 看網格（3 分）：這是 C2 的輸出（materials/outputs/C2.png）。第 2 題常見答案：擴散的圖比較「乾淨」但有時邊緣有雜點，小模型、短訓練的正常現象；很多張比較細、比較暗，下一頁的數字會反映這一點。
-->

---

<div class="eyebrow">03 · Measure · 多樣性</div>

# 多樣性的兩個數字：兩兩距離、類別數

<div class="grid grid-cols-[1.1fr_1fr] gap-5 mt-1">
<div>

<img class="photo" src="/lab11-run-class_counts.png" alt="分類器數出的各類張數：DDPM 10 類都有，但 Pullover、Ankle boot 各 1 張、Coat 2 張；Sneaker、Trouser、Dress、Sandal 偏多" style="width:100%;max-height:170px;object-fit:contain">
<div class="shot-cap">藍：64 張真圖；橘：64 張 DDPM（C4 的小分類器判斷）</div>

</div>
<div style="font-size:18px">

- 兩兩距離是多少？比 DCGAN 的 22.08 大還是小？
- 分類器說出現幾類？有沒有哪幾類特別少？
- 兩個證據說的一樣嗎？和上一頁的網格對得上嗎？

</div>
</div>

<div class="takeaway mt-2">多樣性用「網格＋數字」一起說，和 L09 判斷崩塌的方法一樣。</div>

<CellRef id="C3" kind="run">32 張的兩兩距離：真圖、我們的 DDPM；衣物佔畫面的比例</CellRef>
<CellRef id="C4" kind="run">訓練小分類器 1 個 epoch，數 64 張樣本各是哪一類＝左圖</CellRef>

<div class="expect">實跑（Colab T4，2026-11-25，materials/outputs/C3、C4）：<code>我們的 DDPM 32 張：17.42</code>（真圖 22.90）；<code>真實 42.7%｜DDPM 22.5%</code>；<code>64 張 DDPM 樣本出現 10 類</code></div>

<!--
★ 對照（4 分）：講師實跑：兩兩距離 17.42（真圖 22.90、DCGAN 22.08），分類器數出 10 類都有，但 Pullover、Ankle boot 各只有 1 張、Coat 2 張。距離偏低主要因為圖比較細、比較暗（衣物佔畫面 22.5%，真圖 42.7%）。學員的數字會因為 GPU 和隨機性略有不同。
學員跟做：C3 幾秒；C4 約 30 秒（訓練小分類器，時間待實測）。
-->

---

<div class="eyebrow">03 · Measure · 為什麼好訓練</div>

# 為什麼擴散模型比 GAN 好訓練？

<div class="grid grid-cols-2 gap-6 mt-2">
<div>

<img class="photo" src="/lab09-run-loss.png" alt="L09 的 GAN 損失曲線：D 和 G 的損失整段上下劇烈跳動" style="width:100%;max-height:200px;object-fit:contain">
<div class="shot-cap">L09 的 GAN：兩個損失一直搶（講師 T4 實跑）</div>

</div>
<div>

<img class="photo" src="/lab11-run-loss.png" alt="DDPM 訓練損失：從 0.12 一路下降，最後在 0.033 附近變平，沒有劇烈震盪" style="width:100%;max-height:200px;object-fit:contain">
<div class="shot-cap">今天的 DDPM：每個 epoch 平均 0.120 → 0.033，一路往下（講師 T4 實跑）</div>

</div>
</div>

<div class="grid grid-cols-2 gap-6 mt-2" style="font-size:17px">
<div class="node"><strong>GAN</strong><small>兩個網路互相比賽；loss 下降 ≠ 圖變好</small></div>
<div class="node node--primary"><strong>擴散</strong><small>一個網路、一個 MSE；loss 下降 ≈ 猜雜訊猜得更準</small></div>
</div>

<div class="takeaway mt-2">沒有對手，就沒有「誰贏誰輸」的震盪：損失會穩定下降，但品質還是要看樣本網格。</div>

<!--
○ 選修（3 分）：左圖是 L09 的 lab09 實跑截圖；右圖是 C1 跑完畫出的 loss 圖。提醒：擴散模型的 loss 很早就變平，但樣本還在進步，所以最後一樣要看樣本網格。
-->

---

<div class="eyebrow">04 · Adapt · DDIM</div>

# diffusers 的排程器：同一個網路，換一種走法

```python
from diffusers import DDIMScheduler
sched = DDIMScheduler(num_train_timesteps=1000, beta_start=1e-4, beta_end=0.02,
                      beta_schedule="linear", clip_sample=False)   # 關掉裁切（下一頁）
sched.set_timesteps(50)                       # 只走 50 步
for t in sched.timesteps:                     # 980, 960, …, 0
    eps_hat = model(x, torch.full((n,), int(t)))
    x = sched.step(eps_hat, t, x).prev_sample
```

<div class="grid grid-cols-[1fr_1.5fr] gap-5 mt-2 items-center" style="font-size:16px">
<div class="flex flex-col gap-2">
<div class="node" style="padding:6px 14px"><strong>DDPMScheduler</strong><small>第 19 頁的迴圈：1000 步、每步加回雜訊</small></div>
<div class="node node--primary" style="padding:6px 14px"><strong>DDIMScheduler</strong><small>不加回雜訊、跳著走；<strong>網路不用重訓</strong></small></div>
</div>
<div>
<img class="photo" src="/lab11-run-ddim_steps_250_50_10.png" alt="同一組起點雜訊用 DDIM 250、50、10 步取樣：每一欄都是同一件衣物，10 步略模糊；64 張的秒數 1.66、0.33、0.07" style="width:100%;max-height:105px;object-fit:contain">
<div class="shot-cap">同一組起點雜訊：250／50／10 步畫出同一件（講師 T4）</div>
</div>
</div>

<div class="takeaway mt-2">排程器（scheduler）只管怎麼走回來：網路不變、直接換，但預設值要檢查。</div>

<div class="src">Song et al., DDIM, ICLR 2021 §4.1、§5（S2）；diffusers <code>DDIMScheduler</code>（S6）</div>

<!--
○ 選修（3 分）：scheduler（排程器）。DDIM 論文寫：同一個訓練好的模型，不需要重新訓練（S2 §4.1）。右圖是講師 T4 第二次實跑（D1 的輸出）：每一欄同一個起點雜訊，圖上的三種步數（250、50、10，從五種步數的實跑圖裁出）畫出同一件衣服，10 步略模糊、較淡。學員自己的數字填進最後的 Ship 表。L12 會用 DDIM 縮短檢測時間。clip_sample＝False 的原因在下一頁（講師第一次實跑踩到的坑）。
右圖是 D1 的輸出；學員在下一頁跑 D1。
-->

---

<div class="eyebrow">04 · Adapt · 稽核</div>

# 稽核：程式沒報錯，不代表對

<div class="grid grid-cols-[1.2fr_1fr] gap-5 mt-1">
<div>

<table style="font-size:16px">
<thead><tr><th style="width:36%">稽核問題</th><th>應該是</th></tr></thead>
<tbody>
<tr><td>網路猜的是雜訊嗎？</td><td><code>mse_loss(model(x_t, t), eps)</code></td></tr>
<tr><td>丟進網路的是髒圖嗎？</td><td><code>model(x_t, t)</code>，不是 <code>x0</code></td></tr>
<tr><td>t 是每張圖各自隨機嗎？</td><td><code>randint(0, T, (len(x0),))</code></td></tr>
<tr><td>取樣最後一步加雜訊了嗎？</td><td><code>if t &gt; 0</code>：t＝0 時不加</td></tr>
<tr><td>DDIM 步數越多，圖越好嗎？</td><td>應該差不多；如果越多越糟 → 看排程器的預設值</td></tr>
</tbody>
</table>

</div>
<div>

<img class="photo" src="/lab11-run1-ddim-clip.png" alt="講師第一次實跑的 DDIM 圖：250 步全是雜訊，100 步、50 步是白色方塊，20 步、10 步才是衣服" style="width:100%;max-height:250px;object-fit:contain">
<div class="shot-cap">講師第一次 T4 實跑：250 步全是雜訊、20 步反而清楚 → 預設 <code>clip_sample=True</code> 惹的禍</div>

</div>
</div>

<div class="takeaway mt-2">稽核一定要看圖：程式沒有報錯，是網格「越多步越糟」露出了設定錯誤。</div>

<CellRef id="D1" kind="run">DDIM 走 250／100／50／20／10 步：你的每一欄應該是同一件，不像右圖</CellRef>

<!--
★ 稽核（6 分）：前四列對應最常見的錯誤。第五列是講師自己踩到的坑（research/lab-runs.md）：DDIMScheduler 預設會把每一步估出的乾淨圖 x̂₀ 裁到 −1～1；在雜訊很多的前幾步，x̂₀ 是用「髒圖 ÷ 很小的數」算出來的，小模型猜錯一點就被放大很多，裁掉之後誤差一路累積，步數越多累積越多。改成 clip_sample＝False 後，同一個起點雜訊在 250、100、50、20 步都畫出同一件衣服。一次只改一件事：例如把 EPOCHS 從 20 改成 5，看樣本和兩兩距離怎麼變。
D1 實跑（materials/outputs/D1）：DDPM 1000 步 6.70 秒、DDIM 250／100／50／20／10 步 1.66／0.67／0.33／0.13／0.07 秒；兩兩距離 19.14／19.01／18.68／17.59／16.27。數字填進 Ship 頁的表。
學員跟做：D1 約 1 分（五種步數共約 3 秒，講師 T4）。
-->

---

<div class="eyebrow">05 · Measure · 生成三難</div>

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
| 多樣性 | 沒保證：22.08 | △ 17.42，但 10 類都有 |
| 速度 | ✓ 1 次前向 | ✗ 1000 次 6.7 秒／64 張 |

<table class="fill tight mt-1"><tbody>
<tr><td style="width:34%">你的距離／類別數</td><td class="blank"><FillIn id="tri.div" /></td></tr>
<tr><td>你的 1000 步秒數</td><td class="blank"><FillIn id="tri.sec" /></td></tr>
</tbody></table>

<FillClear group="tri" />

</div>
</div>

<div class="takeaway mt-2">擴散用「慢」換「好訓練、文獻上涵蓋較多模式」；我們的小模型 10 類都有，但距離沒贏。</div>

<div class="muted" style="font-size:16px">這兩列就是學習評量「Diffusion vs GAN」的證據；DDIM 用較少步數換速度。</div>

<div class="src">Xiao et al., 2022：GAN 快但 mode coverage 差、擴散要數千次網路運算（S3）</div>

<!--
★ 三難（3 分）：請學員把自己的數字填進三難表格第二列（C3、C4、C2 印出的數字；最後也會填進 Ship 頁的表）。表裡的 17.42、6.7 秒是講師 T4 實跑。文獻說擴散的 mode coverage 比 GAN 好（S3），我們 8 分鐘的小模型用兩兩距離還看不出來，但 10 類都畫得出來：這個落差要說清楚，不要只背文獻的結論。這張表第四天變成學習評量的備忘錄。
-->

---

<div class="eyebrow">05 · Measure & Risk（風險）</div>

# 風險：生成的圖，是不是背下來的訓練圖？

<div class="grid grid-cols-[1.3fr_1fr] gap-6 mt-2">
<div>

<img class="photo" src="/lab11-run-nearest.png" alt="上排 8 張生成圖，下排是各自在 60,000 張訓練圖裡最像的一張，距離 5.7 到 9.0；形狀相近但細節不同" style="width:100%;max-height:165px;object-fit:contain">
<div class="shot-cap">上：生成圖；下：最像的訓練圖（d＝距離；seed 0，講師 T4）</div>

<table class="mt-1" style="font-size:16px">
<thead><tr><th>最近鄰距離（講師 T4）</th><th>中位數</th><th>最小</th></tr></thead>
<tbody>
<tr><td>16 張生成圖 → 訓練集</td><td>6.55</td><td>4.39</td></tr>
<tr><td>參考：測試圖 → 訓練集</td><td>5.89</td><td>—</td></tr>
</tbody>
</table>

</div>
<div style="font-size:18px">

- **最近鄰檢查**：每張生成圖，找訓練集裡距離最小的一張
- 參考值：沒參加訓練的測試圖，最近鄰距離是多少
- 生成圖的距離明顯更小 → 可能是背下來的
- 型錄、廣告用圖：背下來的圖可能是別人的作品

</div>
</div>

<div class="takeaway mt-2">6.55 比參考值 5.89 還大：這次沒有背下來的跡象。「新」要自己驗證，上架前都要做一次。</div>

<CellRef id="D2" kind="run">16 張生成圖、16 張測試圖，各找 60,000 張訓練圖裡最近的一張＝左圖</CellRef>

<div class="src">L07 第 24 頁（背下訓練資料）；L15 的 LoRA 會再用同一個方法</div>

<!--
★ 風險（4 分）：nearest neighbour（最近鄰）。講師實跑：生成圖的最近鄰距離中位數 6.55，比沒參加訓練的測試圖（5.89）還大 → 沒有背下來的跡象。我們的小模型、Fashion-MNIST 背下來的機會不大，但大模型會（L07 已提過）。左上角「generated」和第一個 d 標籤重疊：這張是第二次實跑的舊畫圖程式畫的；筆記本之後改成把標籤寫在左邊，學員看到的圖版面會不一樣，數字不變。著作權的細節 D6 再談；今天只要會做檢查。左表的數字是 D2 印出的（materials/outputs/D2）。
學員跟做：D2 約 1 分。
-->

---

<div class="eyebrow">06 · Ship</div>

# Ship：交給行銷部的對照表

<table class="mt-2" style="font-size:17px">
<thead><tr><th style="width:30%">做法</th><th>兩兩距離（真圖 22.90）</th><th>64 張的秒數（T4）</th><th>網路跑幾次</th></tr></thead>
<tbody>
<tr><td>L09 DCGAN（20 epochs）</td><td>22.08</td><td>沒有量（一次前向）</td><td>1</td></tr>
<tr><td>DDPM 1000 步</td><td>17.42（10 類都有）</td><td>6.70</td><td>1000</td></tr>
<tr><td>DDIM 50 步</td><td>18.68</td><td>0.33</td><td>50</td></tr>
<tr><td>DDIM 10 步</td><td>16.27（略模糊）</td><td>0.07</td><td>10</td></tr>
</tbody>
</table>

<div class="muted mt-1" style="font-size:16px">講師 T4 實跑。距離比 DCGAN 低，不是因為只會畫一種（10 類都有），主要可能是樣本比較細、比較暗（衣物佔畫面 22.5%，真圖 42.7%；講師第一次實跑的診斷），類別不均（Pullover、Ankle boot 各 1 張）也有影響。兩兩距離只量「彼此差多少」，所以一定要配網格和類別數一起看。</div>

<table class="fill tight mt-2"><tbody>
<tr><td style="width:24%">你的建議（附理由）</td><td class="blank"><FillIn id="ship.rec" hint="例：型錄縮圖改用……：多樣性……，每 64 張……秒，DDIM ……步時圖……" /></td></tr>
</tbody></table>

<FillClear group="ship" />

<CellRef id="D3" kind="run">存成 <code>results.json</code>、打包 <code>lab11_outputs.zip</code>（表上的數字都在裡面）</CellRef>

<!--
★ Ship（4 分）：DCGAN 的數字來自 L09 的講師 T4 實跑（lab09），其餘是 lab11 第二次 T4 實跑（research/lab-runs.md）。誠實面對：KPI「多樣性高於 DCGAN」用兩兩距離看沒有達成；類別數說 10 類都有但比例不均。這張表要原樣交給行銷部，再由他們決定（L16 的備忘錄會再用）。提醒：兩兩距離太大也可能是壞事（樣本是雜訊）。
D3 的 files.download 在 Edge 可能存成沒有名字的 .tmp（講師實跑遇過）：改用 Colab 左側的檔案瀏覽器下載 lab11_outputs.zip。
學員跟做：D3 幾秒。
-->

---

<div class="eyebrow">總整理</div>

# 今天學到的概念鏈

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-4">
  <span class="chip">往前加噪（固定公式）</span><span class="arrow">→</span>
  <span class="chip">一行跳到第 t 步</span><span class="arrow">→</span>
  <span class="chip">網路猜雜訊（MSE）</span><span class="arrow">→</span>
  <span class="chip">U-Net ＋ 時間嵌入</span><span class="arrow">→</span>
  <span class="chip">1000 步取樣</span><span class="arrow">→</span>
  <span class="chip">DDIM 少走幾步</span>
</div>

<div class="takeaway mt-6">擴散模型＝學會「猜雜訊」的 U-Net，加上一個一步一步扣掉雜訊的迴圈。</div>

<div class="muted mt-3" style="font-size:17px">和學習評量的關係：「解釋 Diffusion vs GAN」用今天和 L09 的三難表格；L13 會在這個迴圈裡加上「條件」（要畫哪一類）。</div>

<!--
★ 總整理（2 分）：請學員用一句話回答「擴散模型的網路在猜什麼？」（雜訊）。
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
  :options="['原圖的比例越大', '兩者不變', '雜訊的比例越大', '圖越來越清楚']"
  :why="['相反：ᾱ_t 隨 t 變小，原圖的比例越來越小。', 'ᾱ_t 隨 t 改變，兩個比例都會跟著變。', '', '前向過程是加噪，t 越大圖越髒。']"
  explain="ᾱ_t 從接近 1 降到接近 0：t 越大，√(1−ᾱ_t) 越大，到最後幾乎全是雜訊。">
x<sub>t</sub> ＝ √ᾱ<sub>t</sub>·x₀ ＋ √(1−ᾱ<sub>t</sub>)·ε 中，t 越大？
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
  explain="同一個網路要處理 t＝1 到 t＝T 的圖；告訴它 t，它才知道該去掉多少雜訊。">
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
全部答案與理由：1 B（A 是第 14 頁的常見誤解）、2 C、3 A、4 B（A、D 是 GAN 的問題）。
-->

---

<div class="eyebrow">附錄 · 備用</div>

# 另外兩種看法：分數匹配、ELBO（只認名字）

<div style="font-size:19px" class="mt-4">

- **分數匹配**（score matching）：猜雜訊的方向，等於猜「往資料比較多的方向走」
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
