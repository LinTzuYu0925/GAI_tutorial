---
theme: default
title: PyTorch 第一步
info: |
  生成式AI原理 · 單元 03a（課前自學）
  用學員會的 NumPy 與 sklearn 當起點：Tensor、計算圖、backward、zero_grad／no_grad／eval／item／detach、五行訓練、nn.Module。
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
exportFilename: 03a-pytorch-first-steps
layout: center
class: cover
---

<div class="eyebrow">生成式AI原理 · 單元 03a（課前自學）</div>

# PyTorch 第一步：張量怎麼記住梯度

<p class="subtitle">從你會的 NumPy 和 sklearn 出發，看懂之後每一堂的訓練程式</p>

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-8">
  <span class="chip">Tensor</span><span class="arrow">→</span>
  <span class="chip">計算圖</span><span class="arrow">→</span>
  <span class="chip">backward</span><span class="arrow">→</span>
  <span class="chip">不記帳的更新</span><span class="arrow">→</span>
  <span class="chip">五行</span><span class="arrow">→</span>
  <span class="chip">nn.Module</span>
</div>

<!--
★ 開場（1 分）：這是課前自學單元，第一天第三堂（L03）之前做完。L03 以後每一堂的訓練格，都是今天這幾個觀念的組合。
-->

---

<div class="eyebrow">00 · Frame（定義問題）</div>

# 品保課：感測器判 OK／NG

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L03a】部門：品保課<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>每台機器有「溫度」「振動」兩個感測值，要自動判 OK／NG</dd>
    <dt>現況痛點</dt><dd>sklearn 的 LogisticRegression 只畫得出<strong>直線</strong>，彎的分界判錯很多</dd>
    <dt>成功指標（KPI）</dt><dd>測試準確率贏過 LogisticRegression，而且你能說出每一行訓練程式在做什麼</dd>
    <dt>可用資料</dt><dd>合成感測資料：訓練 400 台、測試 200 台（筆記本內產生，固定 seed）</dd>
    <dt>限制與法規</dt><dd>自學；CPU 就夠（Colab 免費版或自己的電腦）</dd>
    <dt>為何現有工具不夠</dt><dd><code>fit()</code> 把訓練迴圈藏起來；之後的生成模型都要自己寫迴圈</dd>
  </dl>
</div>

<!--
★ 需求單（2 分）：KPI 有兩半。第一半是準確率；第二半才是這份自學的真正目的：看懂訓練程式。
-->

---

<div class="eyebrow">學習目標</div>

# 自學完，你能夠……

1. **轉換** NumPy 陣列與 Tensor，選對 dtype 和 device
2. **說明** forward 怎麼「邊算邊記帳」，`backward()` 怎麼倒著走這本帳；**手算**一個小例子，和 `.grad` 對答案
3. **解釋** `zero_grad()`、`torch.no_grad()`、`model.eval()`、`.item()`、`.detach()`、`requires_grad=False`（凍結）各自對計算圖做了什麼
4. **寫出**訓練一步的五行程式，包成 `nn.Module`，在測試資料上贏過 sklearn
5. **讀懂** L05（AE）和 L09（GAN）真正的訓練程式，逐行說出它在做什麼

<!--
★ 目標（1 分）。不教：CNN、影像、DataLoader、存檔（L03 教）；PyTorch Lightning。
第 5 個目標是整份自學的驗收：第 28、29 頁會拿真的程式來考。
-->

---

<div class="eyebrow">00 · Frame</div>

# sklearn 有 <code>fit()</code>，為什麼還要 PyTorch？

<div class="grid grid-cols-2 gap-5 mt-3" style="font-size:18px">
  <div class="node"><strong>sklearn：<code>model.fit(X, y)</code></strong><small>一行訓練完。迴圈、梯度、更新都在裡面，你改不到</small></div>
  <div class="node node--primary"><strong>PyTorch：迴圈自己寫</strong><small>每一步都看得到，也改得到</small></div>
</div>

<div class="mt-4" style="font-size:18px">之後的生成模型，都需要「改得到」：</div>

<div class="grid grid-cols-3 gap-3 mt-2" style="font-size:17px">
  <div class="node node--warm"><strong>GAN（L09）</strong><small>兩個模型、兩個 optimizer，輪流更新</small></div>
  <div class="node node--warm"><strong>Diffusion（L11）</strong><small>每一步先加噪音，再學著去掉</small></div>
  <div class="node node--warm"><strong>LoRA（L15）</strong><small>凍結大模型，只訓練一小部分</small></div>
</div>

<div class="takeaway mt-4">這門課的生成式工具都建在 PyTorch 上；大部分 Lab 自己寫迴圈，L20 的 SFTTrainer 只是把同一個迴圈包起來。</div>

<!--
★ 為什麼（3 分）：不是 sklearn 不好。sklearn 的模型「固定」；生成模型的訓練方式各不相同，只能自己寫迴圈。
-->

---

<div class="eyebrow">01 · Try（先用現成的）· Lab L1-3a · 自學</div>

# 怎麼自學這份投影片

<div class="grid grid-cols-2 gap-6" style="font-size:18px">
<div>

**開始前**
1. 學員網站按「在 Colab 開啟」：`lab03a-pytorch-first-steps.ipynb`
2. 不用換 GPU：CPU 就夠
3. 每一格左上角有 `# ▶ 代號`，投影片會告訴你跑哪一格

</div>
<div>

**三種格子**
- <strong>跑</strong>：直接執行，對照投影片
- <strong>寫</strong>：把 `...` 換成 1～5 行程式，下面會印 ✅ 或 ❌＋提示
- <strong>看</strong>：讀懂就好

卡住：`# 提示：` 那幾行可以交給 AI agent；最後才開 `-solution.ipynb`。

</div>
</div>

<CellRef id="S1" kind="run">環境與小工具：印出 torch 版本與 device</CellRef>

<div class="expect">實跑輸出（materials/outputs/S1.txt）：<code>torch 2.15.0+cpu | device cpu</code>（本機 CPU 實跑；Colab 的版本號會不同）</div>

<!--
★ 開始（4 分）：S1 定義四個小工具，不用讀懂：check（自我檢查）、show_error（示範錯誤訊息）、print_graph（印出計算圖）、plot_boundary（畫分界）。
在 Colab 上第一次執行會花約 30 秒安裝中文字型。
學員跟做：S1 約 3 分。
-->

---

<div class="eyebrow">01 · Try（先用現成的）</div>

# 先看資料：兩個感測值、兩種結果

<div class="grid grid-cols-[1fr_1.1fr] gap-6 items-center">
<div>

<img src="/lab-A1.png" class="photo" style="max-height:290px;width:auto;margin:0 auto" alt="訓練資料散布圖：藍色 OK、紅色 NG，兩群呈交錯的彎月形" />

</div>
<div style="font-size:18px">

- 每一點是一台機器：橫軸溫度、縱軸振動
- 藍＝OK（0）、紅＝NG（1）
- 兩個值已經**標準化**（平均 0、標準差 1），就像 sklearn 的 `StandardScaler`
- 注意：兩群是**彎的**，一條直線切不乾淨

</div>
</div>

<CellRef id="A1" kind="run">產生 600 台機器的資料，分成訓練 400、測試 200，畫散布圖</CellRef>

<div class="expect">實跑輸出（materials/outputs/A1.txt）：<code>X_train (400, 2) float64 | y_train (400,) int64</code></div>

<!--
★ 資料（3 分）：資料是合成的（兩個交錯的彎月形加上雜訊），所以每個人跑出來都一樣。先記住 X_train 的 dtype 是 float64：第 10 頁會用到。
學員跟做：A1 約 1 分。
-->

---

<div class="eyebrow">01 · Try（先用現成的）</div>

# 用你會的 sklearn 先做一次

<div class="grid grid-cols-[1fr_1.1fr] gap-6 items-center">
<div>

<img src="/lab-A2.png" class="photo" style="max-height:270px;width:auto;margin:0 auto" alt="LogisticRegression 的直線分界與測試資料" />

</div>
<div style="font-size:18px">

```python
sk = LogisticRegression().fit(X_train, y_train)
sk_acc = sk.score(X_test, y_test)
```

- 測試準確率 **0.890**
- 分界是一條**直線**：彎進去的那些點都判錯

</div>
</div>

<CellRef id="A2" kind="run">sklearn LogisticRegression：測試準確率與分界圖</CellRef>

<div class="takeaway mt-2">0.890 是要贏的基準：先用 PyTorch 手寫出同樣的模型，再加一層贏過它。</div>

<!--
★ 基準（3 分）：這是學員會的東西。強調：fit() 一行完成，看不到裡面。今天要打開它。
學員跟做：A2 約 1 分。
-->

---

<div class="eyebrow">02 · Open（打開黑盒子）· Tensor</div>

# Tensor ＝ NumPy 陣列 ＋ 梯度追蹤 ＋ 裝置

<div class="flex flex-col gap-3 mt-3" style="font-size:18px">
  <div class="node node--primary"><strong>① 資料（和 NumPy 一樣）</strong><small>shape、dtype、數值、索引、<code>@</code> 矩陣乘法……你在 NumPy 會的，這裡幾乎都一樣 → 第 9、10 頁</small></div>
  <div class="node node--secondary"><strong>② 梯度追蹤（NumPy 沒有）</strong><small><code>requires_grad=True</code> 的張量，會記住「自己是怎麼被算出來的」（<code>grad_fn</code>），算完 <code>backward()</code> 後把梯度放在 <code>.grad</code> → 第 12～22 頁</small></div>
  <div class="node node--warm"><strong>③ 裝置（NumPy 沒有）</strong><small>放在 CPU 還是 GPU（<code>"cpu"</code>／<code>"cuda"</code>）→ 第 11 頁</small></div>
</div>

<div class="grid grid-cols-3 gap-3 mt-4" style="font-size:16px">
  <div class="pass-box">① 在訓練裡：裝一批資料、模型的權重</div>
  <div class="pass-box">② 在訓練裡：讓 <code>backward()</code> 自動算出每個權重該怎麼調</div>
  <div class="pass-box">③ 在訓練裡：放上 T4 GPU，算得快</div>
</div>

<!--
★ 總覽（3 分）：這一頁是接下來 13 頁的地圖。①是學員已經會的；②是今天的重點；③是一個習慣。
Tensor（張量）就是「多維陣列」；第一次看到這個詞的學員，把它當成 NumPy 的 ndarray 就好。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">02 · Open · Tensor · ① 資料</div>

# 和 NumPy 幾乎一樣

<table class="tight vlines" style="font-size:16.5px">
<thead><tr><th style="width:16%">要做的事</th><th>NumPy</th><th>PyTorch</th><th style="width:22%">實跑結果（兩邊一樣）</th></tr></thead>
<tbody>
<tr><td>形狀</td><td><code>a.shape</code></td><td><code>t.shape</code></td><td><code>(2, 2)</code></td></tr>
<tr><td>取一欄</td><td><code>a[:, 0]</code></td><td><code>t[:, 0]</code></td><td><code>[1, 3]</code></td></tr>
<tr><td>矩陣乘法</td><td><code>a @ a</code></td><td><code>t @ t</code></td><td><code>[[7, 10], [15, 22]]</code></td></tr>
<tr><td>加總</td><td><code>a.sum(<b class="key">axis</b>=0)</code></td><td><code>t.sum(<b class="key">dim</b>=0)</code></td><td><code>[4, 6]</code></td></tr>
<tr><td>換型別</td><td><code>a.<b class="key">astype</b>(np.float32)</code></td><td><code>t.<b class="key">to</b>(torch.float32)</code></td><td>—</td></tr>
<tr><td>轉成 Tensor</td><td colspan="2"><code>torch.from_numpy(X_train)</code>（共用同一塊記憶體）</td><td>dtype：<code>float64</code></td></tr>
<tr><td>轉回 NumPy</td><td colspan="2"><code>t.numpy()</code>；會記梯度的要先 <code>t.detach().cpu().numpy()</code></td><td>—</td></tr>
</tbody>
</table>

<CellRef id="A3" kind="run">同一組運算，NumPy 和 PyTorch 各做一次</CellRef>

<div class="expect">實跑輸出（materials/outputs/A3.txt）：<code>RuntimeError: Can't call numpy() on Tensor that requires grad. Use tensor.detach().numpy() instead.</code></div>

<!--
★ 和 NumPy 一樣（5 分）：只有標黃的名字不同：axis → dim、astype → to。
最後一列先記住樣子就好：會記梯度的張量要 detach 才能轉回 NumPy（為什麼，第 22 頁講）。之後畫圖時常看到 .detach().cpu().numpy() 這一串：detach 剪斷記帳、cpu 搬回 CPU、numpy 轉成陣列。
學員跟做：A3 約 2 分。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">02 · Open · Tensor · ① 資料</div>

# dtype：第一個陷阱

<div class="grid grid-cols-[1.2fr_1fr] gap-5 mt-1">
<div>

```python
layer = nn.Linear(2, 2)          # PyTorch 的層用 float32
layer(torch.from_numpy(X_train)) # X_train 是 float64
```

<div class="expect mt-1">實跑（A4.txt）：<code>RuntimeError: mat1 and mat2 must have the same dtype, but got Double and Float</code></div>

<div class="muted mt-2" style="font-size:15px">Double ＝ float64、Float ＝ float32</div>

</div>
<div>

<table class="tight vlines" style="font-size:16.5px">
<thead><tr><th>張量</th><th>形狀</th><th>dtype</th></tr></thead>
<tbody>
<tr><td><code>X_train_t</code>（特徵）</td><td class="nw">&#91;400, 2&#93;</td><td><code>float32</code>（<code>.float()</code>）</td></tr>
<tr><td><code>y_train_t</code>（類別）</td><td>&#91;400&#93;</td><td><code>int64</code>（<code>.long()</code>）</td></tr>
</tbody>
</table>

<div class="muted mt-2" style="font-size:15px">CrossEntropy 的類別標籤一定要是整數（long）</div>

</div>
</div>

<CellRef id="A4" kind="todo">把 <code>X_train</code> 轉成 float32 的 <code>X_train_t</code>、<code>y_train</code> 轉成 int64 的 <code>y_train_t</code>（各一行：<code>torch.from_numpy(…)</code> 後面接 <code>.float()</code> 或 <code>.long()</code>）</CellRef>

<div class="expect">寫對時（A4.txt）：<code>✅ X_train_t 是 float32、形狀 [400, 2]</code>　<code>✅ y_train_t 是 int64、形狀 [400]</code></div>

<!--
★ dtype（5 分）：NumPy 預設 float64；PyTorch 的層預設 float32（GPU 上 float32 快很多，也省一半記憶體）。之後在 L02、L14 看到 torch_dtype=torch.float16，就是同一件事：選每個數字用幾個位元。
學員跟做：A4 寫約 3 分。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">02 · Open · Tensor · ③ 裝置</div>

# device：資料和模型要在同一個地方

<div class="grid grid-cols-[1.1fr_1fr] gap-5 mt-1">
<div>

```python
device = "cuda" if torch.cuda.is_available() else "cpu"
x = x.to(device)        # 回傳新的張量：一定要接回來
model = model.to(device)
```

<div class="node node--warm mt-2" style="font-size:15px"><strong>在 GPU 上混用 CPU 張量</strong><small>錯誤訊息開頭是 <code>Expected all tensors to be on the same device</code>（示意：本機 CPU 無法觸發，待 Colab GPU 實跑確認）</small></div>

</div>
<div>

<Mcq id="dev.q1" :answer="1"
  :options="['GPU', 'CPU', '看情況']"
  :why="['.to() 回傳新的張量，沒有接回來，x 本身沒變', '', '不是看情況：.to() 從來不會改動原本的 x']"
  explain="對：x.to(&quot;cuda&quot;) 回傳一個新的張量；沒有寫 x = …，x 還在 CPU。">
在有 GPU 的 Colab 上：<code>x = torch.ones(3)</code> 之後執行 <code>x.to("cuda")</code>（沒有接回來），x 在哪？
</Mcq>

</div>
</div>

<CellRef id="A5" kind="run">用 dtype 示範「沒接回來」，再把四個資料張量搬到 device。看到 <code>.to(…)</code>，先看左邊有沒有接回來</CellRef>

<div class="expect">實跑（A5.txt）：<code>沒接回來： torch.float32</code>　<code>接回來： torch.float64</code></div>

<!--
★ device（4 分）：模型的 .to() 是原地搬（模型會變），張量的 .to() 回傳新的（不會變），所以張量一定要接回來。保險起見，兩種都寫成 x = x.to(device)。
同裝置的錯誤只能在有 GPU 的地方觸發；本機 CPU 實跑沒有這個輸出，所以標示意。
學員跟做：A5 約 1 分＋選擇題 1 分。
-->

---

<div class="eyebrow">03 · Open · 計算圖 · 先看地形</div>

# loss 是一片地形，訓練就是下山

<img src="/lab-A6.png" class="photo" style="max-height:212px;width:auto;margin:0 auto" alt="左：loss 對 w、b 的 3D 曲面，標出目前位置與谷底；右：同一片地形的等高線圖，箭頭指向下坡方向" />

<div class="grid grid-cols-4 gap-2 mt-2" style="font-size:15.5px">
  <div class="node"><strong>位置</strong><small>參數 (w, b)；現在在 (2, 1)</small></div>
  <div class="node"><strong>高度</strong><small>loss；現在是 9</small></div>
  <div class="node node--secondary"><strong>目標</strong><small>走到谷底（綠線，loss ＝ 0）</small></div>
  <div class="node node--warm"><strong>坡度 ＝ gradient</strong><small>只看得到腳下：往哪邊、多陡</small></div>
</div>

<CellRef id="A6" kind="run">畫出地形；用「往四周各試走一小步」找下坡方向</CellRef>

<div class="expect">實跑（A6.txt）：<code>你站在 (w=2.0, b=1.0)，高度（loss）= 9.0</code>　<code>下坡方向：w 往 大 、b 往 大</code></div>

<!--
★ 地形（4 分）：先給一個畫面，再進計算圖。
- 位置是參數、高度是 loss。訓練就是在這片地形上一步一步往下走。
- 谷底是一整條線（3w + b = 10），因為兩個旋鈕只有一個條件要滿足；真正的模型有幾百萬個方向，畫不出來，但道理一樣。
- 我們看不到整張地圖，只看得到「腳下的坡度」。A6 用最笨的方法：每個方向各試走一小步、比較高低。兩個參數要算 4 次 loss；幾百萬個參數就要算幾百萬次。
- 下一頁開始的 backward，就是「一次就把每個方向的坡度精確算出來」的方法。
- 注意：gradient 指向「上坡最陡」，所以下山要往反方向走（第 19 頁的 w -= lr * w.grad）。
學員跟做：A6 約 1 分。
-->

---

<div class="eyebrow">03 · Open · 計算圖 · ② 梯度追蹤</div>

# Forward：邊算邊記帳

<CompGraph mode="forward" :h="185" />

<div class="grid grid-cols-[1.1fr_1fr] gap-4 mt-1" style="font-size:15px">
<div>

```python
w = torch.tensor(2.0, requires_grad=True)  # 要訓練
b = torch.tensor(1.0, requires_grad=True)
y = w * x + b              # x = 3 是資料
loss = (y - t) ** 2        # t = 10 是答案
```

</div>
<div>

<div class="expect">實跑（B1.txt）：<code>y = tensor(7., grad_fn=&lt;AddBackward0&gt;)</code><br><code>loss = tensor(9., grad_fn=&lt;PowBackward0&gt;)</code></div>

<div class="muted mt-1" style="font-size:15px"><code>grad_fn</code>＝「被誰算出來的」；這串紀錄＝計算圖。藍＝葉節點（自己建、要訓練）、橘＝資料</div>

</div>
</div>

<CellRef id="B1" kind="todo">建立 <code>w</code>（2.0）和 <code>b</code>（1.0），兩個都要 <code>requires_grad=True</code></CellRef>

<!--
★ 計算圖（6 分）：這是整份自學最重要的一頁。
每做一次運算，PyTorch 就在結果身上記一筆「我是被誰、用什麼算出來的」：y 身上掛著 AddBackward0（被加法算出來），loss 身上掛著 PowBackward0（被平方算出來）。這一串紀錄就叫計算圖（Computation graph）。
藍色的 w、b 是「葉節點」（Leaf）：我們自己建的、要被訓練的。橘色的 x、t 是資料，不用記梯度。
B1 執行後會用 print_graph 把這本帳印成一棵樹，和圖上的四個灰色圓圈一一對應；最底下的 AccumulateGrad 就是「梯度要累積進 w.grad、b.grad 的地方」。
學員跟做：B1 寫約 3 分。
-->

---

<div class="eyebrow">03 · Open · 計算圖 · 練習</div>

# 練習：手算 backward

<CompGraph mode="blank" :fns="false" :h="215" />

<div class="muted" style="font-size:15.5px">從 loss 往回走，每經過一個節點就乘上它的局部斜率（連鎖律）：平方是 2·(輸入)、加減是 ±1、乘以 x 是 x。</div>

<table class="fill tight vlines mt-1">
<thead><tr><th style="width:24%">要算的梯度</th><th>我的答案</th><th style="width:40%">怎麼來的</th></tr></thead>
<tbody>
<tr><td>∂loss/∂y</td><td class="blank"><FillIn id="bw.y" hint="例：2·(y − t) = ?" /></td><td>平方的斜率 × 減 t 的斜率 1</td></tr>
<tr><td>∂loss/∂w</td><td class="blank"><FillIn id="bw.w" /></td><td>∂loss/∂y × x</td></tr>
<tr><td>∂loss/∂b</td><td class="blank"><FillIn id="bw.b" /></td><td>∂loss/∂y × 1</td></tr>
</tbody>
</table>

<FillClear group="bw" corner />

<!--
★ 手算（6 分）：不用 AI、先不執行 B2。這是學員唯一一次自己做 backward；之後都交給 PyTorch。
連鎖律在 DL 課看過概念（DL pp.23–30）。這裡只要會「一路乘回去」。完整推導不需要；想看的人有第 35 頁附錄。
答案在下一頁（B2 實跑）。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">03 · Open · 計算圖</div>

# <code>backward()</code> 對答案：誰拿得到 <code>.grad</code>？

<CompGraph mode="backward" :fns="false" :h="180" />

<div class="grid grid-cols-[1fr_1.1fr] gap-4 mt-1" style="font-size:15px">
<div>

<div class="expect">實跑（B2.txt）：<code>w.grad = tensor(-18.) | b.grad = tensor(-6.)</code><br><code>x.grad = None</code>　<code>y.grad = None</code></div>

<div class="muted mt-1" style="font-size:15px">−18：w 加一點點，loss 減少約 18 倍 → w 該調大</div>

</div>
<div>

<table class="tight vlines" style="font-size:15.5px">
<thead><tr><th style="width:30%">張量</th><th><code>.grad</code></th><th>為什麼</th></tr></thead>
<tbody>
<tr><td><code>w</code>、<code>b</code></td><td>−18、−6</td><td>葉節點＋<code>requires_grad</code></td></tr>
<tr><td><code>x</code>、<code>y</code></td><td>None</td><td>資料／中間結果</td></tr>
<tr><td>凍結的參數</td><td>None</td><td>關掉 requires_grad（L15、L20）</td></tr>
</tbody>
</table>

</div>
</div>

<CellRef id="B2" kind="run"><code>loss.backward()</code>，印出每個張量的 <code>.grad</code></CellRef>

<!--
★ 對答案（5 分）：−6、−18、−6 和手算一樣。backward() 做的事就是我們剛才做的：沿著計算圖倒著走，每一步乘上局部斜率，最後把結果「累積」進葉節點的 .grad。
梯度 −18 的意思：w 增加一點點，loss 會減少約 18 倍那麼多，所以 w 應該往大的方向調。
凍結：L15 會看到 unet.requires_grad_(False)；L20 由 peft 自動凍結，程式裡用 p.requires_grad 檢查哪些參數要訓練。意思都是「這個參數不收梯度、不會被更新」。
學員跟做：B2 約 1 分。
-->

---

<div class="eyebrow">03 · Open · 計算圖 · 用地形讀日誌</div>

# backward ＝ 把日誌倒著讀：−6 × 3 ＝ −18

<img src="/lab-B2.png" class="photo" style="max-height:190px;width:auto;margin:0 auto" alt="三張圖：loss 對 y 的碗形曲線與坡度 −6；y 對 w 的直線斜率 3；loss 對 w 的曲線與坡度 −18" />

<div class="grid grid-cols-3 gap-3 mt-2" style="font-size:15.5px">
  <div class="node"><strong>forward ＝ 寫日誌</strong><small>邊走邊記：爬上一塊石頭（×）、一段坡（＋）、掉進碗（²）。每一筆就是 <code>grad_fn</code></small></div>
  <div class="node node--secondary"><strong>backward ＝ 倒著讀</strong><small>先看大局：碗壁坡度 −6；再看細節：石頭把 w 放大 3 倍。坡度相乘</small></div>
  <div class="node node--warm"><strong><code>.grad</code> ＝ 筆記本</strong><small>每個參數腳下的坡度：w −18、b −6。下山要往<strong>反方向</strong>走</small></div>
</div>

<div class="muted mt-2" style="font-size:15px">接下來也用這張地圖：日誌讀過就丟（第 17 頁）、筆記不擦會累加（第 18 頁）、走路時不寫日誌＝<code>no_grad</code>（第 19 頁）、走一步再看一次腳下（第 20 頁）</div>

<CellRef id="B2" kind="read">B2 最後一張圖：三段坡度，最後一段就是 <code>w.grad</code></CellRef>

<!--
★ 用地形讀日誌（4 分）：把上一頁的手算放回地形裡看。
- forward 時，PyTorch 一邊算一邊記下「走過什麼地形」：這就是計算圖，每個 grad_fn 是一筆紀錄，而且它記得當時的數字（例如 y − t ＝ −3）。
- backward 從終點 loss 開始倒著讀：最外層的 (y − t)² 告訴我們大局（我們在一面陡的碗壁上，坡度 −6）；往裡讀到 w·x，才看到細節（w 站在一塊會把變化放大 3 倍的石頭上）。兩段坡度相乘，就是 w 腳下真正的坡度 −18。這就是連鎖律。
- b 只經過「＋」這段平坡（坡度 1），所以 b 的坡度就是 −6。
- 三張圖都是 B2 用同一組數字畫的：第三張的切線斜率，就是 PyTorch 算出的 w.grad。
- 比喻的限制：我們永遠只知道腳下的坡度，不知道整張地圖；可能走進一個小窪地而不是最低點。
-->

---

<div class="eyebrow">03 · Open · 計算圖</div>

# 這本帳只能用一次

<div class="flex items-center gap-4 mt-6" style="font-size:18px">
  <div class="node" style="width:30%"><strong>forward</strong><small>記帳：建出計算圖，存下中間值（例如 y − t ＝ −3）</small></div><span class="arrow">→</span>
  <div class="node node--secondary" style="width:30%"><strong>backward()</strong><small>倒著走一次，算出梯度，然後<strong>把帳丟掉</strong>（釋放記憶體）</small></div><span class="arrow">→</span>
  <div class="node node--warm" style="width:30%"><strong>再 backward() 一次</strong><small>帳已經沒了 → 報錯</small></div>
</div>

<div class="expect mt-5">實跑（B2.txt）：<code>RuntimeError: Trying to backward through the graph a second time (or directly access saved tensors after they have already been freed). …</code></div>

<div class="takeaway mt-4">所以每一步訓練都要重新 forward：重新記一本新的帳，再 backward。</div>

<!--
○ 選修（2 分）：為什麼要丟掉？大模型的中間值很佔記憶體，算完梯度就用不到了。
錯誤訊息裡的 retain_graph=True 這門課不會用到。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">03 · Open · 梯度</div>

# <code>.grad</code> 會累加，不會覆蓋

<div class="grid grid-cols-[1.1fr_1fr] gap-5 mt-1">
<div>

```python
w.grad, b.grad = None, None        # 先清乾淨
for i in range(2):
    loss = (w * x + b - t) ** 2    # 每次都重新 forward
    loss.backward()                # 沒有清 .grad
    print(w.grad)
```

<div class="expect mt-1">實跑（B3.txt）：<code>第 1 次 backward 後：w.grad = -18.0</code><br><code>第 2 次 backward 後：w.grad = -36.0</code></div>

<CellRef id="B3" kind="run">連續兩次 forward＋backward，不清梯度</CellRef>

<div class="muted mt-2" style="font-size:15px">地形說法：筆記本上的坡度沒擦掉又抄一次，以為坡度是兩倍陡，一步就跨太遠。</div>

</div>
<div style="font-size:16.5px">

**為什麼故意設計成加的？** GPU 放不下一大批資料時，可以分成幾小批各做 backward，梯度加起來就等於一大批（梯度累加）。

**代價**：每一步開始前要自己清空（`w.grad = None`，或 optimizer 的 `zero_grad()`）。

<Mcq id="acc.q1" :answer="2"
  :options="['−18', '0', '−54', '報錯']"
  :why="['那是「覆蓋」的想法，.grad 是用加的', 'PyTorch 不會自動清', '', '每次都重新 forward，有新的帳，所以不會報錯']"
  explain="對：每次加 −18，三次就是 −54。">
連續 3 步都忘了清，每步的梯度都是 −18，<code>w.grad</code> 是多少？
</Mcq>

</div>
</div>

<!--
★ 累加（5 分）：這是最常見的錯誤，而且它不會報錯：梯度只是越來越大，訓練慢慢變差。
學員跟做：B3 約 1 分＋選擇題 1 分。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">03 · Open · 梯度</div>

# 更新參數不能記帳 → <code>torch.no_grad()</code>

<div class="grid grid-cols-[1.15fr_1fr] gap-5 mt-1">
<div>

梯度下降：往梯度的**反方向**走一小步

```python
w -= lr * w.grad      # 直接寫：報錯
```

<div class="expect mt-1">實跑（B4.txt）：<code>RuntimeError: a leaf Variable that requires grad is being used in an in-place operation.</code></div>

<div class="mt-2" style="font-size:16.5px">意思：w 正在被記帳，PyTorch 不讓你在帳上直接改它。更新不是模型的一部分，<strong>先暫停記帳</strong>再改：</div>

```python
with torch.no_grad():  # 這個區塊裡不記帳
    w -= lr * w.grad
```

</div>
<div style="font-size:16.5px">

<div class="expect">寫對時（B4.txt）：<code>更新前：w = 2.0  b = 1.0  loss = 9.0</code><br><code>更新後：w = 2.18  b = 1.06  loss = 5.76</code><br><code>✅ w = 2.18、b = 1.06、.grad 已清空</code></div>

<div class="muted mt-1" style="font-size:15px">lr ＝ 0.01：w ＝ 2 − 0.01 × (−18) ＝ 2.18；loss 從 9 降到 5.76。要寫 <code>w -= …</code>（原地改）；寫 <code>w = w - …</code> 會得到不收梯度的新張量</div>

<div class="muted mt-1" style="font-size:15px">地形說法：「走一步」不是地形的一部分，所以走路時不寫進日誌。</div>

</div>
</div>

<CellRef id="B4" kind="todo">在 <code>with torch.no_grad():</code> 裡更新 <code>w</code>、<code>b</code>，然後把兩個 <code>.grad</code> 設成 <code>None</code></CellRef>

<!--
★ no_grad（6 分）：一次完整的訓練步驟就出現了：forward → backward → 不記帳地更新 → 清梯度。loss 從 9 變成 5.76，模型變好了。
要寫 w -= …（原地改），不要寫 w = w - …：在 no_grad 裡，後者會產生一個 requires_grad=False 的新張量，下一輪就收不到梯度（筆記本的第二個自我檢查會抓到）。
學員跟做：B4 寫約 4 分。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">03 · Open · 梯度</div>

# 手寫訓練：在感測資料上跑 200 步

<div class="grid grid-cols-[1fr_1.25fr] gap-4 mt-1">
<div>

```python
for step in range(200):
    logits = X_train_t @ W + bias      # 記帳
    loss = F.cross_entropy(logits, y_train_t)
    loss.backward()                    # 倒著走
    with torch.no_grad():              # 不記帳地更新
        W -= lr * W.grad
        bias -= lr * bias.grad
    W.grad, bias.grad = None, None     # 清空
```

<div class="node mt-2" style="font-size:15.5px"><strong>CrossEntropy ＝ −log p(正確類別)</strong><small>W、bias 從 0 開始 → 兩類機率都是 0.5；第一台機器正確類別 1 → −log 0.5 ＝ 0.6931（和函式算的一樣）</small></div>

</div>
<div>

<img src="/lab-B5.png" class="photo" style="width:100%" alt="手寫訓練的 loss 曲線，以及手寫版的直線分界" />

<div class="expect mt-1">實跑（B5.txt）：<code>loss：0.693 → 0.228</code><br><code>手寫版測試準確率：0.895（sklearn：0.890）</code><br>直線、準確率幾乎一樣：你手寫出了 LogisticRegression 的 <code>fit()</code></div>

</div>
</div>

<CellRef id="B5" kind="run">手寫 logistic regression：200 步，畫 loss 曲線與分界</CellRef>


<!--
★ 手寫訓練（6 分）：模型換成兩個類別各一個分數（logits），損失換成 CrossEntropy，其他四件事和上一頁完全一樣。
CrossEntropy：正確類別的機率越接近 1，−log p 越接近 0；機率 0.5 時是 0.693。一開始 W 全是 0，兩類機率都是 0.5，所以第一步 loss 就是 0.693。這就是 MLE（最大概似）的白話版：讓正確答案的機率越大越好。
0.895 和 0.890 差一點點：sklearn 預設有一點正則化，模型本質相同。
學員跟做：B5 約 1 分。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">03 · Open · 兩個開關</div>

# <code>no_grad</code> 和 <code>eval()</code> 不一樣

<table class="tight vlines mt-1" style="font-size:16.5px">
<thead><tr><th style="width:22%"></th><th><code>with torch.no_grad():</code></th><th><code>model.eval()</code></th></tr></thead>
<tbody>
<tr><td>管什麼</td><td><strong>記帳</strong>：要不要建計算圖</td><td><strong>層的行為</strong>：Dropout（訓練時隨機關掉一些神經元）、BatchNorm</td></tr>
<tr><td>實跑（B6.txt）</td><td>裡面算出的輸出：<code>requires_grad = False | grad_fn = None</code></td><td><code>train()</code> 跑兩次一樣嗎？<code>False</code><br><code>eval()</code> 跑兩次一樣嗎？<code>True</code></td></tr>
<tr><td>只開這一個</td><td>省記憶體、比較快，但 Dropout 還在亂關</td><td>結果穩定，但還在記帳：<code>eval() 之後還會記帳嗎？ True</code></td></tr>
<tr><td>什麼時候用</td><td>更新參數、推論、評估</td><td>評估、推論（訓練時切回 <code>model.train()</code>）</td></tr>
</tbody>
</table>

<CellRef id="B6" kind="run">一個有 Dropout 的小模型：分別打開兩個開關，看輸出</CellRef>

<div class="takeaway mt-2">評估和推論：兩個都要。<code>model.eval()</code> ＋ <code>with torch.no_grad():</code>，L03～L22 每一堂都會看到這一對。</div>

<!--
★ 兩個開關（5 分）：這是最常被搞混的一對。no_grad 關掉的是「記帳」；eval 關掉的是 Dropout 這種「訓練時才有的隨機行為」。名字很像，管的東西完全不同。
Dropout（隨機丟棄）：訓練時每次隨機關掉一些神經元，防止過度擬合（DL 課的概念）。
學員跟做：B6 約 1 分。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">03 · Open · 兩個開關</div>

# 離開計算圖：<code>.item()</code> 與 <code>.detach()</code>

<div class="grid grid-cols-2 gap-5 mt-1" style="font-size:16px">
<div>

**`.item()`：取出一個 Python 數字**

```python
total_tensor = total_tensor + loss  # ✗
total_float += loss.item()          # ✓
```

<div class="expect mt-1">實跑（B7.txt）：<code>total_tensor = tensor(27., grad_fn=&lt;AddBackward0&gt;)</code><br><code>total_float = 27.0</code></div>

<div class="muted mt-1" style="font-size:15px">數字一樣，但左邊身上掛著三步的計算圖：訓練幾千步，記憶體就一直漲。記錄 loss 一律用 <code>.item()</code>。</div>

</div>
<div>

**`.detach()`：同樣的數字，剪斷帳**

<div class="expect mt-1">實跑（B7.txt）：<code>(w * x).detach() = tensor(6.) | requires_grad = False</code></div>

<div class="mt-2">GAN（L09）訓練判別器 D 時：</div>

```python
fake = g_param * x               # G 產生的
loss_d = (d_param * fake.detach()) ** 2
loss_d.backward()
```

<div class="expect mt-1">實跑（B7.txt）：<code>d_param.grad = tensor(20.2500) | g_param.grad = None</code></div>

<div class="muted mt-1" style="font-size:15px">帳在 <code>fake</code> 剪斷：梯度只到 D。沒有 detach，backward 會一路算進 G。</div>

</div>
</div>

<CellRef id="B7" kind="run">比較 <code>total + loss</code> 和 <code>.item()</code>；<code>.detach()</code> 與 GAN 的小例子</CellRef>

<!--
★ 離開計算圖（6 分）：兩個都是「把數值帶出計算圖」。.item() 給一個 Python 數字（只能用在一個元素的張量）；.detach() 給一個不記帳的張量（任何形狀）。
B7 會用 print_graph 把 total_tensor 身上的帳印出來：三個 PowBackward0，就是三步的帳都還在。
GAN：D 那一步只想更新 D。如果不 detach，loss_d.backward() 會一路倒推進 G，算出 G 的梯度（浪費，而且之後若忘了清，會污染 G 的更新）。L09 再看一次完整版。
學員跟做：B7 約 2 分。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">04 · Adapt（調成我們的）</div>

# 換成 <code>nn.Linear</code> ＋ optimizer：五行

<div class="grid grid-cols-[1fr_1.15fr] gap-5 mt-1">
<div>

```python
linear = nn.Linear(2, 2)            # 裡面就是 W 和 bias
optimizer = torch.optim.SGD(
    linear.parameters(), lr=0.5)
loss_fn = nn.CrossEntropyLoss()

for step in range(200):
    logits = linear(X_train_t)        # ①
    loss = loss_fn(logits, y_train_t) # ②
    optimizer.zero_grad()             # ③
    loss.backward()                   # ④
    optimizer.step()                  # ⑤
```

</div>
<div style="font-size:17px">

<table class="tight vlines" style="font-size:16px">
<thead><tr><th style="width:12%"></th><th>這一行</th><th>對計算圖做什麼</th></tr></thead>
<tbody>
<tr><td>①</td><td>forward</td><td>記帳：建出計算圖</td></tr>
<tr><td>②</td><td>loss</td><td>帳的終點</td></tr>
<tr><td>③</td><td>zero_grad</td><td>清空每個參數的 <code>.grad</code></td></tr>
<tr><td>④</td><td>backward</td><td>倒著走，填好 <code>.grad</code>，丟掉帳</td></tr>
<tr><td>⑤</td><td>step</td><td>不記帳地更新參數</td></tr>
</tbody>
</table>

<div class="expect mt-2">寫對時（C1.txt）：<code>loss：0.581 → 0.228（手寫版最後：0.228）</code></div>

</div>
</div>

<CellRef id="C1" kind="todo">在迴圈的 TODO 寫五行：①算 logits ②算 loss ③清梯度 ④backward ⑤更新</CellRef>

<!--
★ 五行（6 分）：這五行就是 sklearn 的 fit() 裡面藏的東西。最後的 loss 和手寫版一樣是 0.228：同一個模型、同一個最佳解。
③ 放在 ④ 前面任何地方都可以（有人放在迴圈最前面）；重點是 backward 之前要是乾淨的。
之後每一堂（L03 CNN、L05 AE、L07 VAE、L11 Diffusion、L18 GPT）只改 ① 的模型和 ② 的損失，③④⑤ 一字不改。
學員跟做：C1 寫約 4 分。
-->

---

<div class="eyebrow">04 · Adapt</div>

# optimizer 做的，就是你手寫的那幾行

<div class="grid grid-cols-[1fr_auto_1fr] gap-4 items-center mt-4" style="font-size:16.5px">
<div>

**手寫（第 20 頁）**

```python
loss.backward()
with torch.no_grad():
    W -= lr * W.grad
    bias -= lr * bias.grad
W.grad, bias.grad = None, None
```

</div>
<div class="arrow" style="font-size:28px">＝</div>
<div>

**交給 optimizer**

```python
optimizer.zero_grad()
loss.backward()
optimizer.step()
```

</div>
</div>

<div class="grid grid-cols-3 gap-3 mt-5" style="font-size:16px">
  <div class="node"><strong><code>linear.parameters()</code></strong><small>把所有要訓練的葉節點交給 optimizer</small></div>
  <div class="node node--secondary"><strong><code>step()</code></strong><small>＝ <code>no_grad</code> 裡的 <code>W -= lr * W.grad</code>（SGD；Adam 算法更聰明，做的事一樣）</small></div>
  <div class="node node--secondary"><strong><code>zero_grad()</code></strong><small>＝ 把每個 <code>.grad</code> 設成 None</small></div>
</div>

<div class="takeaway mt-4">梯度是 <code>backward()</code> 算的；optimizer 只負責「用梯度去更新」和「清掉梯度」。</div>

<!--
★ 對照（3 分）：常見誤解是「optimizer 會算梯度」。沒有 backward，step() 什麼也不會做（.grad 是 None）。
SGD 就是最單純的梯度下降；C3 換成 Adam（DL 課提過），五行完全不用改。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">04 · Adapt</div>

# <code>nn.Module</code>：把層和接線包起來

<div class="grid grid-cols-[1.1fr_1fr] gap-5 mt-1">
<div>

```python
class TinyNet(nn.Module):
    def __init__(self, hidden=16):
        super().__init__()
        self.fc1 = nn.Linear(2, hidden)   # 建層
        self.act = nn.ReLU()
        self.fc2 = nn.Linear(hidden, 2)
    def forward(self, x):                 # 接線
        return ...                        # C2 你寫

model = TinyNet()
logits = model(X)     # 不要寫 model.forward(X)
```

</div>
<div style="font-size:16px">

<div class="expect">實跑（C2.txt）：<code>fc1.weight 形狀 (16, 2) requires_grad=True 葉節點=True</code><br><code>fc1.bias (16,)</code>　<code>fc2.weight (2, 16)</code>　<code>fc2.bias (2,)</code><br><code>✅ 輸入 [5, 2] → 輸出 [5, 2]</code></div>

<div class="takeaway mt-2"><code>__init__</code> 裡建的層，權重自動變成葉節點、出現在 <code>model.parameters()</code>：optimizer 就從這裡拿。</div>

</div>
</div>

<CellRef id="C2" kind="todo"><code>forward</code>：x 依序流過 <code>fc1</code> → <code>act</code> → <code>fc2</code>，回傳結果</CellRef>

<!--
★ nn.Module（6 分）：__init__ 建層、forward 接線，這個規則之後每一個模型都一樣（L03 的 CNN、L05 的 AE、L09 的 G 和 D）。
用 model(X) 而不是 model.forward(X)：前者會順便做 PyTorch 需要的其他事（例如 hook），之後的 Hugging Face 模型也是這樣呼叫。
ReLU：DL 課的激勵函數（activation function）；沒有它，兩層 Linear 疊起來還是一條直線。
學員跟做：C2 寫約 3 分。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">04 · Adapt</div>

# 加一層隱藏層：同樣的五行

<div class="grid grid-cols-[1fr_1fr] gap-5 mt-2">
<div>

```python
model = TinyNet()
optimizer = torch.optim.Adam(
    model.parameters(), lr=0.01)

model.train()
for step in range(1000):
    logits = model(X_train_t)
    loss = loss_fn(logits, y_train_t)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
```

</div>
<div style="font-size:17px">

和 C1 比，只換了兩樣：

- **模型**：`nn.Linear` → `TinyNet`（2 → 16 → 2，中間有 ReLU）
- **optimizer**：SGD → Adam（步數 1000）

③④⑤ 一字不改；① 只換成新模型。

<CellRef id="C3" kind="run">訓練 TinyNet 1000 步</CellRef>

<div class="expect">實跑（C3.txt）：<code>loss：0.755 → 0.007</code></div>

</div>
</div>

<!--
★ 隱藏層（3 分）：loss 從 0.755 降到 0.007，遠低於直線模型的 0.228：模型能畫出彎的分界了。
訓練 loss 很低不代表測試也好，下一頁用測試集驗收。
學員跟做：C3 約 1 分。
-->

---

<div class="eyebrow">05 · Measure（驗收）</div>

# 驗收：測試集上贏過 sklearn 了嗎？

<img src="/lab-C4.png" class="photo" style="max-height:225px;width:auto;margin:0 auto" alt="左：LogisticRegression 直線分界 89.0%；右：TinyNet 彎曲分界 98.5%" />

<div class="grid grid-cols-[1.1fr_1fr] gap-4 mt-2" style="font-size:16px">
<div>

```python
def accuracy(m, X, y):
    m.eval()                    # 開關 1
    with torch.no_grad():       # 開關 2
        pred = m(X).argmax(dim=1)
    return (pred == y).float().mean().item()
```

</div>
<div>

<CellRef id="C4" kind="run">測試準確率與兩張分界圖</CellRef>

<div class="expect">實跑（C4.txt）：<code>sklearn 0.890 | 手寫線性 0.895 | TinyNet 0.985</code><br><code>✅ TinyNet 贏過 sklearn</code></div>

</div>
</div>

<!--
★ 驗收（4 分）：需求單 KPI 的前半達成：0.985 對 0.890。圖上看得到原因：右邊的分界彎進去了。
accuracy 函式裡同時有 eval() 和 no_grad()（第 21 頁），最後用 .item() 取出數字（第 22 頁）：一個函式用到三個今天學的觀念。
注意：這份資料是合成的、而且很乾淨；真實資料不會差這麼多。重點是方法。
學員跟做：C4 約 1 分。
-->

---

<div class="eyebrow">06 · 讀程式 · 練習</div>

# 讀真的程式 1：L05 的 AE 訓練格

<div class="grid grid-cols-[1.1fr_1fr] gap-4 mt-1">
<div style="font-size:15px">

```python
for epoch in range(1, EPOCHS + 1):
    model.train(); total = 0.0
    for xb, _ in train_loader:
        xb = xb.to(device)
        x_hat = model(xb)
        loss = loss_fn(x_hat, xb)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        total += loss.item() * len(xb)
```

<div class="src">摘自 05-ae-anomaly-detection/materials/src/lab05-ae-anomaly.py 訓練迴圈，程式未改、略去註解與計時（AE：模型試著把輸入重建回來）</div>

</div>
<div>

<table class="fill tight vlines" style="font-size:15px">
<thead><tr><th style="width:40%">這一行</th><th>它做什麼？</th></tr></thead>
<tbody>
<tr><td><code>model.train()</code></td><td class="blank"><PickIn id="read1.a" :options="['記帳：建計算圖', '清空 .grad', '倒著走、填 .grad', '不記帳地更新', '取出 Python 數字', '切換層的行為', '搬到同一個裝置']" /></td></tr>
<tr><td><code>xb.to(device)</code></td><td class="blank"><PickIn id="read1.b" :options="['記帳：建計算圖', '清空 .grad', '倒著走、填 .grad', '不記帳地更新', '取出 Python 數字', '切換層的行為', '搬到同一個裝置']" /></td></tr>
<tr><td><code>x_hat = model(xb)</code></td><td class="blank"><PickIn id="read1.c" :options="['記帳：建計算圖', '清空 .grad', '倒著走、填 .grad', '不記帳地更新', '取出 Python 數字', '切換層的行為', '搬到同一個裝置']" /></td></tr>
<tr><td><code>optimizer.zero_grad()</code></td><td class="blank"><PickIn id="read1.d" :options="['記帳：建計算圖', '清空 .grad', '倒著走、填 .grad', '不記帳地更新', '取出 Python 數字', '切換層的行為', '搬到同一個裝置']" /></td></tr>
<tr><td><code>loss.backward()</code></td><td class="blank"><PickIn id="read1.e" :options="['記帳：建計算圖', '清空 .grad', '倒著走、填 .grad', '不記帳地更新', '取出 Python 數字', '切換層的行為', '搬到同一個裝置']" /></td></tr>
<tr><td><code>optimizer.step()</code></td><td class="blank"><PickIn id="read1.f" :options="['記帳：建計算圖', '清空 .grad', '倒著走、填 .grad', '不記帳地更新', '取出 Python 數字', '切換層的行為', '搬到同一個裝置']" /></td></tr>
<tr><td><code>loss.item()</code></td><td class="blank"><PickIn id="read1.g" :options="['記帳：建計算圖', '清空 .grad', '倒著走、填 .grad', '不記帳地更新', '取出 Python 數字', '切換層的行為', '搬到同一個裝置']" /></td></tr>
</tbody>
</table>

<FillClear group="read1" corner />

</div>
</div>

<!--
★ 讀程式（5 分）：這是第 5 個目標的驗收。程式是 L05 訓練格的原文（只略去註解），學員還沒學過 AE 也沒關係：每一行都是今天學過的。
唯一的新東西：loss_fn(x_hat, xb) 的答案是輸入自己（AE 要把輸入重建回來），還有 train_loader（L03 教，一批一批給資料）。
答案在第 30 頁（自學單元，學員看得到）。
-->

---

<div class="eyebrow">06 · 讀程式 · 練習</div>

# 讀真的程式 2：L09 的 GAN 判別器那一步

<div style="font-size:15px">

```python
fake = g(torch.randn(B, Z, device=device))
loss_d = bce(d(real), ones) + bce(d(fake.detach()), zeros)
opt_d.zero_grad(); loss_d.backward(); opt_d.step()
loss_g = bce(d(fake), ones)
opt_g.zero_grad(); loss_g.backward(); opt_g.step()
hist.append((loss_d.item(), loss_g.item()))
```

</div>

<div class="grid grid-cols-2 gap-5 mt-1">
<div>

<Mcq id="read2.q1" :n="1" :answer="2"
  :options="['讓 D 輸出變成 0 或 1', '只是跑比較快', '剪斷帳：梯度不進 G', '把 fake 搬到 CPU']"
  :why="['detach 不改數值，只剪斷計算圖', '不只是快：沒有 detach，backward 會一路算進 G 的參數', '', '搬裝置是 .to() / .cpu()，不是 detach']"
  explain="對：D 那一步只想更新 D。fake.detach() 讓梯度停在 fake，不會進到 G。">
第 2 行為什麼是 <code>fake.detach()</code>？
</Mcq>

</div>
<div>

<Mcq id="read2.q2" :n="2" :answer="1"
  :options="['可以，fake 算過了', '不行：梯度要回到 G', '不行：要重新產生 fake']"
  :why="['detach 過的 fake 沒有帳，loss_g 的梯度到不了 G', '', '不用重新產生：沒有 detach 的 fake 身上還有 G 的帳']"
  explain="對：G 那一步需要梯度一路倒推回 G，所以第 4 行用原本的 fake（帳還在）。">
G 那一步（第 4 行）可以用 <code>fake.detach()</code> 嗎？
</Mcq>

</div>
</div>

<FillClear group="read2" corner />

<div class="src">摘自 09-gan-upscaling/materials/src/ 的訓練迴圈內層，程式未改、略去註解與標籤準備（g＝生成器、d＝判別器，各有自己的 optimizer）</div>

<!--
★ 讀程式 2（5 分）：這一段在 L09 會再看一次。現在只要看懂 detach：同一個 fake，D 那一步剪斷（只更新 D），G 那一步不剪（梯度要回到 G）。
兩個 optimizer 各自 zero_grad、step：opt_d 只管 d 的參數，opt_g 只管 g 的參數（第 24 頁：optimizer 只更新交給它的參數）。
-->

---
class: answer-page
---

<div class="eyebrow">06 · 讀程式 · 練習解答</div>

# 練習解答：讀程式（先做完上兩頁再看）

<table class="tight vlines" style="font-size:16px">
<thead><tr><th style="width:28%">L05 這一行</th><th style="width:24%">答案</th><th>為什麼（第幾頁）</th></tr></thead>
<tbody>
<tr><td><code>model.train()</code></td><td>切換層的行為</td><td>打開 Dropout 等訓練時的行為；不是「開始訓練」（第 21 頁）</td></tr>
<tr><td><code>xb.to(device)</code></td><td>搬到同一個裝置</td><td>有接回來（第 11 頁）</td></tr>
<tr><td><code>x_hat = model(xb)</code></td><td>記帳：建計算圖</td><td>forward（第 13 頁）</td></tr>
<tr><td><code>optimizer.zero_grad()</code></td><td>清空 .grad</td><td>梯度會累加（第 18 頁）</td></tr>
<tr><td><code>loss.backward()</code></td><td>倒著走、填 .grad</td><td>第 15 頁</td></tr>
<tr><td><code>optimizer.step()</code></td><td>不記帳地更新</td><td>第 19、24 頁</td></tr>
<tr><td><code>loss.item()</code></td><td>取出 Python 數字</td><td>不讓帳一直留著（第 22 頁）</td></tr>
</tbody>
</table>

<div class="takeaway mt-3">L09：D 那一步用 <code>fake.detach()</code>（梯度不進 G）；G 那一步用原本的 <code>fake</code>（梯度要回到 G）。答案 1 C、2 B。</div>

<!--
★ 解答（2 分）：自學單元，所以這頁學員看得到（PickIn 沒有對錯提示，學員要能對答案）。兩題 Mcq 有即時回饋。
-->

---

<div class="eyebrow">總整理</div>

# 速查表：之後每一堂都會看到的寫法

<table class="tight vlines" style="font-size:16px">
<thead><tr><th style="width:34%">寫法</th><th>對計算圖做了什麼</th><th style="width:26%">之後出現在</th></tr></thead>
<tbody>
<tr><td><code>requires_grad=True</code>、<code>model.parameters()</code></td><td>葉節點：會收梯度、會被訓練</td><td>每一堂</td></tr>
<tr><td><code>model(x)</code>、<code>loss_fn(…)</code></td><td>記帳：建計算圖</td><td>每一堂</td></tr>
<tr><td><code>zero_grad()</code> → <code>backward()</code> → <code>step()</code></td><td>清空 <code>.grad</code> → 倒著走、填 <code>.grad</code> → 不記帳地更新</td><td>L03～L13、L15、L16、L18（L20 在 SFTTrainer 裡）</td></tr>
<tr><td><code>with torch.no_grad():</code></td><td>暫停記帳（推論、評估）</td><td>L02～L22</td></tr>
<tr><td><code>model.eval()</code>、<code>model.train()</code></td><td>不管帳，切換 Dropout、BatchNorm</td><td>L03～L22</td></tr>
<tr><td><code>.item()</code></td><td>取出 Python 數字，不留帳</td><td>L02～L13、L15～L18</td></tr>
<tr><td><code>.detach()</code></td><td>同樣的數字，剪斷帳</td><td>L08、L09、L10、L17</td></tr>
<tr><td><code>requires_grad_(False)</code></td><td>凍結：不收梯度、不被更新</td><td>L15（L20 由 peft 自動做）</td></tr>
</tbody>
</table>

<div class="muted mt-2" style="font-size:14px">「之後出現在」：2026-12-02 搜尋所有 Lab 原始檔（*/materials/src/*.py）</div>

<!--
★ 速查表（3 分）：建議學員截圖存起來。之後每一堂遇到看不懂的一行，先回來查這張表。
-->

---

<div class="eyebrow">總整理</div>

# 今天學到的概念鏈

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-6" style="font-size:18px">
  <span class="chip">Tensor（資料＋梯度追蹤＋裝置）</span><span class="arrow">→</span>
  <span class="chip">forward 記帳（計算圖）</span><span class="arrow">→</span>
  <span class="chip">backward 倒著走，填 .grad</span><span class="arrow">→</span>
  <span class="chip">.grad 會累加 → 清空</span><span class="arrow">→</span>
  <span class="chip">不記帳地更新（no_grad）</span><span class="arrow">→</span>
  <span class="chip">optimizer 代勞</span><span class="arrow">→</span>
  <span class="chip chip--primary">五行</span><span class="arrow">→</span>
  <span class="chip">nn.Module</span>
</div>

<div class="takeaway mt-8">幾乎每一個生成模型都是同一個五行迴圈，只換 ① 模型和 ② 損失；GAN 是兩組五行輪流。</div>

<!--
★ 概念鏈（2 分）：L03 一開始會用兩分鐘回顧這條鏈，然後把同一個迴圈用在影像上。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 1／2（iPAS 題型）：點選答案

<Mcq id="quiz1.q1" :n="1" :answer="2"
  :options="['−6', '0', '−12', '報錯：只能 backward 一次']"
  :why="['.grad 是用加的，不會覆蓋', 'PyTorch 不會自動清梯度', '', '每次都重新 forward，有新的帳，所以不會報錯']"
  explain="C 對：每次加 −6，兩次是 −12。這就是為什麼每一步都要 zero_grad()。">
連續做 2 次 forward＋<code>backward()</code>、都沒清梯度，每次 ∂loss/∂b 都是 −6，<code>b.grad</code> 是多少？
</Mcq>

<Mcq id="quiz1.q2" :n="2" :answer="3"
  :options="['只寫 model.eval()', '只寫 with torch.no_grad():', 'model.train() ＋ with torch.no_grad():', 'model.eval() ＋ with torch.no_grad():']"
  :why="['還在記帳，浪費記憶體', 'Dropout 還在隨機關神經元，結果不穩定', 'train() 讓 Dropout 繼續作用，評估結果不穩定', '']"
  explain="D 對：eval() 關掉 Dropout 等訓練時的行為，no_grad() 停止記帳；兩個管的東西不同，評估時都要。">
評估模型時，哪一組寫法最正確？
</Mcq>

<FillClear group="quiz1" corner />

<!--
★ 檢核 1／2（2 分）：學員自己點；點錯會出現「再想想」和那個選項錯在哪。答案：1 C（−12）、2 D。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 2／2（iPAS 題型）：點選答案

<Mcq id="quiz2.q1" :n="1" :answer="0"
  :options="['把那一層參數設成 requires_grad = False', '把那一層放進 with torch.no_grad():', '對那一層呼叫 model.eval()', '對那一層的權重呼叫 .detach()']"
  :why="['', 'no_grad 是「這段程式暫停記帳」，不是讓某一層永遠不被訓練', 'eval() 只切換 Dropout、BatchNorm 的行為，參數照樣會被更新', '.detach() 回傳一個新的張量，原本的權重還是會收梯度']"
  explain="A 對：requires_grad = False 的參數不收梯度，optimizer 也就不會改它（凍結）。L15、L20 的 LoRA 就是這樣做。">
想讓預訓練模型的某一層<strong>不要</strong>被訓練（凍結），要怎麼做？
</Mcq>

<Mcq id="quiz2.q2" :n="2" :answer="1"
  :options="['loss = loss_fn(model(x), y)', 'with torch.no_grad(): w -= lr * w.grad', 'total = total + loss', 'y = w * x + b']"
  :why="['forward 和 loss 都會記帳', '', 'loss 身上有帳，加起來的結果還是掛著帳', 'w 開了 requires_grad，算出來的 y 會記帳']"
  explain="B 對：no_grad 區塊裡的運算不記帳，這正是更新參數要的。">
下列哪一行<strong>不會</strong>在計算圖上留下紀錄？
</Mcq>

<FillClear group="quiz2" corner />

<!--
★ 檢核 2／2（2 分）：答案：1 A、2 B。
-->

---

<div class="eyebrow">附錄 · 選修</div>

# 附錄：logistic loss 的梯度推導

<div style="font-size:17px">

只給想看推導的人。兩個類別、一筆資料 x，分數 z = xW + b，機率 p = softmax(z)，正確類別 c：

<div class="node mt-3" style="font-size:18px">
loss ＝ −log p<sub>c</sub>　→　∂loss/∂z<sub>k</sub> ＝ p<sub>k</sub> − [k ＝ c]
</div>

<div class="mt-3">

- 白話：每個類別的分數，梯度就是「模型給的機率 − 正確答案（1 或 0）」
- 再乘回去：∂loss/∂W ＝ xᵀ (p − 正確答案)，∂loss/∂b ＝ p − 正確答案
- 一批資料就取平均：這正是 B5 的 `loss.backward()` 幫你算的

</div>
</div>

<div class="src">softmax 與 cross-entropy 的梯度：Goodfellow, Bengio, Courville, <em>Deep Learning</em>（2016）§6.2.2.3</div>

<!--
△ 附錄（不計時）：不用背。重點是「機率 − 正確答案」：模型越有把握答對，梯度越小。
-->

---
hostOnly: true
---

<div class="eyebrow">下一步</div>

# 下一堂 L03：同一個迴圈，換成影像

<div class="node node--primary mt-2" style="font-size:18px"><strong>今天</strong><small>兩個感測值、整批 400 台一次餵、TinyNet</small></div>

<div class="node node--warm mt-3" style="font-size:18px"><strong>L03</strong><small>CIFAR-10 影像 [B, C, H, W]、DataLoader 一批一批給、卷積網路（CNN）、存檔 state_dict</small></div>

<div class="takeaway mt-4">五行不變：L03 只多了「影像」和「一批一批」。</div>

<!--
★ 只給講師的託管版看，學員網站不顯示。L03 開場用 2 分鐘回顧本單元的概念鏈與速查表。
-->
