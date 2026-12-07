# 14-stable-diffusion-studio 查證紀錄

依 `technical-research-fact-checking`：只列實際讀過的來源；論文結果標明出處；無法查證者標「待確認」。

| id | 主張 | 來源（標題、URL、章節／頁） | 狀態 | 日期 |
|---|---|---|---|---|
| S1 | SD1.5 權重鏡像 `stable-diffusion-v1-5/stable-diffusion-v1-5`、`stable-diffusion-v1-5/stable-diffusion-inpainting`；CreativeML OpenRAIL-M | Hugging Face 模型卡 | 授權標籤已確認（2026-11-25）：creativeml-openrail-m；卡片寫「intended for research purposes only」，並說明是已下架 runwayml 版的鏡像 | 2026-11-25 |
| S2 | CLIP：4 億組圖文配對的對比式學習；圖與文字投影到同一空間 | Radford et al., *Learning Transferable Visual Models From Natural Language Supervision*, ICML 2021 | 待確認 | 2026-11-25 |
| S3 | `openai/clip-vit-base-patch32` 的投影維度 512 | 模型 config（`projection_dim`） | 待確認（以筆記本輸出為準） | 2026-11-25 |
| S4 | Latent Diffusion：VAE 潛在空間、U-Net 去噪、文字以 cross-attention 進入 U-Net | Rombach et al., *High-Resolution Image Synthesis with Latent Diffusion Models*, CVPR 2022 | 待確認 | 2026-11-25 |
| S5 | SD inpainting 模型 U-Net 有 9 個輸入通道（4 潛在＋1 遮罩＋4 遮罩後影像潛在） | `stable-diffusion-inpainting` 模型卡；筆記本印出 `in_channels` | 待 T4 輸出確認 | 2026-11-25 |
| S6 | diffusers 的 `guidance_scale`：ε_uncond ＋ w·(ε_cond − ε_uncond)；有負面提示時以它取代空字串的 ε_uncond；w ≤ 1 時不做 CFG | diffusers `StableDiffusionPipeline` 原始碼（`do_classifier_free_guidance`） | 待確認（D1-2 已觀察到 w＝1 時負面提示無效） | 2026-11-25 |
| S7 | CLIP score ＝ 100 × max(cos, 0) | Hessel et al., *CLIPScore*, EMNLP 2021（原式有權重 2.5）；torchmetrics `CLIPScore` 用 100× | 待確認：本 lab 用 100 × cos | 2026-11-25 |
| S8 | C2PA 內容憑證；生成圖加浮水印或標示 | c2pa.org 規格 | 待確認 | 2026-11-25 |
| S9 | ControlNet：以邊緣、姿勢等額外條件控制 SD | Zhang, Rao, Agrawala, *Adding Conditional Control to Text-to-Image Diffusion Models*, ICCV 2023 | 待確認 | 2026-11-25 |
| S10 | 文字生成圖模型對職業提示詞有性別、膚色偏差 | Luccioni et al., *Stable Bias: Analyzing Societal Representations in Diffusion Models*, NeurIPS 2023 Datasets & Benchmarks | 待確認 | 2026-11-25 |
| S11 | ControlNet Canny 權重（講師示範用） | Hugging Face `lllyasviel/sd-controlnet-canny`（model card，授權 OpenRAIL） | 待確認 | 2026-11-26 |
| S12 | CLIP 3 維示意圖、餘弦示意圖的縮圖 `clip-headphones.jpg`、`clip-backpack.jpg`、`clip-mug.jpg` | L22 `materials/data/catalog/` 的 c0_2、c6_0、c7_0（SD1.5 生成的虛構商品照，creativeml-openrail-m，見 L22 S3），縮成 112 px | 已確認（來源與授權） | 2026-11-27 |
| S13 | `StableDiffusionPipeline` 的用法：`from_pretrained`、`torch_dtype`、`negative_prompt`、`guidance_scale`、`num_inference_steps`、`generator` | diffusers 文件：Text-to-image（https://huggingface.co/docs/diffusers/using-diffusers/conditional_image_generation） | 待確認（2026-12-07 改版時沒有重讀；筆記本以 diffusers 0.43.0 實跑為準） | 2026-12-07 |
| S14 | 第 6–7、29 頁的授權與大小：SDXL base 授權 OpenRAIL++、fp16 約 6.9 GB、inpainting 版 `diffusers/stable-diffusion-xl-1.0-inpainting-0.1`；SDXL-Turbo 授權 `sai-nc-community`（非商業，商用要向 Stability 申請）、沒有官方 inpainting 版；SD1.5 鏡像 creativeml-openrail-m、fp16 約 2.1 GB；原 runwayml repo 已下架 | Hugging Face Hub API（`/api/models/<id>` 的 license 標籤與檔案大小）、各模型卡 | 已確認 | 2026-12-07 |
| S15 | 第 5–6 頁「AI 的推薦」：SDXL 1.0 base（1024 px）與 SDXL-Turbo（512 px、1–4 步） | 講師 2026-12-07 用第 5 頁的提示詞實問 ChatGPT，回答貼在對話中；投影片只摘要，不逐字引用 | 已記錄 | 2026-12-07 |
| S16 | 回家作業資料 `finegrain/finegrain-product-masks-lite`：MIT；只有 test split、120 筆；欄位 `image`（RGB）與 `mask`（L）；說明寫 103 張產品照（50 UGC、28 棚拍情境、25 去背商品照）、120 個逐像素遮罩 | Hugging Face Hub API `/api/datasets/finegrain/finegrain-product-masks-lite`（sha 17c618f）、資料集 README、datasets-server `/info` | 已確認；講師本機讀檔核對：103 張不同照片（md5），15 張出現兩次、1 張三次；遮罩只有 0／255 | 2026-12-07 |
| S17 | 第 38–39 頁 GitHub 核對表：rembg 26.0k★ MIT；backgroundremover 8.2k★ MIT（下載 u2net）；BiRefNet 4.5k★ MIT；transparent-background 1.3k★ MIT（InSPyReNet，repo MIT）；image-background-remove-tool 1.5k★ Apache-2.0、最後 push 2024-04；BackgroundMattingV2 7.2k★ MIT（要另一張背景照）；MODNet 4.4k★ Apache-2.0（人像摳圖）；U-2-Net Apache-2.0 | GitHub REST API `/repos/<owner>/<repo>`（stargazers_count、license、pushed_at）與各 repo README | 已確認（數字是查詢當天的值） | 2026-12-07 |
| S18 | rembg 2.0.89：`remove()` 不指定模型時預設 `bria-rmbg`（RMBG-2.0），README 寫明商用需要和 BRIA 簽付費合約；模型權重各有授權、和 rembg 的 MIT 無關；`only_mask=True` 只輸出遮罩；`rembg[cpu]` 用 onnxruntime | rembg README（Installation、Usage as a library、Models 段）；PyPI `rembg` 2.0.89 metadata；本機 `inspect.signature(new_session)` 顯示 `model_name='bria-rmbg'` | 已確認 | 2026-12-07 |
