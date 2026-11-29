# 04-colab-hub-gradio Lab 實跑紀錄

每本筆記本在 Colab 從頭跑完後記一列。投影片上的數字、圖片、VRAM 與時間只能引用這裡有紀錄的實跑。

| 日期 | 筆記本 | GPU | torch | 其他套件版本 | VRAM 峰值 | 總時間 | seed | 結果／備註 |
|---|---|---|---|---|---|---|---|---|
| 2026-11-23 | lab04-checkpoint-gradio-solution（煙霧測試） | 無（本機 CPU） | 2.15.0+cpu | torchvision 0.29.2 | — | — | 0 | **不是 T4 實跑**。CIFAR-10 以 FakeData（256 張）代替；續訓流程正確（第二次從 epoch 3 開始）；`predict` 接受灰階 800×600 圖。Part B、Gradio 未測。數字不可用於投影片 |
| 2026-11-26 | lab04-checkpoint-gradio-solution（講師在 Colab 實跑，輸出存在 solution.ipynb） | Tesla T4（可用 VRAM 14.9 / 15.6 GB） | 2.14.1+cu130 | python 3.13.16；transformers、gradio 為當時 `pip -U` 版本 | fp16 峰值 1.19 GB | — | 0 | Part A 只跑到 STOP_AFTER=2（epoch 1 acc 0.528、epoch 2 acc 0.611），續訓那次的輸出未存。Part B（Qwen2.5-0.5B-Instruct，494M 參數）：fp32 估算 1.98 GB／實測峰值 2.17 GB；fp16 估算 0.99 GB／實測峰值 1.19 GB。網格格（2 epoch 模型）：16 張對 13 張 → 投影片「matplotlib 網格」`public/lab04-pred-grid.png`。Gradio 介面截圖 → 「Lab 1／6」`public/lab04-gradio-ui.png`（講師截圖，未上傳圖片狀態） |
| 2026-11-29 | 輸出回收（`materials/outputs/2026-11-26/`，由 2026-11-26 的 `-solution.ipynb` 從 git HEAD 取回） | 同上 | 同上 | 同上 | 同上 | 同上 | 同上 | 同上 | 對應新格號：S1、A1、A2、A6（accuracy 行與舊版相同，舊版訊息文字不同）、B1、B4（`cell-06.txt`，程式有改但輸出列相同）、C1（grid PNG 與 `public/lab04-pred-grid.png` 相同）、C4（Gradio 網址，會過期；不上投影片）。**沒有實跑輸出**：A7 續訓那一行、C3、C5，仍是「待 T4 實跑」。舊版 notebook 在 commit `43f4cb2`。 |
| 2026-11-29 | lab04-checkpoint-gradio-solution（跟著做版，講師從 VS Code 連 Colab T4 從頭跑完；輸出存在 `-solution.ipynb` 與 `materials/outputs/`） | Tesla T4（可用 VRAM 15.5 / 15.6 GB） | 2.14.1+cu130 | python 3.13.16；transformers、gradio 為當時 `pip -U` 版本 | fp16 峰值 1.02 GB | 未記錄（CIFAR-10 下載 2:31） | 0 | 全部 12 個有輸出的格都跑完。A6：epoch 1 acc 0.508、epoch 2 0.609；A7：「找到檢查點：從 epoch 3 接著訓練」，epoch 3 0.649、epoch 4 0.684。B4：fp32 估算 1.98／實測 2.01 GB；fp16 估算 0.99／實測 1.02 GB。C1：4 epoch 模型，16 張對 10 張 → `public/lab04-pred-grid-4ep.png`。C3：灰階圖機率總和 1.0。C5：兩次相同 True。**問題**：C4 share 網址建立失敗（Gradio share 伺服器憑證過期），只有內嵌介面；B1 因為從 VS Code 跑，讀不到 Colab 密鑰 HF_TOKEN（警告，不影響結果）。 |
