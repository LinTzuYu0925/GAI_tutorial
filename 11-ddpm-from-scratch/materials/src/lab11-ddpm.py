# Source of lab11-ddpm(.ipynb / -solution.ipynb). Build: python -X utf8 scripts/py2nb.py <this file>
# 跟著投影片做：每一格都有 id（S1、A1…D4），投影片上的「▶ 筆記本 XX」指的就是這一格。

# %% [markdown]
# # Lab L3-3：先用現成的擴散模型，再寫出它的關鍵幾行（D3-3）
#
# **需求單 #D3-3**（虛構公司：曜嶼電子，行銷部）：GAN 生成器畫的型錄縮圖變化不夠，要不要改用擴散模型？
#
# 今天的順序和業界一樣：**先用現成的模型生成、調旋鈕**，再打開它，寫出最關鍵的幾行，最後用 DDIM 解決「太慢」。
#
# | 代號 | 做什麼 | 你要做的事 |
# |---|---|---|
# | S1 | 環境 | 跑 |
# | A1–A4 | Part A：現成的 DDPM 一次畫一張、換種子；看它一步一步去噪；改步數；打開 pipeline | 跑；A3 改步數 |
# | B1 | Part B：往前加噪（把一張衣服弄髒） | 跑 |
# | C1–C5 | Part C：去噪網路；**寫**訓練的一步、訓練 2 個 epoch；載入講師檢查點；**寫**取樣的一步；**寫**自己的取樣迴圈，和現成 pipeline 對答案 | C2、C4、C5 要自己寫（`TODO`） |
# | D1–D4 | Part D：DDIM 怎麼跳；DDIM 少走幾步；和 DCGAN 並排比；存檔 | 跑 |
#
# 寫 `TODO` 的格：把投影片上的提示框交給 AI agent（或照提示自己寫），寫完逐行讀懂。卡住就打開 `-solution.ipynb`。
#
# > 執行階段請選 **T4 GPU**。所有圖和數字最後會存進 `lab11_outputs.zip`。T4 實跑見 `research/lab-runs.md`；投影片引用的輸出在 `materials/outputs/`。

# %% S1
# 環境
%pip install -q diffusers
import torch, os, math, time, json, random, platform
import numpy as np
import matplotlib.pyplot as plt
import diffusers
print("torch", torch.__version__, "| diffusers", diffusers.__version__, "| python", platform.python_version())
device = "cuda" if torch.cuda.is_available() else "cpu"
if device == "cuda":
    free, total = torch.cuda.mem_get_info()
    print("GPU:", torch.cuda.get_device_name(0), f"| 可用 VRAM {free/1e9:.1f} / {total/1e9:.1f} GB")
SEED = 0
random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)
MODEL_ID = "google/ddpm-cifar10-32"   # 第 6 頁：用它來認識擴散模型的機制
TRY_STEPS = 1000    # A1 的步數；沒有 GPU：改成 50
SAVE_DIR = "generated"  # A1 存圖的資料夾；想存到雲端硬碟：先執行 A1 上方說明的兩行
EPOCHS = 2          # C2 只訓練 2 個 epoch（T4 約 50 秒）；沒有 GPU：改成 1（並把 TRAIN_SUBSET 改成 5000）
TRAIN_SUBSET = None # None＝全部 60,000 張
USE_CKPT = True     # C3 載入講師用同一份程式訓練 20 個 epoch 的檢查點；選修：EPOCHS＝20、USE_CKPT＝False，用你自己的模型
RESULTS = {}        # 所有數字都記在這裡，最後存成 results.json

# %% [markdown]
# ## A. 先用現成的（A1–A4）
# `google/ddpm-cifar10-32`：DDPM 論文作者在 CIFAR-10（32 × 32 的小照片：飛機、汽車、鳥、貓……）上訓練的模型，Apache-2.0。
#
# **A1**：一次畫**一張**，換三個種子（`SEEDS`），每張存成一個 PNG。**種子決定起點的那張雜訊**：同一個種子，畫出來就是同一張。
#
# 想存到雲端硬碟：先在新的一格執行 `from google.colab import drive; drive.mount('/content/drive')`，再把 S1 的 `SAVE_DIR` 改成 `"/content/drive/MyDrive/lab11"`。

# %% A1
from diffusers import DDPMPipeline
pipe = DDPMPipeline.from_pretrained(MODEL_ID).to(device)
os.makedirs(SAVE_DIR, exist_ok=True)
SEEDS = [0, 1, 2]   # 改這裡：換別的種子，就是別張圖
if device == "cuda": torch.cuda.reset_peak_memory_stats()
fig, ax = plt.subplots(1, len(SEEDS), figsize=(2.6 * len(SEEDS), 2.9))
for a, seed in zip(np.atleast_1d(ax), SEEDS):
    gen = torch.Generator(device=device).manual_seed(seed)       # 種子 → 起點的雜訊
    t0 = time.time()
    img = pipe(batch_size=1, num_inference_steps=TRY_STEPS, generator=gen).images[0]
    sec = round(time.time() - t0, 1)
    img.save(f"{SAVE_DIR}/seed{seed}.png")
    a.imshow(img); a.axis("off"); a.set_title(f"seed {seed}  ({sec} s)")
    print(f"seed {seed}：{TRY_STEPS} 步 {sec} 秒 → {SAVE_DIR}/seed{seed}.png")
    RESULTS[f"try_seed{seed}_seconds"] = sec
if device == "cuda": RESULTS["try_vram_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
plt.tight_layout(); plt.savefig("try_seeds.png", dpi=120); plt.show()

# %% [markdown]
# **A2：它是怎麼畫出來的？** 從一張純雜訊開始，每一步**去掉一點雜訊**，走完 1000 步就是一張清楚的圖。
# 下面這格在每一步偷看一下，把途中的幾張存起來（怎麼偷看的不用看懂；C5 你會自己寫這個迴圈）。

# %% A2
KEEP_T = [999, 800, 600, 400, 200, 100, 50]
frames = {}
_step = pipe.scheduler.step
def peek(model_output, timestep, sample, **kw):      # 偷看：走這一步之前的圖記下來
    if int(timestep) in KEEP_T: frames[int(timestep)] = sample[0].detach().cpu()
    return _step(model_output, timestep, sample, **kw)
pipe.scheduler.step = peek
final = pipe(batch_size=1, num_inference_steps=1000, generator=torch.Generator(device=device).manual_seed(SEED), output_type="np").images[0]
pipe.scheduler.step = _step                            # 還原
to_img = lambda x: (x.permute(1, 2, 0) / 2 + 0.5).clamp(0, 1).numpy()
fig, ax = plt.subplots(1, len(KEEP_T) + 1, figsize=(13, 2.2))
for a, t in zip(ax, KEEP_T):
    a.imshow(to_img(frames[t])); a.axis("off"); a.set_title(f"t={t}")
ax[-1].imshow(final); ax[-1].axis("off"); ax[-1].set_title("t=0")
plt.tight_layout(); plt.savefig("reverse_pretrained.png", dpi=120); plt.show()

# %% [markdown]
# **A3：步數是一個旋鈕。** 同一個種子，只改 `num_inference_steps`。
# **練習**：從 N＝多少開始，看得出是一張真的照片？（投影片的表格填你的答案；也可以把 `N_LIST` 改成你想試的步數）

# %% A3
N_LIST = [10, 20, 50, 100, 250, 1000]   # 改這裡
# 學生版：N_LIST = [10, 1000]   # 改這裡：在中間加上你想試的步數（例如 20、50、100、250）
rows = {}
for N in N_LIST:
    g = torch.Generator(device=device).manual_seed(SEED)
    if device == "cuda": torch.cuda.synchronize()
    t0 = time.time()
    rows[N] = pipe(batch_size=4, num_inference_steps=N, generator=g, output_type="np").images
    if device == "cuda": torch.cuda.synchronize()
    RESULTS[f"ddpm_pre_{N}_seconds_4"] = round(time.time() - t0, 2)
    print(f"DDPM {N:4d} 步：4 張 {RESULTS[f'ddpm_pre_{N}_seconds_4']:6.2f} 秒")
fig, ax = plt.subplots(len(N_LIST), 1, figsize=(6, 1.55 * len(N_LIST)))
for a, N in zip(ax, N_LIST):
    a.imshow(np.concatenate(list(rows[N]), 1)); a.axis("off")
    a.set_title(f"N = {N} steps", loc="left", fontsize=9)
plt.tight_layout(); plt.savefig("steps_knob.png", dpi=120); plt.show()

# %% [markdown]
# **打開 pipeline（A4）**：它其實只有兩塊：**去噪網路**（`unet`，負責猜「這張圖裡有什麼雜訊」）和**排程器**（`scheduler`，負責「扣掉多少、再加回多少」的規則）。

# %% A4
print(pipe)
print("unet 參數", f"{sum(p.numel() for p in pipe.unet.parameters()):,}")
cfg = pipe.scheduler.config
print("排程器：", type(pipe.scheduler).__name__, "| 訓練步數", cfg["num_train_timesteps"],
      "| β", cfg["beta_start"], "→", cfg["beta_end"], cfg["beta_schedule"])
RESULTS["pretrained_unet_params"] = sum(p.numel() for p in pipe.unet.parameters())

# %% [markdown]
# ## B. 往前加噪：把一張衣服弄髒（B1）
# 網路怎麼學會「猜雜訊」？先自己出題目：拿一張乾淨的圖，加上雜訊。我們知道加了什麼，就能拿來考網路。
# 接下來換成自己的小模型，資料用 Fashion-MNIST 當「商品縮圖」（和 D3-1 的 DCGAN 同一份資料，才能比）。
#
# 一共 **T＝1000** 步，每一步加一小把雜訊，越後面加越多。很多小把雜訊加起來，等於一次加一大把，而且大小事先就算得出來，所以**可以一次跳到第 t 步**：
#
# 第 t 步的圖 ＝ `sab[t]` × 原圖 ＋ `s1mab[t]` × 雜訊
#
# `sab[t]`（原圖留下多少）從 1 慢慢變成 0；`s1mab[t]`（雜訊佔多少）從 0 慢慢變成 1。

# %% B1
import torch.nn as nn
import torch.nn.functional as F
from torchvision import datasets, transforms

tf = transforms.Compose([transforms.Pad(2), transforms.ToTensor(), transforms.Normalize([0.5], [0.5])])  # 28→32，−1～1
train_ds = datasets.FashionMNIST("data/download", train=True, download=True, transform=tf)
print("訓練圖", len(train_ds), "張；一張", tuple(train_ds[0][0].shape))

T = 1000
betas = torch.linspace(1e-4, 0.02, T)            # 每一步加的雜訊量（DDPM 論文的設定，和 pipe.scheduler 一樣）
alphas = 1 - betas
alpha_bar = torch.cumprod(alphas, dim=0)
sqrt_ab, sqrt_1mab = alpha_bar.sqrt(), (1 - alpha_bar).sqrt()   # 第 t 步：原圖留下多少、雜訊佔多少

def q_sample(x0, t, eps):
    """一次跳到第 t 步：原圖 × sab[t] ＋ 雜訊 × s1mab[t]"""
    return sqrt_ab.to(x0.device)[t].view(-1, 1, 1, 1) * x0 + sqrt_1mab.to(x0.device)[t].view(-1, 1, 1, 1) * eps

STRIP_T = [0, 50, 100, 250, 500, 750, 999]
x0 = train_ds[0][0][None]                         # 第 0 張：一隻短靴
g = torch.Generator().manual_seed(SEED)
eps = torch.randn(x0.shape, generator=g)
fig, ax = plt.subplots(1, len(STRIP_T), figsize=(13, 2.4))
for a, t in zip(ax, STRIP_T):
    a.imshow(q_sample(x0, torch.tensor([t]), eps)[0, 0], cmap="gray", vmin=-1, vmax=1); a.axis("off")
    a.set_title(f"t={t}")
plt.tight_layout(); plt.savefig("forward_strip.png", dpi=120); plt.show()
for t in STRIP_T:
    print(f"t={t:4d}  sab（原圖留下）{sqrt_ab[t]:.3f}   s1mab（雜訊佔）{sqrt_1mab[t]:.3f}")
RESULTS["strip"] = {t: [round(sqrt_ab[t].item(), 3), round(sqrt_1mab[t].item(), 3)] for t in STRIP_T}

# %% [markdown]
# ## C. 去噪網路：D2-2 的 U-Net ＋ 步數 t（C1）
# - 輸入：髒的圖 x_t `[B,1,32,32]` **和** 步數 t `[B]`；輸出：**預測的雜訊** `[B,1,32,32]`（和輸入同樣大小）
# - t 先變成一條 sin／cos 向量（**時間嵌入**），在每一個區塊裡**加**到特徵圖上（不是接在圖片旁邊）
# - 編碼、解碼、跳接（`torch.cat`）都和 D2-2 一樣；上面 `pipe.unet` 是同一種想法的大版本

# %% C1
def time_embedding(t, dim=64):
    """t [B] → [B, dim]：不同頻率的 sin、cos。相近的 t 得到相近的向量。"""
    half = dim // 2
    freqs = torch.exp(-math.log(10000) * torch.arange(half, device=t.device) / half)
    args = t.float()[:, None] * freqs[None]
    return torch.cat([torch.sin(args), torch.cos(args)], dim=1)

class Block(nn.Module):
    """D2-2 的 block（兩次 3×3 卷積），中間加上「時間」"""
    def __init__(self, cin, cout, tdim=64):
        super().__init__()
        self.conv1 = nn.Sequential(nn.Conv2d(cin, cout, 3, padding=1), nn.BatchNorm2d(cout), nn.ReLU())
        self.time = nn.Linear(tdim, cout)              # 時間向量 → 每個通道一個數
        self.conv2 = nn.Sequential(nn.Conv2d(cout, cout, 3, padding=1), nn.BatchNorm2d(cout), nn.ReLU())
    def forward(self, x, temb):
        h = self.conv1(x)
        h = h + self.time(temb)[:, :, None, None]      # [B, cout] → [B, cout, 1, 1]，加到這個通道的每個像素
        return self.conv2(h)

class TinyUNet(nn.Module):
    def __init__(self, c=32, tdim=64):
        super().__init__()
        self.tdim = tdim
        self.tmlp = nn.Sequential(nn.Linear(tdim, tdim), nn.ReLU(), nn.Linear(tdim, tdim))
        self.enc1, self.enc2, self.enc3 = Block(1, c), Block(c, 2 * c), Block(2 * c, 4 * c)
        self.mid = Block(4 * c, 8 * c)
        self.pool = nn.MaxPool2d(2)
        self.up3, self.dec3 = nn.ConvTranspose2d(8 * c, 4 * c, 2, stride=2), Block(8 * c, 4 * c)
        self.up2, self.dec2 = nn.ConvTranspose2d(4 * c, 2 * c, 2, stride=2), Block(4 * c, 2 * c)
        self.up1, self.dec1 = nn.ConvTranspose2d(2 * c, c, 2, stride=2), Block(2 * c, c)
        self.head = nn.Conv2d(c, 1, 1)                  # 每個像素一個數：預測的雜訊

    def forward(self, x, t, show=False):
        temb = self.tmlp(time_embedding(t, self.tdim))
        e1 = self.enc1(x, temb)                         # 32 × 32
        e2 = self.enc2(self.pool(e1), temb)             # 16 × 16
        e3 = self.enc3(self.pool(e2), temb)             # 8 × 8
        b = self.mid(self.pool(e3), temb)               # 4 × 4（瓶頸）
        d3 = self.dec3(torch.cat([self.up3(b), e3], 1), temb)
        d2 = self.dec2(torch.cat([self.up2(d3), e2], 1), temb)
        d1 = self.dec1(torch.cat([self.up1(d2), e1], 1), temb)
        out = self.head(d1)
        if show:
            for name, v in [("x_t", x), ("t", t), ("time_embedding", temb), ("e1", e1), ("e2", e2), ("e3", e3),
                            ("b（瓶頸）", b), ("d1", d1), ("out＝預測的雜訊", out)]:
                print(f"{name:16s}", tuple(v.shape))
        return out

model = TinyUNet().to(device)
with torch.no_grad():
    model(torch.randn(8, 1, 32, 32, device=device), torch.randint(0, T, (8,), device=device), show=True)
RESULTS["params"] = sum(p.numel() for p in model.parameters())
print("參數", f"{RESULTS['params']:,}")

te = time_embedding(torch.arange(T)).numpy()
plt.figure(figsize=(7, 2.6)); plt.imshow(te.T, aspect="auto", cmap="RdBu", interpolation="nearest")
plt.xlabel("t"); plt.ylabel("dimension"); plt.title("time embedding: each column is one t"); plt.colorbar()
plt.tight_layout(); plt.savefig("time_embedding.png", dpi=120); plt.show()

# %% [markdown]
# ## C. 訓練：讓網路猜雜訊（C2）
# 每一批做一次考題：隨機挑一個步數 t、隨機產生雜訊、一次加進乾淨圖，叫網路猜加了什麼雜訊。損失＝**猜的雜訊和真的雜訊的 MSE**。
# 只訓練 **2 個 epoch**（T4 約 50 秒）：看 loss 往下走就好。要訓練到好用需要 20 個 epoch（約 8 分鐘），所以 C3 改載入講師的檢查點。

# %% C2
# 整個資料集一次放進 GPU（60,000 × 32 × 32 只有約 250 MB），每一批直接切，不用 DataLoader
X_all = F.pad(train_ds.data, (2, 2, 2, 2)).float().div(127.5).sub(1)[:, None]      # 和上面的 tf 一樣：補邊、−1～1
X_all = (X_all if TRAIN_SUBSET is None else X_all[:TRAIN_SUBSET]).to(device)
BATCH = 128
steps_per_epoch = len(X_all) // BATCH
opt = torch.optim.Adam(model.parameters(), lr=2e-4)
sab, s1mab = sqrt_ab.to(device), sqrt_1mab.to(device)
hist = []
if device == "cuda": torch.cuda.reset_peak_memory_stats()
t0 = time.time()
for epoch in range(1, EPOCHS + 1):
    model.train()
    for idx in torch.randperm(len(X_all), device=device)[:steps_per_epoch * BATCH].split(BATCH):
        x0 = X_all[idx]
        # >>> TODO: 訓練的一步：t、eps、x_t、eps_pred、loss（照投影片提示框的五步）
        t = torch.randint(0, T, (len(x0),), device=device)
        eps = torch.randn_like(x0)
        x_t = sab[t].view(-1, 1, 1, 1) * x0 + s1mab[t].view(-1, 1, 1, 1) * eps
        eps_pred = model(x_t, t)
        loss = F.mse_loss(eps_pred, eps)
        # <<< TODO
        opt.zero_grad(); loss.backward(); opt.step()
        hist.append(loss.item())
    print(f"epoch {epoch:2d}  loss {np.mean(hist[-steps_per_epoch:]):.4f}  ({time.time()-t0:.0f}s)")
RESULTS["train_seconds"] = round(time.time() - t0, 1)
RESULTS["epochs"] = EPOCHS
RESULTS["final_loss"] = round(float(np.mean(hist[-steps_per_epoch:])), 4)
if device == "cuda":
    RESULTS["train_vram_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
    print(f"訓練 VRAM 峰值 {RESULTS['train_vram_gb']} GB")

plt.figure(figsize=(7, 2.8)); plt.plot(hist, alpha=0.4, label="each step")
k = 50; plt.plot(np.convolve(hist, np.ones(k) / k, mode="valid"), label=f"mean of {k} steps")
plt.xlabel("step"); plt.ylabel("MSE (noise)"); plt.ylim(0, max(0.2, min(1.0, hist[0])))
plt.legend(); plt.title(f"diffusion loss, {EPOCHS} epochs: one network, one plain MSE"); plt.tight_layout(); plt.savefig("loss.png", dpi=120); plt.show()

# %% [markdown]
# ## C. 載入講師的檢查點（C3）
# 講師用**同一份程式**（同一個 TinyUNet、同一個迴圈）在 T4 訓練了 20 個 epoch，存成 `ddpm_fmnist.pt`（4 MB）。
# 你的 2-epoch 模型留著（`my_model`），等一下兩個都拿來畫，比一比。

# %% C3
import copy
CKPT = "ddpm_fmnist.pt"
CKPT_URLS = [f"https://raw.githubusercontent.com/LinTzuYu0925/GAI_tutorial/{b}/11-ddpm-from-scratch/materials/ddpm_fmnist.pt"
             for b in ("main",)]
my_model = copy.deepcopy(model).eval()
if USE_CKPT:
    path = CKPT if os.path.exists(CKPT) else "data/download/" + CKPT      # zip／clone 時檔案就在筆記本旁邊
    if not os.path.exists(path):
        for url in CKPT_URLS:
            if os.system(f"mkdir -p data/download && wget -q -O {path} {url}") == 0: break
    model.load_state_dict({k: v.float() for k, v in torch.load(path, map_location=device).items()})
    print("載入講師的檢查點（20 個 epoch）")
else:
    print("USE_CKPT＝False：用你自己訓練的模型")

# %% [markdown]
# ## C. 取樣：從純雜訊走 1000 步回來（C4）
# 每一步就是第 11 頁那張圖：網路猜出雜訊 → 從 x_t **扣掉一點** → 除了最後一步，再**加回一點新的隨機雜訊 z**。
# 寫完之後，同一個起點雜訊，比一比「有加 z」和「不加 z」畫出來的差別。

# %% C4
@torch.no_grad()
def sample(net, n, seed=SEED, add_z=True):
    net.eval()
    g = torch.Generator(device=device).manual_seed(seed)
    x = torch.randn(n, 1, 32, 32, device=device, generator=g)          # x_T：純雜訊（種子決定）
    for t in reversed(range(T)):
        tt = torch.full((n,), t, device=device, dtype=torch.long)
        # >>> TODO: 取樣的一步：eps_pred、扣掉一點雜訊、t > 0 時加回一點 z（照投影片提示框的三步）
        eps_pred = net(x, tt)
        x = (x - betas[t] / sqrt_1mab[t] * eps_pred) / alphas[t].sqrt()
        if t > 0 and add_z:
            x = x + betas[t].sqrt() * torch.randn(x.shape, device=device, generator=g)
        # <<< TODO
    return x.clamp(-1, 1).cpu()

mine = sample(my_model, 8)
if device == "cuda": torch.cuda.synchronize(); torch.cuda.reset_peak_memory_stats()
t0 = time.time()
samples = sample(model, 64)
if device == "cuda": torch.cuda.synchronize()
RESULTS["ddpm_1000_seconds_64"] = round(time.time() - t0, 1)
if device == "cuda": RESULTS["sample_vram_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
print(f"64 張 × 1000 步：{RESULTS['ddpm_1000_seconds_64']} 秒")
no_z = sample(model, 8, add_z=False)                                   # 同一個種子＝同一個起點，只差有沒有加 z

fig, ax = plt.subplots(3, 8, figsize=(10, 4.2))
for r, (imgs, name) in enumerate([(mine, f"yours, {EPOCHS} epochs"), (samples, "checkpoint, with z"), (no_z, "checkpoint, without z")]):
    for j in range(8): ax[r, j].imshow(imgs[j, 0], cmap="gray", vmin=-1, vmax=1); ax[r, j].axis("off")
    ax[r, 0].set_title(name, loc="left", fontsize=10)
plt.tight_layout(); plt.savefig("sample_rows.png", dpi=120); plt.show()

fig, ax = plt.subplots(8, 8, figsize=(6, 6))
for a, im in zip(ax.flat, samples): a.imshow(im[0], cmap="gray", vmin=-1, vmax=1); a.axis("off")
plt.suptitle(f"tiny DDPM (instructor checkpoint): 64 samples, 1000 steps, seed {SEED}"); plt.tight_layout(); plt.savefig("samples.png", dpi=120); plt.show()

# %% [markdown]
# ## C. 預演 L13：自己把 `unet` 和 `scheduler` 串成迴圈（C5）
# 回到 A1 的現成模型。`pipe(...)` 裡面其實就是一個迴圈：**網路猜雜訊 → 排程器走一步**。
# 自己寫這個迴圈，用同一個種子，結果應該和 `pipe(...)` **一模一樣**。L13 會在這個迴圈裡多寫一行（CFG）。

# %% C5
from diffusers.utils.torch_utils import randn_tensor

@torch.no_grad()
def my_loop(unet, scheduler, n, steps, seed=SEED):
    g = torch.Generator(device=device).manual_seed(seed)
    size = unet.config.sample_size
    x = randn_tensor((n, unet.config.in_channels, size, size), generator=g, device=torch.device(device), dtype=unet.dtype)
    scheduler.set_timesteps(steps)
    for t in scheduler.timesteps:
        # >>> TODO: 迴圈的一步：eps_pred、x（照投影片提示框的兩步）
        eps_pred = unet(x, t).sample
        x = scheduler.step(eps_pred, t, x, generator=g).prev_sample
        # <<< TODO
    return (x / 2 + 0.5).clamp(0, 1).cpu().permute(0, 2, 3, 1).numpy()

N_CHECK = 4
mine_np = my_loop(pipe.unet, pipe.scheduler, N_CHECK, TRY_STEPS)
ref_np = pipe(batch_size=N_CHECK, num_inference_steps=TRY_STEPS,
              generator=torch.Generator(device=device).manual_seed(SEED), output_type="np").images
RESULTS["my_loop_max_abs_diff"] = float(np.abs(mine_np - ref_np).max())
print(f"自己的迴圈 vs pipe(...)：最大差異 {RESULTS['my_loop_max_abs_diff']}")
fig, ax = plt.subplots(2, N_CHECK, figsize=(2 * N_CHECK, 4.2))
for j in range(N_CHECK):
    ax[0, j].imshow(mine_np[j]); ax[0, j].axis("off"); ax[1, j].imshow(ref_np[j]); ax[1, j].axis("off")
ax[0, 0].set_title("my loop", loc="left"); ax[1, 0].set_title("pipe(...)", loc="left")
plt.tight_layout(); plt.savefig("my_loop_vs_pipe.png", dpi=120); plt.show()

# %% [markdown]
# ## D. 太慢了：DDIM 怎麼「跳」？（D1）
# 1000 步＝網路跑 1000 次。DDIM 只停 50 站（999、979、959……），每一站做兩件事：
# 1. 用猜出來的雜訊，**一次扣光** → 得到一張「完成圖的草稿」
# 2. 把草稿**弄髒到下一站的程度**（用 B1 那條「一次跳到第 t 步」的式子），再繼續
#
# 下面記下每一站的圖（上排）和草稿（下排）。DDIM 不加新的隨機雜訊：同一個種子，每次畫出來都一樣。

# %% D1
from diffusers import DDIMScheduler
ddim = DDIMScheduler.from_config(pipe.scheduler.config)    # 同一個網路，只換排程器（走法）
ddim.set_timesteps(50)
g = torch.Generator(device=device).manual_seed(SEED)
x = randn_tensor((1, 3, 32, 32), generator=g, device=torch.device(device), dtype=pipe.unet.dtype)
SHOW = [0, 5, 10, 20, 30, 49]          # 第幾站（共 50 站）
stops, drafts = [], []
with torch.no_grad():
    for i, t in enumerate(ddim.timesteps):
        out = ddim.step(pipe.unet(x, t).sample, t, x)
        if i in SHOW:
            stops.append((int(t), x[0].cpu())); drafts.append(out.pred_original_sample[0].cpu())
        x = out.prev_sample
fig, ax = plt.subplots(2, len(SHOW) + 1, figsize=(12, 3.9))
for j, ((t, xt), d) in enumerate(zip(stops, drafts)):
    ax[0, j].imshow(to_img(xt)); ax[0, j].set_title(f"stop t={t}", fontsize=9)
    ax[1, j].imshow(to_img(d)); ax[1, j].set_title("draft", fontsize=9)
ax[0, -1].imshow(to_img(x[0].cpu())); ax[0, -1].set_title("final", fontsize=9); ax[1, -1].set_visible(False)
for a in ax.flat: a.axis("off")
plt.tight_layout(); plt.savefig("ddim_drafts.png", dpi=120); plt.show()

# %% [markdown]
# **D2：DDIM 少走幾步。** 同一個網路、同一個種子，DDPM 1000 步 vs DDIM 250／50／20 步。看時間，也看圖。

# %% D2
def run_pipe(p, steps, n=8):
    g = torch.Generator(device=device).manual_seed(SEED)
    if device == "cuda": torch.cuda.synchronize()
    t0 = time.time()
    out = p(batch_size=n, num_inference_steps=steps, generator=g, output_type="np").images
    if device == "cuda": torch.cuda.synchronize()
    return out, round(time.time() - t0, 2)

ddim_pipe = DDPMPipeline(unet=pipe.unet, scheduler=DDIMScheduler.from_config(pipe.scheduler.config))
RUNS = [("DDPM", pipe, 1000), ("DDIM", ddim_pipe, 250), ("DDIM", ddim_pipe, 50), ("DDIM", ddim_pipe, 20)]
grid = []
for name, p, steps in RUNS:
    imgs, sec = run_pipe(p, steps)
    RESULTS[f"{name.lower()}_pre_{steps}_seconds_8"] = sec
    print(f"{name} {steps:4d} 步：8 張 {sec:6.2f} 秒")
    grid.append((f"{name} {steps} steps ({sec} s)", imgs))
fig, ax = plt.subplots(len(RUNS), 1, figsize=(10, 1.5 * len(RUNS)))
for a, (title, imgs) in zip(ax, grid):
    a.imshow(np.concatenate(list(imgs), 1)); a.axis("off"); a.set_title(title, loc="left", fontsize=9)
plt.tight_layout(); plt.savefig("ddim_pretrained.png", dpi=120); plt.show()

# %% [markdown]
# ## D. 和 DCGAN 並排比（D3）
# 和 D3-1 同一份資料：左邊放 L09 的 DCGAN 網格、右邊放這裡的 DDPM 網格，用眼睛比「變化夠不夠」。
# 再量自己的小模型用 DDIM 少走幾步要多久（Ship 表用）。

# %% D3
@torch.no_grad()
def sample_ddim(net, n, steps, seed=SEED):
    net.eval()
    # clip_sample=False：這個小模型用預設的 True 會畫壞（講師實測過），所以關掉
    sched = DDIMScheduler(num_train_timesteps=T, beta_start=1e-4, beta_end=0.02, beta_schedule="linear", clip_sample=False)
    sched.set_timesteps(steps)
    g = torch.Generator(device=device).manual_seed(seed)
    x = torch.randn(n, 1, 32, 32, device=device, generator=g)
    for t in sched.timesteps:
        x = sched.step(net(x, torch.full((n,), int(t), device=device, dtype=torch.long)), t, x).prev_sample
    return x.clamp(-1, 1).cpu()

ddim_small = {}
for s in (50, 20):
    if device == "cuda": torch.cuda.synchronize()
    t0 = time.time(); ddim_small[s] = sample_ddim(model, 64, s)
    if device == "cuda": torch.cuda.synchronize()
    RESULTS[f"ddim_{s}_seconds_64"] = round(time.time() - t0, 2)
    print(f"小模型 DDIM {s} 步：64 張 {RESULTS[f'ddim_{s}_seconds_64']} 秒（DDPM 1000 步：{RESULTS['ddpm_1000_seconds_64']} 秒）")
fig, ax = plt.subplots(1, 3, figsize=(12, 4.3))
for a, (imgs, title) in zip(ax, [(samples, "DDPM 1000 steps"), (ddim_small[50], "DDIM 50 steps"), (ddim_small[20], "DDIM 20 steps")]):
    a.imshow(torch.cat([torch.cat(list(imgs[r * 8:(r + 1) * 8, 0]), 1) for r in range(8)], 0), cmap="gray", vmin=-1, vmax=1)
    a.axis("off"); a.set_title(title)
plt.tight_layout(); plt.savefig("small_ddim_grids.png", dpi=120); plt.show()

# %% [markdown]
# ## 存檔（D4）
# 所有數字存成 `results.json`，連同圖片打包成 `lab11_outputs.zip`（在 Colab 會自動下載）。

# %% D4
import zipfile
if device == "cuda": RESULTS["gpu"] = torch.cuda.get_device_name(0)
RESULTS.update(torch=torch.__version__, diffusers=diffusers.__version__, python=platform.python_version(), seed=SEED)
json.dump(RESULTS, open("results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(RESULTS, ensure_ascii=False))
with zipfile.ZipFile("lab11_outputs.zip", "w") as z:
    for f in sorted(os.listdir(".")):
        if f.endswith((".png", ".json")): z.write(f)
    for f in sorted(os.listdir(SAVE_DIR)) if os.path.isdir(SAVE_DIR) else []:
        z.write(os.path.join(SAVE_DIR, f))
try:
    from google.colab import files
    files.download("lab11_outputs.zip")
except ImportError:
    print("不在 Colab：lab11_outputs.zip 已存在目前資料夾")
