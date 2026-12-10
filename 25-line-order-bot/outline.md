# 單元 25 · 手搖飲團購機器人挑戰

> 依據：`planning/challenges/drink-order-bot.md`（2026-12-10 講師核准的設計）。**狀態：草稿，待講師核准**（instructional-design 第 6 步：核准前不製作投影片）。
> 時間：第 1 階段課堂約 3 小時（本 deck 的 Part A、B）；第 2 階段說明約 40 分鐘（Part C），之後 1–2 週分組回家完成。
> **不教**：tool calling、MCP、RAG、多代理人（Agent 模組）；Google Sheet 以外的資料庫。

## 1. 學員假設與學習目標

- **學員**：已完成 L01–L20。會用 Gradio（L04）、呼叫雲端 LLM 並逐列驗證（L19）、自架 4-bit 模型（L19）、QLoRA（L20）、多語 embedding 搜尋（L22，若已上）。其他課程已學過申請 LINE 金鑰、做 LINE Bot。
- **不教**：LINE 金鑰申請（其他課程已教）；Docker、雲端主機帳務。

學完第 1 階段，學員能夠：

1. **和 AI 一起**從零做出網頁點單工具：一句完整的點單 → 驗證過的一列 → CSV 或 Google Sheet。
2. **用 `score.py`** 量自己的正確率、編造、漏掉，並依紅格子修正。

聽完第 2 階段說明，學員能夠：

3. **說明**外面的介面（contract）和裡面的介面（各組自訂）的差別，並在第 0 週交出架構。
4. **說明**每一層需求要解決的問題、要用哪一堂學過的工具。
5. **說明**分組用 GitHub 的流程：issue → branch → 自己跑檢查 → merge 進 dev → CI；截止前 dev → main。

## 2. 概念地圖

| 概念 | 白話定義 | 解決的問題 | 先備 | 例子 | 常見誤解 |
|---|---|---|---|---|---|
| 完整點單 | 一句話裡品項、甜度、冰塊都講了 | 第 1 階段先把最單純的情況做對 | L19 | 「我要一杯四季春半糖少冰」 | 做得出這個就做完了 |
| 價格交給程式算 | 模型只抽欄位，金額用菜單算 | 模型算錯錢 | L19 作業 | 大杯 + 珍珠 | 模型會算數 |
| 驗證 | 每一格都要在菜單允許的值裡 | 編造、寫法不一 | L19 B4 | 熱飲不能少冰 | 提示詞寫了就會照做 |
| 追問 | 不清楚就在群組問，不猜 | 編造的代價比漏掉大 | L19 對答案 | 「珍奶要幾分糖？」 | 問越多越安全 |
| 事件紀錄（event log） | 一則訊息一行 JSON，可以重播 | 同一份測驗大家都能重跑 | L17 JSONL | `{"id","ts","user","type","text"}` | 用 LINE 匯出的 .txt 就好（語音會不見） |
| Contract（外面的介面） | 機器人和評分程式之間固定的函式和型別 | 每組做法不同，評分卻要一樣 | — | `handle(event, state)` | 每組自己定格式 |
| Port／Adapter（裡面的介面） | 核心不認識 LINE 和模型，透過介面換零件 | 四個人分頭做還合得起來 | — | 雲端 NLU ↔ 自架 NLU | 先寫再說，最後再接 |
| CI | 每次 push 到 dev 自動跑檢查和評分 | 改壞了馬上知道 | — | GitHub Actions | CI 要 GPU |
| 簡體字率 | 回覆和表格裡簡體字的數量 | 小模型會飄簡體 | L19、L20 | 0 才合格 | 換提示詞就好 |

## 3. 投影片順序（草稿，約 31 頁）

| # | 標題 | 區塊 | 一句話重點 | ★/○/△ | 學員看得到 |
|---|---|---|---|---|---|
| 1 | 手搖飲團購機器人挑戰 | 封面 | | ★ | 是 |
| 2 | 福委會：每天中午團購，訊息爆炸、常點錯 | A · Frame | 真實痛點：漏單、甜度冰塊錯、算錢錯 | ★ | 是 |
| 3 | 做完長什麼樣子 | A · 目標 | 第 1 階段網頁點單 → 表；第 2 階段 LINE 群組機器人（實跑截圖，待實跑） | ★ | 是 |
| 4 | 兩個階段、一道門檻 | A · 規則 | 第 1 階段個人、有引導；通過才進第 2 階段；第 2 階段 4 人一組、只給需求 | ★ | 是 |
| 5 | 這不是 L19 再做一次 | A · 為什麼難 | L19 做的是第 1 階段；第 2 階段多了狀態、追問、語音、自架、團隊 | ★ | 是 |
| 6 | 第 1 階段：今天要做的五步 | B · 地圖 | 網頁 → LLM 抽欄位 → 驗證 → 存表 → 結單 | ★ | 是 |
| 7 | 菜單變成 menu.json：驗證就靠它 | B · 資料 | 允許的甜度、冰塊、加料都寫在菜單裡：驗證就靠它 | ★ | 是 |
| 8 | 步驟 1：網頁和空的 parse_order，先讓介面通 | B · 步驟 | 給 AI 的話怎麼說；怎麼確認做好了 | ★ | 是 |
| 9 | 步驟 2：規則寫清楚，讓 LLM 回 JSON | B · 步驟 | 欄位、允許值、不知道填 null | ★ | 是 |
| 10 | 步驟 3：驗證，不要相信；金額交給程式算 | B · 步驟 | 不合格標紅、寫出原因 | ★ | 是 |
| 11 | 步驟 4：存進 CSV 或 Google Sheet | B · 步驟 | 先 CSV；Sheet 是加分 | ★ | 是 |
| 12 | 步驟 5：結單，給負責人打電話用 | B · 步驟 | 依品項統計 | ★ | 是 |
| 13 | 用 score.py 檢查自己：紅格子告訴你改哪裡 | B · Measure | 正確、編造、漏掉、紅格子（實跑輸出，待實跑） | ★ | 是 |
| 14 | 門檻：正確率 ≥ 95%、編造 0、簡體 0，再加現場 3 單 | B · Gate | 參考答案兩次都 100%；只比對關鍵字的假機器人 86%，過不了 | ★ | 是 |
| 15 | 第 2 階段：真的群組長這樣 | C · Frame | +1、改單、語音、照片、亂入的訊息 | ★ | 是 |
| 16 | 事件紀錄：一則訊息一行，可以重播 | C · 資料 | 為什麼不用 .txt 匯出：語音會不見 | ★ | 是 |
| 17 | 標準答案裡有什麼 | C · 資料 | final_orders、should_clarify、notes | ★ | 是 |
| 18 | 外面的介面我們定、裡面的介面你們定 | C · 架構 | contract：Event → handle → Reply、export_table | ★ | 是 |
| 19 | Ports and adapters：核心不認識 LINE | C · 架構 | 同一個 handle，接 LINE、接評分、接 Gradio | ★ | 是 |
| 20 | 第 0 週：架構要交什麼 | C · 架構 | ARCHITECTURE.md、型別、介面、假零件、check_contract 通過、--smoke 必過 | ★ | 是 |
| 21 | 第 0 週檢查點：LINE 接頭先通 | C · 架構 | team-kit 的 server.py 是骨架，補完 LINE 的函式、填兩個金鑰；server.py --test＋score.py --smoke 逐項 ✓／✗（實跑節錄） | ★ | 是 |
| 22 | 需求 L1–L3：狀態、追問、對菜單、分帳 | C · 需求 | 各自用到哪一堂 | ★ | 是 |
| 23 | 需求 L4、L6：語音、照片、不被訊息騙 | C · 需求 | 「先問 AI」找 ASR；手寫照片用 VLM（必做）；聊天內容是資料不是指令 | ★ | 是 |
| 24 | 需求 L5：用數字做決定 | C · 需求 | 正確率、編造 vs 漏掉、該問有沒有問、成本、延遲、個資 | ★ | 是 |
| 25 | 需求 L7：自架，而且 0 個簡體字 | C · 需求 | 方法不限；提示：L20 的 QLoRA | ★ | 是 |
| 26 | 伺服器放哪裡 | C · 部署 | Colab T4 + tunnel（預設）、筆電、免費主機、分離部署 | ★ | 是 |
| 27 | score.py 在三個地方跑 | C · Measure | 筆電、Colab、GitHub Actions；模擬 LINE 聊天畫面 | ★ | 是 |
| 28 | GitHub 分組流程 | C · 團隊 | issue → branch → merge 進 dev → CI；截止前 dev → main；金鑰不進 git | ★ | 是 |
| 29 | 角色分工與個人責任 | C · 團隊 | 每人負責一個模組、自己合併進 dev、自己的 AI 協作紀錄 | ★ | 是 |
| 30 | 交什麼、怎麼評分、時程 | C · 評分 | 隱藏測驗、決策備忘、現場展示、個人項目 | ★ | 是 |
| 31 | 講師備註：測試卡、時段、隱藏資料存放 | 講師 | | ★ | 否（hostOnly） |

## 4. Lab／材料

| 材料 | 檔案 | 狀態 |
|---|---|---|
| 菜單 | `materials/menu.json` | 已完成：50嵐 板橋雙十店，81 項（Google Maps 菜單分類，2026-12-10）；甜度、冰塊、加料、只限冷飲待到店確認 |
| 第 1 階段開發集 | `materials/phase1/dev.jsonl`、`gold.csv` | 已完成：30 則（`src/make_phase1.py`） |
| 第 2 階段開發集 | `materials/phase2/dev/chat01–03.jsonl`、媒體、`gold01–03.json` | 已完成：3 份 79 則，語音 5 段（合成）、照片 1 張（合成）（`src/make_phase2.py`）；隱藏集 2 份在 `instructor/`，不進 repo |
| Contract | `materials/contract/`（types、bot_api、webhook.md、llm_cache、examples）、`check_contract.py` | 已完成 |
| 評分 | `materials/score.py`（direct／webhook，模擬 LINE 聊天頁，`--cache`） | 已完成；webhook 模式用講師的參考伺服器測過 |
| LINE 接頭雛形 | `materials/team-kit/server.py`、`bot.py`（假核心）、`server-guide.md` | 已完成：`--smoke` 7/7＋2/2；參考 bot 經過它 webhook 模式 92.9（和 direct 相同）；**還沒接過真的 LINE channel** |
| 指南 | `phase1-guide.md`、`phase2-requirements.md`、`phase2-guide.md`、`team-guide.md`；AI 協作紀錄表格在指南裡 | 已完成 |
| Colab 啟動筆記本、CI 範例 | `materials/team-kit/`（colab_launcher.ipynb、check.yml、ARCHITECTURE.md、.env.example） | 已寫好；啟動筆記本和 CI 待實跑 |

## 5. 常見誤解

- 「第 1 階段做出來就會做第 2 階段」：狀態、追問、語音讓難度跳一級。
- 「提示詞叫它不要寫簡體就好」：要用 score.py 量，0 才算。
- 「四個人各寫各的，最後再接」：沒有先定介面就合不起來。
- 「CI 會跑我的 GPU 模型」：CI 在 GitHub 的機器上，沒有 GPU。

## 6. 待查證

- `line-bot-sdk` v3 能否覆寫 API host（模擬 LINE API 用）。
- Messaging API 設定 webhook URL 的端點。
- OpenCC 衍生的簡體專用字表。
- L7 在 T4 的延遲、VRAM、正確率（參考實跑）。

## 7. 待講師決定

- 第 2 階段各需求的及格線（第 2 階段參考實跑後）。
