# Source of lab14b-white-background(.ipynb / -solution.ipynb). Build: python -X utf8 scripts/py2nb.py <this file>
# 回家作業（L14）。沒有格子代號（和 lab13b 一樣）：投影片用「第 N 步」指到筆記本裡的標題。
# 要寫的 TODO：給 AI agent 的提示詞放在「# 提示：」註解裡，學生版看得到。

# %% [markdown]
# # 回家作業 L14：電商組的白底產品照——先看資料，再到 GitHub 找去背工具
#
# **需求單 #L14-遷移**（虛構公司：曜嶼電子，電商組）：產品照的背景各不相同，上架前要統一成純白底。限制：**產品本身一個像素都不能被改**；要能**商用**。
#
# 課堂的遷移練習已經想過：這是**去背**（每個像素是產品還是背景，L06 的分割），不需要生成模型。這份作業真的做一次，而且用一份**有標準答案**的資料來量。
#
# | 步驟 | 做什麼 | 你要做的事 |
# |---|---|---|
# | 0 | 環境、下載資料 | 跑 |
# | 1 | **先看資料**：一筆長什麼樣子、疊圖、統計、同一張照片出現好幾次 | 1-2 要自己寫（`TODO`）；回答投影片「作業 1／3」的問題 |
# | 2 | 到 GitHub 找去背工具 | 在投影片「作業 2／3」填核對表（不用寫程式） |
# | 3 | 一張圖：去背 → 白底 | 自己寫（`TODO`） |
# | 4 | 120 筆全部量：IoU、產品被塗白多少、背景殘留多少 | 自己寫（`TODO`） |
# | 5 | 最差的 6 筆：為什麼失敗 | 跑；在投影片「作業 3／3」選原因 |
# | 6 | （加分）換一個模型再量一次 | 改一行 |
#
# 寫 `TODO` 的格子：把整格（含 `# 提示：` 註解）交給 AI agent，寫完逐行讀懂。
#
# > 執行階段：**CPU 就可以**（不需要 T4）。資料：`finegrain/finegrain-product-masks-lite`（MIT 授權，約 118 MB）。

# %%
# 第 0 步：環境與資料
%pip install -q "rembg[cpu]==2.0.89"
# 若看到 import 錯誤（例如 numpy 版本）：執行階段 → 重新啟動工作階段，再從第 0 步重跑。
import time, glob, hashlib, platform, subprocess
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
import datasets
from matplotlib import font_manager
# Colab 預設沒有中文字型：安裝 Noto CJK，否則圖上的中文會變成方框
NOTO = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
if not glob.glob(NOTO) and platform.system() == "Linux":
    subprocess.run("apt-get -qq install -y fonts-noto-cjk > /dev/null", shell=True)
for f in glob.glob(NOTO):
    font_manager.fontManager.addfont(f)
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
print("python", platform.python_version(), "| numpy", np.__version__, "| datasets", datasets.__version__)

DATASET = "finegrain/finegrain-product-masks-lite"
ds = datasets.load_dataset(DATASET, split="test")      # 約 118 MB，只有 test 一個 split
print(ds)

MAX_SIDE = 1024   # 原圖最大到 4032 像素：先縮小，記憶體和時間都省很多

def load(i, max_side=MAX_SIDE):
    """第 i 筆：回傳（RGB 圖, 遮罩的 bool 陣列：True＝產品）；長邊縮到 max_side。"""
    row = ds[i]
    im = row["image"].convert("RGB")      # 保險：確定是 3 個顏色通道
    m = row["mask"].convert("L")
    s = max_side / max(im.size)
    if s < 1:
        size = (round(im.width * s), round(im.height * s))
        im = im.resize(size, Image.LANCZOS)
        m = m.resize(size, Image.NEAREST)  # 遮罩只能用最近鄰：不能內插出 0 和 255 之間的灰色
    return im, np.asarray(m) > 127

# %% [markdown]
# ## 第 1 步：先看資料，再動手
#
# 拿到一份資料，**先看它長什麼樣子**，再決定怎麼用：一筆有哪些欄位？遮罩的白色代表什麼？照片有多大？有沒有奇怪的地方？
# 這一步的答案寫在投影片「作業 1／3」的表格裡。

# %%
# 第 1 步-1：一筆資料長什麼樣子
row = ds[0]
print(ds.features)
for k in ["image", "mask"]:
    print(f"{k:5s} → {type(row[k]).__name__}，大小 {row[k].size}，模式 {row[k].mode}")
print("遮罩裡出現的值：", np.unique(np.asarray(row["mask"])))

# %%
# 第 1 步-2：每 8 筆看一筆：上排原圖，下排「只有產品是亮的」疊圖
def overlay(im, mask, dark=0.3):
    """mask 是 True 的地方維持原樣，其他地方變暗（乘 dark）。第 1、5 步都會用到。"""
    # >>> TODO: 疊圖：產品維持原樣，背景變暗
    # 提示：在 overlay() 的 TODO 寫「疊圖」：產品維持原樣、背景變暗。一步一行，存成冒號前的變數名稱。
    # 提示：1. arr：im 轉成 float32 的 numpy 陣列（H, W, 3）
    # 提示：2. dim：mask 是 True 的像素用 arr 原來的值，其他像素用 arr × dark，最後轉成 uint8（np.where；mask 要多加一個維度，才能和 3 個顏色通道對齊）
    # 提示：規則：只改 overlay() 的 TODO；不要加 import；每行上面加一行中文註解。
    arr = np.asarray(im).astype(np.float32)
    dim = np.where(mask[..., None], arr, arr * dark).astype(np.uint8)
    # <<< TODO
    return dim

ROWS = list(range(0, len(ds), 8))       # 0, 8, 16, …, 112，共 15 筆
fig, axes = plt.subplots(2, len(ROWS), figsize=(1.5 * len(ROWS), 4))
for j, i in enumerate(ROWS):
    im, gt = load(i, max_side=400)
    axes[0, j].imshow(im); axes[0, j].set_title(f"#{i}", fontsize=9)
    axes[1, j].imshow(overlay(im, gt))
for ax in axes.flat:
    ax.axis("off")
plt.suptitle("上：原圖　下：資料集的遮罩（亮的＝產品）")
plt.tight_layout(); plt.savefig("hw14-1-grid.png", dpi=100); plt.show()

# %%
# 第 1 步-3：120 筆的統計：照片多大、產品佔畫面多少、有沒有重複的照片
raw = ds.select_columns(["image"]).cast_column("image", datasets.Image(decode=False))  # 原始檔案的位元組：用來找「同一張照片」
sizes, frac, vals, digest = [], [], set(), []
t0 = time.time()
for i in range(len(ds)):
    row = ds[i]
    sizes.append(row["image"].size)
    m = np.asarray(row["mask"])
    vals |= set(np.unique(m).tolist())
    frac.append((m > 127).mean())
    digest.append(hashlib.md5(raw[i]["image"]["bytes"]).hexdigest())   # 檔案一模一樣 → 指紋一樣
print(f"讀完 120 筆：{time.time() - t0:.0f} 秒")
print(f"{len(ds)} 筆遮罩，{len(set(digest))} 張不同的照片")
w = [s[0] for s in sizes]; h = [s[1] for s in sizes]
print(f"寬 {min(w)}～{max(w)}，高 {min(h)}～{max(h)}；{len(set(sizes))} 種不同的大小")
print("遮罩的值：", sorted(vals))
frac = np.array(frac)
print(f"產品佔畫面：最小 {frac.min():.1%}、中位數 {np.median(frac):.1%}、最大 {frac.max():.1%}")
plt.figure(figsize=(6, 2.6))
plt.hist(frac * 100, bins=30)
plt.xlabel("產品佔畫面的 %"); plt.ylabel("筆數")
plt.tight_layout(); plt.show()

# %%
# 第 1 步-4：同一張照片出現好幾次：每一筆的遮罩各標了什麼？
groups = {}
for i, d in enumerate(digest):
    groups.setdefault(d, []).append(i)
dups = [g for g in groups.values() if len(g) > 1]
print(f"出現不只一次的照片：{len(dups)} 張 → {dups}")
show = dups[:4]
fig, axes = plt.subplots(len(show), 3, figsize=(7.5, 2.6 * len(show)))
for r, g in enumerate(show):
    for c in range(3):
        ax = axes[r, c]; ax.axis("off")
        if c < len(g):
            im, gt = load(g[c], max_side=400)
            ax.imshow(overlay(im, gt)); ax.set_title(f"#{g[c]}", fontsize=9)
plt.suptitle("同一張照片、不同筆：亮的是這一筆標的產品")
plt.tight_layout(); plt.savefig("hw14-1-dups.png", dpi=100); plt.show()

# %% [markdown]
# ## 第 2 步：到 GitHub 找去背工具（投影片「作業 2／3」）
#
# 這一步不用寫程式：照投影片先問 AI，再**自己到 GitHub 核對**每一個候選：星數、最近一次更新、**程式的授權**、**模型權重的授權**、是不是只會處理人像。
#
# 選好之後，把**模型的名稱**填到第 3 步的 `MODEL`。下面的解答用 `rembg`（MIT）＋ `u2net` 模型（Apache-2.0）；如果你選了別的工具，第 3 步換成它的寫法，第 4 步的量法不變。

# %% [markdown]
# ## 第 3 步：一張圖：去背 → 白底
#
# 為什麼不直接用工具的「換背景色」功能？它會把產品邊緣半透明的像素和白色混在一起，產品邊緣就被改了。
# 我們只拿工具的**遮罩**，再自己把背景塗白：遮罩是「產品」的地方，像素保證和原圖一模一樣。

# %%
# 第 3 步：一張圖：去背 → 白底
from rembg import new_session, remove
MODEL = "u2net"            # 第 2 步核對過、能商用的模型；rembg 預設的模型商用要付費，所以一定要指定
session = new_session(MODEL)        # 第一次會下載模型權重
im, gt = load(10)
t0 = time.time()
# >>> TODO: 去背 → 白底
# 提示：在第 3 步的 TODO 寫「去背 → 白底」。一步一行，存成冒號前的變數名稱。
# 提示：1. pred：用 rembg 的 remove 和上面的 session，只輸出遮罩（黑白圖），不要輸出去背後的圖
# 提示：2. pm：pred 轉成 numpy，大於 127 的像素是產品（True）
# 提示：3. white：pm 是 True 的像素用 im 原來的值，其他像素填 255（白），轉成 uint8（np.where）
# 提示：規則：只改第 3 步的 TODO；不要加 import；每行上面加一行中文註解。
pred = remove(im, session=session, only_mask=True)
pm = np.asarray(pred) > 127
white = np.where(pm[..., None], np.asarray(im), 255).astype(np.uint8)
# <<< TODO
print(f"{MODEL}：{time.time() - t0:.2f} 秒；遮罩 {pm.shape}，和資料集的遮罩一樣大：{pm.shape == gt.shape}")
fig, axes = plt.subplots(1, 4, figsize=(12, 3.8))
for ax, x, t in zip(axes, [im, overlay(im, gt), overlay(im, pm), white],
                    ["原圖", "資料集的遮罩（標準答案）", f"{MODEL} 的遮罩", "白底結果"]):
    ax.imshow(x); ax.set_title(t, fontsize=10); ax.axis("off")
plt.tight_layout(); plt.savefig("hw14-3-one.png", dpi=100); plt.show()

# %% [markdown]
# ## 第 4 步：120 筆全部量
#
# 需求單說「產品一個像素都不能被改」。只看 IoU 不夠：我們要分開看兩種錯。
#
# | 量什麼 | 意思 | 需求單在意嗎 |
# |---|---|---|
# | `iou` | 模型的遮罩和標準答案重疊多少（L06 學過） | 整體有多準 |
# | `cut` | 產品的像素被模型當成背景、**被塗白**的比例 | **最在意**：產品被改了 |
# | `left` | 背景的像素被模型留下來的比例 | 在意，但比較好補救（人工修一下） |

# %%
# 第 4 步：120 筆全部量（CPU 約幾分鐘）
def score(pm, gt):
    """pm：模型的遮罩，gt：資料集的遮罩（都是 bool，True＝產品）。回傳 (iou, cut, left)，都是 0～1。"""
    # >>> TODO: 三個量測
    # 提示：在 score() 的 TODO 寫三個量測，都是 0～1 的比例。一步一行，存成冒號前的變數名稱。
    # 提示：1. iou：pm 和 gt 交集的像素數 ÷ 聯集的像素數
    # 提示：2. cut：gt 是產品、pm 卻判成背景的像素數 ÷ gt 的產品像素數（這些像素會被塗白＝產品被改了）
    # 提示：3. left：gt 是背景、pm 卻判成產品的像素數 ÷ gt 的背景像素數（背景沒去乾淨）
    # 提示：規則：只改 score() 的 TODO；只用 numpy 的 &、|、~ 和 .sum()；不要加 import；每行上面加一行中文註解。
    iou = (pm & gt).sum() / (pm | gt).sum()
    cut = (gt & ~pm).sum() / gt.sum()
    left = (~gt & pm).sum() / (~gt).sum()
    # <<< TODO
    return iou, cut, left

def run_all(session):
    """120 筆都去背，回傳每一筆的 [編號, iou, cut, left] 和總秒數。"""
    rows, t0 = [], time.time()
    for i in range(len(ds)):
        im, gt = load(i)
        pm = np.asarray(remove(im, session=session, only_mask=True)) > 127
        rows.append((i, *score(pm, gt)))
        if (i + 1) % 20 == 0:
            print(f"  {i + 1}/{len(ds)}，{time.time() - t0:.0f} 秒")
    return np.array(rows), time.time() - t0

res, secs = run_all(session)
iou, cut, left = res[:, 1], res[:, 2], res[:, 3]
print(f"{MODEL}：120 筆 {secs:.0f} 秒（{secs / len(ds):.2f} 秒／筆）")
print(f"IoU 平均 {iou.mean():.3f}、中位數 {np.median(iou):.3f}；IoU < 0.1 的 {(iou < 0.1).sum()} 筆，IoU > 0.9 的 {(iou > 0.9).sum()} 筆")
print(f"產品被塗白（cut）平均 {cut.mean():.1%}；背景殘留（left）平均 {left.mean():.1%}")
print(f"產品幾乎沒被改（cut < 1%）的：{(cut < 0.01).sum()} 筆")
multi = np.array([len(groups[d]) > 1 for d in digest])   # 第 1 步-4：同一張照片有好幾個產品
print(f"照片裡有好幾個產品的 {multi.sum()} 筆：IoU 平均 {iou[multi].mean():.3f}；其他 {(~multi).sum()} 筆：{iou[~multi].mean():.3f}")
plt.figure(figsize=(6, 2.6))
plt.hist(iou, bins=20, range=(0, 1))
plt.xlabel("IoU"); plt.ylabel("筆數"); plt.title(f"{MODEL}：120 筆的 IoU")
plt.tight_layout(); plt.savefig("hw14-4-iou.png", dpi=100); plt.show()

# %% [markdown]
# ## 第 5 步：最差的 6 筆，為什麼失敗？
#
# 平均數會把問題藏起來：一定要看最差的幾張。每一列：原圖、標準答案、模型的遮罩、白底結果。
# 每一筆選一個最可能的原因，填在投影片「作業 3／3」（第 1 步看到的東西，這裡會用到）。

# %%
# 第 5 步：最差的 6 筆
worst = res[np.argsort(iou)[:6]]
fig, axes = plt.subplots(6, 4, figsize=(10, 15))
for r, (i, a, c, l) in enumerate(worst):
    im, gt = load(int(i))                # 和第 4 步同樣大小，遮罩才會和分數一致
    pm = np.asarray(remove(im, session=session, only_mask=True)) > 127
    white = np.where(pm[..., None], np.asarray(im), 255).astype(np.uint8)
    for k, (x, t) in enumerate(zip([im, overlay(im, gt), overlay(im, pm), white],
                                   [f"#{int(i)} 原圖", "標準答案", f"模型（IoU {a:.2f}）", f"白底（產品被塗白 {c:.0%}）"])):
        axes[r, k].imshow(x); axes[r, k].set_title(t, fontsize=10); axes[r, k].axis("off")
plt.tight_layout(); plt.savefig("hw14-5-worst.png", dpi=90); plt.show()
print("最差的 6 筆：", [int(i) for i in worst[:, 0]])

# %% [markdown]
# ## 第 6 步（加分）：換一個模型，同樣 120 筆再量一次
#
# 同一個工具、同一份資料、同一套量法，**只改模型**：這樣比較才公平（和 L14 的「一次只改一個」一樣）。
# 換之前，先到 rembg 的 README 查這個模型的**來源與授權**。

# %%
# 第 6 步（加分）：換模型再量一次
MODEL2 = "isnet-general-use"     # 也可以試 "birefnet-general-lite"（模型大很多，CPU 上要跑十幾分鐘以上）
session2 = new_session(MODEL2)
res2, secs2 = run_all(session2)
iou2 = res2[:, 1]
print(f"{'模型':20s} {'IoU 平均':>8s} {'cut 平均':>8s} {'秒／筆':>6s}")
for name, r, s in [(MODEL, res, secs), (MODEL2, res2, secs2)]:
    print(f"{name:20s} {r[:, 1].mean():8.3f} {r[:, 2].mean():8.1%} {s / len(ds):6.2f}")
better = np.argsort(iou2 - iou)[::-1][:5]
print(f"{MODEL2} 進步最多的 5 筆：", [(int(i), round(float(iou[i]), 2), round(float(iou2[i]), 2)) for i in better])
