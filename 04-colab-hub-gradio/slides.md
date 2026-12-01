---
theme: default
title: 斷線不怕、主管點得到
info: |
  生成式AI原理 · L04
  Drive 檢查點與續訓、Hugging Face Hub、VRAM 估算、T4 注意事項、Gradio 展示（第一天的交付）。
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
exportFilename: 04-colab-hub-gradio
layout: center
class: cover
---

<div class="eyebrow">生成式AI原理 · L04</div>

# 斷線不怕、主管點得到

<p class="subtitle">檢查點、Hugging Face Hub、VRAM（顯示卡記憶體）估算，最後做出一個能點的網頁</p>

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-8">
  <span class="chip">Colab 限制</span><span class="arrow">→</span>
  <span class="chip">檢查點與續訓</span><span class="arrow">→</span>
  <span class="chip">Hub 與模型卡</span><span class="arrow">→</span>
  <span class="chip">VRAM 估算</span><span class="arrow">→</span>
  <span class="chip">Gradio</span>
</div>

<!--
★ 開場（2 分）：今天第一天的最後一堂，要交出第一個「能點的東西」。這一堂的技巧（檢查點、VRAM、Gradio）每一天都會用到。
-->

---

<div class="eyebrow">學習目標</div>

# 今天結束時，你能夠……

1. **存與接續**訓練：檢查點存到 Drive（模型＋優化器＋epoch）
2. **說明**模型倉庫裡有什麼，以及為什麼用 safetensors 而不是 pickle
3. **估算** VRAM（參數 × 位元組），並**實測**一個模型的 fp32 與 fp16
4. **處理** CUDA out of memory
5. **交付**一個 Gradio 網頁（第一天的成品）

<!--
★ 目標（1 分）。不教：HF Spaces 部署（L23）、量化（L19）。
-->

---

<div class="eyebrow">00 · Frame（定義問題）</div>

# 資訊部：白訓練一天，主管只看到截圖

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #L04】部門：資訊部<span>公司：曜嶼電子 <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>訓練到一半 Colab 斷線就全部重來；主管想要自己點得到的展示</dd>
    <dt>現況痛點</dt><dd>上週白訓練一天；成果只有截圖</dd>
    <dt>成功指標（KPI）</dt><dd>斷線後從最後一個 epoch 接著訓練；給主管一個能上傳圖片的網址</dd>
    <dt>可用資料</dt><dd>L03 的 CIFAR-10 分類器；下一步想換成 Hub 上的現成模型（先確認 T4 放得下、授權能用）</dd>
    <dt>限制與法規</dt><dd>免費 Colab（連線時間、閒置中斷、GPU 額度都有限）；模型授權</dd>
    <dt>為何現有工具不夠</dt><dd>模型只在記憶體裡，斷線就沒了；筆記本不是給主管用的介面</dd>
  </dl>
</div>

<!--
★ 需求單（2 分）。
-->

---

<div class="eyebrow">00 · Frame</div>

# 免費 Colab 的三個限制

<div class="grid grid-cols-3 gap-4 mt-4" style="font-size:18px">
<div class="node node--warm"><strong>連線時間有上限</strong><small>一次連線最長數小時，時間到就中斷</small></div>
<div class="node node--warm"><strong>閒置會中斷</strong><small>一段時間沒有互動，執行階段被回收</small></div>
<div class="node node--warm"><strong>GPU 不保證</strong><small>額度用完或尖峰時段，可能拿不到 T4</small></div>
</div>

<div class="takeaway mt-6">斷線時，記憶體裡的變數和模型全部消失；只有存到 Drive 的檔案會留下。</div>

<div class="src">實際時間與額度依 Colab 官方說明，會變動（research/sources.md S1，待確認）。回顧：ML pp.5–6、DL pp.34–35</div>

<!--
★ 限制（3 分）：不要背數字，Colab 會改。重點是：任何超過幾分鐘的訓練，都要存檔。
備案：GPU 額度用完時用 Kaggle（roadmap §1）。
-->

---
codeCopy: false
class: code-locked
---
<div class="eyebrow">Lab L1-4 · 跟著做</div>

# 跟著投影片，一格一格做

<div style="font-size:18px">

**開始前**
1. Open in Colab 打開 `lab04-checkpoint-gradio.ipynb`
2. 執行階段 → 變更執行階段類型 → **T4 GPU**

**Specify**
- 【目標】斷線能接續、主管能點的網頁
- 【限制】免費 T4（16 GB）；檢查點存 Drive
- 【驗收】A7 印出「從 epoch 3 接著訓練」；C5 兩次相同

</div>

<CellRef id="S1" kind="run">S1：格子左上角是 <code># ▶ S1</code>；確認印出 GPU 名稱（T4）</CellRef>

<!--
★ 開始（5 分）：先確認每位學員都看到 T4，再講「寫的格」（A3、A4、B2、C2）。跟著做的規則：一頁一格，做完再翻頁。
備案：沒有 Drive → 自動存在 /content/ckpt；沒有 GPU → 只做估算；share 網址打不開 → 用筆記本內嵌的介面。
-->

---

<div class="eyebrow">01 · Adapt（調成我們的）· 檢查點</div>

# 檢查點要存三樣：權重、優化器、epoch

<div class="grid grid-cols-[1.25fr_1fr] gap-5 mt-1">
<div>

```python
def save_ckpt(epoch, model, optimizer, history):
    torch.save({"epoch": epoch,
                "model": model.state_dict(),
                "optimizer": optimizer.state_dict(),
                "history": history}, CKPT)
```

</div>
<div style="font-size:18px">

- **model**：權重（L03 學過）
- **optimizer**：Adam 的動量；沒存，接續時像重新起步
- **epoch**：知道從哪裡接
- 每個 epoch 結束就存一次

</div>
</div>

<div class="takeaway mt-3">只存權重＝能用模型；存三樣＝能接著訓練。</div>

<CellRef id="A1" kind="run">掛 Drive、設定 CKPT 路徑（沒有 Drive 會存在 /content/ckpt）</CellRef>
<CellRef id="A2" kind="run">D1-3 的 CNN、CIFAR-10、train_one_epoch（不用寫）</CellRef>
<CellRef id="A3" kind="todo" prompt>寫函式 save_ckpt(epoch, model, optimizer, history)：用 torch.save 存一個 dict（epoch、model、optimizer、history）到 CKPT。請逐行用中文註解。
</CellRef>

<!--
★ 存檔（5 分）：比較 L03 只存 state_dict。Drive 授權視窗會跳出來，請學員用自己的帳號。
學員跟做：A1–A3 約 4 分（含 Drive 授權）。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">01 · Adapt · 續訓</div>

# 斷線後：載入檢查點，從下一個 epoch 接著跑

```python
def load_ckpt(model, optimizer):
    if os.path.exists(CKPT):
        ck = torch.load(CKPT, map_location=device)
        model.load_state_dict(ck["model"])
        optimizer.load_state_dict(ck["optimizer"])
        print(f"找到檢查點：從 epoch {ck['epoch'] + 1} 接著訓練")
        return ck["epoch"] + 1, ck["history"]
    return 1, []
```

<CellRef id="A4" kind="todo" prompt>寫函式 load_ckpt(model, optimizer)：如果 CKPT 存在：用 torch.load 讀回來，把 model、optimizer 的狀態放回去，印出「找到檢查點」，回傳 (存檔的 epoch + 1, 存檔的 history)；否則回傳 (1, [])。請逐行用中文註解。</CellRef>
<CellRef id="A5" kind="read">run_training：每個 epoch 跑完就呼叫 save_ckpt；stop_after 用來模擬斷線</CellRef>

<div class="takeaway mt-3">斷線最多損失「一個 epoch」，不是一整天。</div>

<!--
★ 續訓（4 分）：load_ckpt 回傳「下一個要跑的 epoch」與 history。A4 是你要寫的第二個格。
學員跟做：A4 約 3 分；A5 只看不寫。
-->

---

<div class="eyebrow">01 · Adapt · 續訓 · 實跑</div>

# 跑兩次：A6 模擬斷線，A7 接著跑

<div class="flex items-center gap-2 mt-3" style="font-size:18px">
  <div class="node">epoch 1 ✓<small>已存</small></div><span class="arrow">→</span>
  <div class="node">epoch 2 ✓<small>已存</small></div><span class="arrow">→</span>
  <div class="node node--warm node--dashed">epoch 3 ✗<small>斷線</small></div><span class="arrow">→</span>
  <div class="node node--primary">重新連線<small>A7 載入檢查點</small></div><span class="arrow">→</span>
  <div class="node node--primary">epoch 3 起<small>接著跑</small></div>
</div>

<CellRef id="A6" kind="run">run_training(stop_after=2)：印出 epoch 1、2 的測試準確率，然後停下</CellRef>
<CellRef id="A7" kind="run">run_training(stop_after=None)：第一行應該是「找到檢查點」</CellRef>
<CellRef id="A8" kind="run">想從零重來時，取消註解 os.remove(CKPT)</CellRef>

<div class="expect">實跑（Colab T4，2026-11-29，materials/outputs/A6、A7）：A6 印出 <code>epoch 1  test acc 0.508</code>、<code>epoch 2  test acc 0.609</code> 後停下；A7 第一行 <code>找到檢查點：從 epoch 3 接著訓練</code>，接著 epoch 3 0.649、epoch 4 0.684</div>

<!--
★ 實跑（4 分）：A6 停在第 2 個 epoch，A7 從第 3 個 epoch 開始。準確率數字以 T4 實跑為準，投影片不先寫死。
學員跟做：A6、A7 的訓練時間待 T4 實跑後填入（不先寫死）。
-->

---

<div class="eyebrow">02 · Try（先用現成的）· Hub</div>

# <code>from_pretrained</code>：一行下載別人訓練好的模型

```python
from transformers import AutoModelForCausalLM
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct",
                                             dtype=torch.float16)
```

<div class="grid grid-cols-2 gap-4 mt-4" style="font-size:18px">
<div class="node"><strong>"Qwen/Qwen2.5-0.5B-Instruct"</strong><small>「組織／模型名稱」：Hugging Face Hub 上的倉庫</small></div>
<div class="node"><strong>第一次下載、之後讀快取</strong><small>存在 <code>~/.cache/huggingface</code>，斷線後要重下</small></div>
</div>

<div class="takeaway mt-4">Hugging Face Hub 就像「放模型的 GitHub」。</div>

<!--
★ Hub（4 分）：L02 的 pipeline 背後就是 from_pretrained。整班同一個 IP 下載容易被限速，所以課前準備要求每人登入 HF 帳號。
-->

---

<div class="eyebrow">02 · Open（打開黑盒子）· 模型倉庫</div>

# 模型倉庫裡有什麼？

<div class="grid grid-cols-[1fr_1.2fr] gap-6 mt-2">
<div>

```text
Qwen/Qwen2.5-0.5B-Instruct   （示意；筆記本 B1 印出真的清單）
├── config.json
├── model.safetensors
├── tokenizer.json …
├── generation_config.json
└── README.md   ← 模型卡
```

</div>
<div style="font-size:18px">

- **config.json**：架構設定（幾層、多寬）
- **model.safetensors**：權重（一堆數字）
- **tokenizer**：怎麼切 token
- **README.md（模型卡）**：用途、限制、**授權**

</div>
</div>

<div class="takeaway mt-3">架構（config）＋權重（safetensors）＝能用的模型；授權寫在模型卡。</div>

<div class="src">實際檔案清單由筆記本 <code>list_repo_files</code> 印出，以實跑為準</div>

<CellRef id="B1" kind="run">列出倉庫檔案與授權（和左邊的示意比一比）</CellRef>

<!--
★ 倉庫（4 分）：左邊是示意，筆記本 B1 會印出真的清單。
-->

---

<div class="eyebrow">02 · Open · 安全</div>

# 為什麼用 safetensors，不用 pickle？

<div class="grid grid-cols-2 gap-6 mt-4" style="font-size:18px">
<div class="node node--warm"><strong>pickle（.bin、.pt 的傳統格式）</strong><small>載入時可以執行任意程式碼 → 下載來路不明的檔案有風險</small></div>
<div class="node node--primary"><strong>safetensors</strong><small>只存數字和 shape，載入時不執行程式碼，而且讀取快</small></div>
</div>

<div class="takeaway mt-6">別人的模型優先選 safetensors；自己的檢查點用 <code>torch.load</code> 時只載自己存的檔案。</div>

<div class="src">回顧：Vibe 12（pickle 的風險）；safetensors 文件（S4）</div>

<!--
★ 安全（3 分）：新版 PyTorch 的 torch.load 預設 weights_only=True，會擋下大部分可執行內容（版本細節待確認）。
-->

---

<div class="eyebrow">03 · Measure（量測驗收）· VRAM</div>

# 為什麼要算 VRAM？模型要先「放得進」顯示卡

<div class="flex items-center gap-3 mt-3" style="font-size:18px">
  <div class="node" style="width:30%"><strong>硬碟／Google Drive</strong><small>倉庫：檔案、檢查點都放這裡。大，但慢</small></div><span class="arrow">→</span>
  <div class="node" style="width:30%"><strong>RAM（主記憶體）</strong><small>CPU 的桌面：Python 變數、讀進來的資料</small></div><span class="arrow">→</span>
  <div class="node node--primary" style="width:30%"><strong>VRAM（顯示卡記憶體）</strong><small>GPU 的工作檯：GPU 只能算放在這裡的東西</small></div>
</div>

<div class="mt-5" style="font-size:18px"><strong>要放進 VRAM 的：</strong>模型權重 ＋ 這一批資料 ＋ 計算的中間結果（訓練還要梯度）</div>

<div class="mt-4" style="font-size:17px">
<div class="flex justify-between muted"><span>T4 的 VRAM：16 GB（固定，不能加）</span><span>16 GB</span></div>
<div class="flex" style="height:34px;border:2px solid var(--primary);border-radius:6px;overflow:hidden">
  <div style="width:6.25%;background:var(--soft-teal);border-right:1px solid var(--secondary)"></div>
  <div style="flex:1"></div>
</div>
<div class="flex" style="height:34px;border:2px solid var(--warm-accent);border-radius:6px;overflow:hidden;margin-top:6px">
  <div style="width:87.5%;background:var(--soft-amber)"></div>
  <div style="flex:1"></div>
</div>
<div class="muted mt-1">上：0.5B 參數模型，fp16 權重約 1 GB　　下：7B 參數模型，fp16 權重約 14 GB（下一頁教怎麼算）</div>
</div>

<div class="takeaway mt-4">放不下就會出現 <code>CUDA out of memory</code>；所以載入模型之前，先估算會用多少 VRAM。</div>

<div class="src">T4 規格：16 GB 顯示卡記憶體（S5）；Colab 的 <code>nvidia-smi</code> 顯示的可用量會比 16 略少</div>

<!--
★ 為什麼要算（4 分）：用比喻講——硬碟是倉庫、RAM 是 CPU 的桌面、VRAM 是 GPU 的工作檯。模型存在 Drive 裡不算數，要「搬上工作檯」GPU 才能算。工作檯大小是固定的：T4 就是 16 GB，不像 RAM 可以加插。
兩條長條是算術結果（下一頁的公式），不是實測：0.5B 很輕鬆，7B 光權重就快把工作檯占滿，還沒放資料和中間結果。
學員常見誤會：「Colab 有 12 GB RAM 又有 16 GB VRAM，所以有 28 GB」——不對，兩個是不同地方，GPU 計算只看 VRAM。
-->

---

<div class="eyebrow">03 · Measure · VRAM · 單位</div>

# 單位：bit → byte → KB → MB → GB

<div class="grid grid-cols-[1.45fr_1fr] gap-6 mt-1">
<div>

<table style="font-size:16px">
<thead><tr><th style="width:27%">單位</th><th style="width:26%">等於</th><th>感覺一下</th></tr></thead>
<tbody>
<tr><td>bit（位元）</td><td>0 或 1</td><td>最小的單位</td></tr>
<tr><td>byte（位元組）</td><td>8 bit</td><td>一個英文字母</td></tr>
<tr><td>KB（千）</td><td>1,000 B</td><td>CIFAR-10 一張圖 32×32×3 ≈ 3 KB</td></tr>
<tr><td>MB（百萬）</td><td>1,000 KB</td><td>一張手機照片約數 MB</td></tr>
<tr><td>GB（十億）</td><td>1,000 MB</td><td>T4 的 VRAM ＝ 16 GB</td></tr>
</tbody>
</table>

</div>
<div style="font-size:18px">

<strong>一個參數佔幾個 byte？</strong>

<div class="node node--primary mt-2"><strong>fp32</strong>：32 bit ÷ 8 ＝ <strong>4 B</strong></div>
<div class="node node--secondary mt-2"><strong>fp16</strong>：16 bit ÷ 8 ＝ <strong>2 B</strong></div>
<div class="node node--dashed mt-2"><strong>4-bit</strong>：4 bit ÷ 8 ＝ <strong>0.5 B</strong><small>L19 量化再教</small></div>

</div>
</div>

<div class="takeaway mt-4">小寫 b 是 bit，大寫 B 是 byte：網速 100 Mbps 是 bit，檔案 100 MB 是 byte，差 8 倍。</div>

<!--
★ 單位（4 分）：從 0/1 開始，一路乘上去。重點只有兩個：① 8 bit ＝ 1 byte，所以 fp32 的「32」除以 8 就是 4 個 byte；② K、M、G 每一級乘 1,000。
有學員會問 1,024：電腦裡常用 1,024（寫成 KiB、MiB、GiB），nvidia-smi 顯示的 MiB 就是這種。差不到 10%，本課估算一律用 1,000，好算就好。
CIFAR-10 那一格：每個像素 3 個顏色、每個顏色 0–255 剛好 1 個 byte，所以 32×32×3 個 byte。
-->

---

<div class="eyebrow">03 · Measure · VRAM · 估算</div>

# VRAM 估算：參數量 × 每個參數的位元組

<div class="grid grid-cols-[1fr_1.1fr] gap-6 mt-2 items-center">
<div style="font-size:20px">

$$\text{權重記憶體} \approx N \times b$$

- **N**：參數量（0.5B 的 B 是 billion＝十億個，不是 byte）
- **b**：每個參數幾個位元組（fp32 ＝ 4，fp16 ＝ 2）

</div>
<div>

<table style="font-size:18px">
<thead><tr><th>例：0.5B 參數</th><th>計算</th><th>權重</th></tr></thead>
<tbody>
<tr><td>fp32</td><td>0.5 × 10⁹ × 4 B</td><td>2 GB</td></tr>
<tr><td>fp16</td><td>0.5 × 10⁹ × 2 B</td><td>1 GB</td></tr>
</tbody>
</table>

</div>
</div>

<div class="takeaway mt-4">這只是權重；訓練還要梯度、優化器狀態、中間結果，實際會大好幾倍。</div>

<!--
★ VRAM（5 分）：0.5B 讀作「五億」。1 GB 這裡取 10⁹ 位元組。推論時大約是權重再加一些；訓練時 Adam 要再存兩份狀態＋梯度。
-->

---

<div class="eyebrow">03 · Measure · VRAM · 練習</div>

# 練習：T4（16 GB）跑得動嗎？

<div class="muted" style="font-size:17px">用上一頁的公式手算權重大小；最後一欄寫「可以／勉強／不行」並說一句理由</div>

<table class="fill vlines mt-1">
<thead><tr><th style="width:30%">模型（題目給定參數量）</th><th>fp32 權重</th><th>fp16 權重</th><th>T4 推論跑得動嗎？</th></tr></thead>
<tbody>
<tr><td>小型 LLM，1.5B</td><td class="blank"><FillIn id="vram.a32" hint="例：?× 4……" /></td><td class="blank"><FillIn id="vram.a16" /></td><td class="blank"><FillIn id="vram.afit" /></td></tr>
<tr><td>影像 U-Net，0.86B</td><td class="blank"><FillIn id="vram.b32" /></td><td class="blank"><FillIn id="vram.b16" /></td><td class="blank"><FillIn id="vram.bfit" /></td></tr>
<tr><td>中型 LLM，7B</td><td class="blank"><FillIn id="vram.c32" /></td><td class="blank"><FillIn id="vram.c16" /></td><td class="blank"><FillIn id="vram.cfit" hint="例：權重剛好……" /></td></tr>
</tbody>
</table>

<FillClear group="vram" />

<div class="muted mt-2" style="font-size:16px">之後在筆記本 B4 實測 0.5B 模型，看估算和實測差多少。</div>

<CellRef id="B2" kind="todo" prompt>寫函式 est_gb(n_params, nbytes)：回傳 n_params × nbytes ÷ 1e9（單位 GB）。跑完應印出 0.5B 參數、fp16 的估算 1.0 GB；不對就說明錯在哪裡，不要硬改數字。</CellRef>

<!--
★ 練習（8 分）：參數量是題目給的整數，方便手算（真實模型的參數量以模型卡為準）。不收回。
學員跟做：B2 寫 est_gb 約 2 分。
目的：自己發現 7B 在 fp16 的權重就 14 GB，加上其他東西就超過 16 GB → L19 的 4-bit 量化就是為了這個。
-->

---
hostOnly: true
---

<div class="eyebrow">03 · Measure · VRAM · 練習解答</div>

# 練習解答：7B 要等到 L19 的 4-bit

<table class="vlines" style="font-size:18px">
<thead><tr><th style="width:30%">模型</th><th>fp32</th><th>fp16</th><th>T4 推論</th></tr></thead>
<tbody>
<tr><td>小型 LLM，1.5B</td><td>6 GB</td><td>3 GB</td><td>可以（fp16 更寬裕）</td></tr>
<tr><td>影像 U-Net，0.86B</td><td>3.44 GB</td><td>1.72 GB</td><td>可以（還要加文字編碼器、VAE）</td></tr>
<tr><td>中型 LLM，7B</td><td>28 GB</td><td>14 GB</td><td>不行或非常勉強：權重就快滿，沒空間給其他東西</td></tr>
</tbody>
</table>

<div class="takeaway mt-4">怎麼判斷：權重 ≤ 約一半 VRAM 才算舒服；接近上限就要量化（L19）。</div>

<!--
★ 解答（2 分）：這些是算術結果，不是實測。0.5B 的實測值在筆記本 B4（講師實跑後寫進 lab-runs.md）。
-->

---

<div class="eyebrow">03 · Measure · T4</div>

# T4 的三件事

<table style="font-size:18px">
<thead><tr><th style="width:28%">項目</th><th style="width:20%">T4</th><th>所以我們……</th></tr></thead>
<tbody>
<tr><td>fp16（半精度）</td><td>✓ 支援</td><td>推論一律用 <code>torch.float16</code></td></tr>
<tr><td>bf16（另一種 16 位元格式：範圍大、精度低）</td><td>✗ 沒有原生支援</td><td>看到教學用 <code>bfloat16</code>，改成 fp16（L20 微調特別注意）</td></tr>
<tr><td>FlashAttention-2（較快的注意力計算；注意力在 D5 教）</td><td>✗ 需要更新的 GPU</td><td>不要開 <code>attn_implementation="flash_attention_2"</code></td></tr>
</tbody>
</table>

<div class="takeaway mt-4">網路上的範例常為新 GPU 寫；搬到 T4 前先檢查這三項。</div>

<div class="src">T4 屬於 Turing 世代 GPU；FlashAttention-2 需要 Ampere（A100 那一代）以上（S5、S6，待確認）</div>

<!--
★ T4（4 分）：學員用 AI Agent 寫程式時，Agent 常常預設 bf16 或 flash attention——這是 T4 上最常見的報錯來源。
-->

---

<div class="eyebrow">04 · Adapt · 記憶體不足</div>

# CUDA out of memory：照這個順序處理

<div class="flex items-center gap-2 mt-4" style="font-size:18px">
  <div class="node node--primary" style="width:23%"><strong>① batch 變小</strong><small>64 → 32 → 16</small></div><span class="arrow">→</span>
  <div class="node node--primary" style="width:23%"><strong>② 改 fp16</strong><small>推論：權重少一半；訓練改用混合精度（L20）</small></div><span class="arrow">→</span>
  <div class="node node--primary" style="width:23%"><strong>③ 釋放記憶體</strong><small><code>del</code>、<code>gc.collect()</code>、<code>empty_cache()</code></small></div><span class="arrow">→</span>
  <div class="node node--warm" style="width:23%"><strong>④ 重新啟動</strong><small>執行階段 → 重新啟動</small></div>
</div>

```text
torch.OutOfMemoryError: CUDA out of memory. Tried to allocate … GiB.
```

<div class="takeaway mt-3">先改設定，再清記憶體，最後才重新啟動；重新啟動後從檢查點接著跑。</div>

<CellRef id="B3" kind="read">measure(dtype)：載入模型、量峰值 VRAM、再刪掉（下一頁看結果）</CellRef>

<!--
★ OOM（4 分）：錯誤訊息只示範開頭（實際數字依狀況）。最常見原因：同一個筆記本載了兩次大模型。筆記本 measure() 示範了 del＋empty_cache。
del model => remove references not memory

gc.collect()
Python uses reference counting and garbage collection to manage memory.
gc.collect() forces Python to look for unreachable objects and clean them up.

torch.cuda.empty_cache()
PyTorch maintains a CUDA caching allocator.
When you delete a GPU tensor, its memory can become available to PyTorch without being returned to the GPU driver.
-->

---

<div class="eyebrow">04 · Measure · 實測</div>

# 估算 vs 實測：差多少？

<table class="vlines" style="font-size:18px">
<thead><tr><th>Qwen2.5-0.5B-Instruct</th><th>估算（參數 × 位元組）</th><th>實測峰值（B3）</th></tr></thead>
<tbody>
<tr><td>fp32（494M 參數）</td><td>1.98 GB</td><td>2.01 GB</td></tr>
<tr><td>fp16（494M 參數）</td><td>0.99 GB</td><td>1.02 GB</td></tr>
</tbody>
</table>

<CellRef id="B3" kind="read">measure(dtype)：載入模型、量峰值、再刪掉（和 OOM 那頁的 del 一樣）</CellRef>
<CellRef id="B4" kind="run">fp32、fp16 各量一次，對照估算（B2）</CellRef>

<div class="takeaway mt-3">實測比估算大：估算只算權重；實測還包含執行時的其他配置（差多出的部分原因待確認）。</div>

<div class="src">實跑紀錄：講師 Colab T4，2026-11-29，輸出在 materials/outputs/B4.txt（research/lab-runs.md）。你的數字會因 transformers 版本而略有不同（2026-11-26 那次是 2.17／1.19 GB）</div>

<!--
★ 實測（5 分）：先請學員預測 fp16 會是估算的兩倍嗎？結果是「略大」，不是兩倍。差距主要來自估算只算權重。
學員跟做：B4 的下載與量測時間待 T4 實跑後填入。
-->

---

<div class="eyebrow">05 · Ship（交付）· 網格</div>

# 一張圖看一批樣本：matplotlib 網格

<div class="smallcode">

```python
fig, axes = plt.subplots(2, 8, figsize=(14, 4))
for ax, img, t, p in zip(axes.flat, x[:16], y[:16], pred):
    ax.imshow(img.permute(1, 2, 0))   # CHW → HWC
    ax.set_title(f"{CLASSES[p]}\n(true: {CLASSES[t]})", color="green" if p == t else "red")
    ax.axis("off")
```

</div>

<div class="shot mt-1 mx-auto" style="width:62%"><img src="/lab04-pred-grid-4ep.png" alt="2×8 張 CIFAR-10 測試圖，每張標出預測類別與真實類別；16 張中 10 張對（綠）、6 張錯（紅）" /></div>
<div class="shot-cap text-center">實跑（Colab T4，2026-11-29，A7 之後 4 個 epoch 的模型，測試準確率 0.684）：這 16 張對 10 張；紅字＝預測錯</div>

<div class="takeaway mt-1">之後判斷 AE、GAN、擴散模型的好壞，第一步都是「印一張網格來看」。</div>

<div class="src">回顧：Vibe 12a（matplotlib）</div>

<CellRef id="C1" kind="run">16 張測試圖的預測網格（用 A7 的模型）</CellRef>

<!--
★ 網格（3 分）：matplotlib 要 HWC，所以要 permute 回來——L03 的通道順序再出現一次。
16 張太少：4 個 epoch 的模型整體準確率 0.684，這 16 張只對 10 張（2 個 epoch 那次反而對 13 張）。判斷模型要看整個測試集，網格是用來看「錯在哪裡」。
學員跟做：C1 約 1 分。
-->

---

<div class="eyebrow">跟著做 · 寫 C2</div>

# 寫 <code>predict</code>：每一步的輸入與輸出

<div class="muted" style="font-size:17px">不用 AI。主管上傳一張 800×600 的照片（PIL 圖）</div>

<table class="fill vlines mt-1">
<thead><tr><th style="width:34%">步驟</th><th>輸出（型別或 shape）</th><th>為什麼需要這步</th></tr></thead>
<tbody>
<tr><td><code>img.convert("RGB").resize((32, 32))</code></td><td>PIL 圖，32×32，3 通道</td><td>和訓練資料一樣大小</td></tr>
<tr><td><code>tf(...)</code>（ToTensor）</td><td class="blank"><FillIn id="pred.tt" hint="例：[?, ?, ?]……" /></td><td class="blank"><FillIn id="pred.tt-why" /></td></tr>
<tr><td><code>.unsqueeze(0)</code></td><td class="blank"><FillIn id="pred.us" /></td><td class="blank"><FillIn id="pred.us-why" /></td></tr>
<tr><td><code>model(x)</code></td><td class="blank"><FillIn id="pred.m" /></td><td class="blank"><FillIn id="pred.m-why" /></td></tr>
<tr><td><code>softmax(..., 1)[0]</code></td><td class="blank"><FillIn id="pred.sm" /></td><td class="blank"><FillIn id="pred.sm-why" /></td></tr>
</tbody>
</table>

<FillClear group="pred" />

<CellRef id="C2" kind="todo" prompt>寫 predict(img)：輸入 PIL 圖（大小、灰階都可能），輸出 {類別: 機率} 共 10 類。依表格五步做，每步註明 shape，逐行中文註解。</CellRef>

<!--
★ 無 AI 檢核點（7 分）：第一列已填好。不收回。下一頁是解答。
學員跟做：C2 寫 predict 約 5 分（含核對 shape）。
-->

---
hostOnly: true
---

<div class="eyebrow">跟著做 · 對答案 C2</div>

# 練習解答：<code>predict</code> 的每一步

<table class="vlines" style="font-size:18px">
<thead><tr><th style="width:34%">步驟</th><th>輸出</th><th>為什麼</th></tr></thead>
<tbody>
<tr><td>convert＋resize</td><td>PIL 32×32 RGB</td><td>和訓練資料一樣</td></tr>
<tr><td><code>tf(...)</code></td><td>&#91;3, 32, 32&#93;，0–1</td><td>CHW、和訓練時同樣的範圍</td></tr>
<tr><td><code>.unsqueeze(0)</code></td><td>&#91;1, 3, 32, 32&#93;</td><td>模型要一個 batch</td></tr>
<tr><td><code>model(x)</code></td><td>&#91;1, 10&#93;</td><td>10 類的分數</td></tr>
<tr><td><code>softmax(..., 1)&#91;0&#93;</code></td><td>&#91;10&#93;，總和 1</td><td>變成機率，拿掉 batch 維度</td></tr>
</tbody>
</table>

<div class="takeaway mt-4">怎麼對答案：在 <code>predict</code> 裡每一步後面加 <code>print(x.shape)</code>，上傳一張圖看輸出。</div>

<!--
★ 解答（2 分）。
-->

---

<div class="eyebrow">05 · Ship · Gradio</div>

# Gradio：幾行做出網頁

<div class="grid grid-cols-[1.3fr_1fr] gap-5 mt-1">
<div>

```python
demo = gr.Interface(fn=predict,        # predict 在 C2
                    inputs=gr.Image(type="pil"),
                    outputs=gr.Label(num_top_classes=3))
demo.launch(share=True)
```

</div>
<div style="font-size:18px">

- **fn**：你的函式
- **inputs／outputs**：網頁元件
- <code>share=True</code>：產生一個暫時的公開網址，主管用手機也能點

</div>
</div>

<div class="takeaway mt-3">把模型包成「一個函式」，Gradio 就能把它變成網頁。</div>

<div class="src">回顧：數據代理人 pp.50–61（Plotly Dash，同樣的想法）；Gradio 文件（S7）</div>

<CellRef id="C3" kind="run">拿一張灰階 800×600 的圖測試 predict</CellRef>
<CellRef id="C4" kind="run">Gradio 網頁（share=True，會給一個暫時的公開網址）</CellRef>
<div class="expect">C3 實跑（2026-11-29，materials/outputs/C3.txt）：印出 10 類的機率，<code>機率總和： 1.0</code></div>

<!--
★ Gradio（5 分）：2026-11-29 T4 實跑時 share 網址建立失敗（Gradio share 伺服器的憑證過期，見 materials/outputs/C4.txt），只有筆記本內嵌的介面可用；上課前再試一次，打不開就用內嵌介面。unsqueeze(0) 讀作「在最前面加一個 batch 維度」（和 x[None] 一樣）。gr.Interface 適合「一個輸入、一個輸出」；需要多個按鈕、分頁或自訂版面時改用 gr.Blocks（期末專題會用到，L23 示範）。分享網址的有效期限依 Gradio 版本（待確認），正式上線在 L23 講 HF Spaces。
學員跟做：C3、C4 約 2 分（網址要一點時間）。

https://gradio.app/main/guides/understanding-gradio-share-links
-->

---

<div class="eyebrow">Lab L1-4 · 稽核 C5</div>

# 稽核：Audit → Iterate

<table style="font-size:17px">
<thead><tr><th style="width:30%">稽核問題</th><th>具體動作</th><th style="width:30%">應該是</th></tr></thead>
<tbody>
<tr><td>真的接續了嗎？</td><td>看 A7 的第一行</td><td>「從 epoch 3 接著訓練」</td></tr>
<tr><td>優化器也接回來了嗎？</td><td>找 <code>optimizer.load_state_dict</code>（A4）</td><td>有</td></tr>
<tr><td>估算 vs 實測？</td><td>看 B4 的表</td><td>實測 1.02 GB 略大於估算 0.99 GB（fp16，T4 實跑）</td></tr>
<tr><td>灰階圖會不會壞？</td><td>看 C3 的輸出</td><td>機率加起來是 1</td></tr>
<tr><td>同一張圖結果穩定嗎？</td><td>看 C5 的輸出</td><td>兩次相同（True）</td></tr>
</tbody>
</table>

<CellRef id="C5" kind="run">稽核：先切到訓練模式，再對同一張圖跑兩次 predict</CellRef>

<div class="takeaway mt-3">常見錯誤：predict 沒呼叫 model.eval()，同一張圖每次機率都不一樣（Dropout 還開著）。C2 已經有 model.eval()；刪掉它，C5 就會抓到。</div>

<!--
★ 稽核（8 分）：C5 故意切到訓練模式，所以 predict 裡的 eval() 是關鍵。學員要能指出：哪一行讓結果穩定。
學員跟做：C5 約 1 分。
-->

---

<div class="eyebrow">05 · Ship · 選修</div>

# HF 快取與磁碟空間

```bash
!nvidia-smi                       # GPU 用了多少記憶體
!du -sh ~/.cache/huggingface      # 下載的模型佔多少空間
!df -h /content                   # Colab 磁碟還剩多少
```

<div class="takeaway mt-4">模型越下載越多，Colab 磁碟會滿；用不到的模型從快取刪掉。</div>

<!--
○ 快取（2 分）：D3–D4 會下載好幾個影像模型，那時候特別有用。
-->

---

<div class="eyebrow">附錄 · 預告</div>

# HF Spaces：網頁長期掛在網路上

<div class="node mt-4" style="font-size:18px"><strong>Hugging Face Spaces</strong><small>把 Gradio 程式放上去，有一個長期網址；免費方案可能沒有 GPU（L23 處理）</small></div>

<div class="takeaway mt-6">課堂上預設用 Colab 的 share 網址；期末專題再考慮 Spaces。</div>

<!--
△ 備用（1 分）。
-->

---

<div class="eyebrow">07 · Measure & Risk（風險）</div>

# 授權家族：這個模型可以拿來賺錢嗎？

<table style="font-size:18px">
<thead><tr><th style="width:24%">授權</th><th>大意</th><th style="width:26%">本課例子</th></tr></thead>
<tbody>
<tr><td><strong>Apache-2.0、MIT</strong></td><td>寬鬆：可商用，保留授權聲明</td><td>Qwen2.5-0.5B（待確認）</td></tr>
<tr><td><strong>OpenRAIL</strong></td><td>可商用，但列出禁止的用途</td><td>SD1.5</td></tr>
<tr><td><strong>NC（非商用）</strong></td><td>只能研究、個人使用</td><td>MusicGen 權重</td></tr>
<tr><td><strong>自訂授權</strong></td><td>逐條讀；可能限制使用人數或用途</td><td>部分大型模型</td></tr>
</tbody>
</table>

<div class="takeaway mt-3">授權寫在模型卡，而且同一家族不同大小可能不同；用之前讀，交付時寫下來。</div>

<div class="src">各模型授權以模型卡與授權全文為準（research/sources.md S8，待確認）</div>

<!--
★ 授權（4 分）：這不是法律意見；工程師的責任是「讀出來、寫下來、有疑問問法務」。roadmap §9.2：Qwen2.5 不同大小授權不同，D5 會再看。
-->

---

<div class="eyebrow">第一天總整理</div>

# 第一天：從「能做什麼」到「做出能點的東西」

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-4">
  <span class="chip">L01 需求評估表</span><span class="arrow">→</span>
  <span class="chip">L02 文字與影像生成</span><span class="arrow">→</span>
  <span class="chip">L03 PyTorch 迴圈</span><span class="arrow">→</span>
  <span class="chip">L04 檢查點＋Gradio</span>
</div>

<div class="takeaway mt-6">明天開始打開生成模型的黑盒子：先從「只看過良品」的自編碼器開始。</div>

<!--
★ 總整理（2 分）。
-->

---

<div class="eyebrow">第一天 · iPAS 小考</div>

# 第一天小考 1／3（iPAS 題型）：點選答案

<Mcq id="quiz1.q1" :n="1" :answer="1"
  :options="['類別標籤', '一張新的產品圖', '迴歸數值', '混淆矩陣']"
  :why="['類別標籤是判別（分類）模型的輸出。', '', '一個數字是迴歸模型的輸出。', '混淆矩陣是評估分類結果用的表，不是模型輸出。']"
  explain="生成模型輸出一整筆新資料：一張圖、一段文字或一段聲音。">
下列何者是<b>生成</b>模型的輸出？
</Mcq>

<Mcq id="quiz1.q2" :n="2" :answer="1"
  :options="['更穩定', '更多樣', '不變', '變成 greedy']"
  :why="['T 調低才會更穩定：高機率的字更容易被抽中。', '', 'T 會改變機率分布的形狀，結果一定會變。', 'greedy 是 T 趨近 0 的極端：每次都選機率最高的。']"
  explain="T 越高，機率分布越平，低機率的選項也有機會被抽到，結果更多樣，也更容易離題。">
提高溫度 T，抽樣結果會？
</Mcq>

<FillClear group="quiz1" corner />

<!--
★ 檢核 1／3（2 分）：學員自己點；點錯會出現「再想想」和那個選項錯在哪，可以再點一次。答案：1 B、2 B。
-->

---

<div class="eyebrow">第一天 · iPAS 小考</div>

# 第一天小考 2／3（iPAS 題型）：點選答案

<Mcq id="quiz2.q3" :n="3" :answer="0"
  :options="['可重現', '更快', '更省記憶體', '提高準確率']"
  :why="['', 'seed 只決定亂數從哪裡開始，不影響速度。', '記憶體用量由模型和批次大小決定，和 seed 無關。', 'seed 不會讓模型變好；換一個 seed 只是抽到不同的結果。']"
  explain="同一個 seed、同一個模型和設定，就得到同一個結果，方便比較和除錯。">
固定 seed 是為了？
</Mcq>

<Mcq id="quiz2.q4" :n="4" :answer="2"
  :options="['0.5 GB', '1 GB', '2 GB', '4 GB']"
  :why="['0.5 GB 是 4-bit：每個參數 0.5 byte。', '1 GB 是 8-bit：每個參數 1 byte。', '', '4 GB 是 fp32：每個參數 4 bytes。']"
  explain="fp16 每個參數 2 bytes：1×10⁹ × 2 B ＝ 2 GB（只算權重，執行時還要再多一些）。">
1B 參數的模型以 fp16 載入，權重約多少？
</Mcq>

<FillClear group="quiz2" corner />

<!--
★ 檢核 2／3（2 分）。答案：3 A、4 C。
-->

---

<div class="eyebrow">第一天 · iPAS 小考</div>

# 第一天小考 3／3（iPAS 題型）：點選答案

<Mcq id="quiz3.q5" :n="5" :answer="1"
  :options="['只有權重', '權重、優化器狀態、epoch', '只有 loss', '訓練資料']"
  :why="['只有權重可以推論，但優化器的動量等狀態不見了，也不知道訓練到第幾個 epoch。', '', 'loss 只是紀錄；沒有權重就什麼都接不下去。', '訓練資料本來就在，不用存進檢查點。']"
  explain="接續訓練需要三樣：模型權重、優化器狀態、目前的 epoch。">
能接續訓練的檢查點至少要存？
</Mcq>

<Mcq id="quiz3.q6" :n="6" :answer="1"
  :options="['可任意商用', '限非商業用途', '只能在 GPU 用', '不能下載']"
  :why="['NC 正好相反：禁止商業用途。', '', '授權規定的是怎麼用，不是在什麼硬體上跑。', 'NC 模型通常可以下載，只是不能拿去商用。']"
  explain="NC ＝ Non-Commercial（非商業）。公司產品要用，先看模型卡上的授權。">
標示 NC 的模型權重？
</Mcq>

<FillClear group="quiz3" corner />

<!--
★ 檢核 3／3（1 分）。答案：5 B、6 B。
全部答案與理由：1 B、2 B、3 A、4 C、5 B、6 B。第 4 題：1×10⁹×2 B ＝ 2 GB。
-->

---

<div class="eyebrow">第一天作業</div>

# 回家作業（不收回，下次上課開頭對答案）

<div class="steps mt-3">
  <div><span class="num">1</span><strong>第三張需求評估表</strong>：挑課程地圖上任一張需求單（D3–D6），填 L01 的八格</div>
  <div><span class="num">2</span><strong>完成分類器</strong>：lab03 跑完 10 個 epoch，寫下準確率和最常搞混的兩類</div>
  <div><span class="num">3</span><strong>VRAM 實測</strong>：lab04 的 B4 表填完，換一個 1.5B 模型再量一次（記得先估算）</div>
</div>

<div class="takeaway mt-6">每一題都對應今天的一個交付物：畫布、分類器、VRAM 表。</div>

<!--
★ 作業（2 分）：1.5B 模型可以用 Qwen/Qwen2.5-1.5B-Instruct（授權待確認，roadmap §9.2 提到不同大小授權可能不同——這也是作業的一部分：讀出它的授權）。
-->

---
hostOnly: true
---

<div class="eyebrow">下一步</div>

# 下一堂 L05：找出從沒看過的瑕疵

<div class="node node--primary mt-2">品保部 A 線的 AOI 過殺太高，新瑕疵又漏檢，而且幾乎沒有瑕疵樣本。明天用「只看過良品」的自編碼器，把重建誤差變成瑕疵分數，並交出一個 Gradio 檢測站。</div>

<!--
★ 只給講師的託管版看。
-->
