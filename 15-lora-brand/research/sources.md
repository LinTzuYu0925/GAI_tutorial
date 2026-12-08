# 15-lora-brand 查證紀錄

依 `technical-research-fact-checking`：只列實際讀過的來源；論文結果標明出處；無法查證者標「待確認」。

| id | 主張 | 來源（標題、URL、章節／頁） | 狀態 | 日期 |
|---|---|---|---|---|
| S1 | DreamBooth 資料集 `backpack` 00–05 來自 Unsplash（@laurachouette），每張的網址列在 `references_and_licenses.txt` | github.com/google/dreambooth/blob/main/dataset/references_and_licenses.txt | 已確認（2026-11-25 讀取該檔） | 2026-11-25 |
| S2 | LoRA：W 凍結，ΔW ＝ B·A，A 為 r × d、B 為 d × r，B 初始化為 0；縮放 α／r | Hu et al., *LoRA: Low-Rank Adaptation of Large Language Models*, ICLR 2022, §4.1 | 待確認（未逐字核對） | 2026-11-25 |
| S3 | DreamBooth：罕見識別字＋類別詞；3–5 張照片；prior preservation 損失對抗語言漂移與過度擬合 | Ruiz et al., *DreamBooth: Fine Tuning Text-to-Image Diffusion Models for Subject-Driven Generation*, CVPR 2023 | 待確認 | 2026-11-25 |
| S4 | IP-Adapter：參考影像經 CLIP 影像編碼器，以解耦的交叉注意力接入 U-Net；`h94/IP-Adapter` 的 `ip-adapter_sd15.bin`，授權標籤 apache-2.0 | Ye et al., *IP-Adapter*, 2023；HF `h94/IP-Adapter`（授權 2026-11-25 讀取） | 授權已確認；機制待確認 | 2026-11-25 |
| S5 | Textual inversion：只學一個新字的嵌入向量 | Gal et al., *An Image is Worth One Word*, ICLR 2023 | 待確認 | 2026-11-25 |
| S6 | Unsplash License：可免費商用，不可轉售未修改的照片、不可用來建立競爭服務 | unsplash.com/license | 待確認 | 2026-11-25 |
| S7 | 梯度檢查點：反向傳播時重算中間結果以節省記憶體 | Chen et al., *Training Deep Nets with Sublinear Memory Cost*, 2016；PyTorch `torch.utils.checkpoint` 文件 | 待確認 | 2026-11-25 |
| S8 | 第 6–7 頁「AI 的推薦」：A IP-Adapter（免訓練、最快）；B DreamBooth LoRA（最推薦：6～10 張、專屬識別 token、比 IP-Adapter 更適合反覆生成同一款產品）；C DreamBooth 全部微調（不建議 T4：VRAM、成本、過度擬合風險高）。**沒有**給 Hub ID、沒有逐一回答 T4 與授權，雖然提示詞有問 | 講師 2026-12-07 用第 6 頁的提示詞實問 ChatGPT，回答貼在對話中；投影片只摘要，不逐字引用 | 已記錄 | 2026-12-07 |
| S9 | 官方 `examples/dreambooth/train_dreambooth_lora.py`：`check_min_version("0.44.0.dev0")`（main）；LoRA `target_modules` 含 `to_k、to_q、to_v、to_out.0`；參數 `--instance_prompt`、`--rank`、`--gradient_checkpointing`、`--mixed_precision`、`--use_8bit_adam`、`--max_train_steps`、`--learning_rate`、`--with_prior_preservation`；README「Training on a 16GB GPU」用梯度檢查點＋8-bit Adam，訓練文字編碼器要 24 GB | github.com/huggingface/diffusers（main 的 README 與腳本，2026-12-07 讀取）；課堂用的版本要從和已安裝 diffusers 相同的 tag 下載 | 已確認（main）；tag 版待 T4 實跑 | 2026-12-07 |
| S10 | 第 14 頁「AI 的回答」：用官方 `train_dreambooth_lora.py`＋`accelerate launch`；輸出 `pytorch_lora_weights.safetensors`；用 `pipe.load_lora_weights` 掛回 SD1.5，`set_adapters` 調份量、可開關卸下。它建議 600 步、rank 8、`--use_8bit_adam`、git clone 最新 diffusers 後 `pip install -e`；提醒訓練前先釋放 pipe 的 VRAM | 講師 2026-12-08 用第 14 頁的提示詞實問 ChatGPT，回答貼在對話中；投影片只摘要；它的參數和安裝方式和我們的實跑不同（見第 14 頁講者備註） | 已記錄 | 2026-12-08 |
