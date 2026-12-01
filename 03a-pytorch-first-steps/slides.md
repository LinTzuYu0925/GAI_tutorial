---
theme: default
title: PyTorch 第一步
info: |
  生成式AI原理 · 單元 03a
  （一句話說明本單元：要做出什麼）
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

<div class="eyebrow">生成式AI原理 · 單元 03a</div>

# PyTorch 第一步

<p class="subtitle">（副標：跟著投影片，一格一格做出……）</p>

<div class="chain flex flex-wrap items-center gap-x-2 gap-y-3 mt-8">
  <span class="chip">概念一</span><span class="arrow">→</span>
  <span class="chip">概念二</span><span class="arrow">→</span>
  <span class="chip">Lab</span><span class="arrow">→</span>
  <span class="chip">稽核</span>
</div>

<!--
★ 開場：上一單元留下的問題 → 今天要解決什麼。時間見 teaching-plan.md。
-->

---

<div class="eyebrow">學習目標</div>

# 今天結束時，你能夠……

1. **說明**……
2. **實作**……（Colab T4）
3. **稽核**輸出：shape、數字、樣本對不對？

<!--
★ 目標用可觀察的動詞。不教：……（列出，並說明屬於哪個後續單元或 Agent 模組）。
-->

---

<div class="eyebrow">00 · Frame（定義問題）</div>

# 一句話：部門的問題是什麼？

<div class="ticket mt-2">
  <div class="ticket-head">【需求單 #03a-pytorch-first-steps】部門：……<span>公司：…… <span class="fiction" style="color:#fff;border-color:#fff">虛構</span></span></div>
  <dl>
    <dt>問題</dt><dd>……</dd>
    <dt>成功指標（KPI）</dt><dd>……</dd>
    <dt>限制與法規</dt><dd>免費 Colab（T4）；……</dd>
  </dl>
</div>

<!--
★ 需求單（2 分）。
-->

---

<div class="eyebrow">跟著做 · 開始</div>

# 跟著投影片，一格一格做

<div style="font-size:18px">

**開始前**
1. Open in Colab 打開 `materials/lab03a-pytorch-first-steps.ipynb`
2. 執行階段 → 變更執行階段類型 → **T4 GPU**

**Specify**
- 【目標】……
- 【限制】免費 T4（16 GB）……
- 【驗收】……（具體數字或輸出，對應投影片上的 `.expect`）

</div>

<CellRef id="S1" kind="run">S1：格子左上角是 <code># ▶ S1</code>；確認印出 GPU 名稱</CellRef>

<!--
★ 開始（5 分）：先確認每位學員都看到 T4，再講「寫的格」。跟著做的規則：一頁一格，做完再翻頁。
備案：沒有 GPU → 打開 `-solution.ipynb` 讀已記錄的輸出；……
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">01 · Adapt · 概念一</div>

# 一句話標題，直接說結論

```python
def step(x):
    return x + 1      # 換成本課程要看的那段程式，只放最小的一段
```

<CellRef id="A1" kind="run">讀資料或設定路徑（……）</CellRef>
<CellRef id="A2" kind="todo" prompt>寫函式 step(x)：回傳 x 加一。請逐行用中文註解。</CellRef>

<div class="takeaway mt-3">……一句結論，用和程式相同的數字。</div>

<!--
★ 怎麼講、常見誤解、和前一單元哪一頁接上。
學員跟做：A1–A2 約 …… 分。
-->

---
codeCopy: false
class: code-locked
---

<div class="eyebrow">01 · Adapt · 概念二</div>

# 下一步：……

```python
def double(v):
    return v * 2
```

<CellRef id="A3" kind="run">跑 step(x)，看輸出</CellRef>
<CellRef id="A4" kind="todo" prompt>寫函式 double(v)：回傳 v 乘二。請逐行用中文註解。</CellRef>
<CellRef id="A5" kind="read">看 pipeline：把 A2、A4 串起來</CellRef>

<div class="takeaway mt-3">……</div>

<!--
★ ……（分鐘）。
學員跟做：A4 約 …… 分；A5 只看不寫。
-->

---

<div class="eyebrow">01 · Adapt · 跑一次</div>

# 跑完看到什麼？

<CellRef id="A6" kind="run">pipeline(3)：印出結果</CellRef>

<div class="expect">實跑輸出（materials/outputs/cell-XX.txt，講師 T4 實跑）：<code>……</code></div>

<!--
★ 實跑（4 分）：先請學員預測輸出，再跑。數字以 materials/outputs 的實跑輸出為準。
學員跟做：A6 約 …… 分。
-->

---

<div class="eyebrow">02 · Measure · 量測</div>

# 先估算，再實測

<div class="muted" style="font-size:17px">用上一頁的公式手算；最後一欄寫「可以／勉強／不行」並說一句理由</div>

<table class="fill vlines mt-1">
<thead><tr><th style="width:30%">題目給定</th><th>答案一</th><th>答案二</th></tr></thead>
<tbody>
<tr><td>……</td><td class="blank"><FillIn id="p.a1" hint="例：……" /></td><td class="blank"><FillIn id="p.a2" /></td></tr>
<tr><td>……</td><td class="blank"><FillIn id="p.b1" /></td><td class="blank"><FillIn id="p.b2" /></td></tr>
</tbody>
</table>

<FillClear group="p" />

<CellRef id="B1" kind="run">……（跑一次，記下輸出）</CellRef>
<CellRef id="B2" kind="todo" prompt>寫函式 total(vs)：回傳 vs 的總和。跑完應印出……。請逐行用中文註解。</CellRef>

<!--
★ 練習（8 分）：不收回。先手算，再用程式核對。
學員跟做：B2 寫 total 約 …… 分。
-->

---
hostOnly: true
---

<div class="eyebrow">02 · Measure · 練習解答</div>

# 練習解答：……

<table class="vlines" style="font-size:18px">
<thead><tr><th style="width:30%">題目</th><th>答案一</th><th>答案二</th></tr></thead>
<tbody>
<tr><td>……</td><td>……</td><td>……</td></tr>
</tbody>
</table>

<div class="takeaway mt-4">怎麼判斷：……</div>

<!--
★ 解答（2 分）：這些是算術結果，不是實測。
-->

---

<div class="eyebrow">03 · Ship · 交付</div>

# 最後一格：……

<CellRef id="C1" kind="run">……（交付的那一格）</CellRef>

<div class="takeaway mt-3">……</div>

<!--
★ 交付（3 分）。
-->

---

<div class="eyebrow">Lab · 稽核</div>

# 稽核：Audit → Iterate

<table style="font-size:17px">
<thead><tr><th style="width:30%">稽核問題</th><th>具體動作</th><th style="width:30%">應該是</th></tr></thead>
<tbody>
<tr><td>……？</td><td>看 A6 的輸出</td><td>……</td></tr>
<tr><td>……？</td><td>看 B1 的輸出</td><td>……</td></tr>
</tbody>
</table>

<div class="takeaway mt-3">常見錯誤：……（最常見的一個，說明為什麼）。</div>

<!--
★ 稽核（8 分）：學員要能指出：哪一行讓結果正確。
-->

---

<div class="eyebrow">隨堂檢核</div>

# 隨堂檢核 1／2（iPAS 題型）：點選答案

<Mcq id="quiz1.q1" :n="1" :answer="1"
  :options="['……', '……', '……', '……']"
  :why="['A 錯在……', '', 'C 錯在……', 'D 錯在……']"
  explain="B 對，因為……">
題幹……？
</Mcq>

<Mcq id="quiz1.q2" :n="2" :answer="2"
  :options="['……', '……', '……', '……']"
  :why="['A 錯在……', 'B 錯在……', '', 'D 錯在……']"
  explain="C 對，因為……">
題幹……？
</Mcq>

<FillClear group="quiz1" corner />

<!--
★ 檢核 1／2（2 分）：學員自己點；點錯會出現「再想想」和那個選項錯在哪。答案：1 B、2 C。
-->

---
hostOnly: true
---

<div class="eyebrow">下一步</div>

# 下個單元：……

<div class="node node--primary mt-2">今天做到……；下個單元要解決……</div>

<!--
★ 只給講師的託管版看，學員網站不顯示。
-->
