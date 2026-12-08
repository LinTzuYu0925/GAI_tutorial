# D5-1 · 客服單要花多少 token？注意力從哪裡來 · 工作筆記

最後更新：2026-12-09（改版：注意力用 manim 圖教、跟著做的 lab、加入 cross-attention）。

## 1. 檔案

| 檔案 | 用途 |
|---|---|
| `outline.md` | 改版大綱（2026-12-08 講師核准，2026-12-09 開始製作） |
| `slides.md` | 投影片（38 頁：主線 35 頁，其中 3 頁 hostOnly；附錄 3 頁） |
| `teaching-plan.md` | 時間表（含跟做分鐘） |
| `materials/data/tickets.jsonl` | 40 張合成繁中客服單（附英文、類別、緊急程度）；D5-3、D5-4 複製使用 |
| `materials/src/lab17-tokens-attention.py` | 筆記本原始檔（格子 S1、A1–A3、B1–B2、C1–C4、D1；寫格 A3、C2） |
| `materials/lab17-tokens-attention.ipynb`、`-solution.ipynb` | Lab L5-1（跟著做） |
| `materials/outputs/` | 解答筆記本的輸出（`nb_outputs.py extract`）；投影片的 `.expect` 只引用這裡 |
| `manim/scenes.py` | 12 個 manim 場景（ManimCE 0.22.1，conda env `ml-helper`，不用 LaTeX） |
| `manim/probe_coords.py` → `manim/data/probe.json` | 第 14 頁 ProbeLayers 的真實 2D 座標 |
| `manim/render.py` | 渲染全部場景 → `public/m17/<場景>_<段>.mp4`、每段最後一格 `.png`、`sections.json` |
| `components/ManimClip.vue` | 點一下播一段；匯出時顯示該段最後一格 |
| `public/lab17-d1-heatmap.png` | D1 的實跑輸出（`public/lab17-b1-embed.png` 是 B1 的相似度表，第 9 頁改用 3D 示意圖後沒有使用，學員在筆記本會看到同一張） |

重新渲染：在 deck 資料夾執行 `/c/Users/lspss/miniconda3/envs/ml-helper/python.exe manim/render.py`（`manim/media/` 不進 git）。`public/embed_sim.png`、`public/attention_heatmap.png` 是舊版的圖，投影片已經沒有使用，可以刪除。

## 2. 進度

- [x] 改版大綱（講師核准）、manim 場景、投影片、跟著做的筆記本
- [x] 本機 CPU 實跑解答筆記本（2026-12-09），輸出抽到 `materials/outputs/`
- [x] `check-cells`、`check-order.cjs`、`scan-zh.py`、`npm run build`、PNG 逐頁檢視
- [ ] 講師在 Colab 從頭跑一次，核對數字（`research/lab-runs.md`）
- [ ] PDF 匯出、slide-reviewer 審查
- [ ] commit（先 commit `-solution.ipynb`）

## 3. 決定

| 日期 | 內容 |
|---|---|
| 2026-11-26 | 單價用**假設值**（輸入 1、輸出 5 美元／百萬 token），不寫任何廠商報價；lab 要學員自己查價並寫日期 |
| 2026-11-26 | 成本模型去掉固定的系統提示詞：它會蓋掉語言差異；改成「回覆 ≈ 客服單 2 倍、同語言」，系統提示詞留給 D5-3 的 usage |
| 2026-11-26 | 熱力圖拿掉第一個 token（平均拿 0.47 的注意力，像休息站）再重新正規化，並在投影片說明 |
| 2026-11-26 | 誠實呈現：繁中比英文貴多少依 tokenizer 而定（1.02～1.84 倍），不寫成「繁中一定貴很多」 |
| 2026-11-26 | 手算練習用 d＝4（√d＝2），只需要 e^0、e^0.5、e^1 三個數 |
| 2026-12-08 | 注意力參考 3Blue1Brown 的教法改用圖教；manim、「蘋果」、遮罩進主線、跟著做（outline §10） |
| 2026-12-09 | ManimCE、不裝 LaTeX；用 Qwen 的尺寸 896 → 64 標 W_Q、W_K，GPT-3 的 12,288 → 128 只放一行對照 |
| 2026-12-09 | 拿掉解決方案卡和風險頁；cross-attention（第 28–29 頁）進主線，多頭、LSTM 移到附錄 |
| 2026-12-09 | ProbeLayers 用講師本機 CPU 的座標（決定性的 fp32 計算），Colab 跑完再核對 |
| 2026-12-09 | 第 9 頁：右邊的相似度表換成 3D「意思的空間」manim 示意（EmbedSpace，仿 3b1b E(mole)），實測 cosine 改寫在圖說；引入「嵌入空間＝意思的空間」 |

## 4. 本單元詞彙（中文統一）

| 英文 | 中文 | 首次出現頁 |
|---|---|---|
| BPE (Byte Pair Encoding) | 位元組對編碼 | 6 |
| embedding | 嵌入 | 9 |
| embedding space | 嵌入空間（意思的空間） | 9 |
| bag of words | 詞袋 | 10 |
| RNN | 循環神經網路 | 11 |
| hidden state | 隱藏狀態 | 11 |
| seq2seq | 序列到序列 | 12 |
| encoder / decoder | 編碼器／解碼器 | 12 |
| attention | 注意力 | 13 |
| ΔE | 變化量（加到原本向量上的箭頭） | 15 |
| query / key / value | 查詢／鍵／值 | 18、19、22 |
| mask | 遮罩 | 17、21 |
| self-attention | 自注意力 | 28 |
| cross-attention | 交叉注意力 | 28 |
| IP-Adapter | （模型名，不翻） | 29（L15 學過） |
| multi-head | 多頭 | 36（附錄） |
| LSTM / GRU | 長短期記憶／閘門循環單元 | 37（附錄） |

## 5. 待講師注意

- 投影片上的數字來自講師本機 CPU（tiktoken 0.14.0、transformers 5.24.0、torch 2.15.0+cpu）。Colab 的版本不同時，token 數可能差一點點，跑完請核對。
- C4 的第一行印出「是一張客服單的 1 倍」（n＝23 和自己比）。看起來有點怪但沒有錯；要改的話得重跑 C4 並重新抽輸出。
- 第 18–22 頁的 Q、K 方向和分數是編的（「示意」），只有第 14、27、30 頁是真實資料。
