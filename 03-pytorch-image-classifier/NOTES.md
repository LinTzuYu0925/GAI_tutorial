# D1-3 · 第一個 PyTorch 影像分類器 · 工作筆記

最後更新：2026-12-02（改版：不提 Keras，接續課前自學 L03a；資料夾由 03-keras-to-pytorch 改名）。

## 1. 檔案

| 檔案 | 用途 |
|---|---|
| `outline.md` | 大綱（2026-12-02 講師核准改版） |
| `slides.md` | 投影片（24 頁，其中 2 頁 hostOnly：12、24） |
| `materials/src/lab03-pytorch-image-classifier.py` | 筆記本原始檔（在 repo 根目錄：`python -X utf8 scripts/py2nb.py 03-pytorch-image-classifier/materials/src/lab03-pytorch-image-classifier.py`） |
| `materials/lab03-pytorch-image-classifier.ipynb`、`-solution.ipynb` | Lab L1-3 |

## 2. 進度

- [x] 大綱、投影片、筆記本
- [ ] Colab T4 實跑（尚未）
- [x] build、PNG 檢視、`check-order.cjs`、`scan-zh.py`
- [ ] slide-reviewer 審查

## 3. 決定

| 日期 | 內容 |
|---|---|
| 2026-11-23 | Lab 用橋接課三頁版（demo-and-practice §3c） |
| 2026-11-23 | 架構用經典 Keras CIFAR-10 CNN，待核對 LabDay3-2 |
| 2026-11-23 | 優化器兩邊都用 Adam 1e-3、batch 64、10 epochs |
| 2026-12-01 | 學員不會 Keras：刪掉 Keras 回顧、對照表、Keras 參考格；改成接續 L03a。Net 架構不變（和 L04 一致） |
| 2026-12-02 | 第 8 頁先講 Dataset：`ds[idx]` 就是 `__getitem__(idx)`、`len(ds)` 就是 `__len__()`，DataLoader 只挑索引再呼叫 `ds[i]`；A2 加一個小 TODO：`img7, label7 = train_ds[7]`（對照 A1 第 8 張圖） |
| 2026-12-02 | 寫的格改成學員自己打字的小 TODO（A2、A3、B1、C2），每格後有 ✅／❌ 自我檢查；驗收改成 KPI（TARGET_ACC，待 T4 實跑後訂）＋最常搞混的一對 |

## 4. 本單元詞彙（中文統一）

| 英文 | 中文 | 首次出現頁 |
|---|---|---|
| channel | 通道 | 7 |
| DataLoader | 資料載入器（保留英文） | 8 |
| state_dict | 權重字典（保留英文） | 17 |
| confusion matrix | 混淆矩陣（講者備註） | 16 |
| broadcasting | 廣播（保留英文） | 18 |
| maximum likelihood | 最大概似 | 19 |

Tensor、device、gradient、計算圖、葉節點、no_grad 等見 L03a 的 NOTES.md。
