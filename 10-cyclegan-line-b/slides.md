---
theme: default
title: 沒有成對影像的 B 線
info: |
  生成式AI原理 · L10
  B 線換了相機，A 線的瑕疵模型一直誤報；沒有成對影像，用 CycleGAN 把 B 線影像轉成 A 線風格，再量過殺與瑕疵是否被抹掉。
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
exportFilename: 10-cyclegan-line-b
layout: center
class: cover
---

<div class="eyebrow">生成式AI原理 · L10</div>

# 沒有成對影像的 B 線

<p class="subtitle">CycleGAN：兩個偽造者互相檢查，把 B 線的照片「翻譯」成 A 線的樣子</p>

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-8">
  <span class="chip">換相機就誤報</span><span class="arrow">→</span>
  <span class="chip">沒有成對影像</span><span class="arrow">→</span>
  <span class="chip">兩個 G、兩個 D</span><span class="arrow">→</span>
  <span class="chip">循環一致</span><span class="arrow">→</span>
  <span class="chip">過殺降了嗎？</span><span class="arrow">→</span>
  <span class="chip">瑕疵還在嗎？</span>
</div>

<!--
★ 開場（2 分）：昨天（L09）的 GAN 是「從隨機數字畫一張圖」。今天的 GAN 是「把一張圖翻成另一種風格」，而且沒有成對的例子可以學。
-->

---

<div class="eyebrow">00 · Frame（定義問題）</div>

# 品保部 B 線：換了相機，A 線模型一直誤報

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L10】部門：製造品保部（B 線）<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>B 線換了相機，L05 在 A 線訓練的瑕疵模型，在 B 線一直誤報</dd>
    <dt>現況痛點</dt><dd>B 線過殺率高，好板子被打下來重檢；沒有「同一片板子在兩條線各拍一張」的成對影像</dd>
    <dt>成功指標（KPI）</dt><dd>轉換後，A 線模型在 B 線的過殺下降；真實瑕疵沒有被抹掉（漏檢不變差）</dd>
    <dt>可用資料</dt><dd>VisA PCB1（A 線）；用程式做出的 B 線相機差異（偏暖、偏亮、對比強、雜訊多）</dd>
    <dt>限制與法規</dt><dd>Colab T4；64 × 64 小圖、短時間訓練</dd>
    <dt>為何現有工具不夠</dt><dd>pix2pix 需要成對影像；B 線重新收集、重新訓練太慢</dd>
  </dl>
</div>

<!--
★ 需求單（3 分）：過殺（over-kill）：好的被判成壞的；漏檢：壞的沒被抓到（L05 學過）。今天兩個都要看：只降過殺、卻讓瑕疵消失，是更糟的結果。
B 線是我們用程式做出來的（合成），課堂上才知道「正確答案」；真實產線要先拍照比對。
-->

---

<div class="eyebrow">學習目標</div>

# 今天結束時，你能夠……

1. **分辨**成對（paired）和不成對（unpaired）的影像轉換，說出各需要什麼資料
2. **畫出** CycleGAN：兩個生成器、兩個鑑別器
3. **讀懂**循環一致損失和 identity 損失各防止什麼錯誤
4. **說明** PatchGAN 的鑑別器為什麼輸出「一張分數圖」
5. **驗收**轉換：過殺有沒有下降、瑕疵有沒有被抹掉，並和更簡單的方法比較

<!--
★ 目標（1 分）。不教：CycleGAN 的完整原始架構（我們用縮小版）、pix2pix 實作、domain adaptation 的理論（△ 點名）。
-->

---

<div class="eyebrow">00 · Frame · Lab L3-2 · 跟著做</div>

# 跟著投影片，一格一格做

<div class="grid grid-cols-2 gap-6">
<div>

**開始前**
1. Open in Colab：`lab10-cyclegan.ipynb`
2. 執行階段類型 → **T4 GPU**
3. 找格子左上角的 `# ▶ 代號`

</div>
<div>

**今天要回答**
1. A 線模型在 B 線過殺多少？
2. 轉換後，過殺降了嗎？
3. 有沒有瑕疵被抹掉？

</div>
</div>

<div class="muted mt-1" style="font-size:16px">「寫」的格只有 A5、B2：複製提示框給 AI agent，寫完逐行讀懂；卡住開 <code>-solution.ipynb</code>。</div>

<CellRef id="S1" kind="run">環境：確認印出 <code>GPU: Tesla T4</code></CellRef>
<CellRef id="A1" kind="run">下載 VisA（約 1.9 GB），只解壓 <code>pcb1</code>，切成 A 線、B 線、驗證、測試：跑下去就翻頁</CellRef>

<div class="expect">實跑（Colab T4，materials/outputs/S1、A1）：<code>GPU: Tesla T4 | 可用 VRAM 14.5 / 15.6 GB</code>；A_train 400、B_train 400、A_val 100、test_ok 104、anomaly 100</div>

<!--
★ 開始（3 分）：先確認每位學員都看到 T4，再講兩個「寫」的格（A5、B2）。跟著做的規則：一頁一格，做完再翻頁。A1 要下載約 1.9 GB，跑下去就翻頁，下一頁講 Specify 時讓它在背景下載。
備案：L05 已下載過 VisA 的，把 A1 的 DATA_DIR 改成雲端硬碟的資料夾。沒有 GPU → S1 的 EPOCHS_AE＝2、EPOCHS_GAN＝1。
學員跟做：S1 約 2 分；A1 下載時間待 T4 實測（和下一頁重疊）。
-->

---

<div class="eyebrow">00 · Frame · Lab L3-2 · Specify</div>

# Specify：做到什麼才算數

<div style="font-size:18px" class="mt-2">

<strong>【目標】</strong>把 B 線影像轉成 A 線風格，讓 A 線模型在 B 線的過殺下降，且瑕疵不被抹掉<br>
<strong>【限制】</strong>A 線和 B 線用不同的板子（不成對）；不良品不能拿來訓練；Colab T4<br>
<span class="muted" style="font-size:16px">為什麼：真實情況就是沒有成對影像；拿不良品訓練，等於偷看考題</span><br>
<strong>【驗收】</strong>① B 線直接檢測的過殺 ≥ A 線的 3 倍（確認問題存在）　② 轉換後過殺 ≤ 10%　③ 轉換後 AUROC ≥ A 線 − 0.03　④ 瑕疵比值 &lt; 1.5 的不良品，不多於「B 線直接」的張數

</div>

<CellRef id="A2" kind="run">A1 跑完再跑：讀成 64 × 64 的張量和瑕疵遮罩</CellRef>

<div class="expect">實跑（Colab T4，materials/outputs/A2）：<code>讀取完成 17s | 一張圖 (3, 64, 64) | 瑕疵平均佔 0.9% 的像素</code></div>

<!--
★ Specify（3 分）：驗收第 ③④ 點是今天的重點：只看第 ② 點，會選到一個「把所有東西都修成良品」的 G。數字是課前定的門檻，不是預測結果。先記住需求單的 KPI 還有一句「漏檢不變差」：稽核頁會回來對照。
學員跟做：A2 約 1 分（T4 讀取 17 秒）。
-->

---

<div class="eyebrow">00 · Frame</div>

# 同一種板子，換一台相機，像素就不一樣了

<div class="grid grid-cols-[1.35fr_1fr] gap-6 mt-2">
<div>

<img class="photo" src="/line-a-vs-b.png" alt="上排：六張 A 線的 PCB1 板子；下排：同樣六張經過 B 線相機效果，偏暖、偏亮、雜訊多" style="width:100%">
<div class="shot-cap">上：A 線（VisA PCB1）；下：同樣的板子，B 線相機（程式產生）</div>

</div>
<div style="font-size:18px">

- 人眼：一樣是好板子
- L05 的 AE：只看過 A 線 → 顏色、亮度、對比、雜訊都「不正常」→ **誤報**
- 這叫**分布偏移**（domain shift）：訓練和使用時的資料長得不一樣

</div>
</div>

<CellRef id="A3" kind="run">用 <code>to_line_b</code> 做出 B 線（偏暖、偏亮、對比、雜訊），畫出左邊這張對照圖</CellRef>

<div class="takeaway mt-2">模型沒有壞，是資料換了：A 線學到的「正常」，在 B 線不再成立。</div>

<div class="src">影像：VisA PCB1（Zou et al., 2022，CC BY 4.0，S1），64 × 64；左圖是 A3 的輸出（Colab T4，materials/outputs/A3）；B 線是固定公式，不是模型輸出</div>

<!--
★ Frame（4 分）：domain（領域、資料來源）。請學員先猜：B 線的過殺會是多少？第 8 頁 A5 會量出來。
B 線的四個差異：紅 ×1.12、藍 ×0.80（偏暖）；gamma 0.8（偏亮）；對比 ×1.2；雜訊（標準差 0.04）。為什麼不用模糊：模糊會讓 AE 重建「更容易」，反而不會誤報（講師本機試跑發現）。
學員跟做：A3 約 1 分。
-->

---

<div class="eyebrow">00 · Frame · 先量出問題</div>

# 三把尺：過殺、漏檢、AUROC

<table class="mt-2" style="font-size:18px">
<thead><tr><th style="width:18%">尺</th><th>怎麼算</th><th style="width:32%">看什麼</th></tr></thead>
<tbody>
<tr><td>門檻 <code>THR</code></td><td>A 線<strong>驗證良品</strong>分數的第 95 百分位</td><td>A 線上每 100 片好板子約 5 片誤報</td></tr>
<tr><td><strong>過殺</strong></td><td>好板子分數 &gt; THR 的比例</td><td>好的被判成壞的</td></tr>
<tr><td><strong>漏檢</strong></td><td>不良品分數 ≤ THR 的比例</td><td>壞的沒被抓到</td></tr>
<tr><td><strong>AUROC</strong></td><td>不看門檻：良品和不良品的分數分得多開</td><td>1＝完全分開、0.5＝亂猜</td></tr>
</tbody>
</table>

<CellRef id="A4" kind="run">訓練 A 線的 AE（L05 的做法，20 epochs），定出門檻 <code>THR</code></CellRef>

<div class="expect">實跑（Colab T4，materials/outputs/A4）：<code>AE 訓練完成：20 epochs，2s</code>；<code>門檻（A 線驗證良品第 95 百分位）＝ 0.01687</code></div>

<div class="takeaway mt-2">過殺和漏檢跟著門檻走，AUROC 不看門檻：三把尺要一起看。</div>

<!--
★ 三把尺（3 分）：L05 學過，快速複習。AE 只用 A 線良品訓練（加上旋轉 180°）。門檻在 A 線驗證良品上定，不是測試集。
學員跟做：A4 約 1 分（T4 訓練 2 秒）。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">00 · Frame · 先量出問題</div>

# 先量問題：A 線模型在 B 線過殺多少？

```python
over = (s_ok > THR).float().mean().item()     # 過殺：好板子被判壞
miss = (s_bad <= THR).float().mean().item()   # 漏檢：壞板子沒被抓到
auroc = roc_auc_score([0] * len(s_ok) + [1] * len(s_bad),   # 良品 0、不良品 1
                      torch.cat([s_ok, s_bad]).numpy())
```

<CellRef id="A5" kind="todo" prompt>在 A5 格的 TODO 寫兩行：miss ＝ 不良品分數 s_bad ≤ THR 的比例；auroc 用 roc_auc_score，良品標 0、不良品標 1，分數用 torch.cat 接起來。只改 A5 的 TODO，用中文註解為什麼 miss 用 ≤。</CellRef>

<div class="expect">實跑（Colab T4，materials/outputs/A5）：A 線 <code>過殺 1.9% | 漏檢 88.0% | AUROC 0.863</code>；B 線直接 <code>過殺 100.0% | 漏檢 0.0% | AUROC 0.848</code></div>

<div class="takeaway mt-2">B 線每一片好板子都被打下來；AUROC 卻幾乎沒變：排序還在，是分數整體被墊高了。</div>

<!--
★ 量問題（5 分）：先讓學員對照自己剛才的猜測。B 線過殺 100%（驗收 ① 成立：問題確實存在）；B 線漏檢 0% 不是好，是全部打下來。AUROC 0.863 → 0.848：分數的排序還在，是整體被墊高，超過了 A 線的門檻。
A 線漏檢 88% 很高：64 × 64 下瑕疵平均只佔 0.9% 的像素（A2），門檻又設在良品第 95 百分位。今天看的是 B 線相對 A 線的變化，不是把 AE 調到最好。
miss 用 ≤：和過殺的 > 互補，剛好等於門檻的分數算「判成良品」。最常見錯誤：auroc 的標籤順序和分數順序不一致。
學員跟做：A5 寫約 3 分。
-->

---

<div class="eyebrow">00 · Frame · 領域轉換</div>

# 領域轉換（domain transfer）：把 A 領域的畫面變成 B 領域

<img class="photo" src="/domain-transfer.gif" alt="動畫：左邊一匹棕色的馬在草地上，右邊同一個場景裡的馬逐漸變成斑馬，背景草地和柵欄不變" style="max-height:250px;object-fit:contain;margin:0 auto">
<div class="shot-cap">CycleGAN 的經典動畫：馬 → 斑馬。只換「領域的風格」，場景、姿勢、背景都留著</div>

<div class="grid grid-cols-2 gap-6 mt-2" style="font-size:16px">
<div class="node"><strong>馬 → 斑馬</strong><small>換的是「毛皮的樣子」；位置、姿勢、草地不動</small></div>
<div class="node node--primary"><strong>B 線 → A 線（今天的問題）</strong><small>換的是「相機的樣子」（顏色、亮度、雜訊）；板子、元件、瑕疵都不能動</small></div>
</div>

<div class="takeaway mt-2">今天要學的就是這種「只換風格、內容留著」的轉換，而且我們手上沒有成對的照片。</div>

<div class="src">動畫：CycleGAN 示意（Zhu et al., 2017，S3；轉載，僅供課堂教學引用）</div>

<!--
★ 領域轉換（3 分）：domain（領域）＝一群風格相近的照片。請學員先看動畫，說出「什麼變了、什麼沒變」。再對應到今天：B 線照片轉成 A 線風格，變的是相機味道，不變的是板子上的東西。注意最後一句：不變的內容裡包含瑕疵，這是第 3 部分 Measure 要驗收的重點。
-->

---

<div class="eyebrow">00 · Frame · 為什麼不能直接學</div>

# 成對 vs 不成對：我們只有後者

<div class="grid grid-cols-2 gap-6 mt-2" style="font-size:18px">
<div class="node"><strong>成對（pix2pix）</strong><small>每一張 B 都有「同一個東西」的 A 當標準答案 → 可以直接算「G(B) 和標準答案 A 差多少」。但同一片板子要在兩條線各拍一次：產線上幾乎做不到</small></div>
<div class="node node--primary"><strong>不成對（CycleGAN）</strong><small>只有「一堆 A」和「一堆 B」，彼此不對應。沒有標準答案，只能要求：轉出來「像 A」，而且「轉得回去」</small></div>
</div>

<div class="grid grid-cols-2 gap-6 mt-3">
<div><img class="photo" src="/horse.jpg" alt="一匹灰色的馬在草地上低頭吃草" style="height:170px;width:100%;object-fit:cover"><div class="shot-cap">一堆「馬」的照片……</div></div>
<div><img class="photo" src="/zebras.jpg" alt="幾隻斑馬在稀樹草原上吃草" style="height:170px;width:100%;object-fit:cover"><div class="shot-cap">……和一堆「斑馬」的照片：沒有同一隻動物的兩種版本</div></div>
</div>

<div class="takeaway mt-2">CycleGAN 論文最有名的例子就是「馬 ↔ 斑馬」：沒有成對照片，也學得會換風格。</div>

<div class="src">Isola et al., pix2pix, 2017（S2）；Zhu et al., CycleGAN, 2017（S3）；照片：Chad Madden（CC0）、Agness Abubakar Saidi（CC0），Wikimedia Commons（S7、S8）</div>

<!--
★ 成對 vs 不成對（5 分）：問學員：「如果有成對影像，今天最簡單的做法是什麼？」→ 直接訓練一個 B → A 的 U-Net（L06），用 L1 比答案。沒有成對，才需要 CycleGAN。
-->

---

<div class="eyebrow">01 · Try（先看結果）</div>

# 講師跑好的 CycleGAN：B 線照片轉成 A 線風格

<div style="width:732px;margin:0 auto"><img class="photo" src="/lab10-epochs-strip.png" alt="兩列各 6 張：B 線輸入、epoch 1、5、10、20 的 G(B)、A 線同一片板子的照片；顏色從偏黃逐步變成和 A 線一樣的灰底藍板" style="width:100%"><div class="grid grid-cols-6 gap-1 shot-cap" style="text-align:center;font-size:14px"><div>B 線輸入</div><div>epoch 1</div><div>epoch 5</div><div>epoch 10</div><div>epoch 20</div><div>A 線照片（G 沒看過）</div></div><div class="shot-cap" style="text-align:center">上下兩列是兩片不同的板子（lab10，T4 實跑）</div></div>

<div class="takeaway mt-3">先猜：轉完的顏色會像 A 線嗎？板子上的元件、文字會不會被改掉？</div>

<!--
★ 示範（5 分）：用 lab10 解答筆記本跑好的圖。最下面一排是「同一片板子的 A 線照片」：G 訓練時從來沒看過這種配對，我們拿它當答案對照。
-->

---

<div class="eyebrow">02 · Open（打開黑盒子）· 今天的主角圖</div>

# CycleGAN：兩個偽造者、兩個鑑定師

<div class="grid items-center mt-3" style="font-size:17px;grid-template-columns:16% 5% 26% 5% 16% 5% 26%;row-gap:6px">
  <div class="node">B 線照片<small>b</small></div><span class="arrow text-center">→</span>
  <div class="node node--warm"><strong>G：B → A</strong><small>轉成 A 線風格</small></div><span class="arrow text-center">→</span>
  <div class="node">G(b)</div><span class="arrow text-center">→</span>
  <div class="node node--primary"><strong>D_A</strong><small>是真的 A 線照片嗎？</small></div>
  <div class="node">A 線照片<small>a</small></div><span class="arrow text-center">→</span>
  <div class="node node--warm"><strong>F：A → B</strong><small>轉成 B 線風格</small></div><span class="arrow text-center">→</span>
  <div class="node">F(a)</div><span class="arrow text-center">→</span>
  <div class="node node--primary"><strong>D_B</strong><small>是真的 B 線照片嗎？</small></div>
</div>
<div class="muted mt-1" style="font-size:16px;text-align:right">D_A 也看真的 A 線照片 a、D_B 也看真的 B 線照片 b，才學得會分真假（和 L09 一樣）</div>

<div class="grid grid-cols-2 gap-6 mt-4" style="font-size:18px">
<div class="node"><strong>和昨天一樣</strong><small>每一對 G 和 D 就是 L09 的 GAN：G 想騙過 D，D 想分出真假</small></div>
<div class="node node--warm"><strong>今天新的</strong><small>G 的輸入不是隨機數字，而是一張照片；而且有兩對，互相當對方的「檢查員」（下一頁）</small></div>
</div>

<div class="takeaway mt-3">真正上線只用 G（B → A）；F、D_A、D_B 都是訓練時的幫手。</div>

<div class="src">Zhu et al., CycleGAN, ICCV 2017（S3）</div>

<!--
★ 主角圖（5 分）：請學員指出：哪兩個方塊是 L09 的 G？哪兩個是 D？只有箭頭的方向和輸入換了。
-->

---

<div class="eyebrow">02 · Open · 四個願望，四項損失</div>

# 我們要四件事，所以有四項損失

<div class="grid grid-cols-[1.1fr_1fr] gap-5 mt-1 items-start">
<div>
<img class="photo" src="/cyclegan-losses.png" alt="CycleGAN 示意圖：斑馬照片經 G_AB 變成假的馬，再經 G_BA 還原成重建的斑馬；假馬和真馬交給 D_B 判斷真假；原圖和重建圖之間拉一條 L2 損失" style="width:100%;max-height:235px;object-fit:contain">
<div class="shot-cap">圖中「A、B」是領域，本課的 G 是 B→A、F 是 A→B；L2 在本課用 L1</div>
</div>
<div style="font-size:15px;line-height:1.45">

1. **G 把 B 轉成 A**：轉出的 G(b) 要像真的 A
2. **F 把 A 轉成 B**：轉出的 F(a) 要像真的 B
3. **去程再回程**：b → G → F → b̂，要和 b 一樣
4. **回程再去程**：a → F → G → â，要和 a 一樣
5. 假圖要**騙過鑑定師**：G(b) 騙 D_A、F(a) 騙 D_B

</div>
</div>

<div class="grid grid-cols-4 gap-3 mt-2" style="font-size:14px">
<div class="node node--primary"><strong>D_A 損失</strong><small>願望 1、5</small></div>
<div class="node node--primary"><strong>D_B 損失</strong><small>願望 2、5</small></div>
<div class="node node--warm"><strong>b − b̂</strong><small>願望 3：去程循環</small></div>
<div class="node node--warm"><strong>a − â</strong><small>願望 4：回程循環</small></div>
</div>

<div class="takeaway mt-2">3、4 兩項「轉得回來」守住內容；瑕疵有沒有被抹掉，「Measure」那頁會直接量。</div>

<div class="src">圖：CycleGAN 示意（轉載；Zhu et al., 2017，S3；僅供教學引用）</div>

<!--
★ 四個願望（5 分）：先唸願望，再對圖：願望 1、2 是「要像」；3、4 是「要轉得回來」；5 是「騙過鑑定師」。四項損失的來源：兩個鑑別器各一項、兩個方向的循環各一項（identity 之後再補）。
圖上是斑馬 → 馬 → 斑馬：只畫了一個方向，另一個方向對稱。圖上寫 L2，本課和原論文一樣用 L1，下一頁會說明。
連結到 Measure：循環一致「逼」內容留下，但不保證；所以最後要直接量瑕疵存活。
-->

---

<div class="eyebrow">02 · Open · 循環一致</div>

# 只騙過 D 不夠：轉過去，還要轉得回來

<div class="grid grid-cols-2 gap-6 mt-2" style="font-size:18px">
<div class="node node--warm"><strong>只有對抗損失會怎樣？</strong><small>G 只要畫出「任何一張像 A 線的板子」就能騙過 D_A，不一定是輸入的那一片——元件位置、文字都可能換掉</small></div>
<div class="node node--primary"><strong>循環一致（cycle consistency）</strong><small>b → G → F 要回到 b；a → F → G 要回到 a。轉的時候丟掉的資訊，轉回來就補不回去 → 被罰</small></div>
</div>

<div class="flex items-center justify-center gap-2 mt-4" style="font-size:17px">
  <div class="node" style="width:15%">b</div><span class="arrow">→</span>
  <div class="node node--warm" style="width:12%"><strong>G</strong></div><span class="arrow">→</span>
  <div class="node" style="width:15%">G(b)<small>A 風格</small></div><span class="arrow">→</span>
  <div class="node node--warm" style="width:12%"><strong>F</strong></div><span class="arrow">→</span>
  <div class="node" style="width:18%">F(G(b))<small>要 ≈ b</small></div>
</div>

```python
loss_cyc = l1(Fb(G(b)), b) + l1(G(Fb(a)), a)     # 轉過去再轉回來，要和原圖一樣（L1）
```

<div class="muted mt-1" style="font-size:16px">L1：每個像素差的絕對值，再平均（MSE 是差的平方再平均；L1 對少數大誤差比較不敏感）。程式裡 F 寫成 <code>Fb</code>，避免和 torch 的 F 撞名。</div>

<div class="takeaway mt-2">循環一致逼 G 盡量保留內容，但不保證內容不變：第 22 頁要直接量瑕疵還在不在。</div>

<!--
★ 循環一致（6 分）：L1 讀作「每個像素差的絕對值，再平均」。程式裡 F 叫 Fb（避免和 torch.nn.functional 的 F 撞名）。
權重 λ_cyc ＝ 10：循環一致比對抗損失重要得多（論文與官方實作的預設，S3／S4，待逐字核對）。
-->

---

<div class="eyebrow">02 · Open · identity</div>

# identity（恆等）損失：已經是 A 線的照片，就別動它

<div class="grid grid-cols-[1.1fr_1fr] gap-6 mt-3">
<div style="font-size:18px">

- 把 **A 線照片**交給 G（B → A）：應該原封不動；B 線照片交給 F，也應該不變
- 沒有這一項：G 可能順手把顏色也「轉」掉（例如整張偏綠），循環一致照樣成立，因為 F 會轉回來
- 權重比循環一致小：lab 用 λ_id ＝ 5

</div>
<div>

```python
loss_id = l1(G(a), a) + l1(Fb(b), b)
```

<div class="node mt-3" style="font-size:17px"><strong>生成器的總損失</strong><small>對抗 ＋ 10 × 循環一致 ＋ 5 × identity</small></div>

</div>
</div>

<div class="takeaway mt-3">對抗管「像不像 A」、循環管「內容有沒有保留」、identity 管「不該改的別改」。</div>

<div class="src">Zhu et al., 2017（identity 損失用於保留顏色，S3，待逐字核對）；λ 沿用官方實作預設（S4，待確認）</div>

<!--
★ identity（4 分）：identity（恆等）讀作「輸入什麼就輸出什麼」。這是三項損失的總整理頁，下一頁練習會用到。
-->

---

<div class="eyebrow">02 · Open · PatchGAN</div>

# PatchGAN（分塊鑑別器）：鑑定師一塊一塊看

<div class="grid grid-cols-[1fr_1fr] gap-6 mt-2 items-center">
<div>

<svg viewBox="0 0 300 230" style="width:100%;max-height:250px" aria-label="左邊 64 乘 64 的輸入影像上畫出一個約 46 乘 46 的虛線框；右邊 7 乘 7 的分數圖，其中一格被標出，箭頭表示這一格只看那個框">
  <rect x="10" y="20" width="160" height="160" fill="var(--soft-blue)" stroke="var(--primary)" stroke-width="2"/>
  <text x="10" y="200" style="font-size:14px" fill="var(--muted-text)">輸入 64 × 64</text>
  <rect x="22" y="30" width="115" height="115" fill="var(--warm-accent)" fill-opacity="0.15" stroke="var(--warm-accent)" stroke-width="2" stroke-dasharray="6 4"/>
  <text x="26" y="160" style="font-size:13px" fill="var(--warm-accent)">這一格看約 46 × 46</text>
  <g transform="translate(205,55)">
    <rect x="0" y="0" width="84" height="84" fill="#fff" stroke="var(--primary)" stroke-width="1.5"/>
    <g stroke="var(--primary)" stroke-width="0.6" opacity="0.7">
      <line x1="12" y1="0" x2="12" y2="84"/><line x1="24" y1="0" x2="24" y2="84"/><line x1="36" y1="0" x2="36" y2="84"/><line x1="48" y1="0" x2="48" y2="84"/><line x1="60" y1="0" x2="60" y2="84"/><line x1="72" y1="0" x2="72" y2="84"/>
      <line x1="0" y1="12" x2="84" y2="12"/><line x1="0" y1="24" x2="84" y2="24"/><line x1="0" y1="36" x2="84" y2="36"/><line x1="0" y1="48" x2="84" y2="48"/><line x1="0" y1="60" x2="84" y2="60"/><line x1="0" y1="72" x2="84" y2="72"/>
    </g>
    <rect x="12" y="12" width="12" height="12" fill="var(--warm-accent)"/>
    <text x="-2" y="102" style="font-size:14px" fill="var(--muted-text)">分數圖 7 × 7</text>
  </g>
  <path d="M137,60 L215,72" stroke="var(--warm-accent)" stroke-width="2" fill="none"/>
</svg>

</div>
<div style="font-size:18px">

- L09 的 D：整張圖 → **1 個**分數
- PatchGAN：整張圖 → **7 × 7 個**分數，每一格只看輸入的一塊（約 46 × 46，彼此重疊）
- 高寬：64 → 32 → 16 → 8（三次 stride 2）→ 7（最後一層 kernel 4、stride 1）
- 好處：專心看**紋理和顏色**（風格），參數少，不同大小的圖都能用

```python
D_A(x).shape   # [B, 1, 7, 7]
```

</div>
</div>

<div class="takeaway mt-3">換風格只需要「每一小塊都像 A 線」，不需要判斷整張圖的構圖。</div>

<div class="src">Isola et al., pix2pix, 2017 §3.2（PatchGAN，S2）</div>

<!--
★ PatchGAN（5 分）：patch（小塊）。每一格看到的範圍（感受野）從最後一層往回算：4 → 10 → 22 → 46。原論文多一層，每格看 70 × 70。損失就是把 7 × 7 格都和 1（或 0）比 MSE。
-->

---

<div class="eyebrow">02 · Open · 練習</div>

# 練習：哪一項損失擋住哪一種錯？

<div class="muted" style="font-size:17px">不用 AI。每一列填「對抗」、「循環一致」或「identity」，再寫一句理由。第一列已填好。</div>

<table class="fill tight vlines mt-1">
<thead><tr><th style="width:44%">訓練出來的 G 出了這個問題</th><th style="width:18%">哪一項損失</th><th>理由</th></tr></thead>
<tbody>
<tr><td>G(b) 一看就是 B 線的顏色，沒轉過去</td><td>對抗</td><td>D_A 一眼看出不是 A 線</td></tr>
<tr><td>G(b) 很像 A 線，但元件位置和輸入不一樣</td><td class="blank"><FillIn id="loss.a" /></td><td class="blank"><FillIn id="loss.a-why" hint="例：轉回來的時候……" /></td></tr>
<tr><td>A 線照片交給 G，整張被調成偏藍</td><td class="blank"><FillIn id="loss.b" /></td><td class="blank"><FillIn id="loss.b-why" /></td></tr>
<tr><td>同一個 PatchGAN，輸入改成 128 × 128，輸出 shape 是？</td><td class="blank" colspan="2"><FillIn id="loss.shape" /></td></tr>
</tbody>
</table>

<FillClear group="loss" />

<CellRef id="B1" kind="run">填完再跑：建立 G、F、D_A、D_B，印出輸出 shape；再把 <code>t</code> 改成 128 × 128 驗證最後一列</CellRef>

<div class="expect">實跑（Colab T4，materials/outputs/B1）：<code>G 輸出 (4, 3, 64, 64) | D 輸出 (4, 1, 7, 7)</code>；G 參數 1,374,723、D 參數 662,977</div>

<!--
★ 無 AI 檢核點（5 分）：個人作業，不收回。最後一列：照第 16 頁 64 → 32 → 16 → 8 → 7 的算法做一次；填完再跑 B1，把 t 改成 128 × 128 驗證。
學員跟做：B1 約 1 分。
-->

---
hostOnly: true
---

<div class="eyebrow">02 · Open · 練習解答</div>

# 練習解答：三項損失各管一件事

<table class="vlines" style="font-size:18px">
<thead><tr><th style="width:44%">問題</th><th style="width:18%">損失</th><th>理由</th></tr></thead>
<tbody>
<tr><td>元件位置和輸入不一樣</td><td>循環一致</td><td>F 轉回來就不會是原本的 b，L1 很大</td></tr>
<tr><td>A 線照片被調成偏藍</td><td>identity</td><td>G(a) 應該等於 a</td></tr>
<tr><td>128 × 128 輸入</td><td colspan="2">&#91;B, 1, 15, 15&#93;：128 → 64 → 32 → 16（三次減半），最後一層 16 → 15；共 225 格</td></tr>
</tbody>
</table>

<div class="takeaway mt-4">三項損失缺一不可：少了哪一項，就會出現那一列的錯。</div>

<!--
★ 解答（2 分）：補充：循環一致不能保證「完全不改內容」——G 可以把資訊藏在人眼看不到的細微雜訊裡，F 再讀出來（Chu et al. 2017 的觀察，S9）。所以等一下還要直接檢查瑕疵。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">02 · Open · 訓練迴圈</div>

# 訓練一步：先更新兩個 G，再更新兩個 D

```python
fake_a, fake_b = G(b), Fb(a)
pa, pb = D_A(fake_a), D_B(fake_b)
loss_gan = mse(pa, torch.ones_like(pa)) + mse(pb, torch.ones_like(pb))  # 騙過兩個 D
loss_cyc = l1(Fb(fake_a), b) + l1(G(fake_b), a)    # 轉過去再轉回來
loss_id = l1(G(a), a) + l1(Fb(b), b)               # 已經是目標風格就別動
loss_g = loss_gan + LAMBDA_CYC * loss_cyc + LAMBDA_ID * loss_id   # 10、5
opt_g.zero_grad(); loss_g.backward(); opt_g.step()
# D 那一步：真的標 1、假的 detach 後標 0（和 L09 一樣）
```

<CellRef id="B2" kind="todo" prompt>在 B2 格的 TODO 寫兩行：loss_cyc ＝ l1(Fb(fake_a), b) ＋ l1(G(fake_b), a)；loss_id ＝ l1(G(a), a) ＋ l1(Fb(b), b)。只改 B2 的 TODO，不要改模型大小、λ 和 EPOCHS_GAN；用中文註解每一項防止什麼錯。</CellRef>

<div class="node node--warm mt-2" style="font-size:15px"><strong>常見錯誤</strong><small>循環一致寫成 <code>l1(G(b), b)</code>：那只轉了一次，而且 G(b) 本來就不該等於 b。要轉兩次：<code>l1(Fb(G(b)), b)</code></small></div>

<!--
★ 訓練迴圈（6 分）：對抗損失用 MSE（LSGAN：真的標 1、假的標 0，比 BCE 穩）。fake_a 就是 G(b)，所以 Fb(fake_a) 就是 F(G(b))。G 和 F 共用一個優化器 opt_g；D_A 和 D_B 共用 opt_d。
最常見錯誤：循環一致寫成 l1(G(b), b)——那是 identity 的寫法，而且方向錯（b 是 B 線，G(b) 應該是 A 線風格，本來就不該等於 b）。
T4 上 20 個 epoch 約 102 秒（materials/outputs/B2）：跑下去就翻下一頁。
學員跟做：B2 寫約 4 分（含讀懂 agent 寫的程式），訓練約 2 分。
-->

---

<div class="eyebrow">03 · Measure（量測驗收）· 看轉換</div>

# 看轉換、對照預測

<div class="grid grid-cols-[1.2fr_1fr] gap-6 mt-1" style="font-size:18px">
<div>

B3 畫出網格後：

1. 第幾個 epoch 開始，G(B) 的顏色像 A 線？
2. 對照最下排「同一片板子的 A 線照片」：元件、文字有沒有被改？
3. 回到「練習：哪一項損失擋住哪一種錯？」：你的答案在網格裡看得到嗎？

</div>
<div>

<div class="node node--primary"><strong>和隔壁同學比</strong><small>同樣的程式，GPU 上的隨機性讓轉換結果略有不同：這就是 L09 說的 GAN 不穩定</small></div>

</div>
</div>

<div class="expect">B2 實跑（Colab T4，materials/outputs/B2）：20 個 epoch 共 102 秒；最後一行 <code>epoch 20  對抗 0.717  循環 0.136  identity 0.134  D 0.366</code>；<code>VRAM 峰值 0.65 GB</code></div>

<CellRef id="B3" kind="run">B2 跑完再跑：B 線輸入、epoch 1、5、10、20 的 G(B)、同一片板子的 A 線照片</CellRef>

<div class="takeaway mt-2">轉得「像」要用眼睛看，轉得「對」要用數字量：下一頁量。</div>

<!--
★ 對照（5 分）：網格和第 11 頁講師的圖是同一種圖。對抗損失一直上下跳（0.4～1.7）、循環一致從 0.237 降到 0.136：和 L09 一樣，看圖不看對抗損失。第 2 題是給後面的伏筆：肉眼看起來一樣，不代表瑕疵還在。
學員跟做：B3 約 1 分。
-->

---

<div class="eyebrow">03 · Measure · 過殺</div>

# 轉換後再檢測：過殺降了嗎？

<div class="muted" style="font-size:16px">對照組：<strong>顏色正規化</strong>——把 B 線每個顏色通道的平均、標準差調成 A 線的，不用訓練（第 24 頁再談）</div>

<table class="mt-2" style="font-size:18px">
<thead><tr><th style="width:34%">輸入 A 線模型的影像</th><th>過殺</th><th>漏檢</th><th>AUROC</th></tr></thead>
<tbody>
<tr><td>A 線（原本的相機）</td><td>1.9%</td><td>88.0%</td><td>0.863</td></tr>
<tr><td>B 線直接</td><td>100.0%</td><td>0.0%</td><td>0.848</td></tr>
<tr><td>B 線 → 顏色正規化</td><td>8.7%</td><td>57.0%</td><td>0.856</td></tr>
<tr><td>B 線 → CycleGAN G</td><td>0.0%</td><td>98.0%</td><td>0.874</td></tr>
</tbody>
</table>

<CellRef id="C1" kind="run">顏色正規化和 CycleGAN 的 G 各轉一次 B 線，再用 A5 的 <code>report</code> 檢測</CellRef>

<div class="takeaway mt-2">CycleGAN 過殺 0%，漏檢卻是 98%：轉出的圖分數整體偏低，幾乎什麼都不打下來。AUROC 最高，代表排序還在、門檻要重定。</div>

<div class="src">講師 Colab T4 實跑（materials/outputs/A5、C1）；門檻都用 A4 在 A 線定的 THR；你的數字會略有不同</div>

<!--
★ 過殺（5 分）：問學員：「CycleGAN 和顏色正規化，哪一個比較好？」先別急著回答：過殺 0% 看起來最好，但漏檢 98% 等於 100 張不良品只抓到 2 張。AUROC 0.874 是四列最高，表示好壞的「排序」沒被破壞，問題出在門檻是 A 線定的：轉出的圖重建誤差整體下降。為什麼下降（例如 G 把雜訊抹平）是推論，lab 沒有直接量。
驗收 ①–④ 這時其實全都過了，但需求單的 KPI 寫了「漏檢不變差」：稽核頁會回來談。
學員跟做：C1 約 1 分。
-->

---

<div class="eyebrow">03 · Measure（量測驗收）· 最重要的失敗</div>

# 轉換會不會把瑕疵「抹掉」？

<div class="grid grid-cols-[1.2fr_1fr] gap-6 mt-2">
<div>

<img class="photo" src="/lab10-defect-survival.png" alt="4 列：A 線不良品、B 線版本、G(B)、瑕疵遮罩" style="height:300px;object-fit:contain;margin:0 auto"><div class="shot-cap" style="text-align:center">比值最低的 4 張：A 線 → B 線 → G(B) → 遮罩（C3，T4 實跑）</div>

</div>
<div style="font-size:18px">

- G 學的是「把 B 變得像 A 線的**良品**」：它只看過良品
- 刮痕、缺件在 G 眼中是「不像 A」的地方 → 可能被「修好」
- 量法：用 A 線 AE 的重建誤差圖，算「瑕疵區的誤差 ÷ 其他區的誤差」。比值接近 1 → 瑕疵被抹掉了
- lab 用 &lt; 1.5 當「瑕疵看不太出來」：A 線原圖只有 4／100 張低於 1.5

</div>
</div>

<div class="takeaway mt-3">對檢測來說，抹掉瑕疵比誤報更糟：過殺降了，真瑕疵卻可能看不出來。</div>

<!--
★ 瑕疵存活（5 分）：這頁是今天最重要的「Measure」。和 L09 的假細節是同一件事的兩面：L09 是畫出不存在的東西，今天是擦掉存在的東西。
左圖是 C3 的輸出（下一頁學員自己跑）：先問學員第四列 G(B) 裡那幾條刮痕還看得到嗎？
-->

---

<div class="eyebrow">03 · Measure · 瑕疵存活</div>

# 瑕疵存活：四種輸入比一比

<table class="mt-2" style="font-size:18px">
<thead><tr><th style="width:34%">輸入 A 線模型的不良品</th><th>瑕疵區誤差 ÷ 其他區（中位數）</th><th>比值 &lt; 1.5 的張數</th></tr></thead>
<tbody>
<tr><td>A 線原圖</td><td>5.40</td><td>4／100</td></tr>
<tr><td>B 線直接</td><td>1.54</td><td>44／100</td></tr>
<tr><td>B 線 → 顏色正規化</td><td>2.44</td><td>21／100</td></tr>
<tr><td>B 線 → CycleGAN G</td><td>2.35</td><td>27／100</td></tr>
</tbody>
</table>

<CellRef id="C2" kind="run">算每張不良品的瑕疵比值（遮罩內誤差 ÷ 遮罩外），印出這張表</CellRef>
<CellRef id="C3" kind="run">畫出 CycleGAN 之後比值最低（被轉換傷害最大）的 4 張</CellRef>

<div class="takeaway mt-2">CycleGAN 讓瑕疵比 B 線直接更明顯，但比顏色正規化多抹淡了 6 張。</div>

<div class="src">講師 Colab T4 實跑（materials/outputs/C2、C3）；你的數字會略有不同</div>

<!--
★ 瑕疵存活表（4 分）：B 線直接的 44 張不是「被抹掉」，是雜訊和顏色讓整張誤差都變高，瑕疵區相對不突出。兩種轉換都把比值拉回 2 以上，但沒有回到 A 線原圖的 5.40。CycleGAN 27 張 vs 顏色正規化 21 張：在這次實跑裡，訓練了 102 秒的 G 沒有贏過一行公式。
學員跟做：C2、C3 各約 1 分。
-->

---

<div class="eyebrow">04 · Adapt（調整）· 先試簡單的</div>

# 更簡單的方法，常常就夠了

<table class="mt-2" style="font-size:17px">
<thead><tr><th style="width:24%">方法</th><th>做什麼</th><th style="width:30%">什麼時候夠用</th></tr></thead>
<tbody>
<tr><td>顏色正規化</td><td>把 B 線每個顏色通道的平均、標準差調成 A 線的（C1）</td><td>差異主要是顏色、亮度</td></tr>
<tr><td>用 B 線良品重新訓練 AE</td><td>收集幾百張 B 線良品（不用標註），重跑 L05</td><td>B 線已經開工一段時間</td></tr>
<tr><td>CycleGAN</td><td>學出「B → A」的轉換</td><td>差異複雜（紋理、雜訊），又收不到 B 線良品</td></tr>
</tbody>
</table>

<div class="takeaway mt-3">先試最便宜的方法當基準：CycleGAN 要贏過它，才值得多花訓練和驗收的成本。</div>

<!--
○ 選修（3 分）：T4 實跑（C1、C2）：顏色正規化過殺 8.7%、漏檢 57%、瑕疵被抹淡 21 張；CycleGAN 用 A 線門檻時漏檢 98%、抹淡 27 張，只有 AUROC 略高（0.874 vs 0.856）。在我們的合成 B 線上，最便宜的方法並沒有輸。
-->

---

<div class="eyebrow">05 · Ship（交付）· 稽核</div>

# 稽核：Audit → Iterate

<table style="font-size:14px">
<thead><tr><th style="width:28%">稽核問題</th><th>具體動作</th><th style="width:32%">應該是</th></tr></thead>
<tbody>
<tr><td>A、B 線是不同的板子？</td><td>A1：看 <code>split</code> 的切法</td><td>A_train、B_train 沒有重疊</td></tr>
<tr><td>不良品有沒有進訓練？</td><td>找 <code>X&#91;"bad"&#93;</code> 用在哪幾格</td><td>只在 A5、C1–C3 驗收時用</td></tr>
<tr><td>門檻是在哪裡定的？</td><td>A4：看 <code>THR</code></td><td>A 線驗證良品，不是測試集</td></tr>
<tr><td>Agent 寫的 <code>miss</code>、AUROC 對嗎？</td><td>A5：看 <code>report</code></td><td><code>miss</code> 用 ≤（和過殺的 &gt; 互補）；良品標 0、不良品標 1</td></tr>
<tr><td>Agent 寫的 <code>loss_cyc</code> 對嗎？</td><td>B2：看迴圈</td><td>轉兩次：<code>Fb(G(b))</code>、<code>G(Fb(a))</code></td></tr>
<tr><td>有瑕疵被抹掉嗎？</td><td>C2：比值 &lt; 1.5 的張數</td><td>CycleGAN 27、顏色正規化 21（B 線直接 44）</td></tr>
<tr><td>驗收 ①–④ 都過了，夠了嗎？</td><td>對照需求單的 KPI</td><td>不夠：KPI 要「漏檢不變差」，CycleGAN 漏檢 98%</td></tr>
</tbody>
</table>

<div class="takeaway mt-3">一次只改一件事：例如把 λ_cyc 從 10 降到 1，看瑕疵存活會不會變差。</div>

<!--
★ 稽核（5 分）：最後一列是今天的重點：Specify 的驗收四點全過，但需求單的 KPI 寫了「漏檢不變差」，驗收條件漏掉了它。改法（Iterate）：把漏檢加進驗收；門檻改在轉換後的 B 線良品上重新定。
λ_cyc 降低 → G 比較自由 → 通常更像 A 線，但內容（包括瑕疵）更容易被改。這是今天的取捨。
-->

---

<div class="eyebrow">05 · Ship（交付）</div>

# Ship：交給 B 線品保的對照表

<table class="mt-2" style="font-size:18px">
<thead><tr><th style="width:30%">做法</th><th>AUROC</th><th>瑕疵比值 &lt; 1.5</th><th>過殺</th><th>漏檢</th></tr></thead>
<tbody>
<tr><td>A 線（原本的相機）</td><td>0.863</td><td>4／100</td><td>1.9%</td><td>88.0%</td></tr>
<tr><td>B 線直接用 A 線模型</td><td>0.848</td><td>44／100</td><td>100.0%</td><td>0.0%</td></tr>
<tr><td>B 線 → 顏色正規化</td><td>0.856</td><td>21／100</td><td>8.7%</td><td>57.0%</td></tr>
<tr><td>B 線 → CycleGAN</td><td>0.874</td><td>27／100</td><td>0.0%</td><td>98.0%</td></tr>
</tbody>
</table>

<div class="muted mt-2" style="font-size:16px">講師 Colab T4 實跑（A5、C1、C2）；你的數字會略有不同。先看 AUROC 和瑕疵比值（不受門檻影響）。過殺、漏檢都用 A 線定的門檻：B 線直接檢測時幾乎每張都超過門檻，所以漏檢會是 0%——那不是好，是全部打下來。</div>

<div class="takeaway mt-2">建議要附理由：「B 線先用 ＿＿：過殺從 ＿＿ 降到 ＿＿，漏檢 ＿＿；有 ＿＿ 張瑕疵被抹淡」。</div>

<!--
★ Ship（4 分）：門檻設計成 A 線過殺約 5%；測試只有 104 張良品，T4 實跑是 1.9%。請學員用自己的數字填 takeaway 那句建議；講師版的答案：B 線先用顏色正規化（過殺 100% → 8.7%、漏檢 57%、21 張瑕疵被抹淡），CycleGAN 要先重定門檻、再比一次。
-->

---

<div class="eyebrow">06 · Measure & Risk（風險）</div>

# 風險：轉換會「畫」也會「擦」

<div class="grid grid-cols-2 gap-6 mt-3" style="font-size:18px">
<div class="node node--warm"><strong>檢測影像</strong><small>轉換可能抹掉真瑕疵、或畫出假瑕疵。品質決策用的影像，要逐張保留原圖，並定期抽查轉換前後的瑕疵</small></div>
<div class="node node--warm"><strong>換臉、換聲音</strong><small>同樣的「轉換」技術可以把一個人的臉換到另一段影片上（deepfake，深度偽造）。用在真人身上要有當事人同意，並標示經過 AI 處理</small></div>
</div>

<div class="takeaway mt-4">轉換後的影像不是「原始證據」：品質紀錄、新聞、法律用途都要保留原圖。</div>

<div class="src">deepfake 與同意：L21 會再談（聲音複製）</div>

<!--
★ 風險（4 分）：deepfake（深度偽造）。和 L09 的假細節、今天的瑕疵存活連起來：生成模型改過的影像，都要能追溯到原圖。
-->

---

<div class="eyebrow">總整理</div>

# 今天學到的概念鏈

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-4">
  <span class="chip">換相機 → 分布偏移</span><span class="arrow">→</span>
  <span class="chip">沒有成對影像</span><span class="arrow">→</span>
  <span class="chip">G、F、D_A、D_B</span><span class="arrow">→</span>
  <span class="chip">對抗＋循環＋identity</span><span class="arrow">→</span>
  <span class="chip">PatchGAN</span><span class="arrow">→</span>
  <span class="chip">過殺、漏檢、瑕疵存活</span>
</div>

<div class="takeaway mt-6">不成對轉換解決了「沒有答案可學」，但驗收一定要看瑕疵有沒有被改掉，並和簡單方法比。</div>

<div class="muted mt-3" style="font-size:17px">和學習評量的關係：CycleGAN 是「以一張圖為條件」的生成；D4 的條件式生成和 GAN vs 擴散備忘錄，會用到今天的證據（過殺、AUROC、瑕疵存活）。</div>

<!--
★ 總整理（2 分）：請學員用一句話回答「為什麼只看過殺不夠」。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 1／2（iPAS 題型）：點選答案

<Mcq id="quiz1.q1" :n="1" :answer="2"
  :options="['CycleGAN 不需要鑑別器', 'pix2pix 只能處理黑白圖', 'CycleGAN 不需要成對影像', 'CycleGAN 訓練時不用 GPU']"
  :why="['CycleGAN 有兩個鑑別器，一個領域一個。', 'pix2pix 可以處理彩色圖。', '', '兩者都要用 GPU 訓練。']"
  explain="pix2pix 要同一片板子在兩條線拍的成對影像；CycleGAN 只要兩堆照片，靠循環一致損失對齊。">
CycleGAN 和 pix2pix 最大的差別？
</Mcq>

<Mcq id="quiz1.q2" :n="2" :answer="3"
  :options="['G(b) 和 b 一樣', 'D_A 把 G(b) 判成真', 'G(a) 和 a 一樣', 'F(G(b)) 和 b 一樣']"
  :why="['G(b) 要像 A 線，不該和 b 一樣；這是最常見的錯誤。', '這是對抗損失，不是循環一致。', '這是 identity（恆等）損失：已經是 A 線的圖丟進 G 應該不變。', '']"
  explain="b 轉到 A 線再轉回來，F(G(b)) 要和原本的 b 一樣，板子的內容才不會在轉換中被換掉。">
循環一致損失要求？
</Mcq>

<FillClear group="quiz1" corner />

<!--
★ 檢核 1／2（2 分）：學員自己點；點錯會出現「再想想」和那個選項錯在哪，可以再點一次。答案：1 C、2 D。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 2／2（iPAS 題型）：點選答案

<Mcq id="quiz2.q3" :n="3" :answer="1"
  :options="['一個分數', '一張「每一小塊真假」的分數圖', '一張彩色圖', '類別標籤']"
  :why="['一個分數是一般 GAN 的鑑別器；PatchGAN 對每一小塊各給一分。', '', '鑑別器不產生圖。', 'PatchGAN 不分類別，只判真假。']"
  explain="每一格分數只看輸入的一小塊，逼生成器把每一處的紋理都做像。">
PatchGAN 的鑑別器輸出？
</Mcq>

<Mcq id="quiz2.q4" :n="4" :answer="3"
  :options="['轉換後顏色像不像 A 線', '生成器的參數量', '鑑別器的損失有沒有下降', '瑕疵有沒有被抹掉']"
  :why="['只看「像不像」正是陷阱：瑕疵被抹掉的圖也很像 A 線。', '參數量和這個風險無關。', 'D 的損失下降只代表訓練在進行，不代表瑕疵保住了。', '']"
  explain="轉換後的圖要拿去做異常偵測，瑕疵一被抹掉就是漏檢；要用有瑕疵的 B 線圖確認瑕疵還在。">
用轉換解決換相機的誤報，最需要額外檢查？
</Mcq>

<FillClear group="quiz2" corner />

<!--
★ 檢核 2／2（1 分）。答案：3 B、4 D。
全部答案與理由：1 C、2 D（A 是常見錯誤；C 是 identity）、3 B、4 D（A 只是「像」，不代表瑕疵還在）。
-->

---

<div class="eyebrow">附錄 · 備用</div>

# Domain adaptation：讓模型本身適應新資料（只認名字）

<div style="font-size:19px" class="mt-4">

- 今天的做法：**改資料**（把 B 轉成 A），模型不動
- 另一派：**改模型**，讓特徵在 A、B 兩邊長得一樣
- CyCADA：兩件事一起做（像素轉換 ＋ 特徵對齊）

</div>

<div class="takeaway mt-4">看到 domain adaptation、CyCADA，知道是在解決同一個「換相機」問題。</div>

<div class="src">Hoffman et al., CyCADA, ICML 2018（S10，待確認）</div>

<!--
△ 備用（2 分）：學員問「可不可以不要轉影像」時再講。
-->

---
hostOnly: true
---

<div class="eyebrow">下一步</div>

# 下一堂 L11：GAN 一直畫同樣的圖，換擴散模型？

<div style="font-size:19px" class="mt-4">

- 行銷部：GAN 生的商品情境圖都長得差不多（L09 的 mode collapse）
- 擴散模型：從雜訊一步一步去噪，多樣性好，但慢
- 我們會從零寫一個小 DDPM

</div>

<!--
★ 下一步（1 分）：預告。生成三難的第三列（擴散模型）下一堂（L11）填。
-->
