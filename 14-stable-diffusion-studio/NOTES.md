# D4-2 · 產品情境照工作室 · 工作筆記

最後更新：2026-12-07（改版）。

## 1. 檔案

| 檔案 | 用途 |
|---|---|
| `outline.md` | 大綱（講師 2026-12-07 核准：ControlNet 移到附錄） |
| `slides.md` | 投影片（38 頁，其中 3 頁 hostOnly：19、23、38） |
| `teaching-plan.md` | 時間表（★ 116 分、全部 120 分） |
| `materials/src/lab14-sd-studio.py` | 筆記本原始檔（跟做格式：S1、A1–A3、B1–B3、C1–C5、D1–D3） |
| `materials/lab14-sd-studio.ipynb`、`-solution.ipynb` | Lab L4-2 |
| `components/DenoiseStep.vue` | 從 L13 複製，transformer 換成 U-Net、z 標成「DPM-Solver 不加」 |
| `components/CfgPlane.vue`、`CellRef.vue` | 從 `templates/deck/` 複製（第 22 頁平面練習；複製按鈕會讀填空的值） |

## 2. 進度

- [x] 大綱改版並核准（2026-12-07）
- [x] 投影片 38 頁、跟做筆記本（`check-cells.mjs` 15／15 格對齊）
- [x] build、PNG 逐頁檢視、`check-order.cjs`、`scan-zh.py`（2026-12-07）
- [ ] Colab T4 從頭跑新版筆記本；用實跑輸出取代「上一版實跑」與「待 T4 實跑」
- [ ] slide-reviewer 審查（`planning/reviews-d4.md`）

## 3. 決定

| 日期 | 內容 |
|---|---|
| 2026-11-25 | 「現有產品照」用 SD 生成的白底照代替：不需要上傳檔案、沒有授權問題；學員可換成自己的照片 |
| 2026-11-25 | 排程器用 DPM-Solver（25 步）；DDPM／DDIM 只在附錄認名字 |
| 2026-11-25 | 偏差稽核由學員人工計數，不用自動分類器判斷性別或年齡 |
| 2026-11-25 | 負面提示詞獨立一頁，放在 CFG 那一行裡解釋（取代 ε_uncond），回答 D1-2 的觀察（審查意見） |
| 2026-12-07 | 找工具＝問 AI：講師實問 ChatGPT 得到 SDXL base 與 SDXL-Turbo；投影片逐欄核對 T4、inpainting 版、授權，選 SD1.5（S14、S15） |
| 2026-12-07 | ControlNet 移到附錄（講師示範）；inpainting 的 9 通道當「模型手術（認得）」，用 L06 的 `torch.cat` 接上 |
| 2026-12-07 | 第 5 頁提示詞由講師給；第 10 頁（中文預測）、第 12 頁（負面提示詞，寫的格子）保留 |
| 2026-12-07 | 第 22 頁用 CfgPlane 互動平面練負面提示詞；遷移練習＝電商組 200 張白底（答案：去背／分割，不需要生成） |
| 2026-12-07 | 新版筆記本留著 safety checker（預設）；上一版實跑是關掉的，第 9、29 頁講者備註有說明 |

## 4. 本單元詞彙（中文統一）

| 英文 | 中文 | 首次出現頁 |
|---|---|---|
| inpainting | 局部重繪 | 5 |
| text encoder | 文字編碼器 | 15 |
| guidance scale | 指導強度 w（L13） | 11 |
| negative prompt | 負面提示詞（D1-2） | 12 |
| img2img | img2img（以圖生圖） | 13 |
| scheduler | 排程器 | 14 |
| contrastive learning | 對比式學習 | 16 |
| cosine similarity | 餘弦相似度 | 17 |
| cross-attention | 交叉注意力 | 20 |
| mask | 遮罩 | 24 |
| CLIP score | CLIP 分數 | 26 |
| C2PA | 內容憑證 | 29 |
| safety checker | 安全檢查器（講者備註） | 29 |
| ControlNet | ControlNet | 36 |

## 5. 待講師注意

- 新版筆記本還沒有 T4 實跑：第 10、12、25 頁的 expect 是「待 T4 實跑」，其他數字是上一版（2026-11-25／26）的。
- SDXL 在 T4 上的時間與 VRAM 沒有實測；投影片只說權重大約是 SD1.5 的三倍。

## 6. 調查：第 31 頁遷移練習（200 張改白底）能不能變成回家作業？（2026-12-07）

**結論：可以。** 有一個免費、MIT 授權的電商產品照資料集，正好拿來驗收：用一個能商用的去背模型把它改成白底，再量「產品被改了多少」。這和今天 C5 的稽核是同一個想法。作業照「先用現成工具」的順序做；「自己訓練一個模型」只能當加分題，而且資料授權是非商業。

### 資料集（已查 Hub API 與資料集說明，2026-12-07）

| 資料集 | 內容 | 授權 | 大小 | 適合 |
|---|---|---|---|---|
| `finegrain/finegrain-product-masks-lite` | 103 張常見產品照（50 張消費者自拍、28 張棚拍情境照、25 張去背商品照），120 個逐像素遮罩；只有 test split | MIT | 約 118 MB、120 筆 | **驗收集**：背景各不相同，和需求單的情況一樣；T4 免費額度下載得動 |
| `Nfiniteai/product-masks-sample` | 3D 模型渲染的居家產品照＋遮罩；train 2559、val 151 | Hub 標籤寫 cc-by-sa-4.0，但說明寫 **CC BY-NC-SA、僅供研究**：以說明為準 | 約 3.8 GB | 加分題的訓練集（課程非營利，可以用；但正好拿來教「標籤和說明不一致時看說明」） |
| DIS5K（Qin et al., ECCV 2022） | 5470 張高精度前景遮罩，不限產品 | 程式 Apache 2.0；資料另有 Terms of Use PDF，**未讀到，待確認** | 數 GB | 不建議：不是產品照、條款沒查到 |
| 自己合成 | 用今天的 SD＋inpainting 把同一個產品放到不同背景，遮罩本來就知道 | 自己生成（CreativeML OpenRAIL-M） | 自訂 | 備案：和 L06「合成資料只進訓練集」的教訓一起講 |

### 現成去背模型（找工具那一步，學員要自己核對授權）

| 模型 | 授權 | 能不能商用（需求單要求） |
|---|---|---|
| `ZhengPeng7/BiRefNet` | MIT（Hub 標籤） | 可以 |
| `rembg`（套件；預設模型 U²-Net） | 套件 MIT；各模型授權另查（待確認） | 套件可以，模型要查 |
| `briaai/RMBG-2.0` | CC BY-NC 4.0（gated） | **不行**：要另外買授權 |
| `briaai/RMBG-1.4` | Hub 標 other（BRIA 自訂授權） | 要讀條款（待確認） |

第一題很可能碰到和第 6–7 頁一樣的陷阱：如果 AI 推薦 RMBG，它不能商用（AI 實際會推薦什麼，待講師實問）。

### 作業草案（待講師決定）

1. **找工具**：問 AI「200 張產品照改白底、要能商用、Colab T4」，Hub 核對 → 選 BiRefNet（或 rembg）。說明為什麼不用 SD／inpainting：不需要生成新東西（第 31 頁的答案）。
2. **用**：對 finegrain lite 的 120 筆跑去背，前景貼到純白底；存成一張 2 × 6 對照圖。
3. **量**：每張算 IoU（預測遮罩 vs 資料集遮罩）、產品區的像素改變多少（應該接近 0：只換背景；邊緣羽化會有一點）；列出最差的 5 張，說明失敗原因（透明、反光、白色產品放白桌面……）。
4. **（加分）調**：挑一個門檻或後處理（腐蝕／膨脹、羽化），重新量 IoU；或用 nfinite 的子集微調。微調 BiRefNet 在 T4 的 VRAM 與時間**沒有實測**，作業上線前要先跑一次。

### 待確認

- BiRefNet 在 T4、1024 px 推論的 VRAM 與時間；finegrain lite 下載與 120 張推論的總時間（待 T4 實跑）。
- `rembg` 預設模型的權重授權；DIS5K 資料條款。
- 作業要放在 L14 還是 L15 之後（L15 教 LoRA 微調，加分題放那裡比較順）。

來源：Hub API `/api/datasets/finegrain/finegrain-product-masks-lite`、`/api/datasets/Nfiniteai/product-masks-sample`（含 README 的 Licensing Information）、`/api/models/ZhengPeng7/BiRefNet`、`/api/models/briaai/RMBG-1.4`；RMBG-2.0 的 GitHub README 與 Hub 頁；rembg 的 LICENSE.txt；DIS 專案頁 https://xuebinqin.github.io/dis/index.html（2026-12-07 查詢）。
