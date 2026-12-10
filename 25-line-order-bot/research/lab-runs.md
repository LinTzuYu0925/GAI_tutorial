# 25-line-order-bot Lab 實跑紀錄

每本筆記本在 Colab 從頭跑完後記一列。投影片上的數字、圖片、VRAM 與時間只能引用這裡有紀錄的實跑。

| 日期 | 筆記本 | GPU | torch | 其他套件版本 | VRAM 峰值 | 總時間 | seed | 結果／備註 |
|---|---|---|---|---|---|---|---|---|

## 2026-12-10 講師本機 CPU：評分工具自我測試（不是 LLM，不是 T4）

- **目的**：確認 `score.py`、`check_contract.py` 會正確分出正確、錯、編造、漏掉。用的是關鍵字比對的假機器人（不在 repo，只在講師暫存區），**不是**參考答案。
- **假機器人 1**（找最長的品名或別名；甜度、冰塊只認 menu.json 的原字；數量一律 1；找不到品項就猜珍珠奶茶）：
  - 180 格：正確 155、錯 13、編造 12、漏掉 0 → 格子正確率 86.1%；整列全對 19/30；門檻未通過（exit 1）。
  - 錯的都在預期的地方：「三分糖／五分糖／七分糖／零糖」沒換成標準寫法、「冰塊少一點」、數量（兩杯、x2、3杯、2杯）連帶金額。
  - P25 美式咖啡、P26 抹茶拿鐵：店裡沒賣，猜成珍珠奶茶 → 每則 6 格編造。
- **假機器人 2**（品名代替 id、「大杯」、「五分糖」）：`check_contract.py` 列出 9 個不符合契約的地方。
- **投影片引用**：第 13 頁可以引用假機器人 1 的報告，但要標明「只比對關鍵字的程式，不是 LLM」。
- **注意**：純關鍵字就有 86%，表示第 1 階段的資料對「換寫法」和「店裡沒賣」最敏感；門檻 X 等 LLM 參考實跑後再定。

## 2026-12-10 講師本機：第 1 階段參考答案（雲端 Gemini；不是 T4，不用 GPU）

- **參考答案**：`instructor/phase1_ref_bot.py`（git 忽略，不公開）。LLM 只抽欄位（品名從菜單清單挑、甜度與冰塊有換算規則、沒寫的填 null）；程式把品名換成 id、檢查值、用 menu.json 算金額；不在菜單就回 None。
- **模型**：gemini-3.5-flash-lite（google-genai 3.8.0，Python 3.14.9），一則一次呼叫，max_output_tokens 256。
- **第 1 次**：180 格全對（正確 180、錯 0、編造 0、漏掉 0），整列全對 30/30，簡體 0，平均 6.09 秒／則。
- **第 2 次**：同樣 180 格全對，平均 8.74 秒／則（延遲隨時段變動）。
- **門檻**：定為格子正確率 ≥ 95%、編造 0、簡體 0、程式錯誤 0（關鍵字假機器人 86.1% 過不了；好的 LLM 版本可以錯最多 9 格）。
- 原始輸出：`instructor/report-phase1-ref.json`、`instructor/report-phase1-ref-run2.json`（git 忽略）。

## 2026-12-10 講師本機：第 2 階段評分程式自我測試（CPU，不呼叫模型）

- **抄答案的假機器人**（handle 照 gold 的 should_clarify 追問、export_table 直接回 gold）：3 份 79 則、245 格全對，追問 F1 1.00，總分 100.0。
- **什麼都不做的假機器人**：總分 0.6（穩定是乘上去的，不做事拿不到分）。
- **check_contract.py --phase 2**：回錯的 kind、品名代替 id、「中杯」都會被抓出來，訊息指到學生的程式，不是 score.py。
- 第 1 階段用同一支 score.py 重跑關鍵字假機器人：結果和之前一樣（86.1%），沒有被改壞。

## 2026-12-10 講師本機：第 2 階段參考答案（雲端 Gemini；不是 T4）

- **參考答案**：`instructor/phase2_ref/`（git 忽略）。LLM 只回「操作」（add／copy／update／cancel），程式管狀態、權限、菜單、金額；語音、照片也用 Gemini 轉文字。所有模型呼叫都包在 `contract/llm_cache.py`。
- **模型**：gemini-3.5-flash-lite（google-genai 3.8.0），temperature 0。
- **第 1 次**：總分 91.2；格子正確率 93.3%（正確 222、錯 2、編造 0、漏掉 14），追問 F1 0.94，穩定 0.84。錯的是參考答案自己的程式問題（「梅綠」沒用 item_raw 對別名；「那換冰淇淋紅茶」沒有當成新點），修掉後重跑。
- **第 2 次**（修過）：總分 90.4；格子正確率 95.5%（正確 234、錯 4、編造 7、漏掉 0），追問 recall 0.88、precision 1.00，穩定 0.82，簡體 0。
  - chat01 全對。chat02：「跟剛剛一樣」複製錯杯（Lily 被複製成小陳的布丁奶茶）。chat03：「烏龍綠」被模型當成黃金烏龍 → 多出一列、7 格編造、少問一次。這兩個都是開發集刻意放的陷阱，標準答案沒有問題。
  - **延遲**：當天 API 很忙（多次 503、重試），每則平均 5–26 秒，最慢 428 秒；所以「穩定」只有 0.82。這是 L5 延遲要量的東西，不是評分程式的問題。
- **用錄下來的回答重播**（`--cache replay`，0 次 API 呼叫）：總分 92.9（格子一樣，穩定 1.00）。
- **webhook 模式**：講師的參考伺服器（`instructor/phase2_ref/server.py`，只用內建套件）＋ score.py 的模擬 LINE，伺服器用 replay 開：總分 92.9，和 direct 重播完全一樣；同一個伺服器連跑兩次也一樣。每則 0.04–1.1 秒。
  - 實跑時找到兩個問題並修掉：Windows 的 `localhost` 先試 IPv6，伺服器只聽 IPv4 時每次連線多等 2 秒（score.py 的伺服器改成 IPv4／IPv6 都收，連線時把 localhost 換成 127.0.0.1）；重跑時沿用同一個 groupId 會拿到上次的 state（改成每次跑用新的 groupId、事件 id）。
- **還沒實跑**：Colab T4 的 L7 自架版本、`team-kit/colab_launcher.ipynb`、`team-kit/check.yml`（要一個 GitHub 測試 repo）。
- 原始輸出：`instructor/phase2_ref/report-dev-*.json`、`.html`；錄下來的回答 `llm_cache.jsonl`（142 筆）（都在 git 忽略的資料夾）。

## 2026-12-10 — `score.py --smoke`（LINE 接頭檢查）自測，本機 Windows

- 只做 LINE 的假伺服器（驗簽章、每則回「收到」、沒有 kind 標頭、沒有 `/table`、不下載媒體）：必過 5/7（✗ kind 標頭、✗ `/table` 404），之後要過 0/2，結束碼 1。
- 同一個假伺服器，但 `LINE_API_BASE` 指到不存在的 port（模擬 SDK 沒改網址）：必過 2/6；回覆 0 則並提示 `LINE_API_BASE`／`line_base_path`；伺服器出錯顯示「處理到一半斷線」。
- 沒開伺服器：`/health` ✗，提示檢查 `PORT`、`WEBHOOK_URL`。
- 參考伺服器（`instructor/phase2_ref`，即時呼叫 Gemini）：必過 7/7、之後要過 2/2，每則 1.4–2.0 秒。
- 改寫 webhook 送出程式後回歸：參考伺服器＋`ORDER_BOT_LLM_CACHE=replay`，webhook 模式總分 92.9（和之前相同）。

## 2026-12-10 — team-kit LINE 接頭雛形（`server.py`＋假 `bot.py`），本機 Windows

暫存 repo 照 team-guide 的結構（`server.py`、`bot.py` 在最上層，`tools/` 放 score.py、contract、menu、phase2），`.env` 用隨機產生的測試 secret／token。

- `check_contract.py --phase 2 --bot bot.py`（假 bot）：符合契約（提醒：/結單 沒有 summary）。
- `server.py --test`＋`score.py --smoke`：必過 7/7、之後要過 2/2（文字 0.02 秒、語音照片 0.05 秒）。
- `server.py --test`＋`score.py --phase 2 --mode webhook`（假 bot）：3 份 79 則，出錯 0，總分 0.6（表是空的，預期）。
- 把 bot 換成講師參考 bot（`ORDER_BOT_LLM_CACHE=replay`），同一個 `server.py --test`：webhook 模式總分 92.9（格子 234／245、F1 0.93、穩定 1.00），和 direct 模式相同 → 接頭沒有改動資料。
- 模擬 Colab：沒有 `.env`、金鑰只放環境變數，`server.py --test --port 8001`＋`score.py --smoke --webhook-url http://localhost:8001/callback`：7/7＋2/2。
- 沒有金鑰：`server.py` 印出「缺 LINE_CHANNEL_SECRET 或 LINE_CHANNEL_ACCESS_TOKEN…」後結束。
- 沒測：接真的 LINE channel（沒有 channel）、Colab 實跑。

## 2026-12-10 — `team-kit/tests/test_contract.py`，本機 Windows

本機沒有裝 pytest，用一個只提供 `pytest.skip` 的替身逐一呼叫 4 個 test 函式（測試檔只用到 `pytest.skip`）；還沒用真的 pytest 9.2.0、也還沒在 GitHub Actions 跑過。

- 假 `bot.py`：4 過。
- 講師參考 bot，`llm_cache.jsonl` 沒有範例的錄音：1 過、3 跳過（提示先 `--cache record`）。
- 用 `check_contract.py --phase 2 --cache record` 錄範例一次（即時 Gemini），拿掉金鑰再跑：4 過。
- 故意寫錯的 bot（kind='ok'、item_id 寫品名、不擋重送）：1 過、3 失敗，訊息分別指出 kind、item_id、重送多一列。
