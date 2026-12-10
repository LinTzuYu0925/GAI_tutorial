# D5-2 · 模型怎麼寫出一封回覆 · 工作筆記

最後更新：2026-12-09（改版：講師權重、跟著做、照 3b1b DL5／DL7 的順序講）。

## 1. 檔案

| 檔案 | 用途 |
|---|---|
| `outline.md` | 改版大綱（2026-12-09 講師核准） |
| `slides.md` | 投影片（40 頁，其中 2 頁 hostOnly；37–40 附錄） |
| `teaching-plan.md` | 時間表 |
| `materials/src/lab18-mini-gpt.py` | 筆記本原始檔（格子 S1、A1–A3、B1–B5、C1–C4、D1；寫格 B3、C1） |
| `materials/src/train_checkpoints.py` | 講師訓練權重的腳本（模型程式和 B1 一樣） |
| `materials/src/make_replies.py` → `materials/data/replies.txt` | 合成客服回覆（模板、seed 2026） |
| `materials/data_upload/minigpt_step0000／0100／0500／2000.pt`、`minigpt_nomask.pt` | 講師權重（fp16，各約 1.8 MB）；放在 `data_upload/`，因為根目錄 `.gitignore` 擋掉所有 `data/` |
| `materials/data_upload/minigpt_history.json` | 訓練紀錄（每 100 步的 train／val loss、秒數） |
| `materials/outputs/` | 解答筆記本的輸出（投影片只引用這裡） |
| `public/m17/` | 從 L17 直接搬來的 manim 影片（DeltaE、ValueSum、ScoreGrid），不改、不重新渲染 |
| `components/GptMap.vue` | Open 每一頁右上角的小地圖 |
| `public/qwen_next_token.png`、`public/minigpt_loss.png` | A1、B4 的輸出圖 |

## 2. 進度

- [x] 改版大綱（講師核准 2026-12-09）
- [x] 講師權重：本機 CPU 訓練
- [x] 筆記本改成跟著做格式；本機 CPU 跑完解答筆記本
- [ ] 講師 Colab（CPU／T4）實跑：C3 秒數
- [ ] slide-reviewer 審查

## 3. 決定

| 日期 | 內容 |
|---|---|
| 2026-11-26 | 位置編碼用正弦（接 D3-3 時間嵌入），RoPE 只認名字 |
| 2026-11-26 | 語料是模板做的，loss 會很低：投影片直說「特別好猜」，用照抄率量「只會背 vs 亂寫」 |
| 2026-11-26 | 「流暢≠正確」用語料裡真實存在的錯（電熱水壺支援 iPhone），不編造 |
| 2026-12-09 | 改用講師權重（roadmap §2.7.5）：4 個訓練階段＋拿掉遮罩；學員不訓練，D1 選修 |
| 2026-12-09 | 不做新的 manim；L17 的影片直接搬過來（講師） |
| 2026-12-09 | Open 照 3Blue1Brown DL5（整條路、unembedding、溫度）與 DL7（MLP：問問題 → ReLU → 加方向）的順序；MLP 的例子用語料裡的「行動電源 → 20000mAh、不能托運」，標示意 |
| 2026-12-09 | 迷你 GPT 的 MLP 改用 ReLU（舊版 GELU），和第 9 頁的講法一致；輸出層改名 `unembed` |
| 2026-12-09 | 遮罩 TODO（B3）放在載入權重（B4）之前：權重是有遮罩訓練的，先寫好遮罩才能載入 |
| 2026-12-09 | 遷移練習：法務（不能有創意）＋行銷（越多樣越好）（講師） |
| 2026-12-09 | BERT／T5／GPT 移到遮罩之後（講師）：16 遮罩（64 道題）→ 17 新頁 Encoder／Decoder（差一個遮罩）→ 18 BERT／T5／GPT 改成積木疊法；後面各頁 +1，頁碼引用、outline、teaching-plan、詞彙表同步 |

## 4. 本單元詞彙（中文統一）

| 英文 | 中文 | 首次出現頁 |
|---|---|---|
| logits | 分數（還沒變成機率） | 5 |
| MLP (multilayer perceptron) | MLP（多層感知器） | 7 |
| neuron | 神經元 | 9 |
| residual connection | 殘差 | 10 |
| LayerNorm | 層正規化 | 10 |
| multi-head attention | 多頭注意力 | 11 |
| positional encoding | 位置編碼 | 12 |
| RoPE | 旋轉位置編碼 | 12 |
| unembedding | 輸出矩陣 | 15 |
| encoder / decoder | 編碼器／解碼器 | 17 |
| maximum likelihood | 最大概似 | 19 |
| causal mask | 遮罩 | 20 |
| temperature / top-k / top-p | 溫度／top-k／top-p | 23 |
| KV cache | KV 快取 | 26 |
| DiT | Diffusion Transformer | 29 |
| hallucination | 幻覺 | 30 |
| GQA | 分組查詢注意力 | 37 |
| superposition | 疊加 | 39 |
