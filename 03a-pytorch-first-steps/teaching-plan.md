# 教學計畫：單元 03a PyTorch 第一步

更新：（日期）　對應投影片：`slides.md`（N 頁，其中 M 頁 hostOnly）。預算：N 分鐘。

頁碼以 `slides.md` 的順序為準（hostOnly 解答頁計入頁碼）。`slides.print.md` 匯出時會略過 hostOnly 頁，頁碼會變。

## 1. 怎麼使用這份計畫

- **學員**：Colab（T4）跑 `materials/lab03a-pytorch-first-steps.ipynb`。每格左上角有 `# ▶ 代號`，投影片的「▶ 筆記本 XX」指的就是那一格。
- **流程**：每頁對應幾格，學員一邊聽一邊在自己的筆記本做。「寫」的格用提示框（PromptBox／prompt bar）交給 AI agent，寫完要逐行讀懂；不複製貼上投影片上的程式。
- **沒有 GPU 額度**：打開 `-solution.ipynb`，讀 `materials/outputs/` 的已記錄輸出。
- **沒有 Agent 額度**：打開 `-solution.ipynb` 讀同一格，然後自己打字寫（不是複製貼上）。
- **誠實原則**：投影片上的輸出、圖片、VRAM 與時間全部來自 `materials/outputs/`（Colab T4 實跑）。沒有記錄的寫「待 T4 實跑」。

## 2. 時間表

分鐘數取自投影片備忘；未實跑的執行時間列為「待實跑」。

| 區塊 | 頁 | 分鐘 | 標記 | 跟做 |
|---|---|---|---|---|

合計：★ N 分、★＋○ N 分、全部 N 分（預算 N）。超出預算時寫在這裡，並寫候選處理方式。

## 3. 課前準備清單

- [ ] Colab T4 從頭跑完每本筆記本；輸出存到 `materials/outputs/`
- [ ] 投影片上的 `.expect` 改用 `materials/outputs/` 的實跑輸出；沒有記錄的保留「待 T4 實跑」
- [ ] 程式改過的格，舊輸出會在建置時被丟掉（看建置印出的 `outputs dropped`）；重跑後再存
- [ ] 時間表與頁碼和 `slides.md` 同步
- [ ] 決定超出的時間怎麼處理
