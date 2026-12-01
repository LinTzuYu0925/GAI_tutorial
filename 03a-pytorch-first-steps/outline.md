# 單元 03a · PyTorch 第一步：張量怎麼記住梯度

> 依據：`planning/course_roadmap.md` D1-3a、`planning/slide-plan/D1-value-and-tooling.md` D1-3a。**狀態：草稿，待講師核准**（instructional-design 第 6 步：核准前不製作投影片與 Lab）。
> 格式：**課前自學**（第一天第三堂之前完成），跟著投影片做（`followalong-lab` skill）。每格有代號（S1、A1…），投影片用 `<CellRef>` 指向它。
> 為什麼有這份：D1-3 上課時發現學員**不會 Keras**（DL 概念懂，但沒寫過任何框架的程式）。03a 用學員真的會的 NumPy 與 sklearn 當起點，建立 PyTorch 的基本功，讓 03 以後每一堂的程式碼都讀得懂。

## 1. 學員假設與學習目標

- **學員會**：NumPy 陣列的 shape、索引、`@`（Vibe 12a；數據代理人 pp.47–49）；sklearn 的 `fit`／`predict`、LogisticRegression（ML pp.42–43）；「梯度下降、反向傳播」的**概念**（ML pp.24–34；DL pp.23–30）；Python 類別（Vibe 13）。
- **學員不會**：任何深度學習框架的程式（Keras 也不會）。
- **不教**：CNN、影像、DataLoader、state_dict（03 教）；Lightning／Accelerate；自訂 autograd Function。

學完後，學員能夠：

1. **轉換** NumPy 陣列與 Tensor，並選對 dtype 和 device。
2. **說明** forward 怎麼「邊算邊記帳」（計算圖、`grad_fn`），`backward()` 怎麼倒著走這本帳，並**手算**一個小例子的梯度、和 `.grad` 對答案。
3. **解釋** `zero_grad()`、`torch.no_grad()`、`model.eval()`、`.item()`、`.detach()`、`requires_grad=False` 各自對計算圖做了什麼。
4. **寫出**訓練一步的五行程式，並包成 `nn.Module`；在測試資料上**勝過** sklearn 的 LogisticRegression。
5. **讀懂**之後單元真正的訓練程式（05 的 AE、09 的 GAN），逐行說出它在做什麼。

## 2. 概念地圖

| 概念 | 白話定義 | 解決的問題 | 先備 | 例子 | 常見誤解 |
|---|---|---|---|---|---|
| Tensor（張量） | NumPy 陣列＋梯度追蹤＋所在裝置 | 讓陣列能自動算梯度、能上 GPU | NumPy | `torch.from_numpy(X)` | 和 NumPy 完全不同，要重學 |
| dtype | 每個數字的型別 | 層要 float32，類別標籤要 long | NumPy dtype | `.float()`、`.long()` | NumPy 預設 float64 也能直接餵 |
| device | 張量放在 CPU 還是 GPU | 模型和資料要在同一處 | Colab GPU | `x = x.to(device)` | `x.to("cuda")` 會原地改 x |
| 計算圖（Computation graph） | forward 時記下「誰由誰算出來」 | 讓 backward 知道怎麼倒推 | 反向傳播概念 | `loss.grad_fn` | 梯度是 PyTorch「另外算」的，和 forward 無關 |
| `backward()` | 沿著計算圖倒著套連鎖律 | 自動算出每個參數的梯度 | 連鎖律（概念） | `w.grad` = −18 | 每個張量都會有 `.grad` |
| 葉節點（Leaf）與 `requires_grad` | 我們自己建、要被訓練的張量 | 決定誰收梯度、誰被凍結 | — | `w`、`b`；LoRA 的凍結 | 中間結果也有 `.grad` |
| 梯度累加 | `.grad` 是用加的，不是覆蓋 | 小 batch 湊成大 batch | — | −18 → −36 | PyTorch 每步會自動清 |
| `torch.no_grad()` | 暫停記帳 | 更新參數、推論時不需要記 | — | 手寫更新、評估 | 和 `model.eval()` 一樣 |
| `model.eval()`／`train()` | 切換層的行為（Dropout、BatchNorm） | 評估結果穩定 | Dropout 概念 | 評估前 `eval()` | 會停止算梯度 |
| `.item()`／`.detach()` | 把數值帶出計算圖 | 記錄 loss、畫圖、GAN 的 D 那一步 | — | `total += loss.item()` | `total += loss` 沒差 |
| optimizer | 幫你做「暫停記帳＋更新＋清梯度」 | 不用手寫每個參數的更新 | 梯度下降 | `torch.optim.SGD` | optimizer 會自己算梯度 |
| 五行訓練 | forward、loss、zero_grad、backward、step | 每一個模型的訓練格都長這樣 | — | C1 | 順序可以隨便換 |
| `nn.Module` | `__init__` 建層、`forward` 接線；參數就是葉節點 | 組合模型、一次交給 optimizer | 類別 | `TinyNet` | 要呼叫 `model.forward(x)` |

## 3. 投影片順序（草稿；寫好 slides.md 後用 `outline-rows.mjs --write` 重新產生）

貫穿的小例子：`w=2、b=1`（要訓練）、`x=3`（資料）、目標 `t=10`；`y = w·x + b = 7`，`loss = (y − t)² = 9`。手算：∂loss/∂y = 2(y−t) = −6，∂loss/∂w = −6·x = −18，∂loss/∂b = −6。

<!-- slide-table:start -->
| # | 標題 | 區塊 | 一句話重點 | ★/○/△ | 學員看得到 |
|---|---|---|---|---|---|
| 1 | PyTorch 第一步：張量怎麼記住梯度 | 生成式AI原理 · L03a（課前自學） | 概念鏈：Tensor → 計算圖 → backward → 不記帳的更新 → 五行 → Module | ★ | 是 |
| 2 | 品保課：感測器判 OK／NG | 00 · Frame（定義問題） | 需求單：兩個感測值（溫度、振動）判良品；sklearn 已經能做，但邊界是直的 | ★ | 是 |
| 3 | 自學完，你能夠…… | 學習目標 | 五個目標；最後一個是「讀懂 05、09 的訓練程式」 | ★ | 是 |
| 4 | sklearn 有 fit()，為什麼還要 PyTorch？ | 00 · Frame | fit() 把迴圈藏起來；GAN 要兩個優化器輪流、Diffusion 要自己加噪音，只能自己寫迴圈 | ★ | 是 |
| 5 | 怎麼自學這份投影片 | 01 · Try · Lab L1-3a | 開筆記本、找 ▶ 代號、每個 TODO 後面有 ✅／❌ 自我檢查（S1） | ★ | 是 |
| 6 | 先看資料：兩個感測值、兩種結果 | 01 · Try | 散布圖：OK 和 NG 的分界是彎的（A1） | ★ | 是 |
| 7 | 用你會的 sklearn 先做一次 | 01 · Try | LogisticRegression 的準確率與直線邊界，就是我們要贏的基準（A2） | ★ | 是 |
| 8 | Tensor ＝ NumPy 陣列 ＋ 梯度追蹤 ＋ 裝置 | 02 · Open · Tensor | 三層圖：資料（和 NumPy 一樣）／記住怎麼算出來／放在哪裡；後兩層接下來細講 | ★ | 是 |
| 9 | 和 NumPy 幾乎一樣 | 02 · Open · Tensor | 左右對照表；只有 axis→dim、astype→to 不同；`t.detach().cpu().numpy()` 回 NumPy（A3） | ★ | 是 |
| 10 | dtype：第一個陷阱 | 02 · Open · Tensor | NumPy 預設 float64；層要 float32、標籤要 long；真實錯誤訊息（A4 寫） | ★ | 是 |
| 11 | device：資料和模型要在同一處 | 02 · Open · Tensor | `x = x.to(device)` 要接回來；同裝置錯誤訊息；Mcq（A5） | ★ | 是 |
| 12 | Forward：邊算邊記帳 | 03 · Open · 計算圖 | 小例子的計算圖；`y.grad_fn`、`loss.grad_fn`；x 不記（B1 寫：建立 w、b） | ★ | 是 |
| 13 | 練習：手算 backward | 03 · Open · 計算圖 · 練習 | 同一張圖倒著走：FillIn 填 ∂loss/∂y、∂loss/∂w、∂loss/∂b | ★ | 是 |
| 14 | backward() 對答案：誰拿得到 .grad？ | 03 · Open · 計算圖 | `w.grad`＝−18、`b.grad`＝−6；x、y 是 None；只有 requires_grad 的葉節點收梯度；預告 LoRA 的凍結（B2） | ★ | 是 |
| 15 | 這本帳只能用一次 | 03 · Open · 計算圖 | backward 後計算圖就釋放；第二次 backward 會報錯，所以每一步都重新 forward（B2） | ○ | 是 |
| 16 | .grad 會累加，不會覆蓋 | 03 · Open · 梯度 | −18 → −36；為什麼這樣設計（小 batch 湊大 batch）；所以每步要清；Mcq（B3） | ★ | 是 |
| 17 | 更新參數不能記帳 → torch.no_grad() | 03 · Open · 梯度 | 直接 `w -= lr*w.grad` 的錯誤訊息；在 no_grad 裡更新＋清梯度（B4 寫） | ★ | 是 |
| 18 | 手寫訓練：在感測資料上跑 200 步 | 03 · Open · 梯度 | CrossEntropy ＝ −log p(正確類別)；loss 曲線；直線邊界和 sklearn 幾乎一樣（B5） | ★ | 是 |
| 19 | 兩個開關：no_grad 和 eval() 不一樣 | 03 · Open · 開關 | no_grad 停止記帳；eval() 改變層的行為；2×2 表（B6） | ★ | 是 |
| 20 | 離開計算圖：.item() 與 .detach() | 03 · Open · 開關 | `total += loss` 讓每一步的帳都留著；`.detach()` 剪斷，GAN 的 D 那一步會用（B7） | ★ | 是 |
| 21 | 換成 nn.Linear ＋ optimizer：五行 | 04 · Adapt（調成我們的） | 每一行標上它對計算圖做什麼（C1 寫） | ★ | 是 |
| 22 | optimizer 做的就是你手寫的那幾行 | 04 · Adapt | 對照：手寫的 no_grad 更新 ↔ `step()`；手寫清梯度 ↔ `zero_grad()` | ★ | 是 |
| 23 | nn.Module：把層和接線包起來 | 04 · Adapt | `__init__` 建層、`forward` 接線；`named_parameters()` 就是葉節點（C2 寫 forward） | ★ | 是 |
| 24 | 加一層隱藏層：邊界彎了 | 04 · Adapt | Linear → ReLU → Linear；同樣五行訓練（C3） | ★ | 是 |
| 25 | 驗收：測試集上贏過 sklearn 了嗎？ | 05 · Measure（驗收） | eval()＋no_grad 算準確率；兩張邊界圖並排（C4） | ★ | 是 |
| 26 | 讀真的程式 1：L05 的 AE 訓練格 | 06 · 讀程式 · 練習 | 原封不動的五行；每行選它對計算圖做什麼（FillIn） | ★ | 是 |
| 27 | 讀真的程式 2：L09 的 GAN 判別器那一步 | 06 · 讀程式 · 練習 | 為什麼是 `fake.detach()`？（Mcq） | ★ | 是 |
| 28 | 練習解答：讀程式 | 06 · 讀程式 · 練習解答 | 逐行答案 | ★ | 否（hostOnly） |
| 29 | 速查表：之後每一堂都會看到的寫法 | 總整理 | 寫法｜對計算圖做了什麼｜在哪幾堂出現 | ★ | 是 |
| 30 | 今天學到的概念鏈 | 總整理 | Tensor → 計算圖 → backward → 累加與清空 → 不記帳的更新 → optimizer → 五行 → Module | ★ | 是 |
| 31 | 隨堂檢核 1／2（iPAS 題型）：點選答案 | 隨堂檢核 | | ★ | 是 |
| 32 | 隨堂檢核 2／2（iPAS 題型）：點選答案 | 隨堂檢核 | | ★ | 是 |
| 33 | 附錄：logistic loss 的梯度推導 | 附錄 · 選修 | 只給想看推導的人 | △ | 是 |
| 34 | 下一堂 L03：同一個迴圈，換成影像 | 下一步 | | ★ | 否（hostOnly） |
<!-- slide-table:end -->

## 4. Lab

| Lab | 筆記本 | 模型／資料 | T4 VRAM 峰值 | 時間 | 備案 |
|---|---|---|---|---|---|
| L1-3a（課前自學、跟著做） | `materials/lab03a-pytorch-first-steps.ipynb`（解答：`-solution.ipynb`；原始檔 `materials/src/`） | 合成感測資料（筆記本內產生，固定 seed，訓練 400／測試 200 筆）；LogisticRegression vs 2→16→2 MLP | 極小（CPU 即可） | 自學約 150 分（待實測） | 無 GPU：直接用 CPU；卡住：每個 TODO 的提示註解可交給 AI agent；最後開解答筆記本 |

- **寫的格（小步驟，學員自己打字）**：A4（轉 dtype，2 行）、B1（建立 w、b，2 行）、B4（no_grad 更新，3 行）、C1（五行）、C2（forward，1–2 行）。共 5 格，超過 `followalong-lab` 建議的 4 格，這是講師的選擇（自學、每格很小）。
- **自我檢查**：每個寫的格後面印 ✅／❌＋提示；學生版沒寫時印 ❌，不會整本當掉。
- **錯誤訊息**：第 10、11、15、17 頁要秀的錯誤，由筆記本用 `try/except` 實際觸發並印出，投影片只引用實跑輸出。

## 4a. 投影片與筆記本格的對照

<!-- cell-map:start -->
| 格 | 投影片 | 動作 | TODO |
|---|---|---|---|
| S1 | 5 | 跑 |  |
| A1 | 6 | 跑 |  |
| A2 | 7 | 跑 |  |
| A3 | 9 | 跑 |  |
| A4 | 10 | 寫 | 是 |
| A5 | 11 | 跑 |  |
| B1 | 12 | 寫 | 是 |
| B2 | 14、15 | 跑 |  |
| B3 | 16 | 跑 |  |
| B4 | 17 | 寫 | 是 |
| B5 | 18 | 跑 |  |
| B6 | 19 | 跑 |  |
| B7 | 20 | 跑 |  |
| C1 | 21 | 寫 | 是 |
| C2 | 23 | 寫 | 是 |
| C3 | 24 | 跑 |  |
| C4 | 25 | 跑 |  |
<!-- cell-map:end -->

## 5. 常見誤解

- 「`x.to("cuda")` 會把 x 搬過去」：要寫 `x = x.to(device)`（第 11 頁）。
- 「每個張量都有 `.grad`」：只有 requires_grad 的葉節點有（第 14 頁）。
- 「PyTorch 每一步會自動清梯度」：會累加（第 16 頁）。
- 「`no_grad` 和 `eval()` 是同一件事」（第 19 頁）。
- 「`total += loss` 和 `total += loss.item()` 一樣」（第 20 頁）。
- 「optimizer 會自己算梯度」：梯度是 `backward()` 算的，optimizer 只負責更新（第 22 頁）。

## 6. 隨堂檢核（草稿，四題，`<Mcq>`）

1. 連續做 3 次 forward＋`backward()`、都沒清梯度，每次 ∂loss/∂w 都是 −18，`w.grad` 是多少？（−54；錯誤選項：−18「以為會覆蓋」、0「以為會自動清」、報錯「以為只能 backward 一次」——每次都重新 forward，所以不會報錯）
2. 評估模型時，哪一組寫法最正確？（`model.eval()` ＋ `with torch.no_grad():`；只寫其中一個各錯在哪）
3. 想讓預訓練模型的某一層**不要**被訓練，要怎麼做？（把該層參數設 `requires_grad=False`；錯誤選項：放進 `no_grad`「那是暫停記帳，不是凍結」、`model.eval()`、`.detach()` 權重）
4. 下列哪一行**不會**在計算圖上留下紀錄？（`with torch.no_grad(): w -= lr * w.grad`；其他選項都會記帳）

## 7. 待查證

- 資料參數（雜訊、彎曲程度）要讓 LogisticRegression 明顯輸給 MLP（目標：差距 ≥ 8 個百分點），以實跑為準。
- 各錯誤訊息在 Colab 目前 PyTorch 版本的確切文字（實跑後引用）。
- ML pp.42–43、數據代理人 pp.47–49 的引用沿用 `curriculum-analysis.md`，製作時再核對一次。

## 8. 待講師決定

- 03a 怎麼發給學員（第一天前寄連結？第一天午休？），以及要不要在 03 開頭花 5 分鐘收自學問題。
- 03a 要不要開放解答筆記本（`site.config.json` 的 `"solution": true`）：自學情境建議開放。
