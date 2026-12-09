# D5-3 · 雜亂訊息變成一張表：雲端 API 還是自架 · 工作筆記

最後更新：2026-12-09。

## 1. 檔案

| 檔案 | 用途 |
|---|---|
| `outline.md` | 大綱（含 slide-table、cell-map） |
| `slides.md` | 投影片（44 頁，其中 7 頁 hostOnly） |
| `teaching-plan.md` | 時間表、回家作業、課前清單 |
| `materials/src/make_data.py` | 產生兩份合成資料和標準答案表（固定 seed） |
| `materials/data_upload/orders_messy.jsonl`、`orders_gold.csv` | 課堂：24 則訂單訊息＋標準答案表 |
| `materials/data_upload/repair_notes.jsonl`、`repair_gold.csv` | 作業：40 則送修登記＋標準答案表（放 `data_upload/`：根目錄 `.gitignore` 擋掉所有 `data/`，作業資料要進 repo，Colab 才下載得到） |
| `materials/src/lab19-order-table.py` | 課堂 lab 原始檔（跟做，有格子編號）；解答會發給學員 |
| `materials/src/lab19b-repair-table.py` | 回家作業原始檔（CPU、只用 Gemini）；解答不發 |
| `research/lab-runs.md`、`research/runs/` | 實跑紀錄與原始輸出 |

## 2. 進度

- [x] 重新規劃（訂單訊息 → 資料表；跟做 lab＋同步驟的回家作業）
- [x] 兩份資料、兩本筆記本（py2nb 編譯、學生版 TODO 清空）
- [x] 講師本機實跑：課堂 lab 的雲端部分、回家作業全部（真的呼叫 Gemini）
- [x] 本機 CPU 試跑自架：Qwen2.5-0.5B（0／24 合格）；1.5B 見 `research/lab-runs.md`
- [ ] 講師 Colab T4 實跑課堂 lab：C2、C3、D1、D2 Gradio 截圖
- [x] build、PNG 逐頁檢視、`check-cells`、`check-order.cjs`、`scan-zh.py`
- [ ] slide-reviewer 審查

## 3. 決定

| 日期 | 內容 |
|---|---|
| 2026-11-26 | 用 Gemini 免費 API（`gemini-3.5-flash-lite`，`google-genai`）；成本欄用付費層單價換算，並標註免費層的限流與資料再利用 |
| 2026-11-26 | 自架成本＝秒數 × 假設 GPU 租金（0.5 美元／小時），標示為假設 |
| 2026-12-09 | 任務從「客服單分類」改成「雜亂訊息 → 結構化資料表」：課堂和回家作業同一套步驟（遮個資 → 規則 → 驗證 → 資料表 → 對答案），換資料（訂單訊息 → 送修登記） |
| 2026-12-09 | 分數由我們的 `compare` 算（格子正確率、整列全對、編造、漏掉、紅格子）；學員只對照，不自己改分 |
| 2026-12-09 | 課堂 lab 改成跟做（S1、A1–A3、B1–B8、C1–C3、D1–D2），4 個寫格（A2、B2、B4、B7）用提示詞條 |
| 2026-12-09 | 自架保留，做同一個任務（Qwen2.5-1.5B fp16、4-bit）：決策表三列可以直接比 |
| 2026-12-09 | 課堂 lab 的解答發給學員當參考；作業解答不發，L20 開場講 |
| 2026-12-09 | 一次送 8 則（批次），用 id 對回原訊息；沒過的單獨重問一次，還是不合格就「交給人工」（留在表裡） |
| 2026-12-09 | 舊版 lab19-triage 和 `tickets.jsonl`、`lab19-gradio-ui.png` 刪除（git 歷史裡有；deck 17 有自己的 tickets 副本） |

## 4. 本單元詞彙（中文統一）

| 英文 | 中文 | 首次出現頁 |
|---|---|---|
| structured data | 結構化資料 | 4 |
| SDK | 軟體開發套件 | 6 |
| PII | 個資 | 9 |
| regex | 正規表示式 | 9 |
| masking | 個資遮罩（遮個資） | 9 |
| usage | 用量（token 數） | 10 |
| system prompt / `SYSTEM` | 系統提示詞（規則） | 10 |
| validation | 驗證 | 13 |
| batch | 批次 | 16 |
| DataFrame | 資料表 | 17 |
| ground truth | 標準答案表 | 18 |
| hallucinated value | 編造（訊息沒寫的值被填上） | 18 |
| missed value | 漏掉（訊息有寫卻留空） | 18 |
| chat template | 對話範本 | 21 |
| quantization | 量化 | 22 |
| GGUF / Ollama | — | 28 |
| streaming | 串流 | 29 |
| structured outputs | schema 強制輸出 | 29 |
