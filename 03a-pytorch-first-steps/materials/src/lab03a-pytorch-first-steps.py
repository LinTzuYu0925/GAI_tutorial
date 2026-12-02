# Source of lab03a-pytorch-first-steps(.ipynb / -solution.ipynb). Build: python -X utf8 scripts/py2nb.py <this file>
# 課前自學。每一格左上角有 `# ▶ 代號`，投影片上的「▶ 筆記本 XX」指的就是這一格。

# %% [markdown]
# # Lab L1-3a：PyTorch 第一步——張量怎麼記住梯度（課前自學）
#
# **需求單 #D1-3a**（虛構公司：曜嶼電子，品保課）：每台機器有「溫度」「振動」兩個感測值，要自動判 **OK／NG**。
# sklearn 的 LogisticRegression 已經做得到，但它只畫得出**直線**的分界。今天用 PyTorch 從零做一次，最後用一個小神經網路贏過它。
#
# **怎麼自學**：投影片一頁對應一兩格。每一格左上角有 `# ▶ 代號`。
# - **跑**：直接執行，看輸出、對照投影片。
# - **寫**：把 `...` 換成你的程式（1～5 行），執行後下面會印 ✅ 或 ❌＋提示。卡住時，`# 提示：` 那幾行可以整段交給 AI agent；最後才打開 `-solution.ipynb`。
#
# | 代號 | 做什麼 | 你要做的事 |
# |---|---|---|
# | S1 | 環境與小工具 | 跑 |
# | A1–A6 | Part A：資料、sklearn 基準、Tensor、dtype、device、loss 地形 | A4 寫 |
# | B1–B7 | Part B：計算圖、backward、梯度累加、no_grad、手寫訓練、eval、item／detach | B1、B4 寫 |
# | C1–C4 | Part C：optimizer 與五行、nn.Module、隱藏層、驗收 | C1、C2 寫 |
#
# 不需要 GPU：這份資料很小，CPU 幾秒就跑完。

# %% S1
# 環境與小工具（工具函式不用讀懂，會用就好）
import warnings
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import matplotlib.pyplot as plt

device = "cuda" if torch.cuda.is_available() else "cpu"
print("torch", torch.__version__, "| device", device)
torch.manual_seed(0)


def check(name, test, hint):
    """自我檢查：test() 為 True 印 ✅，否則印 ❌＋提示；還沒寫（NameError 等）也只印 ❌，不會中斷。"""
    try:
        ok = bool(test())
    except Exception as e:  # 學生版還沒寫時會走到這裡
        print(f"❌ {name}：{type(e).__name__}: {str(e).splitlines()[0][:80]}\n   提示：{hint}")
        return
    print(f"✅ {name}" if ok else f"❌ {name}\n   提示：{hint}")


def show_error(fn):
    """執行 fn，把錯誤的類型和第一行訊息印出來（示範常見錯誤用）。"""
    try:
        fn()
        print("（沒有錯誤）")
    except Exception as e:
        print(f"⚠️ {type(e).__name__}: {str(e).splitlines()[0]}")


def print_graph(t, name="loss"):
    """沿著 grad_fn 往回走，印出計算圖（PyTorch 在 forward 時記下的帳）。"""
    print(name)

    def walk(fn, prefix):
        kids = [f for f, _ in fn.next_functions if f is not None]
        for i, f in enumerate(kids):
            last = i == len(kids) - 1
            label = type(f).__name__
            if label == "AccumulateGrad":
                label += f"（葉節點，形狀 {tuple(f.variable.shape)}）"
            print(prefix + ("└─ " if last else "├─ ") + label)
            walk(f, prefix + ("   " if last else "│  "))

    print("└─ " + type(t.grad_fn).__name__)
    walk(t.grad_fn, "   ")


def plot_boundary(ax, predict, X, y, title):
    """畫分界：predict 收 NumPy [N, 2]，回傳 0/1。"""
    g0, g1 = np.meshgrid(np.linspace(-2.5, 2.5, 200), np.linspace(-2.5, 2.5, 200))
    grid = np.c_[g0.ravel(), g1.ravel()]
    ax.contourf(g0, g1, predict(grid).reshape(g0.shape), alpha=0.25, cmap="coolwarm", levels=[-0.5, 0.5, 1.5])
    ax.scatter(X[:, 0], X[:, 1], c=y, cmap="coolwarm", s=10, edgecolors="none")
    ax.set_title(title); ax.set_xlabel("溫度（標準化）"); ax.set_ylabel("振動（標準化）")


# 中文字型：Colab 預設沒有，裝 Noto CJK（約 30 秒）；Windows 用微軟正黑體
import glob, subprocess, sys
from matplotlib import font_manager
NOTO = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
if sys.platform.startswith("linux") and not glob.glob(NOTO):
    subprocess.run("apt-get -qq install -y fonts-noto-cjk > /dev/null", shell=True)
for f in glob.glob(NOTO):
    font_manager.fontManager.addfont(f)
plt.rcParams["font.sans-serif"] = ["Noto Sans CJK JP", "Microsoft JhengHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
print("小工具準備好了：check、show_error、print_graph、plot_boundary")

# %% [markdown]
# ## Part A：資料、sklearn 基準、Tensor
# ### A1 先看資料
# 600 台機器：400 台訓練、200 台測試。標籤 0 ＝ OK、1 ＝ NG。兩個感測值已經**標準化**（平均 0、標準差 1，就像 sklearn 的 `StandardScaler`）。

# %% A1
def make_sensor_data(n, noise=0.15, seed=0):
    rng = np.random.default_rng(seed)
    label = rng.integers(0, 2, n)
    angle = rng.uniform(0, np.pi, n)
    x0 = np.where(label == 0, np.cos(angle), 1 - np.cos(angle))          # 兩個交錯的彎月形
    x1 = np.where(label == 0, np.sin(angle), 0.5 - np.sin(angle))
    X = np.stack([x0, x1], axis=1) + rng.normal(0, noise, (n, 2))
    return X, label

X_all, y_all = make_sensor_data(600)
X_all = (X_all - X_all.mean(axis=0)) / X_all.std(axis=0)                  # 標準化
X_train, y_train = X_all[:400], y_all[:400]
X_test, y_test = X_all[400:], y_all[400:]
print("X_train", X_train.shape, X_train.dtype, "| y_train", y_train.shape, y_train.dtype)
print("NG 比例：訓練", y_train.mean().round(2), "| 測試", y_test.mean().round(2))

fig, ax = plt.subplots(figsize=(4.5, 4))
ax.scatter(X_train[:, 0], X_train[:, 1], c=y_train, cmap="coolwarm", s=10)
ax.set_title("訓練資料：藍＝OK、紅＝NG"); ax.set_xlabel("溫度（標準化）"); ax.set_ylabel("振動（標準化）")
plt.show()

# %% [markdown]
# ### A2 用你會的 sklearn 先做一次
# 這就是我們要贏的**基準**。注意它的分界是一條直線。

# %% A2
from sklearn.linear_model import LogisticRegression

sk = LogisticRegression().fit(X_train, y_train)
sk_acc = sk.score(X_test, y_test)
print(f"sklearn LogisticRegression 測試準確率：{sk_acc:.3f}")

fig, ax = plt.subplots(figsize=(4.5, 4))
plot_boundary(ax, sk.predict, X_test, y_test, f"LogisticRegression：{sk_acc:.1%}")
plt.show()

# %% [markdown]
# ### A3 Tensor 和 NumPy 幾乎一樣
# 同一個運算，左邊 NumPy、右邊 PyTorch。只有少數名字不同：`axis` → `dim`、`.astype()` → `.to()`。

# %% A3
a = np.array([[1., 2.], [3., 4.]])
t = torch.tensor([[1., 2.], [3., 4.]])
print("shape   ", a.shape, "|", t.shape)
print("取一欄  ", a[:, 0], "|", t[:, 0])
print("矩陣乘法", (a @ a).tolist(), "|", (t @ t).tolist())
print("加總    ", a.sum(axis=0), "|", t.sum(dim=0))
print("平均    ", a.mean(), "|", t.mean())

# NumPy → Tensor → NumPy
t2 = torch.from_numpy(X_train)              # 和 X_train 共用同一塊記憶體
print("from_numpy 的 dtype：", t2.dtype)     # 注意：float64
back = t.numpy()
print("回到 NumPy：", type(back).__name__)

# 會記梯度的張量不能直接 .numpy()（第 22 頁會解釋）
w_demo = torch.tensor([1., 2.], requires_grad=True)
show_error(lambda: w_demo.numpy())
print("要先 detach：", w_demo.detach().cpu().numpy())

# %% [markdown]
# ### A4 dtype：第一個陷阱
# NumPy 預設 `float64`，但 PyTorch 的層用 `float32`；`CrossEntropy` 的類別標籤要 `long`（int64）。先看直接餵會怎樣：

# %% A4
layer = nn.Linear(2, 2)
show_error(lambda: layer(torch.from_numpy(X_train)))   # float64 餵進 float32 的層

# >>> TODO: 把 X_train 轉成 float32 的 X_train_t、y_train 轉成 int64 的 y_train_t（各一行）
# 提示：用 torch.from_numpy(...)，後面接 .float() 或 .long()。
X_train_t = torch.from_numpy(X_train).float()
y_train_t = torch.from_numpy(y_train).long()
# <<< TODO
X_test_t = torch.from_numpy(X_test).float()            # 測試資料幫你轉好了
y_test_t = torch.from_numpy(y_test).long()

check("X_train_t 是 float32、形狀 [400, 2]", lambda: X_train_t.dtype == torch.float32 and tuple(X_train_t.shape) == (400, 2),
      "X_train_t = torch.from_numpy(X_train).float()")
check("y_train_t 是 int64、形狀 [400]", lambda: y_train_t.dtype == torch.int64 and tuple(y_train_t.shape) == (400,),
      "y_train_t = torch.from_numpy(y_train).long()")

# %% [markdown]
# ### A5 device：資料和模型要在同一個地方
# `.to()` **不會**改原本的張量，它回傳一個新的。所以一定要接回來：`x = x.to(device)`。

# %% A5
x_demo = torch.ones(3)
x_demo.to(torch.float64)                  # 沒接回來
print("沒接回來：", x_demo.dtype)
x_demo = x_demo.to(torch.float64)         # 接回來
print("接回來：  ", x_demo.dtype)

if device == "cuda":
    show_error(lambda: torch.ones(3) + torch.ones(3, device="cuda"))   # 一個在 CPU、一個在 GPU
else:
    print("（現在在 CPU 上，沒辦法示範「不同裝置」的錯誤；錯誤訊息見投影片）")

X_train_t, y_train_t = X_train_t.to(device), y_train_t.to(device)
X_test_t, y_test_t = X_test_t.to(device), y_test_t.to(device)
print("資料都在：", X_train_t.device, y_train_t.device, X_test_t.device, y_test_t.device)

# %% [markdown]
# ### A6 loss 是一片地形，訓練是下山
# 小例子 `loss = (w·x + b − t)²`（x=3、t=10）有兩個旋鈕 w、b。把每一組 (w, b) 的 loss 畫成高度，就是一片地形。
# 你站在 (w=2, b=1)。往哪邊走會變低？這一格用最笨的方法：往四周各試走一小步，看哪邊比較低。

# %% A6
def elevation(w_, b_, x_=3.0, t_=10.0):
    return (w_ * x_ + b_ - t_) ** 2                 # loss 就是「高度」

w0, b0, eps = 2.0, 1.0, 1e-3
print(f"你站在 (w={w0}, b={b0})，高度（loss）= {elevation(w0, b0)}")
# 往四周各試走一小步：哪個方向變低？（下一節的 backward 會一次精確算出來）
dw = (elevation(w0 + eps, b0) - elevation(w0 - eps, b0)) / (2 * eps)
db = (elevation(w0, b0 + eps) - elevation(w0, b0 - eps)) / (2 * eps)
down = -np.array([dw, db]); down = down / np.linalg.norm(down)
print("下坡方向：w 往", "大" if down[0] > 0 else "小", "、b 往", "大" if down[1] > 0 else "小")

ws, bs = np.linspace(-1, 5, 121), np.linspace(-3, 6, 121)
WW, BB = np.meshgrid(ws, bs)
LL = elevation(WW, BB)
valley_w = np.linspace(13 / 3 - 3, 13 / 3, 50)          # 谷底：3w + b = 10（b 在 -3～6 之間）
valley_w = valley_w[(10 - 3 * valley_w >= -3) & (10 - 3 * valley_w <= 6)]

fig = plt.figure(figsize=(11, 4.4))
ax3 = fig.add_subplot(1, 2, 1, projection="3d", computed_zorder=False)
ax3.plot_surface(WW, BB, LL, cmap="YlGnBu_r", alpha=0.85, linewidth=0, rstride=3, cstride=3)
ax3.plot(valley_w, 10 - 3 * valley_w, 0 * valley_w, c="#16847a", lw=3, label="谷底")
ax3.scatter([w0], [b0], [elevation(w0, b0)], c="#b85c20", s=70, depthshade=False, zorder=5)
ax3.plot([w0, w0], [b0, b0], [elevation(w0, b0), 160], c="#b85c20", lw=2, zorder=5)   # 插一根旗竿，標出位置
ax3.text(w0, b0, 170, "你在這裡", color="#b85c20", fontsize=11, zorder=6)
ax3.set_xlabel("w"); ax3.set_ylabel("b"); ax3.set_zlabel("loss（高度）")
ax3.set_title("loss 地形（3D）"); ax3.view_init(elev=28, azim=-60)

ax2 = fig.add_subplot(1, 2, 2)
cs = ax2.contourf(WW, BB, LL, levels=20, cmap="YlGnBu_r")
ax2.contour(WW, BB, LL, levels=20, colors="white", linewidths=0.4)
ax2.plot(valley_w, 10 - 3 * valley_w, c="#16847a", lw=3, label="谷底（loss = 0）")
ax2.scatter([w0], [b0], c="#b85c20", s=60, zorder=3, label="你在這裡")
ax2.annotate("", xy=(w0 + 1.1 * down[0], b0 + 1.1 * down[1]), xytext=(w0, b0),
             arrowprops=dict(arrowstyle="-|>", color="#b85c20", lw=2.5))
ax2.text(w0 + 0.15, b0 - 0.7, "下坡方向", color="#b85c20")
ax2.set_xlabel("w"); ax2.set_ylabel("b"); ax2.set_title("等高線（登山地圖）")
ax2.legend(loc="lower left", fontsize=8); fig.colorbar(cs, ax=ax2, label="loss")
plt.tight_layout(); plt.show()

# %% [markdown]
# ## Part B：張量怎麼記住梯度
# ### B1 Forward：邊算邊記帳
# 一個可以手算的小例子：`y = w·x + b`，`loss = (y − t)²`，其中 `w=2`、`b=1` 是要訓練的參數，`x=3` 是資料，`t=10` 是答案。

# %% B1
x = torch.tensor(3.0)      # 資料：不用記梯度
t = torch.tensor(10.0)     # 答案

# >>> TODO: 建立 w（值 2.0）和 b（值 1.0），兩個都要 requires_grad=True（各一行）
# 提示：w = torch.tensor(2.0, requires_grad=True)
w = torch.tensor(2.0, requires_grad=True)
b = torch.tensor(1.0, requires_grad=True)
# <<< TODO
check("w = 2、b = 1，兩個都會記梯度", lambda: w.requires_grad and b.requires_grad and w.item() == 2.0 and b.item() == 1.0,
      "w = torch.tensor(2.0, requires_grad=True)；b 同理，值是 1.0")

y = w * x + b
loss = (y - t) ** 2
print("y    =", y)
print("loss =", loss)
print("x 有沒有在記：", x.requires_grad, "| w 有沒有在記：", w.requires_grad)
print()
print_graph(loss)

# %% [markdown]
# ### B2 `backward()`：倒著走這本帳
# 先在投影片上手算 ∂loss/∂w 和 ∂loss/∂b，再執行這一格對答案。

# %% B2
loss.backward()
print("w.grad =", w.grad, "| b.grad =", b.grad)
print("x.grad =", x.grad, "（x 沒有 requires_grad，不記）")
with warnings.catch_warnings():
    warnings.simplefilter("ignore")                  # 讀中間結果的 .grad 會跳警告，這裡先關掉
    print("y.grad =", y.grad, "（y 是中間結果，不是葉節點：", y.is_leaf, "）")
check("w.grad = -18、b.grad = -6", lambda: float(w.grad) == -18.0 and float(b.grad) == -6.0,
      "重新執行 B1 再執行 B2（B2 只能執行一次，原因見下一行）")

print("\n同一個 loss 再 backward 一次：")
show_error(lambda: loss.backward())

# 用地形看 backward：從大局（碗壁）讀到細節（大石頭），坡度相乘
xv, tv, wv, bv = x.item(), t.item(), w.item(), b.item()
y0 = wv * xv + bv
slope_y = 2 * (y0 - tv)                           # ① 碗壁：loss 對 y 的坡度
slope_w = w.grad.item()                           # ③ 合起來：PyTorch 算出的 ∂loss/∂w
print(f"\n① 碗壁坡度 {slope_y:g} × ② 石頭倍率 x = {xv:g} → ③ {slope_y * xv:g}（w.grad = {slope_w:g}）")

fig, axes = plt.subplots(1, 3, figsize=(12, 3.4))
ys = np.linspace(2, 14, 100)
axes[0].plot(ys, (ys - tv) ** 2, c="#2457c5")
axes[0].plot([y0 - 1.5, y0 + 1.5], [(y0 - tv) ** 2 - 1.5 * slope_y, (y0 - tv) ** 2 + 1.5 * slope_y], c="#b85c20", lw=2.5)
axes[0].scatter([y0], [(y0 - tv) ** 2], c="#b85c20", zorder=3)
axes[0].set_title(f"① 大局：碗壁，坡度 {slope_y:g}"); axes[0].set_xlabel("y"); axes[0].set_ylabel("loss")
wl = np.linspace(0, 4, 100)
axes[1].plot(wl, wl * xv + bv, c="#2457c5")
axes[1].scatter([wv], [y0], c="#b85c20", zorder=3)
axes[1].annotate("", xy=(wv + 1, y0 + xv), xytext=(wv, y0), arrowprops=dict(arrowstyle="-|>", color="#b85c20", lw=2))
axes[1].set_title(f"② 細節：大石頭，w 動 1、y 動 {xv:g}"); axes[1].set_xlabel("w"); axes[1].set_ylabel("y = w·x + b")
axes[2].plot(wl, (wl * xv + bv - tv) ** 2, c="#2457c5")
axes[2].plot([wv - 0.4, wv + 0.4], [(y0 - tv) ** 2 - 0.4 * slope_w, (y0 - tv) ** 2 + 0.4 * slope_w], c="#b85c20", lw=2.5)
axes[2].scatter([wv], [(y0 - tv) ** 2], c="#b85c20", zorder=3)
axes[2].set_title(f"③ 相乘：{slope_y:g} × {xv:g} = {slope_w:g}"); axes[2].set_xlabel("w"); axes[2].set_ylabel("loss")
plt.tight_layout(); plt.show()

# %% [markdown]
# ### B3 `.grad` 會累加，不會覆蓋
# 每次都**重新 forward**（新的帳），但不清 `.grad`，看看 `w.grad` 怎麼變。

# %% B3
w.grad, b.grad = None, None                         # 先清乾淨
for i in range(2):
    loss = (w * x + b - t) ** 2                     # 重新 forward
    loss.backward()
    print(f"第 {i + 1} 次 backward 後：w.grad = {w.grad}")
check("第二次是 -36（加上去了）", lambda: float(w.grad) == -36.0, "從 B1 重新依序執行")

# %% [markdown]
# ### B4 更新參數不能記帳 → `torch.no_grad()`
# 梯度下降：參數往梯度的反方向走一小步，`w ← w − lr·∂loss/∂w`。先看直接寫會怎樣：

# %% B4
lr = 0.01
w.grad, b.grad = None, None
loss = (w * x + b - t) ** 2
loss.backward()
print("更新前：w =", w.item(), " b =", b.item(), " loss =", loss.item())
show_error(lambda: w.sub_(lr * w.grad))              # 就是 w -= lr * w.grad

# >>> TODO: 在 with torch.no_grad(): 裡面更新 w 和 b（往梯度反方向走 lr 倍），然後把兩個 .grad 設成 None
# 提示：with torch.no_grad():
# 提示：    w -= lr * w.grad
# 提示：    b -= lr * b.grad
# 提示：w.grad, b.grad = None, None
with torch.no_grad():
    w -= lr * w.grad
    b -= lr * b.grad
w.grad, b.grad = None, None
# <<< TODO

new_loss = (w * x + b - t) ** 2
print("更新後：w =", round(w.item(), 4), " b =", round(b.item(), 4), " loss =", round(new_loss.item(), 4))
check("w = 2.18、b = 1.06、.grad 已清空", lambda: abs(w.item() - 2.18) < 1e-5 and abs(b.item() - 1.06) < 1e-5 and w.grad is None and b.grad is None,
      "從 B1 依序重跑；更新要寫在 with torch.no_grad(): 裡面，最後把 w.grad、b.grad 設成 None")
check("w 還是葉節點、還會記梯度", lambda: w.is_leaf and w.requires_grad, "更新要用 w -= ...（原地改），不要寫 w = w - ...")

# %% [markdown]
# ### B5 手寫訓練：在感測資料上跑 200 步
# 同樣的四件事：forward → loss → backward → 不記帳地更新＋清梯度。
# 這次模型是 `logits = X @ W + bias`（兩個類別各一個分數），損失是 **CrossEntropy ＝ −log p(正確類別)**。

# %% B5
W = torch.zeros(2, 2, device=device, requires_grad=True)
bias = torch.zeros(2, device=device, requires_grad=True)

# CrossEntropy 就是「−log（正確類別的機率）」：第一台機器手算一次，和函式比對
logits0 = X_train_t[:1] @ W + bias
p0 = logits0.softmax(dim=1)
print("第一台機器：機率", p0.tolist(), "| 正確類別", y_train_t[0].item())
print("  −log p(正確類別) =", round(-p0[0, y_train_t[0]].log().item(), 4),
      "| F.cross_entropy =", round(F.cross_entropy(logits0, y_train_t[:1]).item(), 4))

lr = 0.5
hand_hist = []
for step in range(200):
    logits = X_train_t @ W + bias                     # forward：記帳
    loss = F.cross_entropy(logits, y_train_t)         # 損失
    loss.backward()                                   # 倒著走帳，填好 W.grad、bias.grad
    with torch.no_grad():                             # 更新不記帳
        W -= lr * W.grad
        bias -= lr * bias.grad
    W.grad, bias.grad = None, None                    # 清空，下一步重新算
    hand_hist.append(loss.item())                     # .item()：第 22 頁講

with torch.no_grad():
    hand_acc = ((X_test_t @ W + bias).argmax(dim=1) == y_test_t).float().mean().item()
print(f"loss：{hand_hist[0]:.3f} → {hand_hist[-1]:.3f}")
print(f"手寫版測試準確率：{hand_acc:.3f}（sklearn：{sk_acc:.3f}）")

def hand_predict(grid):
    with torch.no_grad():
        g = torch.tensor(grid, dtype=torch.float32, device=device)
        return (g @ W + bias).argmax(dim=1).cpu().numpy()

fig, axes = plt.subplots(1, 2, figsize=(9, 3.6))
axes[0].plot(hand_hist); axes[0].set_title("手寫訓練的 loss"); axes[0].set_xlabel("步數")
plot_boundary(axes[1], hand_predict, X_test, y_test, f"手寫版：{hand_acc:.1%}")
plt.tight_layout(); plt.show()

# %% [markdown]
# ### B6 兩個開關：`torch.no_grad()` 和 `model.eval()` 不一樣
# 用一個有 Dropout 的小模型（怎麼組模型，第 25 頁講）。

# %% B6
torch.manual_seed(0)
demo = nn.Sequential(nn.Linear(2, 8), nn.ReLU(), nn.Dropout(0.5), nn.Linear(8, 2)).to(device)
xb = X_test_t[:1]

out = demo(xb)
print("一般 forward    ：requires_grad =", out.requires_grad, "| grad_fn =", type(out.grad_fn).__name__)
with torch.no_grad():
    out = demo(xb)
print("no_grad 裡面    ：requires_grad =", out.requires_grad, "| grad_fn =", out.grad_fn)

demo.train()
with torch.no_grad():
    a1, a2 = demo(xb), demo(xb)
print("train() 跑兩次一樣嗎？", torch.equal(a1, a2), "（Dropout 每次關掉不同的神經元）")
demo.eval()
with torch.no_grad():
    a1, a2 = demo(xb), demo(xb)
print("eval()  跑兩次一樣嗎？", torch.equal(a1, a2), "（Dropout 關閉）")
print("eval() 之後還會記帳嗎？", demo(xb).requires_grad, "← eval() 不管記帳，記帳要用 no_grad 關")

# %% [markdown]
# ### B7 離開計算圖：`.item()` 和 `.detach()`

# %% B7
w = torch.tensor(2.0, requires_grad=True)
b = torch.tensor(1.0, requires_grad=True)

total_tensor, total_float = 0, 0.0
for i in range(3):
    loss = (w * x + b - t) ** 2
    total_tensor = total_tensor + loss          # 錯：三步的帳都接在一起，一直留在記憶體
    total_float += loss.item()                  # 對：只取出一個 Python 數字
print("total_tensor =", total_tensor)
print("total_float  =", total_float)
print_graph(total_tensor, "total_tensor 身上掛著的帳")

print("\n.detach()：同樣的數字、沒有帳")
d = (w * x).detach()
print("w * x          =", w * x)
print("(w * x).detach() =", d, "| requires_grad =", d.requires_grad)

print("\nGAN 預告：判別器那一步要用 fake.detach()")
g_param = torch.tensor(1.5, requires_grad=True)      # 想成生成器 G 的參數
d_param = torch.tensor(0.5, requires_grad=True)      # 想成判別器 D 的參數
fake = g_param * x                                    # G 產生的「假資料」
loss_d = (d_param * fake.detach()) ** 2               # D 的 loss：fake 剪斷了
loss_d.backward()
print("d_param.grad =", d_param.grad, "| g_param.grad =", g_param.grad, "← G 沒有被這一步更新")

# %% [markdown]
# ## Part C：交給 PyTorch 的工具
# ### C1 換成 `nn.Linear` ＋ optimizer：五行
# `nn.Linear(2, 2)` 裡面就是 B5 的 `W` 和 `bias`；optimizer 幫你做「不記帳地更新」和「清梯度」。

# %% C1
torch.manual_seed(0)
linear = nn.Linear(2, 2).to(device)
optimizer = torch.optim.SGD(linear.parameters(), lr=0.5)
loss_fn = nn.CrossEntropyLoss()

lin_hist = []
for step in range(200):
    # >>> TODO: 五行：算 logits、算 loss、清梯度、backward、更新
    # 提示：logits = linear(X_train_t)
    # 提示：loss = loss_fn(logits, y_train_t)
    # 提示：optimizer.zero_grad()；loss.backward()；optimizer.step()（各一行）
    logits = linear(X_train_t)
    loss = loss_fn(logits, y_train_t)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    # <<< TODO
    lin_hist.append(loss.item())

print(f"loss：{lin_hist[0]:.3f} → {lin_hist[-1]:.3f}（手寫版最後：{hand_hist[-1]:.3f}）")
check("loss 有下降，最後和手寫版差不多", lambda: lin_hist[-1] < lin_hist[0] and abs(lin_hist[-1] - hand_hist[-1]) < 0.05,
      "順序：logits → loss → optimizer.zero_grad() → loss.backward() → optimizer.step()")

# %% [markdown]
# ### C2 `nn.Module`：把層和接線包起來
# `__init__` 建層，`forward` 寫資料怎麼流過這些層。使用時寫 `model(x)`，不要寫 `model.forward(x)`。

# %% C2
class TinyNet(nn.Module):
    def __init__(self, hidden=16):
        super().__init__()
        self.fc1 = nn.Linear(2, hidden)
        self.act = nn.ReLU()
        self.fc2 = nn.Linear(hidden, 2)

    def forward(self, x):
        # >>> TODO: x 依序流過 fc1 → act → fc2，回傳結果（logits）
        # 提示：return self.fc2(self.act(self.fc1(x)))
        return self.fc2(self.act(self.fc1(x)))
        # <<< TODO

torch.manual_seed(0)
model = TinyNet().to(device)
print("model.parameters() 就是 optimizer 要更新的葉節點：")
for name, p in model.named_parameters():
    print(f"  {name:11s} 形狀 {str(tuple(p.shape)):8s} requires_grad={p.requires_grad} 葉節點={p.is_leaf}")
check("輸入 [5, 2] → 輸出 [5, 2]", lambda: tuple(model(X_train_t[:5]).shape) == (5, 2),
      "forward 要 return 東西：return self.fc2(self.act(self.fc1(x)))")

# %% [markdown]
# ### C3 加一層隱藏層：邊界彎了
# 一樣的五行。這裡換成 Adam（另一種 optimizer），五行不用改。

# %% C3
torch.manual_seed(0)
model = TinyNet().to(device)
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)

model.train()
mlp_hist = []
for step in range(1000):
    logits = model(X_train_t)
    loss = loss_fn(logits, y_train_t)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    mlp_hist.append(loss.item())
print(f"loss：{mlp_hist[0]:.3f} → {mlp_hist[-1]:.3f}")

# %% [markdown]
# ### C4 驗收：測試集上贏過 sklearn 了嗎？
# 評估一定是 `model.eval()` ＋ `torch.no_grad()` 一起用。

# %% C4
def accuracy(m, X, y):
    m.eval()
    with torch.no_grad():
        pred = m(X).argmax(dim=1)
    return (pred == y).float().mean().item()

mlp_acc = accuracy(model, X_test_t, y_test_t)
print(f"測試準確率：sklearn {sk_acc:.3f} | 手寫線性 {hand_acc:.3f} | TinyNet {mlp_acc:.3f}")

def mlp_predict(grid):
    model.eval()
    with torch.no_grad():
        g = torch.tensor(grid, dtype=torch.float32, device=device)
        return model(g).argmax(dim=1).cpu().numpy()

fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))
plot_boundary(axes[0], sk.predict, X_test, y_test, f"sklearn LogisticRegression：{sk_acc:.1%}")
plot_boundary(axes[1], mlp_predict, X_test, y_test, f"PyTorch TinyNet：{mlp_acc:.1%}")
plt.tight_layout(); plt.show()
check("TinyNet 贏過 sklearn", lambda: mlp_acc > sk_acc, "確認 C2 的 forward 和 C3 的訓練都跑過")
