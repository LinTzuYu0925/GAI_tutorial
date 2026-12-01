# D1-3 · 第一個 PyTorch 影像分類器

> 依據：`planning/course_roadmap.md` D1-3、`planning/slide-plan/D1-value-and-tooling.md` D1-3。**狀態：改版草稿，待講師核准（2026-12-01）**。
> 改版原因：舊版以「從 Keras 搬到 PyTorch」為主軸，但學員**不會 Keras**。新版完全不提 Keras，改成接續課前自學的 **03a**：03a 在小資料上學會 Tensor、計算圖、五行訓練與 `nn.Module`，03 把同一個迴圈用在影像上。
> 核准後資料夾改名為 `03-pytorch-image-classifier`（學員網站會顯示資料夾名稱）。
> 時間：2 小時。**不教**：Lightning、Accelerate、分散式訓練、自訂 CUDA。

## 1. 學員假設與學習目標

- **學員**：完成 03a（Tensor、dtype、device、計算圖、`zero_grad`／`no_grad`／`eval`／`.item()`、五行、`nn.Module`）；CNN、卷積、池化、Dropout 的**概念**（DL pp.38–55）；shape／dtype（Vibe 12a）；類別（Vibe 13）。**沒寫過**影像模型的程式。
- **不教**：新的生成式 AI 概念；計算圖的細節（03a 已教，這裡只回顧）。

學完後，學員能夠：

1. **說明**影像張量 `[B, C, H, W]` 每一維的意思，並和 matplotlib 的 `[H, W, C]` 互轉。
2. **用** Dataset 與 DataLoader 一批一批、打亂地取資料。
3. **預測**卷積網路每一層的輸出 shape（不靠 AI）。
4. **重用** 03a 的五行訓練 CNN，正確評估（`eval()`＋`no_grad`），並找出最常混淆的類別。
5. **存檔與載入** `state_dict`。

## 2. 概念地圖

| 概念 | 白話定義 | 解決的問題 | 先備 | 例子 | 常見誤解 |
|---|---|---|---|---|---|
| [B, C, H, W] | 一批影像：張數、通道、高、寬 | 對接所有影像模型 | 03a Tensor；DL CNN | `permute(0, 2, 3, 1)` 畫圖 | 通道在最後（那是 matplotlib／PIL 的習慣） |
| Dataset／DataLoader | 一筆一筆給資料／一批一批、打亂地給 | 資料太大，不能一次放進 GPU | 03a（整批餵） | CIFAR10＋DataLoader | 不 shuffle 也沒差 |
| Conv2d | 要寫輸入通道數的卷積層 | 影像特徵 | DL CNN 概念 | `nn.Conv2d(3, 32, 3)` | 輸入通道 PyTorch 會自己推 |
| Flatten 的數字 | 攤平後的長度 64×6×6 | 第一個 Linear 的輸入大小 | shape 預測 | 2304 | 隨便寫，PyTorch 會自己對 |
| 五行迴圈（回顧） | 03a 的同一個迴圈，外面多一層 `for x, y in loader` | 訓練 | 03a | `train_one_epoch` | 影像要另一套訓練方法 |
| eval／no_grad（回顧） | Dropout 關掉；不記帳 | 正確、省記憶體地評估 | 03a | `evaluate` | 只寫其中一個就好 |
| 混淆的類別 | 每一類各自的準確率 | 只看總準確率會漏掉弱點 | ML 評估指標 | 貓 vs 狗 | 總準確率高就沒問題 |
| state_dict | 參數名稱 → 數值（就是 03a 的葉節點） | 存檔、交給 04 | 03a `named_parameters()` | `cifar_cnn.pt` | 存了就能直接載，不用類別 |

## 3. 投影片順序（草稿；寫好 slides.md 後用 `outline-rows.mjs --write` 重新產生）

<!-- slide-table:start -->
| # | 標題 | 區塊 | 一句話重點 | ★/○/△ | 學員看得到 |
|---|---|---|---|---|---|
| 1 | 第一個 PyTorch 影像分類器 | 生成式AI原理 · L03 | | ★ | 是 |
| 2 | 工廠資訊組：瑕疵影像要自動分類 | 00 · Frame（定義問題） | 需求單：用 PyTorch 訓練第一個影像分類器（CIFAR-10 代替瑕疵影像） | ★ | 是 |
| 3 | 今天結束時，你能夠…… | 學習目標 | | ★ | 是 |
| 4 | 為什麼是 PyTorch？ | 00 · Frame | 這門課要用的生成式工具（transformers、diffusers、peft、trl）都建在 PyTorch 上 | ★ | 是 |
| 5 | 跟著投影片，一格一格做 | 01 · Try · Lab L1-3 · 跟著做 | 開筆記本、找 ▶ 代號（S1：套件、device、EPOCHS） | ★ | 是 |
| 6 | 先回顧 03a：五行和計算圖 | 01 · Try（回顧） | 五行各對計算圖做什麼；今天只多了「影像」和「一批一批」 | ★ | 是 |
| 7 | 影像也是 Tensor：通道放前面 | 02 · Open · 影像張量 | PyTorch [B, C, H, W]；畫圖時 permute 成 [H, W, C]（A1） | ★ | 是 |
| 8 | Dataset 與 DataLoader：一批一批、打亂地給 | 02 · Open · 資料 | 03a 整批餵；影像太多，要分批（A2 寫） | ★ | 是 |
| 9 | CNN 也是 nn.Module | 02 · Open · nn.Module | 和 03a 的 TinyNet 一樣：`__init__` 建層、`forward` 接線；Conv2d 要寫輸入通道數 | ★ | 是 |
| 10 | 寫 Net：卷積區塊＋分類器 | 02 · Open · nn.Module | 分兩小格寫；寫好先別執行，下一頁先預測 shape（A3 寫） | ★ | 是 |
| 11 | 練習：預測每一層的輸出 shape | 02 · Open · 練習 | FillIn 表；再跑 A3 對答案 | ★ | 是 |
| 12 | 練習解答：64 × 6 × 6 ＝ 2304 是這樣來的 | 02 · Open · 練習解答 | | ★ | 否（hostOnly） |
| 13 | 訓練一個 epoch：03a 的五行，外面多一層迴圈 | 03 · Adapt · 訓練迴圈 | `for x, y in loader` → `.to(device)` → 五行 → `.item()` 記 loss（B1 寫） | ★ | 是 |
| 14 | 評估：eval() 在 CNN 上真的有差 | 03 · Adapt · 評估 | 這個 Net 有 Dropout；同一批資料 train() 和 eval() 輸出不同（B2） | ★ | 是 |
| 15 | 開始訓練：一個 epoch 一行 | 03 · Adapt · 訓練 | 之後每個生成模型的訓練格都長這樣（B3） | ★ | 是 |
| 16 | 驗收：達標了嗎？哪幾類最容易搞混？ | 04 · Measure（驗收） | 總準確率對照需求單 KPI；每類準確率與混淆最多的一對（C1） | ★ | 是 |
| 17 | 存檔：只存權重（state_dict） | 05 · Ship（交付） | state_dict 就是 03a 的葉節點；載入要先有同樣的 Net（C2 寫） | ★ | 是 |
| 18 | Broadcasting（廣播）：shape 不同也能相減 | 附錄 · 選修 | 從最後一維往前對齊 | ○ | 是 |
| 19 | 加碼：用梯度下降找平均值 | 附錄 · 選修 | MLE 直覺（C3） | ○ | 是 |
| 20 | PyTorch Lightning、Accelerate | 附錄 · 只認名字 | 先會自己寫迴圈，再用工具省事 | △ | 是 |
| 21 | 今天學到的概念鏈 | 總整理 | 影像張量 → DataLoader → CNN Module → 五行 → eval → state_dict | ★ | 是 |
| 22 | 隨堂檢核 1／2（iPAS 題型）：點選答案 | 隨堂檢核 | | ★ | 是 |
| 23 | 隨堂檢核 2／2（iPAS 題型）：點選答案 | 隨堂檢核 | | ★ | 是 |
| 24 | 下一堂 L04：斷線不怕、主管點得到 | 下一步 | | ★ | 否（hostOnly） |
<!-- slide-table:end -->

**和舊版的差別**：刪掉「Keras 回顧」「Keras ↔ PyTorch 對照表」「Tensor／device」（03a 已教）、Keras 參考格 A1；舊的「忘了 zero_grad」「eval＋no_grad」兩頁合併成第 14 頁（只講 Dropout 的實際差異，原理指回 03a）；稽核頁改成對照需求單 KPI＋混淆類別；新增第 6 頁（回顧 03a）。`Net` 架構不變，必須和 `04-colab-hub-gradio/materials/src/lab04-checkpoint-gradio.py` 的 `Net` 一致。

## 4. Lab

| Lab | 筆記本 | 模型／資料 | T4 VRAM 峰值 | 時間 | 備案 |
|---|---|---|---|---|---|
| L1-3（跟著做） | `materials/lab03-pytorch-image-classifier.ipynb`（改名後；解答：`-solution.ipynb`；原始檔 `materials/src/`） | CIFAR-10（torchvision）；Net（Conv32-Conv32-Pool-Conv64-Conv64-Pool-512-10，含 Dropout） | 待實測 | B3 訓練 10 epochs 時間待實測 | CPU：EPOCHS=1；卡住：TODO 下的提示註解可交給 AI agent；斷線：解答筆記本 |

**寫的格（小步驟，學員自己打字）**：A2（兩個 DataLoader，2 行）、A3（卷積區塊、分類器，分兩個小 TODO）、B1（五行）、C2（存檔＋載入，2 行）。每格後面有 ✅／❌ 自我檢查。

<!-- cell-map:start -->
| 格 | 投影片 | 動作 | TODO |
|---|---|---|---|
| S1 | 5 | 跑 |  |
| A1 | 7 | 跑 |  |
| A2 | 8 | 寫 | 是 |
| A3 | 10、11 | 寫 | 是 |
| B1 | 13 | 寫 | 是 |
| B2 | 14 | 跑 |  |
| B3 | 15 | 跑 |  |
| C1 | 16 | 跑 |  |
| C2 | 17 | 寫 | 是 |
| C3 | 19 | 跑 |  |
<!-- cell-map:end -->

尚無 Colab T4 實跑輸出（`materials/outputs/` 還沒建立），所以改版不會丟掉任何紀錄。投影片的 `.expect` 方塊只寫由程式決定的 shape，或「待 T4 實跑確認」。

## 5. 常見誤解

- 影像通道在最後（第 7 頁）。
- Conv2d 不用寫輸入通道數；Flatten 後的數字隨便填（第 9、11 頁）。
- 只要總準確率高就好（第 16 頁）。
- 存了 state_dict 就能直接載，不用 Net 類別（第 17 頁）。

## 6. 隨堂檢核（草稿，四題，`<Mcq>`）

1. 一批 64 張 32×32 的彩色圖，在 PyTorch 的 shape？（`[64, 3, 32, 32]`；`[64, 32, 32, 3]` 是畫圖用的順序）
2. `nn.Conv2d(3, 32, 3)` 接一張 `[1, 3, 32, 32]`、沒有 padding，輸出？（`[1, 32, 30, 30]`）
3. 有 Dropout 的模型評估時忘了 `model.eval()` 會怎樣？（每次跑準確率都不一樣，而且偏低）
4. 只有 `cifar_cnn.pt`（state_dict），要怎麼載入？（先建立同樣的 `Net()`，再 `load_state_dict`）

## 7. 待查證

- 10 epochs 的測試準確率、每 epoch 時間、VRAM（T4 實跑）；需求單 KPI 的數字等實跑後由講師訂，在那之前寫「待 T4 實跑確認」。
- `.item()` 與 `num_workers=2` 在 Colab 的速度差異（若要在講者備註提）。

## 8. 待講師決定

- 第 6 頁回顧 03a 時，要不要先用 2 題 Mcq 檢查學員是否真的做完自學。
- 03a 沒做完的學員：讓他們直接跟 03 做（03 每一頁都指回 03a 的頁碼），還是先花 10 分鐘補 03a 第 12–17 頁。
