---
theme: default
title: 從 Keras 到 PyTorch
info: |
  生成式AI原理 · L03
  把 DL 課跑過的 CIFAR-10 CNN 從 Keras 搬到 PyTorch：Tensor、nn.Module、DataLoader、五行訓練迴圈、state_dict。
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
exportFilename: 03-keras-to-pytorch
layout: center
class: cover
---

<div class="eyebrow">生成式AI原理 · L03</div>

# 從 Keras 到 PyTorch

<p class="subtitle">同一個 CIFAR-10 CNN，換一個框架，自己寫訓練迴圈</p>

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-8">
  <span class="chip">為什麼搬</span><span class="arrow">→</span>
  <span class="chip">對照表</span><span class="arrow">→</span>
  <span class="chip">Tensor</span><span class="arrow">→</span>
  <span class="chip">nn.Module</span><span class="arrow">→</span>
  <span class="chip">五行迴圈</span><span class="arrow">→</span>
  <span class="chip">移植與驗收</span>
</div>

<!--
★ 開場（2 分）：這是一堂「橋接課」：不教新的 AI 概念，只把你會的東西換成 PyTorch 的寫法。之後每一個生成模型都用今天的迴圈訓練。
-->

---

<div class="eyebrow">00 · Frame（定義問題）</div>

# 工廠資訊組：分類器要搬家

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L03】部門：工廠資訊組<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>瑕疵分類器是 Keras 寫的，要接 Hugging Face 生態系得先搬到 PyTorch</dd>
    <dt>現況痛點</dt><dd>生成式工具（transformers、diffusers、peft、trl）都以 PyTorch 為主</dd>
    <dt>成功指標（KPI）</dt><dd>PyTorch 版測試準確率和 Keras 版差距在 ±2 個百分點內；存成 state_dict</dd>
    <dt>可用資料</dt><dd>CIFAR-10（代替公司的瑕疵影像；DL 課 LabDay3-2 用過）</dd>
    <dt>限制與法規</dt><dd>Colab T4；一堂課內訓練完</dd>
    <dt>為何現有工具不夠</dt><dd>Keras 的 <code>fit()</code> 把訓練迴圈藏起來；生成模型需要自己寫迴圈</dd>
  </dl>
</div>

<!--
★ 需求單（2 分）：KPI 是「和 Keras 版一樣好」，不是「越高越好」。搬家的驗收標準是行為一致。
-->

---

<div class="eyebrow">學習目標</div>

# 今天結束時，你能夠……

1. **對照** Keras 的每一步在 PyTorch 叫什麼
2. **預測**卷積網路每一層的輸出 shape（&#91;B, C, H, W&#93;），不靠 AI
3. **寫出並解釋**訓練一步的五行程式
4. **移植** LabDay3-2 的 CNN，比較準確率，存成 <code>state_dict</code>

<!--
★ 目標（1 分）。不教：PyTorch Lightning、分散式訓練、自訂 CUDA。
-->

---

<div class="eyebrow">00 · Frame</div>

# 為什麼要搬到 PyTorch？

<div class="grid grid-cols-4 gap-3 mt-4" style="font-size:18px">
  <div class="node node--primary"><strong>transformers</strong><small>LLM、Tokenizer<br><span class="nw">L02、D5</span></small></div>
  <div class="node node--primary"><strong>diffusers</strong><small>擴散模型<br><span class="nw">D3、D4</span></small></div>
  <div class="node node--primary"><strong>peft</strong><small>LoRA 微調<br><span class="nw">L15、L20</span></small></div>
  <div class="node node--primary"><strong>trl</strong><small>LLM 微調<br><span class="nw">L20</span></small></div>
</div>

<div class="node mt-5" style="font-size:18px"><strong>PyTorch</strong><small>這四個套件的模型都是 <code>torch.nn.Module</code>；訓練、微調都寫 PyTorch 迴圈</small></div>

<div class="takeaway mt-5">不是 Keras 不好，而是這門課要用的生成式工具都建在 PyTorch 上。</div>

<div class="src">回顧：DL pp.36–37（TF 與 PyTorch 比較）、pp.94–97（PyTorch 附錄）；套件文件見 research/sources.md S1–S4</div>

<!--
★ 為什麼（3 分）：L02 已經用過 transformers 和 diffusers，學員看過 torch_dtype、.to("cuda")——今天把這些看懂。
-->

---

<div class="eyebrow">01 · Try（先用現成的）· Lab L1-3 · 跟著做</div>

# 跟著投影片，一格一格搬家

<div class="grid grid-cols-2 gap-6" style="font-size:18px">
<div>

**開始前**
1. Open in Colab：`lab03-keras-to-pytorch.ipynb`
2. 執行階段類型 → **T4 GPU**
3. 找格子左上角的 `# ▶ 代號`

</div>
<div>

**Specify**
- 【目標】把 LabDay3-2 的 CNN 搬到 PyTorch
- 【限制】架構、epoch 數、batch 大小和 Keras 版一樣
- 【驗收】逐層 shape 對、loss 下降、準確率差距 ≤ 2 個百分點、存檔載回不變

</div>
</div>

<div class="muted mt-1" style="font-size:16px">「寫」的格只有 A4、A5、B1：複製提示框給 AI agent，寫完逐行讀懂；卡住開 <code>-solution.ipynb</code>。</div>

<CellRef id="S1" kind="run">環境：確認印出 <code>device: cuda | Tesla T4</code></CellRef>

<div class="expect">待 T4 實跑確認（本機 CPU 版會印出 <code>device: cpu</code>，那時把 <code>EPOCHS</code> 改成 1）</div>

<!--
★ 開始（3 分）：先確認每位學員都看到 T4，再講三個「寫」的格（A4、A5、B1）。跟著做的規則：一頁一格，做完再翻頁。
驗收寫在執行前（Specify）：最後的稽核頁會一條一條對回這四項。
學員跟做：S1 約 2 分（開 Colab、換 T4、執行）。
-->

---

<div class="eyebrow">01 · Try（先用現成的）</div>

# 先回顧：你在 DL 課跑過的 Keras 版

```python
model = keras.Sequential([
    keras.Input((32, 32, 3)),
    layers.Conv2D(32, 3, padding="same", activation="relu"),
    layers.Conv2D(32, 3, activation="relu"), layers.MaxPooling2D(),
    layers.Conv2D(64, 3, padding="same", activation="relu"),
    layers.Conv2D(64, 3, activation="relu"), layers.MaxPooling2D(),
    layers.Flatten(), layers.Dense(512, activation="relu"), layers.Dense(10)])
model.compile(optimizer="adam", loss=..., metrics=["accuracy"])
model.fit(x_train, y_train, batch_size=64, epochs=10)
```

<div class="takeaway mt-2">你已經會每一步；只是 <code>fit()</code> 一行把「訓練迴圈」藏起來了。</div>

<CellRef id="A1" kind="run">Keras 參考值：把 DL 課的測試準確率填進 <code>KERAS_ACC</code>；沒有的話把 <code>RUN_KERAS</code> 改成 True（多花幾分鐘）</CellRef>

<div class="src">回顧：DL pp.38–55（CNN）、LabDay3-2；Dropout 省略未列</div>

<!--
★ 回顧（4 分）：請學員打開自己 DL 課的 LabDay3-2，對照層數。若不同，筆記本 A5 的 Net 與 A1 的 Keras 參考版要一起改。
這一頁是「已經會的」，不要重講 CNN（R-C11）。
A1：建議填自己 DL 課的準確率；現場訓練 Keras 版的時間待實測，會卡住後面的格子（Colab 一次跑一格）。
學員跟做：A1 約 1 分（只填數字時）。
-->

---

<div class="eyebrow">02 · Open（打開黑盒子）</div>

# Keras ↔ PyTorch 對照表

<table style="font-size:18px">
<thead><tr><th style="width:26%">要做的事</th><th style="width:34%">Keras</th><th>PyTorch</th></tr></thead>
<tbody>
<tr><td>資料</td><td>NumPy 陣列 <code>x_train</code></td><td><code>Dataset</code> ＋ <code>DataLoader</code></td></tr>
<tr><td>定義模型</td><td><code>Sequential</code>／繼承 <code>keras.Model</code></td><td>繼承 <code>nn.Module</code></td></tr>
<tr><td>損失函數</td><td><code>compile(loss=...)</code></td><td><code>loss_fn = nn.CrossEntropyLoss()</code></td></tr>
<tr><td>優化器</td><td><code>compile(optimizer="adam")</code></td><td><code>torch.optim.Adam(model.parameters())</code></td></tr>
<tr><td>訓練</td><td><code>fit()</code></td><td><strong>自己寫迴圈</strong>（五行）</td></tr>
<tr><td>評估</td><td><code>evaluate()</code></td><td><code>model.eval()</code> ＋ <code>torch.no_grad()</code></td></tr>
<tr><td>存檔</td><td><code>model.save()</code></td><td><code>torch.save(model.state_dict())</code></td></tr>
</tbody>
</table>

<div class="takeaway mt-3">只有「訓練」那一列差最多：Keras 一行，PyTorch 自己寫。</div>

<div class="src">回顧：DL pp.16–33（Keras 訓練流程）</div>

<!--
★ 對照表（5 分）：這張表就是今天的地圖，後面每一頁對應一列。Lab 的稽核也照這張表一列一列檢查。
-->

---

<div class="eyebrow">02 · Open · Tensor</div>

# Tensor：資料和模型要在同一個 device

<div class="grid grid-cols-[1.15fr_1fr] gap-6 mt-1">
<div>

```python
x = torch.rand(64, 3, 32, 32)
x.dtype, x.device     # float32, cpu
x = x.to("cuda")      # 搬到 GPU
model = Net().to("cuda")   # Net 在下一頁定義
y = model(x)          # 兩個都在 cuda 才能算
```

</div>
<div style="font-size:18px">

- **dtype**：每個數字怎麼存（float32、float16）
- **device（裝置）**：放在哪裡算（cpu、cuda）
- <code>.to(...)</code> 讀作「搬到……」

<div class="node node--warm mt-3"><strong>最常見的錯誤</strong><small>Expected all tensors to be on the same device → 有東西忘了 <code>.to(device)</code></small></div>

</div>
</div>

<div class="takeaway mt-2">Keras 自動決定 GPU；PyTorch 要你自己把模型和每個 batch 搬過去。</div>

<CellRef id="A2" kind="run">建立 tensor、搬到 GPU，再故意讓模型在 GPU、資料留在 CPU，看錯誤訊息</CellRef>

<div class="src">回顧：Vibe 12a（shape、dtype）</div>

<!--
★ Tensor（5 分）：tensor 和 NumPy 陣列幾乎一樣，多了 device 與自動微分。A2 的後半故意出錯：模型在 cuda、資料在 cpu，看錯誤訊息怎麼寫（實際訊息待 T4 實跑確認）。在 CPU 上不會出錯，A2 會印出說明。
學員跟做：A2 約 2 分。
-->

---

<div class="eyebrow">02 · Open · 通道順序</div>

# 通道放哪裡？Keras 放最後，PyTorch 放前面

<div class="grid grid-cols-2 gap-8 mt-4" style="font-size:19px">
<div class="node"><strong>Keras：&#91;B, H, W, C&#93;</strong><small>&#91;64, 32, 32, 3&#93;：64 張、32×32、3 個顏色通道</small></div>
<div class="node node--primary"><strong>PyTorch：&#91;B, C, H, W&#93;</strong><small>&#91;64, 3, 32, 32&#93;：通道排在高寬前面</small></div>
</div>

```python
x = x.permute(0, 3, 1, 2)   # [B,H,W,C] → [B,C,H,W]：把第 3 維搬到第 1 維
```

<div class="node mt-3" style="font-size:18px"><strong><code>transforms.ToTensor()</code> 一次做兩件事</strong><small>HWC → CHW，0–255 → 0–1（等於 Keras 版的 <code>/255.0</code>）</small></div>

<div class="takeaway mt-2">同一張圖，只是軸的順序不同；看到 shape 先問「通道在哪一維」。</div>

<CellRef id="A3" kind="run"><code>permute</code> 前後各印一次 shape：(64, 32, 32, 3) → (64, 3, 32, 32)</CellRef>

<!--
★ 通道（4 分）：B 讀作 batch、C 通道、H 高、W 寬。之後所有影像模型（AE、U-Net、擴散）都用 [B, C, H, W]。
A3 的兩個 shape 由 permute 的規則決定，不是實跑數字。
學員跟做：A3 約 1 分。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">02 · Open · 資料</div>

# Dataset 與 DataLoader：取代 <code>fit(batch_size=…)</code>

<div class="grid grid-cols-[1.25fr_1fr] gap-5 mt-1">
<div>

```python
tf = transforms.ToTensor()
train_ds = datasets.CIFAR10("data/download", train=True,
                            download=True, transform=tf)
# A4 的 TODO
train_loader = DataLoader(train_ds, batch_size=BATCH,
                          shuffle=True, num_workers=2)
test_loader = DataLoader(test_ds, batch_size=256,
                         shuffle=False, num_workers=2)
```

</div>
<div style="font-size:18px">

- **Dataset**：第 i 筆資料是什麼（一張圖＋標籤）
- **DataLoader**：一次拿一批、打亂順序
- <code>shuffle=True</code> 只給訓練集

</div>
</div>

<CellRef id="A4" kind="todo" prompt>在 A4 格的 TODO 建立兩個 DataLoader：train_loader 用 train_ds、batch_size=BATCH、shuffle=True；test_loader 用 test_ds、batch_size=256、shuffle=False；兩個都設 num_workers=2。只改 A4 的 TODO，逐行用中文註解。</CellRef>

<div class="expect">執行後應印出 <code>x (64, 3, 32, 32) torch.float32 | y (64,) torch.int64</code>，像素範圍 0 到 1（shape 由程式決定；第一次下載 CIFAR-10 的時間待 T4 實跑確認）</div>

<!--
★ DataLoader（5 分）：這裡用 torchvision 現成的 Dataset。之後 D2 會自己寫一個讀 PCB 影像的 Dataset。
A4 第一次執行會下載 CIFAR-10（約 170 MB）。印出的像素範圍 0 到 1，就是 ToTensor 做了 /255。
學員跟做：A4 寫約 4 分（含讀懂 agent 寫的程式、等下載）。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">02 · Open · nn.Module</div>

# nn.Module：和繼承 keras.Model 一樣

<div class="grid grid-cols-[1.25fr_1fr] gap-5 mt-1">
<div>

```python
class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1), nn.ReLU(),
            nn.Conv2d(32, 32, 3), nn.ReLU(), ...)
        self.classifier = nn.Sequential(
            nn.Flatten(), nn.Linear(64*6*6, 512),
            nn.ReLU(), nn.Linear(512, 10))
    def forward(self, x):
        return self.classifier(self.features(x))
```

</div>
<div style="font-size:18px">

- `__init__`：**建**好每一層
- `forward`：**接**線，資料怎麼流
- `Conv2d(3, 32, 3)` 讀作「輸入 3 通道、輸出 32 通道、3×3 卷積核」
- `padding=1` ＝ Keras 的 `"same"`（3×3、stride 1 時）

</div>
</div>

<div class="takeaway mt-2">PyTorch 的卷積要寫「輸入通道數」；Keras 會自己推。</div>

<div class="src">回顧：DL p.20（繼承 keras.Model）、Vibe 13（類別）</div>

<!--
★ nn.Module（4 分）：64*6*6 從哪來？後面的練習自己推。Dropout 在這頁省略，下一頁有完整的版本。
常見誤解：以為呼叫 model.forward(x)——應該寫 model(x)，PyTorch 會自動呼叫 forward。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">02 · Open · nn.Module</div>

# 寫 Net：照 Keras 版一層一層對

<div class="grid grid-cols-[1.1fr_1fr] gap-5 mt-1">
<div>

```python
# A5：Net.__init__ 裡的 TODO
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
self.classifier = nn.Sequential(
    nn.Flatten(),
    nn.Linear(64 * 6 * 6, 512),
    nn.ReLU(), nn.Dropout(0.5),
    nn.Linear(512, 10))
```

<div class="muted mt-2" style="font-size:17px">Keras 的 <code>padding="same"</code> → <code>padding=1</code>；三個 Dropout 都要寫，少一個準確率就對不起來</div>

</div>
</div>

<CellRef id="A5" kind="todo" prompt>在 A5 格 Net 的 __init__ 用 nn.Sequential 建立 self.features 和 self.classifier，層數、通道、Dropout 都要和 A1 的 Keras 模型一樣（Keras 的 "same" 用 padding=1；Flatten 之後是 nn.Linear(64 * 6 * 6, 512)）。只改 A5 的 TODO，逐行用中文註解這一層做什麼，不要寫 shape。</CellRef>

<div class="takeaway mt-2">寫好、讀懂，<strong>先別按執行</strong>：下一頁先預測每一層的 shape，再跑 A5 對答案。</div>

<!--
★ 寫 Net（2 分講解）：左右兩段就是 A1 的 Keras 模型一層一層翻過來。提示框請 agent「不要寫 shape」：shape 是下一頁練習的答案。
常見錯誤：agent 少寫 Dropout（投影片上一頁就省略了），模型照樣跑得動，但準確率和 Keras 版對不起來——稽核頁會抓到。
學員跟做：A5 寫約 4 分；執行在下一頁。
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
<tr><td>第二個卷積區塊（同樣 3 層）</td><td class="blank"><FillIn id="shape.p2" /></td><td class="blank"><FillIn id="shape.p2-real" /></td></tr>
<tr><td><code>Flatten()</code></td><td class="blank"><FillIn id="shape.flat" hint="例：[64, 某個乘積]……" /></td><td class="blank"><FillIn id="shape.flat-real" /></td></tr>
<tr><td><code>Linear(…, 512)</code> → <code>Linear(512, 10)</code></td><td class="blank"><FillIn id="shape.out" /></td><td class="blank"><FillIn id="shape.out-real" /></td></tr>
</tbody>
</table>

<FillClear group="shape" corner />

<CellRef id="A5" kind="run">表填完再跑：逐層印出 shape 與參數量，填進「實際」那一欄</CellRef>

<!--
★ 無 AI 檢核點（10 分）：先手算，再執行 A5，它會逐層印出 shape 與參數量（本機 CPU 測過：1,250,858）。不收回。
目的：自己推出 64*6*6 = 2304 從哪裡來——這是移植時最常寫錯的數字。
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
★ 解答（3 分）：這些是由卷積規則算出來的，執行筆記本會印出同樣的 shape（講師實跑時再確認一次）。
-->


---
codeCopy: false
class: code-locked
---

<div class="eyebrow">03 · Adapt（調成我們的）· 訓練迴圈</div>

# 訓練一步＝五行程式

<div class="grid grid-cols-[1.05fr_1.2fr] gap-5 mt-1">
<div>

```python
for x, y in train_loader:
    x, y = x.to(device), y.to(device)
    logits = model(x)            # ①
    loss = loss_fn(logits, y)    # ②
    optimizer.zero_grad()        # ③
    loss.backward()              # ④
    optimizer.step()             # ⑤
```

</div>
<div style="font-size:18px">

1. **forward**：「模型看這批圖，給 10 類分數」
2. **loss**：「和正確答案差多少」
3. **zero_grad**：「把上一批的梯度清掉」
4. **backward**：「算出每個參數該往哪裡調、調多少」
5. **step**：「照梯度真的調一點」

</div>
</div>

<div class="takeaway mt-2">Keras 的 <code>fit()</code> 每一批都在做這五件事；PyTorch 讓你看見、也讓你改。</div>

<CellRef id="B1" kind="todo" prompt>在 B1 格 train_one_epoch 迴圈的 TODO 寫五行：logits = model(x)、loss = loss_fn(logits, y)、optimizer.zero_grad()、loss.backward()、optimizer.step()。變數名稱用 loss。只改 B1 的 TODO，逐行用中文註解。</CellRef>

<div class="src">回顧：DL pp.25–27（損失與反向傳播）</div>

<!--
★ 五行（8 分）：一行一行用中文唸。強調：生成模型的訓練只會改①②（模型和損失不同），③④⑤永遠一樣。L05 的 AE 會直接重用這個迴圈。
B1 只定義函式，執行後只印「train_one_epoch 定義好了」；真正的訓練在 B4。
學員跟做：B1 寫約 4 分。
-->

---

<div class="eyebrow">03 · Adapt · 常見錯誤</div>

# 忘了 <code>zero_grad()</code>：梯度會一直加上去

<div class="flex items-center gap-4 mt-4" style="font-size:19px">
  <div class="node" style="width:30%"><strong>第一次 backward</strong><small>某個參數的梯度 ＝ g</small></div><span class="arrow">→</span>
  <div class="node node--warm" style="width:30%"><strong>沒清，再 backward</strong><small>同一批再算一次：梯度 ＝ g ＋ g ＝ 2g</small></div><span class="arrow">→</span>
  <div class="node node--warm" style="width:30%"><strong>結果</strong><small>梯度變成過去所有批次的總和，方向被舊批次帶偏，訓練變差</small></div>
</div>

<CellRef id="B2" kind="run">同一批 8 張圖，連做兩次 backward，看最後一層 bias 的梯度</CellRef>

```text
第一次 backward 後：-0.149505
沒有 zero_grad 再一次：-0.299010（約為 2 倍＝梯度被加總了）
```

<div class="takeaway mt-2">PyTorch 預設把梯度「累加」；每一批開始前都要清空。</div>

<div class="src">實跑：改版前的筆記本，seed 0，本機 CPU（torch 2.15.0，2026-11-26）；你的數字會不同（隨機初始化），但第二個一定是第一個的 2 倍。B2 的 T4 輸出待實跑確認</div>

<!--
★ 常見錯誤（4 分）：B2 用同一批資料做兩次 backward 印出梯度。-0.149505 → -0.299010，剛好兩倍：第二次的梯度直接加在第一次上面。這個設計是故意的（有時要累加梯度來模擬大 batch），所以不會報錯——更危險。
上面的數字是改版前（格子順序不同）的本機實跑，學員看到的數字一定不一樣；請他們自己算第二個除以第一個。
學員跟做：B2 約 1 分。
-->

---

<div class="eyebrow">03 · Adapt · 評估</div>

# 評估前：<code>model.eval()</code> ＋ <code>torch.no_grad()</code>

<div class="grid grid-cols-[1.2fr_1fr] gap-5 mt-1">
<div>

```python
@torch.no_grad()          # 整個函式不記錄梯度
def evaluate(model, loader):
    model.eval()          # 關掉 Dropout
    correct = 0
    for x, y in loader:
        x, y = x.to(device), y.to(device)
        correct += (model(x).argmax(1) == y).sum().item()
    return correct / len(loader.dataset)
```

</div>
<div style="font-size:18px">

- <code>model.eval()</code>：Dropout 不再隨機丟、BatchNorm 用固定統計值
- <code>no_grad()</code>：不記錄計算過程 → 省記憶體、較快
- <code>@</code> 是**裝飾器**（decorator）：把整個函式包在 <code>no_grad</code> 裡

</div>
</div>

<div class="takeaway mt-2">忘了 <code>eval()</code>：準確率會忽高忽低；訓練時記得切回 <code>model.train()</code>。</div>

<CellRef id="B3" kind="read">對照左邊讀 <code>evaluate</code>，再執行：還沒訓練的模型，準確率應該在 0.1 左右（10 類亂猜）</CellRef>

<!--
★ 評估（5 分）：裝飾器第一次出現，就照右邊那句解釋，不展開語法細節。
B3 印出還沒訓練的準確率，約 0.1（10 類亂猜的期望值；實際數字待 T4 實跑確認）。這個數字是下一頁訓練的起點。
學員跟做：B3 約 1 分。
-->

---

<div class="eyebrow">03 · Adapt · 訓練</div>

# 開始訓練：一個 epoch 一行

```python
for epoch in range(1, EPOCHS + 1):
    tr_loss = train_one_epoch(model, train_loader)   # B1：五行跑完整個訓練集
    acc = evaluate(model, test_loader)               # B3：eval ＋ no_grad
    print(f"epoch {epoch:2d}  train loss {tr_loss:.3f}  test acc {acc:.3f}")
```

<CellRef id="B4" kind="run">訓練 10 個 epoch：每行印出 train loss、test acc 和累計秒數</CellRef>

<div class="expect">待 T4 實跑確認：每 epoch 秒數與最後的準確率。該看到的趨勢：train loss 一行比一行小，test acc 從 B3 的 0.1 左右往上</div>

<div class="takeaway mt-3">這幾行就是 Keras 的 <code>fit(epochs=10)</code>；之後每個生成模型的訓練格都長這樣。</div>

<!--
★ 訓練（2 分講解＋等訓練）：訓練時間待 T4 實測；等的時候讓學員回頭對照練習頁的 shape，或先讀下一頁的稽核表。
CPU 備案：S1 把 EPOCHS 改成 1。斷線：開 -solution.ipynb 看流程。
學員跟做：B4 執行，時間待實跑（講師課前實跑後填入）。
-->

---

<div class="eyebrow">04 · Measure（驗收）</div>

# Audit → Iterate：「跑得動」不等於「搬對了」

<table style="font-size:17px">
<thead><tr><th style="width:30%">稽核問題</th><th>具體動作</th><th style="width:30%">應該是</th></tr></thead>
<tbody>
<tr><td>架構一樣嗎？</td><td>對照 Keras 版每一層；比參數量（A5）</td><td>層數、通道、Dropout 都一樣；參數 1,250,858（本機已確認）</td></tr>
<tr><td>輸入範圍一樣嗎？</td><td>看 A4 印出的像素最小、最大值</td><td>0 到 1（和 <code>/255.0</code> 一樣）</td></tr>
<tr><td>loss 有下降嗎？</td><td>看 C1 的訓練曲線</td><td>每個 epoch 往下</td></tr>
<tr><td>評估有關 Dropout 嗎？</td><td>在 B3 找 <code>model.eval()</code></td><td>在 <code>evaluate</code> 裡</td></tr>
<tr><td>準確率差距？</td><td>看 C1 印出的差距</td><td>±2 個百分點內</td></tr>
</tbody>
</table>

<CellRef id="C1" kind="run">和 A1 的 Keras 參考值比較，畫出 loss 與準確率曲線</CellRef>

<div class="takeaway mt-2">差太多時一次只改一件事（例如補上 Dropout），再跑一次比較。</div>

<!--
★ 稽核（8 分）：一列一列對回第 5 頁的【驗收】。常見原因：Agent 少寫 Dropout、正規化方式不同（例如多做了 Normalize）、優化器學習率不同。
C1 沒有 Keras 參考值時會提醒回 A1 填。準確率與差距待 T4 實跑確認。
學員跟做：C1 約 2 分。
-->

---

<div class="eyebrow">05 · Ship（交付）</div>

# 存檔：只存權重（state_dict）

```python
torch.save(model.state_dict(), "cifar_cnn.pt")       # 存：一包「層名稱 → 權重」

model2 = Net().to(device)                            # 先建同樣的類別
model2.load_state_dict(torch.load("cifar_cnn.pt"))   # 再把權重放進去
```

<div class="takeaway mt-4">state_dict 只有數字，沒有程式；載入時要先有同樣的 <code>Net</code> 類別。</div>

<CellRef id="C2" kind="run">存檔、建新的 <code>Net</code>、載回權重，再評估一次：準確率要和 B4 最後一行一樣</CellRef>

<!--
★ 存檔（3 分）：對照 Keras 的 model.save() 會連架構一起存。L04 會再加上「優化器狀態＋epoch」，做成可以斷線續訓的檢查點。
請學員把 cifar_cnn.pt 下載或存到 Drive，L04 會用到。
學員跟做：C2 約 1 分。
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
○ Broadcasting（3 分）：NumPy 的規則相同（DL 課的 NumPy 範例常用到，但沒有正式講規則）。0.49 等數字只是示範用的平均值，不是 CIFAR-10 的實際統計。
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
- L18 的交叉熵是同一個想法

</div>
</div>

<div class="takeaway mt-2">「找參數讓資料最像模型會產生的」——這就是訓練生成模型的核心。</div>

<CellRef id="C3" kind="run">選做：印出梯度下降找到的 μ 和資料平均，兩個應該很接近</CellRef>

<!--
○ 最大概似的直覺（4 分）：不推導。C3 會印出找到的 μ 和資料平均，兩者應該很接近（本機 CPU 測過會收斂；T4 數字待實跑確認）。
學員跟做：C3 約 1 分（選做）。
-->

---

<div class="eyebrow">附錄 · 只認名字</div>

# PyTorch Lightning、Accelerate

<div class="grid grid-cols-2 gap-6 mt-4" style="font-size:18px">
<div class="node"><strong>PyTorch Lightning</strong><small>把訓練迴圈包起來，像 Keras 的 <code>fit()</code></small></div>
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
  <span class="chip">Tensor／device</span><span class="arrow">→</span>
  <span class="chip">&#91;B, C, H, W&#93;</span><span class="arrow">→</span>
  <span class="chip">nn.Module</span><span class="arrow">→</span>
  <span class="chip">DataLoader</span><span class="arrow">→</span>
  <span class="chip">五行迴圈</span><span class="arrow">→</span>
  <span class="chip">eval／no_grad</span><span class="arrow">→</span>
  <span class="chip">state_dict</span>
</div>

<div class="takeaway mt-6">之後每個生成模型都用同一個迴圈，只換模型和損失函數。</div>

<!--
★ 總整理（2 分）。風險回顧：Agent 寫的移植版「跑得動」不代表「搬對了」，一定要跑稽核表。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 1／2（iPAS 題型）：點選答案

<Mcq id="quiz1.q1" :n="1" :answer="1"
  :options="['[B, H, W, C]', '[B, C, H, W]', '[C, B, H, W]', '[H, W, C, B]']"
  :why="['這是 Keras 的 channels-last；搬到 PyTorch 要把 C 移到 H、W 前面。', '', '批次 B 永遠在第一維，DataLoader 一次給一整批。', '批次 B 永遠在第一維，通道 C 緊接在後。']"
  explain="PyTorch 是 channels-first：批次、通道、高、寬。一批 CIFAR-10 是 [B, 3, 32, 32]。">
PyTorch 影像 tensor 的慣用排列？
</Mcq>

<Mcq id="quiz1.q2" :n="2" :answer="2"
  :options="['loss.backward()', 'optimizer.step()', 'optimizer.zero_grad()', 'model.eval()']"
  :why="['backward() 是算梯度，而且會「加」到舊梯度上，這正是要先清掉的原因。', 'step() 是用梯度更新參數，不會清掉梯度。', '', 'eval() 是切換到評估模式，和清梯度無關。']"
  explain="PyTorch 的梯度會累加；每一批先 zero_grad()，再 backward()、step()。">
每一批訓練開始前要呼叫哪一個，避免梯度累加？
</Mcq>

<FillClear group="quiz1" corner />

<!--
★ 檢核 1／2（2 分）：學員自己點；點錯會出現「再想想」和那個選項錯在哪，可以再點一次。答案：1 B、2 C。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 2／2（iPAS 題型）：點選答案

<Mcq id="quiz2.q3" :n="3" :answer="1"
  :options="['開始訓練', '關閉 Dropout 等訓練專用行為', '刪除梯度', '存檔']"
  :why="['開始訓練要切回 model.train()。', '', '清梯度是 optimizer.zero_grad()；不算梯度是 torch.no_grad()。', '存檔是 torch.save(model.state_dict(), …)。']"
  explain="eval() 把 Dropout 關掉、BatchNorm 改用訓練時累積的統計值；評估和推論前都要呼叫。">
<code>model.eval()</code> 的作用？
</Mcq>

<Mcq id="quiz2.q4" :n="4" :answer="0"
  :options="['建立同樣架構的模型', '重新訓練', '安裝 Keras', '把資料轉成 NumPy']"
  :why="['', '載入權重就是為了不用重新訓練。', 'state_dict 是 PyTorch 的格式，和 Keras 無關。', '載入權重和資料格式無關。']"
  explain="state_dict 只存每一層的數字，不存架構；要先建立同一個類別的模型，再 load_state_dict()。">
載入 <code>state_dict</code> 前必須先做什麼？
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
★ 只給講師的託管版看。請學員保留 cifar_cnn.pt（下載或存到 Drive）。
-->
