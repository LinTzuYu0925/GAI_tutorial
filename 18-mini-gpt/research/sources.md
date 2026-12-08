# 18-mini-gpt 查證紀錄

| id | 主張 | 來源 | 狀態 | 日期 |
|---|---|---|---|---|
| S1 | 迷你 GPT 的 loss、樣本、照抄率、Qwen 前 10 名、KV cache 秒數 | lab18 講師本機 CPU 實跑（`research/lab-runs.md`） | 已實跑；T4 待講師 | 2026-11-26 |
| S2 | Qwen2.5-0.5B：24 層、14 個注意力頭、2 個 KV 頭（GQA）、隱藏維度 896 | 本機快取的 `config.json` | 已確認 | 2026-11-26 |
| S3 | `Qwen/Qwen2.5-0.5B-Instruct` 授權 Apache-2.0 | HF 模型卡 | 待確認 | 2026-11-26 |
| S4 | 迷你字元 GPT 的結構（Head／MultiHead／Block） | Karpathy, nanoGPT 與 *Let's build GPT*（結構參考，程式為本課重寫） | 參考 | 2026-11-26 |
| S5 | Transformer、正弦位置編碼、縮放內積注意力 | Vaswani et al., *Attention Is All You Need*, 2017 | 待確認 | 2026-11-26 |
| S6 | DiT：以 Transformer 取代 U-Net、切塊成 token | Peebles & Xie, *Scalable Diffusion Models with Transformers*, ICCV 2023 | 待確認 | 2026-11-26 |
| S7 | GQA：多個頭共用 K、V | Ainslie et al., *GQA*, 2023 | 待確認 | 2026-11-26 |
| S8 | 圖解方式（文字接龍迴圈、區塊圖、溫度長條圖） | `planning/research/visual-survey-d5-d6.md`（李宏毅 GenAI 2024、Transformer Explainer、Illustrated GPT-2） | 搜尋摘要 | 2026-11-26 |
| S9 | 後來不少文字生圖模型改用 Transformer 去噪（例如 PixArt-α、SD3、FLUX） | 各模型的論文／模型卡 | 待確認 | 2026-11-26 |
| S10 | 4 個訓練階段＋拿掉遮罩的權重、loss 紀錄、B／C 部分的輸出 | `materials/src/train_checkpoints.py` 與解答筆記本，講師本機 CPU 實跑（`research/lab-runs.md` 2026-12-09） | 已實跑；T4 待講師 | 2026-12-09 |
| S11 | Qwen2.5-0.5B 的 MLP 寬度、詞彙表大小、輸出矩陣與嵌入共用、參數占比 | A3 從本機模型的 config 與參數讀出 | 已實跑 | 2026-12-09 |
| S15 | Open 的講法：預測、抽一個、接上去（0:00）；整條路（3:03）；unembedding（20:22）；softmax 與溫度、T＝0 vs T＝5（22:22）；每個位置都拿來預測、訓練比較有效率（文字版） | 3Blue1Brown, *Transformers, the tech behind LLMs*（DL 第 5 章）文字版 https://www.3blue1brown.com/lessons/gpt ；影片 youtube wjZofJX0v4M | 文字版已讀；影片逐點截圖（2026-12-09）；只學畫法，不複製畫面 | 2026-12-09 |
| S16 | MLP：每一列是一個問題（內積）→ ReLU 只留「是」（神經元）→ 每一欄是一個方向 → 加回去；例子是假設的、真實神經元很少這麼乾淨；superposition | 3Blue1Brown, *How might LLMs store facts*（DL 第 7 章）文字版 https://www.3blue1brown.com/lessons/mlp ；影片 youtube 9-Jl0dxWQs8 | 文字版已讀；影片逐點截圖（2026-12-09） | 2026-12-09 |
