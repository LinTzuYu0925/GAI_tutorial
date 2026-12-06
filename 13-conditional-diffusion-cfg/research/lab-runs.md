# 13-conditional-diffusion-cfg 實跑紀錄

投影片上的數字、圖片、VRAM 和時間都要來自這裡記錄的執行。

## 2026-12-06 新版整本 T4 實跑（正式紀錄）

- 筆記本：`materials/lab13-cfg-solution.ipynb`（9 格，`jupyter nbconvert --execute` 在 Colab T4 從頭跑完，無錯誤）；輸出抽到 `materials/outputs/`。
- 環境：Tesla T4（可用 15.5／15.6 GB）、torch 2.14.1+cu130、diffusers 0.43.0、Python 3.13.16；seed 0。
- A1 下載＋載入 47.6 秒、VRAM 1.7 GB；transformer 749,826,464、VAE 83,653,863 參數。
- A2 編號 backpack 414、coffee mug 504、running shoe 770、teapot 849；16 張 × 50 步（w＝4）27.9 秒、VRAM 3.86 GB；16 張都是指定類別，部分有假文字、浮水印。
- A3 `ValueError: our brand sneaker does not exist. …`；名稱 1842 個。
- B1 跑鞋 × 4，w＝1／2／4／8：3.8／7.5／7.8／7.9 秒；w＝1：一團變形的鞋、穿鞋的腳在紅地板、雜亂房間裡的一雙；w＝4：四張乾淨的側面跑鞋；w＝8：同樣構圖、顏色更飽和、彼此更像。
- B2 DPM-Solver 25 步 16 張 15.5 秒（DDIM 50 步 27.9 秒）；背包四張構圖、顏色相同，只有細節不同。
- C1 **diffusers 的 DiT 每一個區塊都有自己的類別查表**：`transformer_blocks.{0..27}.norm1.emb.class_embedder.embedding_table`，28 張、各 (1001, 1152)；輸入 4 通道、輸出 8 通道、小圖 32。
- C2 自己的 CFG 迴圈 vs `pipe(...)`（背包、咖啡杯，DDIM 50 步，w＝4）最大差異 0.0。
- D1 W_SHIP＝4，用自己的迴圈生成 16 張（和 A2 同一個種子，圖相同）。

## 2026-12-06 新版（DiT-XL/2）可行性實跑

完整紀錄：可行性檢查的結果檔（講師本機 scratchpad `feas13/results.md`），Colab 筆記本 Untitled4（講師雲端硬碟）。圖沒有存檔，投影片的圖位寫「待 T4 實跑」。

- 環境：Colab T4（14.56 GiB）、torch 2.14.1+cu130、diffusers 0.43.0、Python 3.13.16。
- `facebook/DiT-XL-2-256`：下載 3.33 GB 26.8 秒、載入 fp16 2.8 秒、VRAM 1.58 GB；transformer 749,826,464、VAE 83,653,863 參數；類別嵌入 `Embedding(1001, 1152)`；`len(pipe.labels)` 1842。
- 編號：backpack 414、coffee mug 504、running shoe 770、teapot 849。
- 16 張（四類 × 4）、w＝4、seed 0：DDIM 50 步 27.0 秒、DPM-Solver 25 步 15.1 秒，VRAM 都是 3.59 GB；16 張都是指定類別；部分有假文字、浮水印。
- 跑鞋 × 4、DDIM 50：w＝1／2／4／8 各 3.9／7.6／7.9／8.2 秒。w＝1 有變形、穿鞋的腳、雜亂房間；w＝4 四張乾淨的單隻側面；w＝8 四張都是白色側面、顏色偏飽和。
- 512：1 張 DPM 25 步 4.3 秒、VRAM 2.19 GB；256 同條件 1.5 秒。
- 自己的 CFG 迴圈 vs `pipe(...)`：DDIM 50、DPM 25 最大差異都是 0.0（T4 fp16）；本機 CPU fp32 為 4.6e-6。
- 清單外名稱：`ValueError: our brand sneaker does not exist. …`（訊息約 35,000 字）；傳字串 → `r does not exist`。

## 舊版（Fashion-MNIST 從頭訓練，現為 `lab13b-cfg-from-scratch`、附錄第 33 頁）

## 本機 CPU 煙霧測試（2026-11-25，不是 T4 實跑；數字不上投影片）

- 環境：torch 2.15.0+cpu、torchvision 0.29.2、Python 3.12；用講師的 runlab 腳本（去掉 `%pip`）。
- 縮小設定：EPOCHS＝1、SUBSET＝3000、N_PER_CLASS＝10、**T＝100**（只為了檢查程式能跑完；真正的 lab 是 T＝1000）。
- 形狀：一批圖 (128, 1, 32, 32)，值域 −1～1；U-Net 輸入 (4, 1, 32, 32) → 輸出 (4, 1, 32, 32)；參數 3,689,345。
- 1 個 epoch（3000 張）43 秒，loss 0.620；取樣 8 張 × 100 步 8.3 秒；四個 w 的網格（80 張 × 100 步）315 秒。
- 分類器（3000 張、2 epochs）真實測試準確率 75.1%。忠實度 w＝0／1／3／7：7%／8%／12%／17%（模型只訓練 1 個 epoch、圖仍是雜訊狀，只確認流程）。
- 發現並修正：KID 原本用未標準化的 ReLU 特徵，數值上百、難讀 → 特徵改用真實圖的平均與標準差標準化後再算 FID／KID。

## Colab T4 實跑

| 日期 | 筆記本 | 環境 | 時間 | VRAM 峰值 | 種子 | 備註 |
|---|---|---|---|---|---|---|
| 2026-11-25 | `lab13-cfg-solution.ipynb`（commit d0950d4，從 GitHub 開啟，「全部執行」） | Colab T4（Tesla T4，可用 15.5／15.6 GB）；torch 2.14.1+cu130、Python 3.13.16 | 訓練 10 epochs 369 秒（每個 epoch 約 37 秒；loss 0.0919 → 0.0316）；8 張運動鞋 1000 步 7.0 秒；四個 w × 80 張 139 秒；量測（4 個 w × 500 張）891 秒；全程約 25 分鐘 | 0.95 GB（訓練） | SEED＝0 | 參數 3,689,345。分類器真實測試準確率 88.2%；真實圖每類 50 張，特徵保留 77／128 維，同類兩兩距離 17.30 |

**對照表（T4 實跑）**

| w | 忠實度 | 同類兩兩距離 | FID（特徵） | KID（特徵） |
|---|---|---|---|---|
| 0 | 10.6% | 19.59 | 20.18 | 0.4045 |
| 1 | 80.8% | 15.94 | 4.54 | 0.0696 |
| 3 | 97.0% | 14.19 | 4.51 | 0.0297 |
| 7 | 99.0% | 14.10 | 11.96 | 0.2016 |
| 真實 | 88.2% | 17.30 | 0 | 0 |

驗收（Lab 3／7）：① w＝0 的 10.6% 遠低於 w＝3 的 97.0% ✓　② w＝3 ≥ 80% ✓　③ 同類距離隨 w 變小 ✓　④ w＝3 的 KID 最好 ✓。

**投影片使用的輸出**：`public/lab13-run-sneakers.png`（第 5 頁）、`lab13-run-cfg-grid.png`（第 12 頁）、`lab13-run-tradeoff.png`（Lab 1／7、7／7）：Colab 輸出的螢幕截圖裁切（不是筆記本存檔 PNG），解析度為螢幕解析度。

**同一天較早的一次嘗試（中止）**：commit 39553a5 的版本（N_PER_CLASS＝100、未去掉死維度）。訓練結果完全相同（loss 逐 epoch 一致），但量測每個 w 要 394 秒，且 FID 出現奇異矩陣警告 → 中止，改成 N_PER_CLASS＝50、只用真實圖上有變化的特徵維度、FID 加 eps 備案後重跑（上表）。

**實跑後的修改**：分類器準確率那一行的說明文字從「忠實度的天花板」改成「生成圖可能比真實圖更典型」（實跑發現忠實度 97% ＞ 分類器 88.2%）。只改 print 的文字，數值與流程不變，未重跑。
