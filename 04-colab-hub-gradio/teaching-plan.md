# 教學計畫：D1-4 斷線不怕、主管點得到

更新：2026-11-28（改版：跟著投影片做）　對應投影片：`slides.md`（33 頁，其中 3 頁 hostOnly：第 16、22、33 頁）。預算：120 分鐘（2 小時 session，見 `planning/course_roadmap.md`）。

頁碼以 `slides.md` 的順序為準（hostOnly 解答頁計入頁碼）。`slides.print.md` 匯出時會略過 hostOnly 頁，頁碼會變（例如第 17 頁在 print 版是第 16 頁）。

## 1. 怎麼使用這份計畫

- **學員**：Colab（T4）跑 `lab04-checkpoint-gradio.ipynb`。每一格左上角有 `# ▶ 代號`（S1、A1…C5），投影片上的「▶ 筆記本 XX」指的就是那一格。
- **流程**：第 5 頁是地圖與開始步驟；第 6–24 頁一頁對應幾格，學員一邊聽一邊在自己的筆記本做。「寫」的格有 4 個（A3、A4、B2、C2），其餘是跑、看。第 25–27 頁是 HF 快取、Spaces 與授權，之後是第一天總整理與小考。
- **在投影片上直接填**：第 15 頁（B2 手算表）與第 21 頁（C2 predict 步驟表），不收回。
- **沒有 GPU 額度**：Part A 用 CPU（慢，EPOCHS 改小）；B3–B4 只做估算。
- **沒有 Agent 額度**：不需要。寫的格卡住就看投影片上的程式（第 6、7、21 頁），或打開 `-solution.ipynb`。
- **誠實原則**：VRAM、時間、截圖都來自 Colab T4 實跑（`research/lab-runs.md`）。

## 2. 時間表

分鐘數取自投影片備忘（★ 講解與學員跟做的估計；未實跑的執行時間列在「待實跑」）。

| 區塊 | 頁 | 分鐘 | 標記 |
|---|---|---|---|
| 開場、需求單、目標、限制 | 1–4 | 8 | ★ |
| 地圖與開始（S1） | 5 | 5 | ★ |
| 檢查點（A1–A3 跟做 4 分） | 6 | 9 | ★ |
| 續訓（A4 跟做 3 分） | 7 | 7 | ★ |
| 跑兩次（A6–A8，**訓練時間待實跑**） | 8 | 4 | ★ |
| Hub、模型倉庫（B1）、safetensors | 9–11 | 11 | ★ |
| VRAM 為何、單位、估算 | 12–14 | 13 | ★ |
| 練習：T4 跑得動嗎（B2 跟做 2 分）、解答 | 15–16 | 12 | ★ |
| T4、OOM | 17–18 | 8 | ★ |
| 估算 vs 實測（B3–B4，**下載與量測時間待實跑**） | 19 | 5 | ★ |
| 網格（C1） | 20 | 4 | ★ |
| 寫 predict（C2 跟做約 5 分）、解答 | 21–22 | 14 | ★ |
| Gradio（C3–C4） | 23 | 7 | ★ |
| 稽核（C5） | 24 | 9 | ★ |
| HF 快取（選修） | 25 | 2 | ○ |
| HF Spaces（預告） | 26 | 1 | △ |
| 授權 | 27 | 4 | ★ |
| 第一天總整理、iPAS 小考、回家作業 | 28–32 | 9 | ★ |
| 下一堂預告（hostOnly） | 33 | 0 | — |

合計：★ 129 分、★＋○ 131 分、全部 132 分。**超出預算 120 分鐘 12 分，還不含未實跑的執行時間**（A6、A7 訓練、B4 的模型下載與量測）。這一點還沒有決定怎麼處理（候選：把第 25–26 頁移到課後、縮短第 24 頁稽核、或把續訓和 predict 的跟做時間再壓縮）。T4 實跑後以實際分鐘數為準。

## 3. 課前準備清單

- [ ] Colab T4 實跑 `lab04-checkpoint-gradio-solution.ipynb` 全部格（A1–C5），記錄每格時間，寫入 `research/lab-runs.md`
- [ ] 實跑後把 CellRef 的「預期」與 `.expect` 方塊改成實測輸出（第 8、23 頁目前標「待 T4 實跑確認」）
- [ ] Part A 第二次執行（A7 的續訓）的輸出要存檔，確認「找到檢查點：從 epoch 3 接著訓練」
- [ ] 第 20 頁的網格圖是 2 個 epoch 的模型；A7 之後的模型是 4 個 epoch，實跑後決定要不要重拍
- [ ] 第 19 頁的實測表已用 2026-11-26 紀錄（fp16 估算 0.99 GB、實測 1.19 GB；fp32 估算 1.98 GB、實測 2.17 GB）；T4 全流程重跑後要再確認
- [ ] 確認 Gradio share 網址在教室網路可開（C4）
- [ ] 決定超出的 12 分鐘（與未實跑的執行時間）怎麼處理（見第 2 節）

## 4. 已完成的檢查（本機）

- `python -X utf8 scripts/py2nb.py …/lab04-checkpoint-gradio.py`：編譯通過；18 個格的 id 不重複；學員版每個格都有 `# ▶ 代號`，TODO 格變成 `...`
- `node scripts/check-cells.mjs 04-colab-hub-gradio`：PASS（18 格、19 個 CellRef，順序與筆記本一致，TODO 格都有「寫」的 CellRef）
- `node .claude/skills/slide-order-sync/check-order.cjs 04-colab-hub-gradio`：eyebrow 編號遞增；`outline.md` 與投影片一致
- `python -X utf8 scripts/scan-zh.py 04-colab-hub-gradio`：通過
- `npm run build`：通過；`slidev export --format png`：30 頁（print 版）已輸出並逐頁目視，第 5、20 頁已修正版面
- 本機邏輯測試（只有 torch，沒有 torchvision）：A3–A7 的存檔與續訓、C2 的 predict、C3 機率總和 1.0、C5 兩次相同 True。**這不是 CIFAR-10 或 Qwen 的實跑**，只驗證程式流程，T4 實跑仍是必要的
- **沒有做**：C1 的 matplotlib 網格（本機沒有 matplotlib，未跑）；B1、B3、B4、C4 需要網路或 GPU，未跑
