# 03a-pytorch-first-steps 查證紀錄

依 `technical-research-fact-checking`：只列實際讀過的來源；論文結果標明出處；無法查證者標「待確認」。

| id | 主張 | 來源（標題、URL、章節／頁） | 狀態 | 日期 |
|---|---|---|---|---|
| S1 | softmax＋cross-entropy 的梯度是「機率 − 正確答案（one-hot）」（第 33 頁附錄） | Goodfellow, Bengio, Courville, *Deep Learning*（MIT Press, 2016）§6.2.2.3 Softmax Units；https://www.deeplearningbook.org/contents/mlp.html | 依教科書；本單元不另推導 | 2026-12-02 |
| S2 | `.grad` 預設累加、`backward()` 後釋放計算圖、葉節點原地修改報錯、`no_grad` 不建圖 | 本機實跑 `materials/outputs/B2.txt`、`B3.txt`、`B4.txt`、`B6.txt`（torch 2.15.0）；PyTorch 文件 Autograd mechanics：https://pytorch.org/docs/stable/notes/autograd.html | 實跑確認 | 2026-12-02 |
| S3 | 「之後出現在」各寫法的單元清單（第 29 頁） | 2026-12-02 對 `*/materials/src/*.py` 的 grep（no_grad、zero_grad、backward、item、eval／train、detach、requires_grad） | 實測 | 2026-12-02 |
| S4 | 第 26、27 頁的程式摘錄 | `05-ae-anomaly-detection/materials/src/lab05-ae-anomaly.py` 訓練迴圈；`09-gan-upscaling/materials/src/` 訓練迴圈內層（程式未改，略去註解） | 對照原檔 | 2026-12-02 |
