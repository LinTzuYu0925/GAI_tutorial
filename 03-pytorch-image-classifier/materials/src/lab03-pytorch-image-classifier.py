# Source of lab03-pytorch-image-classifier(.ipynb / -solution.ipynb). Build: python -X utf8 scripts/py2nb.py <this file>
# 跟著投影片做：每一格都有 id（S1、A1…C3），投影片上的「▶ 筆記本 XX」指的就是這一格。

# %% [markdown]
# # Lab L1-3：第一個 PyTorch 影像分類器（D1-3）
#
# **需求單 #D1-3**（虛構公司：曜嶼電子，工廠資訊組）：瑕疵影像要自動分類，而且要能接上 Hugging Face 生態系，所以用 PyTorch 訓練。
# **驗收**：測試準確率達到 `TARGET_ACC`；說得出最常搞混的兩類；權重存成 `state_dict`，載回來準確率不變。
#
# CIFAR-10（10 類、32×32 彩色小圖）代替公司的瑕疵影像。
#
# **先做完課前自學 L03a**：今天的五行訓練、`no_grad`、`eval()`、`.item()` 都在 L03a 學過，這裡只是換成影像、一批一批給。
#
# | 代號 | 做什麼 | 你要做的事 |
# |---|---|---|
# | S1 | 環境與小工具 | 跑 |
# | S2 | 下載 CIFAR-10（從 Drive，幾秒） | 跑 |
# | A1–A3 | Part A：影像張量、DataLoader、CNN | A2、A3 自己寫（`TODO`） |
# | B1–B3 | Part B：訓練一個 epoch、eval 的差別、訓練 10 個 epoch | B1 自己寫（`TODO`） |
# | C1–C3 | Part C：驗收、存檔、選做：梯度下降找平均值 | C2 自己寫（`TODO`） |
#
# 寫 `TODO` 的格：把 `...` 換成 1～5 行程式，執行後會印 ✅ 或 ❌＋提示。卡住時 `# 提示：` 那幾行可以交給 AI agent；最後才開 `-solution.ipynb`。
#
# > 狀態：本筆記本尚未在 Colab T4 實跑（見 `research/lab-runs.md`）。

# %% S1
# 環境與小工具
import sys, time
import torch, torchvision
import torch.nn as nn
import matplotlib.pyplot as plt
print("torch", torch.__version__, "| torchvision", torchvision.__version__)
device = "cuda" if torch.cuda.is_available() else "cpu"
print("device:", device, "|", torch.cuda.get_device_name(0) if device == "cuda" else "CPU（較慢：把 EPOCHS 改成 1）")
torch.manual_seed(0)
EPOCHS = 10
BATCH = 64
TARGET_ACC = 0.70                      # 需求單的 KPI：暫定，待 T4 實跑後由講師訂
NUM_WORKERS = 2 if sys.platform.startswith("linux") else 0   # Windows 本機用 0
CLASSES = ["airplane", "automobile", "bird", "cat", "deer", "dog", "frog", "horse", "ship", "truck"]


def check(name, test, hint):
    """自我檢查：test() 為 True 印 ✅，否則印 ❌＋提示；還沒寫也只印 ❌，不會中斷。"""
    try:
        ok = bool(test())
    except Exception as e:
        print(f"❌ {name}：{type(e).__name__}: {str(e).splitlines()[0][:80]}\n   提示：{hint}")
        return
    print(f"✅ {name}" if ok else f"❌ {name}\n   提示：{hint}")

# %% [markdown]
# ### S2 下載 CIFAR-10（約 163 MB）
# 官方網站（多倫多大學）很慢，所以先從講師的 Google Drive 下載，通常幾秒就好。依序試三個來源，前一個成功就停：
# 1. **你自己的 Google Drive**：把 `USE_MY_DRIVE` 改成 `True`（會跳出 Google 登入授權視窗）。檔案放在 `我的雲端硬碟/` 或 `我的雲端硬碟/Colab Notebooks/`。
# 2. **講師的公開 Drive 連結**（預設）：用 `gdown` 下載，Colab 已內建。
# 3. **官方網站**：前兩個都失敗時才用，比較慢。
#
# 下載的是壓縮檔；A1 建 Dataset 時，torchvision 會先核對 MD5，再解壓縮。

# %% S2
import os, shutil, hashlib

USE_MY_DRIVE = False                   # 改成 True：從自己的 Google Drive 複製
DATA_DIR = "data/download"
CIFAR_GZ = os.path.join(DATA_DIR, "cifar-10-python.tar.gz")
CIFAR_MD5 = "c58f30108f718f92721af3b95e74349a"        # 官方公布的 MD5
CIFAR_DRIVE_ID = "1kf43DZh3lVwSVEWc5poWGtDduesU17om"  # 講師 Drive 上的公開檔案
os.makedirs(DATA_DIR, exist_ok=True)


def md5_ok(path):
    if not os.path.exists(path):
        return False
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest() == CIFAR_MD5


t0 = time.time()
if md5_ok(CIFAR_GZ):
    print("已經下載過了")
else:
    if USE_MY_DRIVE:                                   # 來源 1：自己的 Drive
        try:
            from google.colab import drive
            drive.mount("/content/drive")
            for p in ["/content/drive/MyDrive/cifar-10-python.tar.gz",
                      "/content/drive/MyDrive/Colab Notebooks/cifar-10-python.tar.gz"]:
                if os.path.exists(p):
                    shutil.copy(p, CIFAR_GZ); print("來源：自己的 Drive", p); break
            else:
                print("自己的 Drive 找不到 cifar-10-python.tar.gz，改用講師連結")
        except Exception as e:
            print("無法使用自己的 Drive：", type(e).__name__, e)
    if not md5_ok(CIFAR_GZ):                           # 來源 2：講師的公開連結
        try:
            import gdown
            gdown.download(id=CIFAR_DRIVE_ID, output=CIFAR_GZ, quiet=True)
            print("來源：講師的 Drive 連結")
        except Exception as e:
            print("講師連結下載失敗：", type(e).__name__, str(e).splitlines()[0][:80])
    if not md5_ok(CIFAR_GZ):                           # 來源 3：交給 A1 從官方網站下載
        if os.path.exists(CIFAR_GZ):
            os.remove(CIFAR_GZ)                        # 壞掉或不完整的檔案先刪掉
        print("Drive 都沒成功：A1 會從官方網站下載（比較慢，請耐心等）")
print(f"壓縮檔 {'✅ MD5 正確' if md5_ok(CIFAR_GZ) else '尚未取得'}（{time.time() - t0:.0f}s）")

# %% [markdown]
# ## Part A：影像、DataLoader、CNN
# ### A1 影像也是 Tensor：`[C, H, W]`，通道在前
# `ToTensor()` 做兩件事：把圖片變成 `[3, 32, 32]`（通道在前），像素從 0–255 變成 0–1。
# 畫圖（matplotlib）要的是 `[H, W, C]`，所以要 `permute`。

# %% A1
from torchvision import datasets, transforms

tf = transforms.ToTensor()
# download=True：S2 已放好壓縮檔就只核對、解壓縮；沒有才從官方網站下載
train_ds = datasets.CIFAR10(DATA_DIR, train=True, download=True, transform=tf)
test_ds = datasets.CIFAR10(DATA_DIR, train=False, download=True, transform=tf)
print("訓練", len(train_ds), "張 | 測試", len(test_ds), "張")

img, label = train_ds[0]
print("一張圖：", tuple(img.shape), img.dtype, "| 像素範圍", round(img.min().item(), 3), "～", round(img.max().item(), 3), "| 類別", CLASSES[label])
print("畫圖要的順序：", tuple(img.permute(1, 2, 0).shape))

fig, axes = plt.subplots(1, 8, figsize=(10, 1.6))
for i, ax in enumerate(axes):
    im, lb = train_ds[i]
    ax.imshow(im.permute(1, 2, 0)); ax.set_title(CLASSES[lb], fontsize=8); ax.axis("off")
plt.show()

# %% [markdown]
# ### A2 Dataset 與 DataLoader：拿一筆、拿一批
# **Dataset** 只回答兩件事：共有幾筆（`__len__`）、第 idx 筆是什麼（`__getitem__(idx)`，回傳那一筆的 (圖, 標籤)）。
# 寫 `train_ds[7]` 就是在呼叫 `train_ds.__getitem__(7)`。
#
# **DataLoader** 挑一批索引（訓練集先打亂），對每個索引呼叫一次 `train_ds[i]`，再疊成一批。
# L03a 一次餵 400 筆；這裡有 50,000 張圖，要分批。

# %% A2
from torch.utils.data import DataLoader

print("len(train_ds) =", len(train_ds), "（就是 train_ds.__len__()）")

# >>> TODO: ① 用索引拿出訓練集第 7 筆（索引從 0 開始，是 A1 畫的第 8 張圖），存成 img7、label7
# 提示：img7, label7 = train_ds[7]
img7, label7 = train_ds[7]
# <<< TODO

check("拿到第 7 筆", lambda: torch.equal(img7, train_ds.__getitem__(7)[0]) and label7 == train_ds.__getitem__(7)[1],
      "img7, label7 = train_ds[7]   # 中括號會呼叫 __getitem__(7)，回傳 (圖, 標籤)")
if "label7" in globals():
    print("第 7 筆：圖", tuple(img7.shape), "| 標籤", label7, "=", CLASSES[label7], "← 對照 A1 的第 8 張圖")

# >>> TODO: ② 建立 train_loader（batch_size=BATCH、shuffle=True）和 test_loader（batch_size=256、shuffle=False），兩個都加 num_workers=NUM_WORKERS
# 提示：train_loader = DataLoader(train_ds, batch_size=BATCH, shuffle=True, num_workers=NUM_WORKERS)
# 提示：test_loader 同理，但 batch_size=256、shuffle=False（測試不用打亂）
train_loader = DataLoader(train_ds, batch_size=BATCH, shuffle=True, num_workers=NUM_WORKERS)
test_loader = DataLoader(test_ds, batch_size=256, shuffle=False, num_workers=NUM_WORKERS)
# <<< TODO

check("train_loader 一批 64 張、有打亂", lambda: train_loader.batch_size == BATCH and isinstance(train_loader.sampler, torch.utils.data.RandomSampler),
      "DataLoader(train_ds, batch_size=BATCH, shuffle=True, num_workers=NUM_WORKERS)")
check("test_loader 一批 256 張、不打亂", lambda: test_loader.batch_size == 256 and isinstance(test_loader.sampler, torch.utils.data.SequentialSampler),
      "DataLoader(test_ds, batch_size=256, shuffle=False, num_workers=NUM_WORKERS)")
xb, yb = next(iter(train_loader))
print("一個 batch：x", tuple(xb.shape), xb.dtype, "| y", tuple(yb.shape), yb.dtype)

# %% [markdown]
# ### A3 CNN 也是 `nn.Module`
# 和 L03a 的 TinyNet 一樣：`__init__` 建層、`forward` 接線。
# **寫好先別執行**：在投影片「練習：預測每一層的輸出 shape」寫下預測，再執行這一格對答案。

# %% A3
class Net(nn.Module):
    def __init__(self):
        super().__init__()
        # >>> TODO: features：兩個卷積區塊。第一塊 Conv2d(3,32,3,padding=1)、ReLU、Conv2d(32,32,3)、ReLU、MaxPool2d(2)、Dropout(0.25)；第二塊把 3→32 換成 32→64、32→32 換成 64→64
        # 提示：self.features = nn.Sequential( 第一塊的 6 層, 第二塊的 6 層 )
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1), nn.ReLU(),
            nn.Conv2d(32, 32, 3), nn.ReLU(),
            nn.MaxPool2d(2), nn.Dropout(0.25),
            nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(),
            nn.Conv2d(64, 64, 3), nn.ReLU(),
            nn.MaxPool2d(2), nn.Dropout(0.25),
        )
        # <<< TODO
        # >>> TODO: classifier：Flatten → Linear(64*6*6, 512) → ReLU → Dropout(0.5) → Linear(512, 10)
        # 提示：self.classifier = nn.Sequential(nn.Flatten(), nn.Linear(64 * 6 * 6, 512), nn.ReLU(), nn.Dropout(0.5), nn.Linear(512, 10))
        self.classifier = nn.Sequential(
            nn.Flatten(), nn.Linear(64 * 6 * 6, 512), nn.ReLU(), nn.Dropout(0.5), nn.Linear(512, 10),
        )
        # <<< TODO

    def forward(self, x):
        return self.classifier(self.features(x))

model = Net().to(device)
print("參數量：", sum(p.numel() for p in model.parameters()))

check("輸出是 [64, 10]（每張圖 10 類的分數）", lambda: tuple(model(xb[:64].to(device)).shape) == (64, 10),
      "對照投影片的 shape 表，檢查每一層的通道數和 Flatten 後的 64*6*6")

# 逐層印出 shape（對答案用）
if hasattr(model, "features") and hasattr(model, "classifier"):
    h = xb[:64].to(device)
    print(f"{'input':42s} {tuple(h.shape)}")
    for layer in list(model.features) + list(model.classifier):
        h = layer(h)
        if not isinstance(layer, (nn.ReLU, nn.Dropout)):
            print(f"{str(layer)[:40]:42s} {tuple(h.shape)}")

# %% [markdown]
# ## Part B：訓練迴圈
# ### B1 訓練一個 epoch：L03a 的五行，外面多一層 `for x, y in loader`

# %% B1
loss_fn = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)

def train_one_epoch(model, loader):
    model.train()                              # 開 Dropout
    total, n = 0.0, 0
    for x, y in loader:
        x, y = x.to(device), y.to(device)      # 每一批都搬到 device
        # >>> TODO: 五行：算 logits、算 loss、清梯度、backward、更新
        # 提示：logits = model(x)；loss = loss_fn(logits, y)
        # 提示：optimizer.zero_grad()；loss.backward()；optimizer.step()
        logits = model(x)
        loss = loss_fn(logits, y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        # <<< TODO
        total += loss.item() * len(x); n += len(x)   # .item()：只拿數字，不留帳
    return total / n

def small_test():
    """同一批資料訓練幾步：參數要有更新、loss 要下降。"""
    before = model.state_dict()["classifier.4.bias"].clone()
    l_first = train_one_epoch(model, [(xb, yb)])
    l_after = train_one_epoch(model, [(xb, yb)] * 5)
    return not torch.equal(before, model.state_dict()["classifier.4.bias"]) and l_after < l_first

check("五行寫好了：參數有更新、loss 下降", small_test,
      "順序：logits → loss → optimizer.zero_grad() → loss.backward() → optimizer.step()")
model = Net().to(device)                        # 小測試用過的模型丟掉，重新開始
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)

# %% [markdown]
# ### B2 評估：這個 Net 有 Dropout，`eval()` 真的有差

# %% B2
xs = xb[:8].to(device)
with torch.no_grad():
    model.train()
    same_train = torch.equal(model(xs), model(xs))
    model.eval()
    same_eval = torch.equal(model(xs), model(xs))
print("train() 同一批跑兩次，輸出一樣嗎？", same_train, "（Dropout 每次關掉不同神經元）")
print("eval()  同一批跑兩次，輸出一樣嗎？", same_eval)

def evaluate(model, loader):
    model.eval()                               # 開關 1：關 Dropout
    correct, n = 0, 0
    with torch.no_grad():                      # 開關 2：不記帳
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            correct += (model(x).argmax(dim=1) == y).sum().item(); n += len(x)
    return correct / n

print("還沒訓練的準確率：", round(evaluate(model, test_loader), 3), "（10 類亂猜約 0.1）")

# %% [markdown]
# ### B3 訓練 10 個 epoch

# %% B3
history = []
t0 = time.time()
for epoch in range(1, EPOCHS + 1):
    tr_loss = train_one_epoch(model, train_loader)
    acc = evaluate(model, test_loader)
    history.append((epoch, tr_loss, acc))
    print(f"epoch {epoch:2d}  train loss {tr_loss:.3f}  test acc {acc:.3f}  ({time.time() - t0:.0f}s)")

# %% [markdown]
# ## Part C：驗收與交付
# ### C1 Measure：達標了嗎？哪兩類最容易搞混？

# %% C1
acc = history[-1][2]
print(f"測試準確率 {acc:.3f}（KPI {TARGET_ACC}）→", "達標" if acc >= TARGET_ACC else "未達標：多訓練幾個 epoch，或檢查 A3 的架構")

conf = torch.zeros(10, 10, dtype=torch.long)       # conf[真實, 預測]
model.eval()
with torch.no_grad():
    for x, y in test_loader:
        pred = model(x.to(device)).argmax(dim=1).cpu()
        for t, p in zip(y, pred):
            conf[t, p] += 1
per_class = conf.diag() / conf.sum(dim=1)
for i in per_class.argsort():
    print(f"  {CLASSES[i]:10s} {per_class[i]:.3f}")
off = conf.clone(); off.fill_diagonal_(0)
t, p = divmod(off.argmax().item(), 10)
print(f"最常搞混：真的是 {CLASSES[t]}，被判成 {CLASSES[p]}，共 {off[t, p].item()} 張")

ep, ls, ac = zip(*history)
fig, ax = plt.subplots(1, 2, figsize=(9, 3))
ax[0].plot(ep, ls, marker="o"); ax[0].set_title("train loss")
ax[1].plot(ep, ac, marker="o"); ax[1].axhline(TARGET_ACC, ls="--", c="gray"); ax[1].set_title("test accuracy")
plt.tight_layout(); plt.show()

# %% [markdown]
# ### C2 Ship：存成 `state_dict`，再載回來驗證
# `state_dict` 就是 L03a 說的葉節點：每個參數的名字 → 數值。只有數字，沒有程式，所以載入前要先有同樣的 `Net`。

# %% C2
# >>> TODO: 存檔：torch.save(model.state_dict(), "cifar_cnn.pt")；載回：建立新的 model2 = Net().to(device)，再 model2.load_state_dict(torch.load("cifar_cnn.pt", map_location=device))
# 提示：torch.save(model.state_dict(), "cifar_cnn.pt")
# 提示：model2 = Net().to(device)
# 提示：model2.load_state_dict(torch.load("cifar_cnn.pt", map_location=device))
torch.save(model.state_dict(), "cifar_cnn.pt")
model2 = Net().to(device)
model2.load_state_dict(torch.load("cifar_cnn.pt", map_location=device))
# <<< TODO

check("載回後準確率和原本一樣", lambda: abs(evaluate(model2, test_loader) - acc) < 1e-9,
      "先 torch.save(model.state_dict(), ...)，再建新的 Net() 並 load_state_dict")
print("state_dict 的前三個名字：", list(model.state_dict())[:3])

# %% [markdown]
# ### C3 選做：用梯度下降找平均值（最大概似的直覺）
# 讓「平方誤差最小」的 μ，就是資料的平均。之後 L18 的交叉熵也是同一個想法：讓資料出現的機率最大。

# %% C3
data = torch.randn(1000) * 2 + 5
mu = torch.zeros(1, requires_grad=True)
opt = torch.optim.SGD([mu], lr=0.1)
for step in range(100):
    loss = ((data - mu) ** 2).mean()
    opt.zero_grad(); loss.backward(); opt.step()
print(f"梯度下降找到 μ = {mu.item():.3f}；資料平均 = {data.mean().item():.3f}")
