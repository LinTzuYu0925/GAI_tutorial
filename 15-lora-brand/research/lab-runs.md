# 15-lora-brand 實跑紀錄

投影片上的數字、圖片、VRAM 和時間都要來自這裡記錄的執行。

## 本機檢查（2026-11-25）

- `python -X utf8 scripts/py2nb.py …/lab15-lora.py`：學員版與解答版都建出來，解答版語法檢查通過。
- 照片來源已確認：`google/dreambooth` 的 `dataset/backpack/00–05.jpg`，出處在 `references_and_licenses.txt`。

## 上一版 Colab T4 實跑（2026-11-27，自己寫的訓練迴圈）

解答筆記本在 commit `43f4cb2`（`git show 43f4cb2:15-lora-brand/materials/lab15-lora-solution.ipynb`）。投影片標「上一版實跑」的都來自這裡。

| 項目 | 值 |
|---|---|
| 環境 | torch 2.14.1+cu130、diffusers 0.43.0、peft 0.21.2、python 3.13.16；Tesla T4，可用 VRAM 8.0／15.6 GB（開始時） |
| 訓練資料 | 6 張產品照 512 × 512；左右翻轉後 12 個潛在 (12, 4, 64, 64)，文字向量 (1, 77, 768) |
| 參數量 | U-Net 全部 860M；LoRA（r＝4）797,184 個（0.09%） |
| 練習表（768 × 768 的層） | r＝4：6,144（1.04%）；r＝8：12,288（2.08%）；r＝16：24,576（4.17%） |
| 訓練 | 400 步、174 秒；`torch.cuda.max_memory_allocated` 峰值 6.98 GB；每 100 步平均 loss 0.1325、0.1598、0.1962、0.1067 |
| LoRA 檔 | 3.2 MB；所有 lora_B 範數加總 20.816（訓練前 0） |
| 稽核 | LoRA 關掉 vs 加 LoRA 前：最大像素差 0 |
| 和最像的訓練照相似度（CLIP 影像） | 只用提示詞 0.839；LoRA 開 0.857；LoRA 關 0.785；參考線（訓練照之間）0.954 |
| 圖 | 訓練照、只用提示詞 4 張、IP-Adapter 0.3／0.6／0.9（公園長椅）、LoRA 前後對照 |

上一版和新版的差別：上一版 safety checker 關掉、訓練是自己寫的迴圈、VRAM 用 `max_memory_allocated`；新版留著 safety checker、用官方腳本、VRAM 用 `nvidia-smi` 量整張卡。數字不能直接比。

## 新版 Colab T4 實跑（2026-12-07，講師執行，官方腳本）

輸出：`materials/outputs/`（`nb_outputs.py extract`，2026-12-07）。解答筆記本**還沒 commit**。

| 格 | 結果 |
|---|---|
| S1 | torch 2.14.1+cu130、diffusers 0.43.0、transformers 5.24.1、peft 0.21.2、python 3.13.16；Tesla T4，可用 VRAM 15.5／15.6 GB；腳本從 `v0.43.0` tag 下載 |
| A1 | 只用提示詞 4 張 17.0 秒；VRAM 峰值 3.42 GB |
| A2 | 參考照＋雪山（圖：`A2.png`） |
| A3 | 9 張 36 秒；VRAM 峰值 4.73 GB；scale 0.3 場景換得過去、背包款式不一；0.6、0.9 背景變成參考照的天空和樹，連人也畫進來（圖：`A3.png`，第 13 頁） |
| B1 | `accelerate launch` 指令和投影片第 20 頁一致 |
| B2 | 400 步 3 分 43 秒（1.79 it/s），最後 loss 0.193；含載入 288 秒；`nvidia-smi` 最高 4.42 GB；LoRA 檔 256 個矩陣、797,184 個參數、3.2 MB |
| C1 | LoRA 關掉 vs 載入前：最大像素差 0 |
| D1 | 像不像產品／聽不聽提示詞：只用提示詞 0.811／31.4；IP-Adapter 0.3 0.897／34.2、0.6 0.942／27.5、0.9 0.952／26.9；LoRA 0.856／33.9；參考線 0.954 |
| D2 | LoRA 圖和最像的訓練照並排（`D2.png`） |
| D3 | `README.md`、`pytorch_lora_weights.safetensors` 3.23 MB；新 pipeline 畫海灘圖（`D3.png`） |

格 id 和現在的筆記本一致：B1＝下載官方腳本＋ARGS、B2＝訓練。同日曾規劃把下載拆成獨立的一格（B1 下載／B2 ARGS／B3 訓練），沒有建成筆記本，2026-12-08 取消，原始檔改回兩格。

注意：B2 的輸出有兩條 400/400 進度列（03:18 與 03:43），取最後一條。

### 投影片用到的圖（2026-12-07 從 `materials/outputs/` 複製到 `public/`）

| 投影片 | 檔案 | 來源 |
|---|---|---|
| 4 | `lab15-a1-prompt-only.png` | A1 |
| 9 | `lab15-a2-snow.png` | A2 |
| 10、12 | `lab15-ref-large.png`、`lab15-ref-photo.png` | A2 左半（參考照）裁切 |
| 13 | `lab15-a3-grid.png` | A3 |
| 26 | `lab15-c1-before-after.png` | C1 |
| 27 | `lab15-d1-2d.png` | D1 |
| 28 | `lab15-d2-nearest.png` | D2 |
| 30 | `lab15-d3-beach.png` | D3 |

觀察（講師判讀前的紀錄）：C1 雪山、D3 海灘的背包是藍綠色，LoRA 沒學到；D1 裡 IP-Adapter 0.3 兩個數字都比 LoRA 高。

上一版的圖（`lab15-prompt-only.png`、`lab15-ip-adapter.png`、`lab15-lora-before-after.png`、`lab15-*-row.png`）投影片已不再使用。
