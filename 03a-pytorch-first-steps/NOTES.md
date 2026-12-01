# 單元 03a · PyTorch 第一步 · 工作筆記

最後更新：2026-12-02。

## 1. 檔案

| 檔案 | 用途 |
|---|---|
| `outline.md` | 大綱（講師核准後才製作投影片） |
| `slides.md` | 投影片（34 頁，其中 1 頁 hostOnly：34；第 28 頁解答因為是自學單元而開放）；`components/CompGraph.vue` 是本單元的計算圖（forward／blank／backward 三種模式） |
| `components/` | 練習頁輸入欄位 `FillIn`、`FillClear`、`answerStore`；提示詞複製 `PromptBox`、`PromptBlank`（從 `templates/deck/` 複製） |
| `teaching-plan.md` | 時間表 |
| `materials/` | Lab 筆記本（學員版、解答版）、輸出 |
| `research/sources.md`、`research/lab-runs.md` | 查證紀錄；Colab T4 實跑紀錄 |

建置：本資料夾 `npm run dev`、`npm run build`、`npm run export:png`、`npm run export`。不要在此執行 `npm install`。

## 2. 進度

- [x] 大綱核准（2026-12-02）
- [x] 投影片、Lab 筆記本
- [x] 本機 CPU 從頭跑完解答筆記本（`research/lab-runs.md`）；Colab 實跑待做
- [x] build、匯出 PNG 並逐頁檢視、`check-order.cjs`、`scan-zh.py`、`check-cells.mjs`
- [ ] slide-reviewer 審查

## 3. 決定

| 日期 | 內容 |
|---|---|
| 2026-12-01 | 學員不會 Keras：新增本單元（課前自學），用 NumPy／sklearn 當起點，以計算圖解釋所有之後會用到的寫法 |
| 2026-12-02 | 寫的格 5 格（A4、B1、B4、C1、C2），超過 followalong-lab 建議的 4 格：講師選擇「小步驟、學員自己打字」 |
| 2026-12-02 | 資料雜訊 0.15：sklearn 0.890 對 TinyNet 0.985（雜訊 0.25 時差距只有 5.5 個百分點） |

## 4. 本單元詞彙（中文統一）

| 英文 | 中文 | 首次出現頁 |
|---|---|---|
| Tensor | 張量 | 8 |
| Computation graph | 計算圖（「記帳」） | 12 |
| Leaf（leaf tensor） | 葉節點 | 12 |
| grad_fn | （不翻，「誰算出它的」） | 12 |
| autograd | 自動微分 | 14（講者備註） |
| Gradient accumulation | 梯度累加 | 16 |
| Freeze | 凍結 | 14 |
| logits | （不翻，各類別的分數） | 18 |
| CrossEntropy | 交叉熵（投影片寫英文） | 10 |
| optimizer | （不翻） | 21 |

## 5. 翻譯略過與待講師注意
