# 03a-pytorch-first-steps Lab 實跑紀錄

每本筆記本在 Colab 從頭跑完後記一列。投影片上的數字、圖片、VRAM 與時間只能引用這裡有紀錄的實跑。

| 日期 | 筆記本 | GPU | torch | 其他套件版本 | VRAM 峰值 | 總時間 | seed | 結果／備註 |
|---|---|---|---|---|---|---|---|---|
| 2026-12-02 | lab03a-pytorch-first-steps-solution（從頭跑完 17 格） | 無（本機 CPU，Windows；conda 環境 ml-helper） | 2.15.0+cpu | scikit-learn 1.9.1；matplotlib 3.11.2；python 3.12；本機需 `KMP_DUPLICATE_LIB_OK=TRUE`（OpenMP 重複載入，Colab 不會遇到） | — | 9.5 秒 | 0（資料 seed 0，noise 0.15） | **本機 CPU 實跑，不是 T4**。這份 Lab 本來就是 CPU 自學，數字由 seed 決定，投影片引用這一列。sklearn 0.890、手寫線性 0.895、TinyNet 0.985；B2 `w.grad=-18`、`b.grad=-6`；B3 −18→−36；B4 w=2.18、b=1.06、loss 9→5.76；所有自我檢查 ✅。學員版（空白 TODO）也跑過：A4 印 ❌＋提示，後面的格因變數未定義連帶報 NameError（預期）。Colab 上的 dtype／device 錯誤訊息待 Colab 實跑時核對（device 錯誤只在 GPU 上才會出現，本列沒有） |
| 2026-12-02 | lab03a-pytorch-first-steps-solution（新增 A6、B2 加三張圖後從頭重跑 18 格） | 無（本機 CPU，Windows；ml-helper） | 2.15.0+cpu | scikit-learn 1.9.1；matplotlib 3.11.2 | — | 9.4 秒 | 0 | **本機 CPU**。原有數字全部不變（A1、A2、B5、C4 的圖與前次逐位元相同）。A6：`你站在 (w=2.0, b=1.0)，高度（loss）= 9.0`、`下坡方向：w 往 大 、b 往 大`；B2：`① 碗壁坡度 -6 × ② 石頭倍率 x = 3 → ③ -18（w.grad = -18）`。第 12、16 頁的圖 lab-A6.png、lab-B2.png 取自此列 |
