# 08-vqvae-tokens Lab 實跑紀錄

每本筆記本在 Colab 從頭跑完後記一列。投影片上的數字、圖片、VRAM 與時間只能引用這裡有紀錄的實跑。

| 日期 | 筆記本 | GPU | torch | 其他套件版本 | VRAM 峰值 | 總時間 | seed | 結果／備註 |
|---|---|---|---|---|---|---|---|---|
| 2026-11-24 | lab08-vqvae-solution（煙霧測試） | 無（本機 CPU） | 2.15.0+cpu | transformers、torchaudio（CPU）、soundfile | — | 77 秒（EPOCHS 1） | 0 | **不是 T4 實跑；音訊是合成的 44.1 kHz 雙聲道正弦波**（Wikimedia 回傳 429）。EnCodec：1.5／3／6／12／24 kbps → 2／4／8／16／32 本 × 750 步，實際 kbps 與設定一致。SNR 在 24 kbps 仍約 1 dB → 改用頻譜誤差。Part B：K＝128 用到 69 格、K＝512 用到 62 格（1 epoch）。數字不可放投影片 |
| 2026-11-27 以前（隨 commit 43f4cb2 存入） | lab08-vqvae-solution | Colab T4 | 2.14.1+cu130 | Python 3.13.16 | — | — | 0 | 講師 T4 實跑（解答筆記本存有輸出，實跑日期未記錄）。EnCodec：2／4／8／16／32 本 × 750 步，實際 kbps 與設定一致，頻譜誤差 7.80／7.18／6.78／6.49／6.33 dB。VQ-VAE（EPOCHS 5）：K＝16／128／512 → MSE 0.0090／0.0063／0.0060，用到 16／110／119 格，每個 K 51 秒。2026-12-04 依格號存到 `materials/outputs/` |
