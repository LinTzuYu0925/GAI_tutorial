# 13-conditional-diffusion-cfg 查證紀錄

依 `technical-research-fact-checking`：只列實際讀過的來源；論文結果標明出處；無法查證者標「待確認」。2026-12-06 改版（DiT 現成模型）後重新編號；舊版（Fashion-MNIST 從頭訓練）的來源移到最下面，供附錄第 33 頁與 `lab13b` 使用。

| id | 主張 | 來源（標題、URL、章節／頁） | 狀態 | 日期 |
|---|---|---|---|---|
| S1 | DiT：在 VAE 的潛在空間上用 Transformer 去噪；類別嵌入；訓練時類別丟棄率 0.1；用 FID 選 guidance | Peebles & Xie, *Scalable Diffusion Models with Transformers*, ICCV 2023, arXiv:2212.09748, §3 | 待確認（未逐字核對；丟棄率 0.1 待查） | 2026-12-06 |
| S2 | diffusers `DiTPipeline`：`get_label_ids`（給清單，字串會被拆字母）、`guidance_scale` 預設 4、`num_inference_steps` 預設 50（文件字串寫 250）、`guidance_scale > 1` 才做 CFG、沒有類別＝1000、CFG 套在前 4 個通道、VAE scaling 0.18215；`facebook/DiT-XL-2-256` 授權 CC BY-NC 4.0、沒有 pipeline_tag、權重 .bin 3.33 GB | diffusers 0.43.0 `pipelines/dit/pipeline_dit.py`（本機安裝的原始碼）；huggingface.co/facebook/DiT-XL-2-256（Hub API `?blobs=true`、model_index.json、README） | 已查證（可行性檢查讀原始碼與 Hub API） | 2026-12-06 |
| S3 | Classifier guidance：用另外訓練、看得懂雜訊圖的分類器，對 x_t 的梯度引導取樣；openai/guided-diffusion 提供分類器權重 | Dhariwal & Nichol, *Diffusion Models Beat GANs on Image Synthesis*, NeurIPS 2021, §4, Algorithm 2；github.com/openai/guided-diffusion | 待確認（未逐字核對；repo 授權待查） | 2026-12-06 |
| S4 | Classifier-free guidance：同一個模型以機率 p_uncond 丟掉條件來訓練；取樣時 ε̃ ＝ (1＋w)ε(z,c) − w·ε(z)。本課寫成 ε_uncond ＋ w·(ε_cond − ε_uncond)，本課的 w 等於論文的 1＋w（diffusers 的 `guidance_scale` 也採本課寫法） | Ho & Salimans, *Classifier-Free Diffusion Guidance*, 2022, arXiv:2207.12598, §3 | 待確認（未逐字核對） | 2026-11-25 |
| S5 | FID：兩組 Inception 特徵各擬合高斯，算 Fréchet 距離 | Heusel et al., NeurIPS 2017 | 待確認 | 2026-11-25 |
| S6 | KID：特徵上的 MMD，無偏估計，小樣本較穩 | Bińkowski et al., *Demystifying MMD GANs*, ICLR 2018 | 待確認 | 2026-11-25 |
| S7 | 第 14 頁的街景照片 CC0；4 個通道圖是 L07 lab 的 T4 實跑（SD VAE 把 512 × 512 壓成 4 × 64 × 64） | lumoplank，經 Wikimedia Commons：https://commons.wikimedia.org/wiki/File:Night_markets_of_Taipei_-_TaipeiNM4948.jpg；07-vae-latent-space materials/outputs C2 | 已確認（L07 sources S1） | 2026-12-07 |
| S8 | 第 8 頁：模型卡只有摘要；`model_index.json` 第一行 `"_class_name": "DiTPipeline"`；diffusers 文件 `DiTPipeline.__call__` 的 Example（DPM-Solver、25 步、`pipe.labels`、`get_label_ids`） | huggingface.co/facebook/DiT-XL-2-256（README、model_index.json）；diffusers `pipeline_dit.py` EXAMPLE_DOC_STRING | 已查證（講師 2026-12-07 讀檔） | 2026-12-07 |

## 舊版來源（附錄第 33 頁、`lab13b-cfg-from-scratch`）

| id | 主張 | 來源 | 狀態 |
|---|---|---|---|
| O1 | DDPM 排程 T＝1000、β 從 1e-4 線性到 0.02；預測雜訊的 MSE 損失 | Ho, Jain, Abbeel, NeurIPS 2020, §4 | 待確認（與 D3-3 共用） |
| O2 | Fashion-MNIST：10 類、60 000＋10 000、28 × 28 灰階，MIT 授權 | Xiao, Rasul, Vollgraf, 2017 | 待確認 |
