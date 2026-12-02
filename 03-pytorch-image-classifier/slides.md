---
theme: default
title: 第一個 PyTorch 影像分類器
info: |
  生成式AI原理 · L03
  把課前自學 L03a 的五行訓練用在影像上：[B, C, H, W]、DataLoader、CNN（nn.Module）、eval／no_grad、state_dict。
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
exportFilename: 03-pytorch-image-classifier
layout: center
class: cover
---

<div class="eyebrow">生成式AI原理 · L03</div>

# 第一個 PyTorch 影像分類器

<p class="subtitle">L03a 的五行訓練，換成影像、一批一批給</p>

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-8">
  <span class="chip">回顧 L03a</span><span class="arrow">→</span>
  <span class="chip">影像張量</span><span class="arrow">→</span>
  <span class="chip">DataLoader</span><span class="arrow">→</span>
  <span class="chip">CNN</span><span class="arrow">→</span>
  <span class="chip">訓練與評估</span><span class="arrow">→</span>
  <span class="chip">驗收與存檔</span>
</div>

<!--
★ 開場（2 分）：這堂接續課前自學 L03a。L03a 在兩個感測值上學會了 Tensor、計算圖、五行和 nn.Module；今天把同一套用在影像上。之後每一個生成模型都用今天的迴圈訓練。
-->

---

<div class="eyebrow">00 · Frame（定義問題）</div>

# 工廠資訊組：瑕疵影像要自動分類

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L03】部門：工廠資訊組<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>瑕疵影像要自動分類，而且要能接上 Hugging Face 生態系</dd>
    <dt>現況痛點</dt><dd>生成式工具（transformers、diffusers、peft、trl）都以 PyTorch 為主</dd>
    <dt>成功指標（KPI）</dt><dd>測試準確率 ≥ <code>TARGET_ACC</code>（講師依 T4 實跑訂）；說得出最常搞混的兩類；存成 state_dict</dd>
    <dt>可用資料</dt><dd>CIFAR-10：10 類、32×32 彩色小圖（代替公司的瑕疵影像）</dd>
    <dt>限制與法規</dt><dd>Colab T4；一堂課內訓練完</dd>
    <dt>為何現有工具不夠</dt><dd>L03a 的資料兩欄就夠；影像是 &#91;B, C, H, W&#93;、量大，要分批、要卷積</dd>
  </dl>
</div>

<!--
★ 需求單（2 分）：KPI 有三件事：準確率、知道弱點（搞混哪兩類）、交付檔案。L04 用同一個 Net 做成可續訓的檢查點和主管點得到的網頁。
-->

---

<div class="eyebrow">學習目標</div>

# 今天結束時，你能夠……

1. **說明**影像張量 &#91;B, C, H, W&#93; 每一維的意思，並換成畫圖用的 &#91;H, W, C&#93;
2. **用** Dataset 與 DataLoader 一批一批、打亂地取資料
3. **預測**卷積網路每一層的輸出 shape（不靠 AI）
4. **重用** L03a 的五行訓練 CNN，正確評估，找出最常搞混的類別
5. **存檔與載入** <code>state_dict</code>

<!--
★ 目標（1 分）。不教：PyTorch Lightning、分散式訓練、自訂 CUDA。計算圖的細節 L03a 已經教過，今天只回顧。
-->

---

<div class="eyebrow">00 · Frame</div>

# 為什麼是 PyTorch？

<div class="grid grid-cols-4 gap-3 mt-4" style="font-size:18px">
  <div class="node node--primary"><strong>transformers</strong><small>LLM、Tokenizer<br><span class="nw">L02、D5</span></small></div>
  <div class="node node--primary"><strong>diffusers</strong><small>擴散模型<br><span class="nw">D3、D4</span></small></div>
  <div class="node node--primary"><strong>peft</strong><small>LoRA 微調<br><span class="nw">L15、L20</span></small></div>
  <div class="node node--primary"><strong>trl</strong><small>LLM 微調<br><span class="nw">L20</span></small></div>
</div>

<div class="node mt-5" style="font-size:18px"><strong>PyTorch</strong><small>這四個套件的模型都是 <code>torch.nn.Module</code>；訓練、微調都寫 PyTorch 迴圈</small></div>

<div class="takeaway mt-5">這門課要用的生成式工具都建在 PyTorch 上；今天的分類器是第一個完整的 PyTorch 模型。</div>

<div class="src">套件文件見 research/sources.md S1–S4（待逐一核對官方文件）</div>

<!--
★ 為什麼（3 分）：L02 已經用過 transformers 和 diffusers，學員看過 torch_dtype、.to("cuda")、torch.no_grad()——L03a 解釋了這些，今天用在自己訓練的模型上。
-->

---

<div class="eyebrow">01 · Try（先用現成的）· Lab L1-3 · 跟著做</div>

# 跟著投影片，一格一格做

<div class="grid grid-cols-2 gap-6" style="font-size:18px">
<div>

**開始前**
1. 學員網站按「在 Colab 開啟」（`materials/` 的 lab03 筆記本）
2. 執行階段類型 → **T4 GPU**
3. 找格子左上角的 `# ▶ 代號`

</div>
<div>

**Specify**
- 【目標】用 PyTorch 訓練 CIFAR-10 分類器
- 【輸入→輸出】&#91;64,3,32,32&#93; → &#91;64,10&#93;；交付 cifar_cnn.pt
- 【限制】T4；10 個 epoch；一批 64 張
- 【驗收】shape 對、loss 降、準確率 ≥ KPI、說出搞混的兩類、載回不變

</div>
</div>

<div class="muted mt-1" style="font-size:16px">「寫」的格 A2、A3、B1、C2 自己打字，執行後印 ✅／❌＋提示；卡住時 <code># 提示：</code> 可交給 AI agent。</div>

<CellRef id="S1" kind="run">環境與小工具：確認印出 <code>device: cuda | Tesla T4</code></CellRef>

<div class="expect">待 T4 實跑確認（本機 CPU 會印出 <code>device: cpu</code>，那時把 <code>EPOCHS</code> 改成 1）</div>

<CellRef id="S2" kind="run">下載 CIFAR-10：從講師的 Google Drive 複製壓縮檔，應印出 <code>✅ MD5 正確</code></CellRef>

<!--
★ 開始（3 分）：先確認每位學員都看到 T4，再講四個「寫」的格。跟著做的規則：一頁一格，做完再翻頁。
驗收寫在執行前（Specify）：最後的驗收頁會一條一條對回來。
學員跟做：S1 約 2 分（開 Colab、換 T4、執行）。
S2 依序試三個來源：自己的 Drive（USE_MY_DRIVE=True 才用）→ 講師的公開 Drive 連結（gdown）→ 官方網站。全班同時下載若遇到 Drive「下載次數過多」，S2 會自動退回官方網站；也可以請學員把檔案複製到自己的 Drive，改 USE_MY_DRIVE=True 再跑一次。
-->


---

<div class="eyebrow">01 · Try · 回顧 L03a</div>

# 先回顧 L03a：五行和計算圖

<div class="grid grid-cols-[1fr_1.15fr] gap-5 mt-1">
<div>

```python
for step in range(1000):
    logits = model(X_train_t)          # ①
    loss = loss_fn(logits, y_train_t)  # ②
    optimizer.zero_grad()              # ③
    loss.backward()                    # ④
    optimizer.step()                   # ⑤
```

</div>
<div>

<table class="tight vlines" style="font-size:16px">
<thead><tr><th style="width:14%"></th><th>對計算圖做什麼</th></tr></thead>
<tbody>
<tr><td>①②</td><td>記帳：建出計算圖，終點是 loss</td></tr>
<tr><td>③</td><td>清空 <code>.grad</code>（不清會累加）</td></tr>
<tr><td>④</td><td>倒著走、填好 <code>.grad</code>、丟掉帳</td></tr>
<tr><td>⑤</td><td>不記帳地更新參數</td></tr>
<tr><td>評估</td><td><code>model.eval()</code> ＋ <code>torch.no_grad()</code></td></tr>
</tbody>
</table>

</div>
</div>

<div class="takeaway mt-3">今天只多兩件事：資料變成<strong>影像</strong>，而且太多了，要<strong>一批一批</strong>給。五個動作和順序都不變，只換變數名。</div>

<div class="src">回顧：L03a 第 23、26 頁（五行）、第 21 頁（兩個開關）、第 31 頁（速查表）</div>

<!--
★ 回顧（4 分）：用 L03a 的速查表把五行唸一次。可以現場問：「忘了 ③ 會怎樣？」（梯度累加）、「評估時要開哪兩個開關？」
沒做完 L03a 的學員：今天每一頁都標了 L03a 的頁碼，課後補做。
-->

---

<div class="eyebrow">02 · Open（打開黑盒子）· 影像張量</div>

# 影像也是 Tensor：通道放前面

<div class="grid grid-cols-2 gap-8 mt-4" style="font-size:19px">
<div class="node node--primary"><strong>PyTorch：&#91;B, C, H, W&#93;</strong><small>&#91;64, 3, 32, 32&#93;：64 張、3 個顏色通道、高 32、寬 32</small></div>
<div class="node"><strong>畫圖（matplotlib、PIL）：&#91;H, W, C&#93;</strong><small>&#91;32, 32, 3&#93;：通道在最後</small></div>
</div>

```python
img, label = train_ds[0]          # 一張圖：[3, 32, 32]
plt.imshow(img.permute(1, 2, 0))  # 換成 [32, 32, 3] 才能畫
```

<div class="node mt-3" style="font-size:18px"><strong><code>transforms.ToTensor()</code> 一次做兩件事</strong><small>HWC → CHW，0–255 → 0–1</small></div>

<CellRef id="A1" kind="run">載入 CIFAR-10，印出一張圖的 shape 與像素範圍，畫出前 8 張</CellRef>

<div class="expect">執行後應印出 <code>一張圖： (3, 32, 32) torch.float32</code>、<code>畫圖要的順序： (32, 32, 3)</code>（shape 由程式決定）；像素在 0～1 之間，實際值與下載時間待 T4 實跑確認</div>

<!--
★ 影像張量（5 分）：B 讀作 batch、C 通道、H 高、W 寬。之後所有影像模型（AE、U-Net、擴散）都用 [B, C, H, W]。看到 shape 先問「通道在哪一維」。
permute(1, 2, 0)：新的第 0 維拿舊的第 1 維（H），以此類推。
A1 只核對 S2 下載的壓縮檔並解壓縮；S2 沒成功時，A1 才從官方網站下載（約 170 MB，較慢）。
學員跟做：A1 約 2 分。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">02 · Open · 資料</div>

# Dataset 與 DataLoader：拿一筆、拿一批

<div class="grid grid-cols-3 gap-3 mt-1" style="font-size:16px">
  <div class="node node--primary"><strong>拿一筆：<code>ds[idx]</code></strong><small>就是呼叫 <code>ds.__getitem__(idx)</code>，回傳<b>第 idx 筆</b>（圖, 標籤）；索引從 0 開始</small></div>
  <div class="node"><strong>共幾筆：<code>len(ds)</code></strong><small>就是呼叫 <code>ds.__len__()</code>；CIFAR-10 訓練集 50,000</small></div>
  <div class="node node--secondary"><strong>拿一批：DataLoader</strong><small>挑 64 個索引（訓練集先打亂），每個呼叫一次 <code>ds[i]</code>，疊成 <code>[64, 3, 32, 32]</code></small></div>
</div>

```python
img7, label7 = train_ds[7]          # TODO ①：用索引拿第 7 筆
# TODO ②：兩個 DataLoader
train_loader = DataLoader(train_ds, batch_size=BATCH, shuffle=True,  num_workers=...)
test_loader  = DataLoader(test_ds,  batch_size=256,   shuffle=False, num_workers=...)
```

<CellRef id="A2" kind="todo">① 用索引拿出第 7 筆，存成 <code>img7, label7</code>；② 建立 <code>train_loader</code>（<code>BATCH</code>、打亂）和 <code>test_loader</code>（256、不打亂），都加 <code>num_workers=NUM_WORKERS</code></CellRef>

<div class="expect">寫對時：<code>✅ 拿到第 7 筆</code>（類別對照 A1 的第 8 張圖）　<code>✅ train_loader 一批 64 張、有打亂</code>　<code>✅ test_loader …</code>　<code>一個 batch：x (64, 3, 32, 32) | y (64,)</code>（shape 由程式決定）</div>

<!--
★ Dataset 與 DataLoader（5 分）：先講 Dataset，再講 DataLoader。
- Dataset 只要回答兩個問題：「共有幾筆？」（__len__）和「第 idx 筆是什麼？」（__getitem__）。中括號 ds[7] 是 Python 的語法糖，背後就是呼叫 ds.__getitem__(7)。
- 索引從 0 開始：第 7 筆是 A1 畫出來的第 8 張圖，學員可以對照類別。
- DataLoader 本身不碰圖片：它只決定「這一批要哪幾個索引」（shuffle 就是把索引打亂），再對每個索引呼叫 ds[i]、把 64 筆疊起來。所以之後換成自己的資料，只要寫好 __getitem__ 和 __len__，DataLoader 照用。
- 為什麼分批：50,000 張一起算，中間結果放不下；分批也讓每個 epoch 更新很多次。
這裡用 torchvision 現成的 Dataset。之後 D2 會自己寫一個讀 PCB 影像的 Dataset（就是寫這兩個方法）。
num_workers：同時用幾個背景行程讀資料；Colab 用 2，Windows 本機用 0（S1 已經設好 NUM_WORKERS）。
y 是 int64：和 L03a 第 10 頁一樣，CrossEntropy 的類別標籤要 long。
學員跟做：A2 寫約 4 分（① 一行、② 兩行）。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">02 · Open · nn.Module</div>

# CNN 也是 nn.Module

<div class="grid grid-cols-[1.2fr_1fr] gap-5 mt-1">
<div>

```python
class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(      # 卷積區塊
            nn.Conv2d(3, 32, 3, padding=1), nn.ReLU(),
            ...)
        self.classifier = nn.Sequential(    # 分類器
            nn.Flatten(), nn.Linear(64*6*6, 512), ...)
    def forward(self, x):
        return self.classifier(self.features(x))
```

</div>
<div style="font-size:18px">

- 和 L03a 的 `TinyNet` 一樣：`__init__` **建**層、`forward` **接**線
- <code>nn.Sequential</code>：把幾層依序串起來
- <code>Conv2d(3, 32, 3)</code> 讀作「輸入 3 通道、輸出 32 通道、3×3 卷積核」
- <code>padding=1</code>：邊緣補一圈，3×3 卷積後大小不變

</div>
</div>

<div class="takeaway mt-2">PyTorch 的卷積要自己寫「輸入通道數」：上一層輸出幾個通道，下一層就寫幾個。</div>

<div class="src">回顧：L03a 第 25 頁（nn.Module）；DL pp.38–55（CNN 概念）</div>

<!--
★ CNN（4 分）：CNN 的概念 DL 課教過（卷積、池化、Dropout），這裡只講 PyTorch 怎麼寫。64*6*6 從哪來？等一下的練習自己推。
常見誤解：以為呼叫 model.forward(x)——應該寫 model(x)（L03a 第 25 頁）。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">02 · Open · nn.Module</div>

# 寫 Net：卷積區塊＋分類器

<div class="grid grid-cols-[1.1fr_1fr] gap-5 mt-1">
<div>

```python
# A3 第一個 TODO：兩個卷積區塊
self.features = nn.Sequential(
    nn.Conv2d(3, 32, 3, padding=1), nn.ReLU(),
    nn.Conv2d(32, 32, 3), nn.ReLU(),
    nn.MaxPool2d(2), nn.Dropout(0.25),
    nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(),
    nn.Conv2d(64, 64, 3), nn.ReLU(),
    nn.MaxPool2d(2), nn.Dropout(0.25))
```

</div>
<div>

```python
# A3 第二個 TODO：分類器
self.classifier = nn.Sequential(
    nn.Flatten(),
    nn.Linear(64 * 6 * 6, 512),
    nn.ReLU(), nn.Dropout(0.5),
    nn.Linear(512, 10))
```

<div class="muted mt-2" style="font-size:15.5px">第二塊和第一塊一樣，只是通道 3→32 換成 32→64、32→32 換成 64→64；三個 Dropout 都要寫。MaxPool2d(2)：高寬減半；Flatten：攤成一長條；Linear(2304, 512)：2304 個數字進、512 個出</div>

</div>
</div>

<CellRef id="A3" kind="todo">照投影片打：<code>self.features</code>（兩個卷積區塊）和 <code>self.classifier</code>（Flatten → 512 → 10）</CellRef>

<div class="takeaway mt-2">寫好、讀懂，<strong>先別按執行</strong>：下一頁先預測每一層的 shape，再跑 A3 對答案。</div>

<!--
★ 寫 Net（2 分講解）：L04 用一模一樣的 Net 架構（它會自己重新訓練、存成可續訓的檢查點），所以層數、通道、Dropout 都不能改。
學員自己打字，不複製（這頁鎖住複製）：打的時候順便讀每一層。
學員跟做：A3 寫約 5 分；執行在下一頁。
-->

---

<div class="eyebrow">02 · Open · nn.Module · 練習</div>

# 練習：預測每一層的輸出 shape

<div class="muted" style="font-size:16px"><strong>照著做</strong>（不同的層）：<code>Conv2d(3, 8, 5)</code> 輸入 &#91;1, 3, 28, 28&#93; → 沒有 padding，5×5 每邊少 2 → &#91;1, 8, 24, 24&#93;</div>
<div class="muted" style="font-size:17px">不用 AI、先不執行。3×3 卷積：<code>padding=1</code> 大小不變；沒有 padding 每邊少 1。池化 2×2：高寬除以 2（無條件捨去）</div>

<table class="fill tight vlines mt-1">
<thead><tr><th style="width:36%">層</th><th>我預測的輸出 shape</th><th>實際（筆記本印出）</th></tr></thead>
<tbody>
<tr><td>輸入</td><td>&#91;64, 3, 32, 32&#93;</td><td>&#91;64, 3, 32, 32&#93;</td></tr>
<tr><td><code>Conv2d(3, 32, 3, padding=1)</code></td><td class="blank"><FillIn id="shape.c1" hint="例：[64, ?, ?, ?]……" /></td><td class="blank"><FillIn id="shape.c1-real" /></td></tr>
<tr><td><code>Conv2d(32, 32, 3)</code></td><td class="blank"><FillIn id="shape.c2" /></td><td class="blank"><FillIn id="shape.c2-real" /></td></tr>
<tr><td><code>MaxPool2d(2)</code></td><td class="blank"><FillIn id="shape.p1" /></td><td class="blank"><FillIn id="shape.p1-real" /></td></tr>
<tr><td>第二個卷積區塊（Conv→Conv→Pool；ReLU、Dropout 不改 shape）</td><td class="blank"><FillIn id="shape.p2" /></td><td class="blank"><FillIn id="shape.p2-real" /></td></tr>
<tr><td><code>Flatten()</code></td><td class="blank"><FillIn id="shape.flat" hint="例：[64, 某個乘積]……" /></td><td class="blank"><FillIn id="shape.flat-real" /></td></tr>
<tr><td><code>Linear(…, 512)</code> → <code>Linear(512, 10)</code></td><td class="blank"><FillIn id="shape.out" /></td><td class="blank"><FillIn id="shape.out-real" /></td></tr>
</tbody>
</table>

<FillClear group="shape" corner />

<CellRef id="A3" kind="run">表填完再跑：逐層印出 shape 與參數量，填進「實際」那一欄</CellRef>

<!--
★ 無 AI 檢核點（10 分）：先手算，再執行 A3，它會逐層印出 shape 與參數量（本機 CPU 測過：1,250,858）。不收回。
目的：自己推出 64*6*6 = 2304 從哪裡來——這是寫 CNN 最常寫錯的數字。
-->

---
hostOnly: true
---

<div class="eyebrow">02 · Open · nn.Module · 練習解答</div>

# 練習解答：64 × 6 × 6 ＝ 2304 是這樣來的

<table class="tight vlines" style="font-size:18px">
<thead><tr><th style="width:40%">層</th><th>輸出 shape</th><th>為什麼</th></tr></thead>
<tbody>
<tr><td>輸入</td><td>&#91;64, 3, 32, 32&#93;</td><td>—</td></tr>
<tr><td><code>Conv2d(3, 32, 3, padding=1)</code></td><td>&#91;64, 32, 32, 32&#93;</td><td>通道 3→32；padding 保持 32</td></tr>
<tr><td><code>Conv2d(32, 32, 3)</code></td><td>&#91;64, 32, 30, 30&#93;</td><td>沒有 padding：32−2</td></tr>
<tr><td><code>MaxPool2d(2)</code></td><td>&#91;64, 32, 15, 15&#93;</td><td>30÷2</td></tr>
<tr><td>第二個卷積區塊</td><td>&#91;64, 64, 6, 6&#93;</td><td>15 → 15 → 13 → 6（13÷2 捨去）</td></tr>
<tr><td><code>Flatten()</code></td><td>&#91;64, 2304&#93;</td><td>64×6×6</td></tr>
<tr><td>兩個 <code>Linear</code></td><td>&#91;64, 10&#93;</td><td>10 類的分數</td></tr>
</tbody>
</table>

<div class="takeaway mt-3">怎麼對答案：筆記本逐層 <code>print(h.shape)</code>；Flatten 的數字寫錯，第一個 Linear 就會報 shape 錯誤。</div>

<!--
★ 解答（3 分）：本機 CPU 煙霧測試（2026-12-02）逐層印出的 shape 和這張表完全一致；參數量 1,250,858。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">03 · Adapt（調成我們的）· 訓練迴圈</div>

# 訓練一個 epoch：L03a 的五行，外面多一層迴圈

<div class="grid grid-cols-[1.15fr_1fr] gap-5 mt-1">
<div>

```python
def train_one_epoch(model, loader):
    model.train()                         # 開 Dropout
    for x, y in loader:                   # 新：一批一批
        x, y = x.to(device), y.to(device) # 新：每批搬上 GPU
        logits = model(x)            # ①
        loss = loss_fn(logits, y)    # ②
        optimizer.zero_grad()        # ③
        loss.backward()              # ④
        optimizer.step()             # ⑤
        total += loss.item() * len(x)     # 只拿數字
```

</div>
<div style="font-size:17px">

和 L03a 比，多了三行：

- <code>for x, y in loader</code>：一個 epoch ＝ 整個訓練集走一遍
- <code>.to(device)</code>：每批都搬（L03a 第 11 頁）
- <code>loss.item()</code>：只拿數字（L03a 第 22 頁）

</div>
</div>

<CellRef id="B1" kind="todo">在迴圈的 TODO 寫五行：①算 logits ②算 loss ③清梯度 ④backward ⑤更新</CellRef>

<div class="expect">寫對時：<code>✅ 五行寫好了：參數有更新、loss 下降</code>（同一批資料訓練幾步的小測試）</div>

<!--
★ 五行（6 分）：中間五行的動作和順序和 L03a 第 23 頁一樣，只換了變數名。生成模型的訓練只會改 ①②（模型和損失不同），③④⑤永遠一樣。L05 的 AE 會直接重用這個迴圈。
B1 最後的小測試會訓練幾步，然後把模型重新建立，所以不影響後面的訓練。
學員跟做：B1 寫約 4 分。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">03 · Adapt · 評估</div>

# 評估：<code>eval()</code> 在 CNN 上真的有差

<div class="grid grid-cols-[1.2fr_1fr] gap-5 mt-1">
<div>

```python
def evaluate(model, loader):
    model.eval()                 # 開關 1：關 Dropout
    with torch.no_grad():        # 開關 2：不記帳
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            pred = model(x).argmax(dim=1)
            correct += (pred == y).sum().item()
    return correct / n
```

</div>
<div style="font-size:17px">

這個 Net 有 3 個 Dropout：

- <code>train()</code>：同一批跑兩次，輸出**不一樣**
- <code>eval()</code>：同一批跑兩次，輸出**一樣**

忘了 <code>eval()</code>：準確率會忽高忽低，而且通常偏低。

</div>
</div>

<CellRef id="B2" kind="run">同一批跑兩次比較 train()／eval()，再算還沒訓練的準確率（10 類亂猜約 0.1）</CellRef>

<div class="expect">待 T4 實跑確認。該看到：<code>train() … 一樣嗎？ False</code>、<code>eval() … 一樣嗎？ True</code>；還沒訓練的準確率約 0.1</div>

<!--
★ 評估（4 分）：L03a 第 21 頁在小模型上看過這兩個開關；今天的 CNN 真的有 Dropout，所以 eval() 的差別會直接反映在準確率上。
訓練時記得切回 model.train()（train_one_epoch 第一行已經寫了）。
學員跟做：B2 約 1 分。
-->

---

<div class="eyebrow">03 · Adapt · 訓練</div>

# 開始訓練：一個 epoch 一行

```python
for epoch in range(1, EPOCHS + 1):
    tr_loss = train_one_epoch(model, train_loader)   # B1：五行跑完整個訓練集
    acc = evaluate(model, test_loader)               # B2：eval ＋ no_grad
    print(f"epoch {epoch:2d}  train loss {tr_loss:.3f}  test acc {acc:.3f}")
```

<CellRef id="B3" kind="run">訓練 10 個 epoch：每行印出 train loss、test acc 和累計秒數</CellRef>

<div class="expect">待 T4 實跑確認：每 epoch 秒數與最後的準確率。該看到的趨勢：train loss 一行比一行小，test acc 從 B2 的 0.1 左右往上</div>

<div class="takeaway mt-3">這幾行就是 sklearn 的 <code>fit()</code> 裡面藏的東西；之後每個生成模型的訓練格都長這樣。</div>

<!--
★ 訓練（2 分講解＋等訓練）：訓練時間待 T4 實測；等的時候讓學員回頭對照練習頁的 shape，或先讀下一頁的驗收表。
CPU 備案：S1 把 EPOCHS 改成 1。斷線：開 -solution.ipynb 看流程。
學員跟做：B3 執行，時間待實跑（講師課前實跑後填入）。
-->

---

<div class="eyebrow">04 · Measure（驗收）</div>

# 驗收：達標了嗎？哪兩類最容易搞混？

<table style="font-size:17px">
<thead><tr><th style="width:28%">驗收問題</th><th>具體動作</th><th style="width:32%">應該是</th></tr></thead>
<tbody>
<tr><td>架構對嗎？</td><td>看 A3 的參數量與逐層 shape</td><td>參數 1,250,858；最後 &#91;64, 10&#93;</td></tr>
<tr><td>loss 有下降嗎？</td><td>看 C1 的訓練曲線</td><td>每個 epoch 往下</td></tr>
<tr><td>達到 KPI 嗎？</td><td>C1 印出的準確率 vs <code>TARGET_ACC</code></td><td>≥ KPI（待 T4 實跑確認）</td></tr>
<tr><td>弱點在哪？</td><td>C1 印出的每類準確率、最常搞混的一對</td><td>說得出是哪兩類、為什麼像</td></tr>
</tbody>
</table>

<CellRef id="C1" kind="run">準確率對照 KPI、每類準確率、最常搞混的一對，畫出 loss 與準確率曲線</CellRef>

<div class="takeaway mt-2">總準確率高，不代表每一類都好：交給工廠前，要說得出模型最常在哪裡出錯。</div>

<!--
★ 驗收（8 分）：一列一列對回第 5 頁的【驗收】。C1 用「混淆矩陣」算每一類的準確率：conf[真實, 預測]，對角線是答對的。
常見的搞混是長得像的類別（例如貓和狗），實際是哪一對待 T4 實跑確認；請學員自己看圖說出為什麼會像。
未達標時一次只改一件事（例如多訓練幾個 epoch），再跑一次比較。
學員跟做：C1 約 2 分。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">05 · Ship（交付）</div>

# 存檔：只存權重（state_dict）

```python
torch.save(model.state_dict(), "cifar_cnn.pt")     # 存：一包「參數名稱 → 數值」

model2 = Net().to(device)                          # 先建同樣的類別
model2.load_state_dict(torch.load("cifar_cnn.pt", map_location=device))  # 再放進去
```

<div class="node mt-3" style="font-size:17px"><strong>state_dict 就是 L03a 的葉節點</strong><small><code>model.parameters()</code> 是 optimizer 要更新的那些張量；state_dict 把它們的名字和數值存起來，例如 <code>features.0.weight</code>、<code>features.0.bias</code></small></div>

<CellRef id="C2" kind="todo">存檔，再建一個新的 <code>model2 = Net()</code> 並載回權重（三行）</CellRef>

<div class="expect">寫對時：<code>✅ 載回後準確率和原本一樣</code>、<code>state_dict 的前三個名字： ['features.0.weight', 'features.0.bias', 'features.2.weight']</code>（名字由 Net 的結構決定）</div>

<!--
★ 存檔（4 分）：state_dict 只有數字，沒有程式；載入時要先有同樣的 Net 類別。L04 會再加上「優化器狀態＋epoch」，做成可以斷線續訓的檢查點。
名字裡的 0、2 是 nn.Sequential 裡的位置：features.0 是第一個 Conv2d，features.1 是 ReLU（沒有參數，所以不在 state_dict 裡）。
學員跟做：C2 寫約 2 分。
-->

---

<div class="eyebrow">附錄 · 選修</div>

# Broadcasting（廣播）：shape 不同也能相減

```python
x = torch.rand(64, 3, 32, 32)
mean = torch.tensor([0.49, 0.48, 0.45]).view(3, 1, 1)   # [3, 1, 1]
x_norm = x - mean     # [64, 3, 32, 32]：mean 自動「複製」到每張圖、每個像素
```

<div class="takeaway mt-4">從最後一維往前對齊；大小是 1 的維度會自動延伸。</div>

<!--
○ Broadcasting（3 分）：NumPy 的規則相同。0.49 等數字只是示範用的平均值，不是 CIFAR-10 的實際統計。
-->

---

<div class="eyebrow">附錄 · 選修</div>

# 加碼：用梯度下降找平均值

<div class="grid grid-cols-[1.2fr_1fr] gap-5 mt-1">
<div>

```python
data = torch.randn(1000) * 2 + 5
mu = torch.zeros(1, requires_grad=True)
opt = torch.optim.SGD([mu], lr=0.1)
for step in range(100):
    loss = ((data - mu) ** 2).mean()
    opt.zero_grad(); loss.backward(); opt.step()
```

</div>
<div style="font-size:18px">

- 讓平方誤差最小的 μ，就是資料平均
- 假設資料是常態分布時，這也是「讓資料出現機率最大」（最大概似，maximum likelihood）的最簡單例子
- 今天 B1 的 CrossEntropyLoss 就是同一個想法（L18 再用一次）

</div>
</div>

<div class="takeaway mt-2">「找參數讓資料最像模型會產生的」——這就是訓練生成模型的核心。</div>

<CellRef id="C3" kind="run">選做：印出梯度下降找到的 μ 和資料平均，兩個應該很接近</CellRef>

<div class="expect">本機 CPU 煙霧測試（research/lab-runs.md 2026-12-02）：<code>梯度下降找到 μ = 5.003；資料平均 = 5.003</code>；T4 數字待實跑確認</div>

<!--
○ 最大概似的直覺（4 分）：不推導。mu 就是一個葉節點（L03a 第 15 頁），整個迴圈就是五行的縮小版。
學員跟做：C3 約 1 分（選做）。
-->

---

<div class="eyebrow">附錄 · 只認名字</div>

# PyTorch Lightning、Accelerate

<div class="grid grid-cols-2 gap-6 mt-4" style="font-size:18px">
<div class="node"><strong>PyTorch Lightning</strong><small>把訓練迴圈包起來，像 sklearn 的 <code>fit()</code></small></div>
<div class="node"><strong>Accelerate</strong><small>同一份迴圈在多張 GPU 或混合精度下執行</small></div>
</div>

<div class="takeaway mt-6">先會自己寫迴圈，再用工具省事；這門課不用它們。</div>

<!--
△ 備用（1 分）。
-->

---

<div class="eyebrow">總整理</div>

# 今天學到的概念鏈

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-4">
  <span class="chip">&#91;B, C, H, W&#93;</span><span class="arrow">→</span>
  <span class="chip">DataLoader</span><span class="arrow">→</span>
  <span class="chip">CNN（nn.Module）</span><span class="arrow">→</span>
  <span class="chip chip--primary">五行（L03a）</span><span class="arrow">→</span>
  <span class="chip">eval ＋ no_grad</span><span class="arrow">→</span>
  <span class="chip">驗收：KPI＋搞混的類別</span><span class="arrow">→</span>
  <span class="chip">state_dict</span>
</div>

<div class="takeaway mt-6">之後每個生成模型都用同一個迴圈，只換模型和損失函數。</div>

<!--
★ 總整理（2 分）。風險回顧：程式「跑得動」不代表「模型對」，一定要跑驗收表。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 1／2（iPAS 題型）：點選答案

<Mcq id="quiz1.q1" :n="1" :answer="1"
  :options="['[64, 32, 32, 3]', '[64, 3, 32, 32]', '[3, 64, 32, 32]', '[32, 32, 3, 64]']"
  :why="['這是畫圖（matplotlib、PIL）的通道在後；PyTorch 把 C 放在 H、W 前面。', '', '批次 B 永遠在第一維，DataLoader 一次給一整批。', '批次 B 永遠在第一維，通道 C 緊接在後。']"
  explain="PyTorch 是通道在前：批次、通道、高、寬。一批 64 張 CIFAR-10 是 [64, 3, 32, 32]。">
一批 64 張 32×32 的彩色圖，在 PyTorch 的 shape 是？
</Mcq>

<Mcq id="quiz1.q2" :n="2" :answer="2"
  :options="['[1, 32, 32, 32]', '[1, 3, 30, 30]', '[1, 32, 30, 30]', '[1, 32, 15, 15]']"
  :why="['沒有 padding，3×3 卷積每邊少 1，32 → 30。', '輸出通道是 Conv2d 的第二個數字：32。', '', '這是再經過 MaxPool2d(2) 之後的大小。']"
  explain="通道 3 → 32；沒有 padding，32 − 2 ＝ 30。">
<code>nn.Conv2d(3, 32, 3)</code> 接一張 &#91;1, 3, 32, 32&#93;（沒有 padding），輸出是？
</Mcq>

<FillClear group="quiz1" corner />

<!--
★ 檢核 1／2（2 分）：學員自己點；點錯會出現「再想想」和那個選項錯在哪。答案：1 B、2 C。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 2／2（iPAS 題型）：點選答案

<Mcq id="quiz2.q3" :n="3" :answer="1"
  :options="['沒有影響，eval() 只是讓它跑比較快', '準確率會忽高忽低，而且通常偏低', '會報錯', '模型會被重新訓練']"
  :why="['讓它跑比較快、省記憶體的是 no_grad；eval() 管的是 Dropout。', '', '不會報錯：Dropout 照樣在作用，只是結果不穩定。', 'eval() 不會更新參數；更新參數的是 optimizer.step()。']"
  explain="這個 Net 有 3 個 Dropout；沒有 eval()，每次評估都會隨機關掉一部分神經元。">
評估有 Dropout 的模型時，忘了 <code>model.eval()</code> 會怎樣？
</Mcq>

<Mcq id="quiz2.q4" :n="4" :answer="0"
  :options="['先建立同樣的 Net()，再 load_state_dict', '直接 torch.load 就能用', '重新訓練', '把資料轉成 NumPy']"
  :why="['', 'state_dict 只有數字，沒有架構；torch.load 回來的是一包「名稱 → 數值」。', '載入權重就是為了不用重新訓練。', '載入權重和資料格式無關。']"
  explain="state_dict 只存每個參數的名字和數值，不存架構；要先建立同一個類別的模型，再 load_state_dict()。">
只有 <code>cifar_cnn.pt</code>（state_dict），要怎麼載入？
</Mcq>

<FillClear group="quiz2" corner />

<!--
★ 檢核 2／2（2 分）。答案：3 B、4 A。
全部答案與理由：1 B、2 C、3 B、4 A。
-->

---
hostOnly: true
---

<div class="eyebrow">下一步</div>

# 下一堂 L04：斷線不怕、主管點得到

<div class="node node--primary mt-2">今天的分類器只存在 Colab 的記憶體裡。下一堂把它做成「斷線可以續訓」的檢查點，從 Hugging Face Hub 載模型、估算 VRAM，最後用 Gradio 做成主管點得到的網頁。</div>

<!--
★ 只給講師的託管版看。L04 用同一個 Net 重新訓練，不需要今天的 cifar_cnn.pt。
-->
