# 17-tokens-attention-bridge 查證紀錄

依 `technical-research-fact-checking`：只列實際讀過的來源；論文結果標明出處；無法查證者標「待確認」。

| id | 主張 | 來源 | 狀態 | 日期 |
|---|---|---|---|---|
| S1 | tiktoken 提供 `o200k_base`、`cl100k_base` 兩種編碼；o200k 詞彙表約 20 萬 | tiktoken 套件（本機 0.14.0 實際載入兩種編碼） | 編碼可用已驗證；對應哪些模型待確認 | 2026-11-26 |
| S2 | 40 張客服單的 token 數、BPE 合併、嵌入相似度、√d 實驗、熱力圖 | 本課 lab17 講師本機 CPU 實跑（`research/lab-runs.md`） | 已實跑；Colab 待核對 | 2026-11-26 |
| S3 | `Qwen/Qwen2.5-0.5B-Instruct`：詞彙表 151,936、隱藏維度 896；授權 Apache-2.0 | 本機載入的嵌入矩陣 shape；HF 模型卡 | shape 已驗證；授權待確認 | 2026-11-26 |
| S4 | BPE：重複合併最常出現的相鄰片段；GPT 系列從位元組開始 | HF LLM Course 第 6 章第 5 節；Karpathy minbpe（`planning/research/visual-survey-d5-d6.md`） | 搜尋結果摘要；頁面未完整閱讀 | 2026-11-26 |
| S5 | Bahdanau 注意力：解碼器對編碼器每個隱藏狀態算權重 | Bahdanau, Cho, Bengio, *Neural Machine Translation by Jointly Learning to Align and Translate*, 2014 | 待確認 | 2026-11-26 |
| S6 | 縮放內積注意力 softmax(QKᵀ/√d)V；Transformer 只用注意力 | Vaswani et al., *Attention Is All You Need*, 2017 | 待確認 | 2026-11-26 |
| S7 | 個資法：蒐集、處理、利用需特定目的與告知 | 個人資料保護法（全國法規資料庫） | 待確認（法務判斷，投影片只建立習慣） | 2026-11-26 |
| S8 | 注意力權重不一定是模型決策的解釋 | Jain & Wallace, *Attention is not Explanation*, 2019 | 待確認 | 2026-11-26 |
| S9 | 很多注意力集中在第一個 token（attention sink） | Xiao et al., *Efficient Streaming Language Models with Attention Sinks*, 2023；本 lab 量到 0.47 | 論文待確認；數字已實跑 | 2026-11-26 |
| S10 | 注意力的教法：同字多義的動機、E′＝E＋ΔE、Q→K→方格→softmax→遮罩→V 的順序、點大小方格、名詞／形容詞例子是編的 | 3Blue1Brown, *Attention in transformers, step-by-step*（DL 第 6 章）文字版 https://www.3blue1brown.com/lessons/attention ；影片 youtube eMlx5fFNoYc 只讀到頁面框架 | 文字版已讀（圖片本身沒看到，依圖說） | 2026-12-08 |
| S11 | 同一個「果」在不同上下文：第 0 層相同，第 2 層起最近鄰 8／8 分對意思 | 講師本機 CPU 探索（Qwen2.5-0.5B，`research/lab-runs.md`） | 探索結果；Colab 待重跑 | 2026-12-08 |
| S12 | IP-Adapter（解耦的 cross-attention）：query 共用，參考照的 token 有自己的 K′、V′ 投影；輸出 ＝ 文字的注意力 ＋ scale × 參考照的注意力；SD1.5 本體凍結 | Ye et al., *IP-Adapter: Text Compatible Image Prompt Adapter for Text-to-Image Diffusion Models*, 2023；diffusers 0.43.0 `IPAdapterAttnProcessor2_0`（本機原始碼：`to_k_ip`、`to_v_ip`、`hidden_states + scale * current_ip_hidden_states`） | 實作已核對；論文全文待讀 | 2026-12-09 |
| S13 | Qwen2.5-0.5B-Instruct：24 層、14 個頭、hidden 896、每頭 64 維；因果（只看前面的字） | 本機 config；C1 右邊的字檢查（差 0.000000）；C4 輸出 | 已實跑 | 2026-12-09 |
| S14 | GPT-3 175B：嵌入 12,288 維、每頭 128 維（第 18 頁的對照行） | 3Blue1Brown 文字版（S10）；Brown et al., *Language Models are Few-Shot Learners*, 2020，表 2.1 | 3b1b 已讀；論文表格待確認 | 2026-12-09 |
