# 19-api-vs-self-host 查證紀錄

| id | 主張 | 來源 | 狀態 | 日期 |
|---|---|---|---|---|
| S1 | `from google import genai; client.interactions.create(model, system_instruction, input, generation_config={"max_output_tokens"})`；`output_text`；用量 `usage.total_input_tokens／total_output_tokens`；套件 `google-genai`，金鑰環境變數 `GEMINI_API_KEY` | aistudio.google.com/docs（get-started、text-generation，由 ai.google.dev 轉址） | 文件已讀；2026-12-09 講師本機用真實金鑰跑過 B1、B6（`usage.total_input_tokens／total_output_tokens` 有值）；Colab 待跑 | 2026-12-09 |
| S2 | 免費額度：輸入「可能被用來改進產品」（付費層不會）；有每分鐘／每天上限（數字在 AI Studio 儀表板，文件未列）；Gemini 4 與 3.6 以後模型會忽略 temperature／top_p／top_k | aistudio.google.com/docs（pricing、rate-limits） | 官方文件已讀；EEA／英國／瑞士免費層限制頁面未見，待確認 | 2026-11-26 |
| S3 | 單價：`gemini-3.5-flash-lite` 輸入 0.30／輸出 2.50 美元／百萬 token（付費層）；免費層不收費 | aistudio.google.com/docs/pricing | 官方價格頁；部分模型 2027-01-01 起調價，上線前請再查 | 2026-11-26 |
| S4 | B5 練習：四列回覆的收下／退回；B8、作業第 4 步的正確率、編造、漏掉 | 講師本機實跑（`research/lab-runs.md`、`research/runs/`） | 已實跑（本機；T4 待跑） | 2026-12-09 |
| S5 | Qwen2.5-1.5B-Instruct 授權 Apache-2.0、1.54B 參數；Qwen2.5-3B-Instruct 授權標 other（Qwen Research License） | Hugging Face API 的模型資訊（license 標籤、safetensors 參數量） | 已確認 | 2026-12-09 |
| S6 | Gradio `share=True` 連結 72 小時有效 | Gradio 文件 | 待確認 | 2026-11-26 |
| S7 | NF4（QLoRA 論文）、GPTQ、AWQ | Dettmers et al. 2023；Frantar et al. 2022；Lin et al. 2023 | 待確認 | 2026-11-26 |
| S8 | 量化圖解（刻度、bytes／參數） | Grootendorst, *A Visual Guide to Quantization*（`planning/research/visual-survey-d5-d6.md`） | 搜尋摘要 | 2026-11-26 |
| S9 | 兩份資料（24 則訂單訊息、40 則送修登記）與標準答案表全是合成的；電話用 000 號段、Email 用 example.com，人名、地址、單號、序號都是編的 | `materials/src/make_data.py`（固定 seed；assert 檢查值都在清單裡、保固用日期算） | 自製 | 2026-12-09 |
