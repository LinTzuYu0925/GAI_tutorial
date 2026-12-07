# D4-2 · 產品情境照工作室 · 工作筆記

最後更新：2026-12-07（改版）。

## 1. 檔案

| 檔案 | 用途 |
|---|---|
| `outline.md` | 大綱（講師 2026-12-07 核准：ControlNet 移到附錄） |
| `slides.md` | 投影片（45 頁，其中 6 頁 hostOnly：19、23、37、39、41、45） |
| `teaching-plan.md` | 時間表（★ 116 分、全部 120 分） |
| `materials/src/lab14-sd-studio.py` | 筆記本原始檔（跟做格式：S1、A1–A3、B1–B3、C1–C5、D1–D3） |
| `materials/lab14-sd-studio.ipynb`、`-solution.ipynb` | Lab L4-2 |
| `materials/src/lab14b-white-background.py` → `lab14b-white-background.ipynb`、`-solution.ipynb` | 回家作業：白底產品照（第 35–41 頁） |
| `components/DenoiseStep.vue` | 從 L13 複製，transformer 換成 U-Net、z 標成「DPM-Solver 不加」 |
| `components/CfgPlane.vue`、`CellRef.vue` | 從 `templates/deck/` 複製（第 22 頁平面練習；複製按鈕會讀填空的值） |
| `components/PickIn.vue` | 從 `templates/deck/` 複製（第 40 頁：最差 6 筆的原因下拉選單） |

## 2. 進度

- [x] 大綱改版並核准（2026-12-07）
- [x] 投影片 38 頁、跟做筆記本（`check-cells.mjs` 15／15 格對齊）
- [x] build、PNG 逐頁檢視、`check-order.cjs`、`scan-zh.py`（2026-12-07）
- [ ] Colab T4 從頭跑新版筆記本；用實跑輸出取代「上一版實跑」與「待 T4 實跑」
- [x] 回家作業頁（35–41）與 lab14b 筆記本（講師本機 CPU 試跑通過）
- [ ] lab14b 在 Colab 實跑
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
| 2026-12-07 | 回家作業（第 35–41 頁、lab14b）：finegrain 資料集、先看資料、到 GitHub 找去背工具；解答 rembg＋u2net（CPU） |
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

**結論：可以，已做成作業（見下方「作業」）。** 有一個免費、MIT 授權的電商產品照資料集，正好拿來驗收：用一個能商用的去背模型把它改成白底，再量「產品被改了多少」。這和今天 C5 的稽核是同一個想法。作業照「先用現成工具」的順序做；「自己訓練一個模型」只能當加分題，而且資料授權是非商業。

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

### 作業（2026-12-07 講師指定，已做）

講師指定：用 `finegrain/finegrain-product-masks-lite`；**先叫學員把資料視覺化**、看資料長什麼樣子；**到 GitHub 找**去背工具（不是 Hub）。

- 投影片第 35–41 頁（第 37、39、41 頁是 hostOnly 解答）：總覽 → 作業 1／3 看資料 → 作業 2／3 GitHub 核對表 → 作業 3／3 白底＋量測＋最差 6 筆的原因（`PickIn` 下拉選單）。
- 筆記本 `materials/lab14b-white-background.ipynb`（原始檔 `materials/src/lab14b-white-background.py`）：第 0–6 步，沒有格子代號（和 lab13b 一樣，check-cells 不檢查它）；要寫的三格（`overlay()`、第 3 步去背、`score()`）把給 agent 的提示詞放在 `# 提示：` 註解裡。
- 解答用 **rembg（MIT）＋ u2net（Apache-2.0）**，`rembg[cpu]`：整份作業不需要 T4。加分題換 `isnet-general-use`。
- 看資料時要發現的事：120 筆遮罩只有 103 張不同的照片（15 張出現兩次、1 張三次）：同一張照片的不同筆，各標一個不同的產品。去背工具只會找最顯眼的東西，所以這些筆 IoU 很低：不一定是工具不好。
- 找工具時要抓到的陷阱：rembg 2.0.89 的 `remove()` 不指定模型時預設下載 **bria-rmbg（RMBG-2.0），README 寫明商用要付費**。程式授權 ≠ 模型授權。
- 白底自己合成（遮罩是產品的地方貼回原像素），不用 rembg 的 `bgcolor`：後者會讓產品邊緣的半透明像素和白色混在一起。

### 待確認

- **Colab 實跑**（CPU 執行階段）：`rembg[cpu]==2.0.89` 在 Colab 會不會升級 numpy 而要重啟；第 1 步讀 120 筆與第 4 步的時間。現在的數字是講師本機 CPU 試跑（`research/lab-runs.md`）。
- `rembg` 的 u2net 權重從 rembg 的 GitHub release 下載，授權以原作 U-2-Net repo（Apache-2.0）為準。
- DIS5K 資料條款（只有在要用它當訓練集時才需要）。
- ~~作業要放在 L14 還是 L15 之後~~：**講師決定放在 L14**（2026-12-07）。
- 加分：用 nfinite 子集微調分割模型：沒有放進作業（T4 時間沒實測）。
