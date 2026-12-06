# D4-1 · 指定生成第 k 類 · 工作筆記

最後更新：2026-12-06（改版：DiT-XL/2 現成模型，草稿待核准）。

## 1. 檔案

| 檔案 | 用途 |
|---|---|
| `outline.md` | 大綱（第二版草稿，待講師核准） |
| `slides.md` | 投影片（34 頁，其中 2 頁 hostOnly：21、34） |
| `teaching-plan.md` | 時間表 |
| `materials/src/lab13-cfg.py` | 筆記本原始檔 |
| `materials/lab13-cfg.ipynb`、`-solution.ipynb` | Lab L4-1（DiT-XL/2；學習評量 b＝C2＋口試） |
| `materials/lab13b-cfg-from-scratch*.ipynb`（原始檔 `src/lab13b-cfg-from-scratch.py`） | 舊版：Fashion-MNIST 從頭訓練（附錄第 33 頁，選修） |

## 2. 進度

2026-12-06 改版：
- [x] 可行性實跑（數字已上投影片，標「講師可行性實跑」）
- [x] 新版 `slides.md`、`lab13-cfg.py`；build、`check-cells`、`check-order`、`scan-zh`
- [x] 整本 T4 實跑、`nb_outputs.py extract`、第 10、12、13、24 頁換成實跑圖；PNG 檢視
- [ ] slide-reviewer
- 實跑發現：diffusers 的 DiT 每個區塊各有一張類別查表（28 張），第 14、16 頁已照實跑改寫

舊版（2026-11-25）：

- [x] 大綱、投影片、筆記本
- [x] 本機 CPU 煙霧測試（見 lab-runs）
- [x] Colab T4 實跑（2026-11-25）；第 5、12、14、16、22 頁已換成實跑輸出
- [x] build、PNG 檢視、`check-order.cjs`、`scan-zh.py`
- [ ] slide-reviewer 審查（結果記在 `planning/reviews-d4.md`）

## 3. 決定

| 日期 | 內容 |
|---|---|
| 2026-11-25 | FID／KID 用 lab 自己訓練的分類器特徵（128 維，以真實圖標準化），不下載 Inception：少一個相依套件，且讓學員看到「特徵點雲」的完整程式；投影片明說數字不能和論文比 |
| 2026-11-25 | 多樣性沿用 D3-1 的 `mean_pairwise`（同類兩兩距離），讓 GAN 與擴散用同一把尺 |
| 2026-11-25 | CFG 採 diffusers 的寫法 ε_uncond ＋ w·(ε_cond − ε_uncond)，w＝1 即一般條件模型；論文寫法差 1 在第 9 頁註明 |
| 2026-11-25 | D3-3 的 lab11 還不存在（平行建置中），lab13 自帶完整的小 U-Net 與排程，不載入 L3-3 的檢查點；第二階段再對齊符號 |

| 2026-12-06 | 改版：需求單改成「給類別名稱就出圖」；用現成的 `facebook/DiT-XL-2-256`（CC BY-NC 4.0，本課非營利可用）；學習評量（b）＝C2 自己寫 CFG 那一行並和 pipeline 對答案（T4 上最大差異 0.0）＋口試；從頭訓練移到附錄選修 |

## 4. 本單元詞彙（中文統一）

| 英文 | 中文 | 首次出現頁 |
|---|---|---|
| class-conditional image generation | 類別條件影像生成 | 5 |
| class embedding | 類別嵌入 | 16 |
| embedding | 嵌入 | 16 |
| classifier guidance | 分類器引導 | 17 |
| label dropout | 標籤丟棄 | 18 |
| classifier-free guidance (CFG) | 無分類器引導 | 19 |
| guidance scale (w) | 指導強度（guidance_scale） | 11 |
| FID / KID | FID／KID（特徵點雲的距離） | 23 |

## 5. 待講師注意

- 學習評量（b）繳交方式。
