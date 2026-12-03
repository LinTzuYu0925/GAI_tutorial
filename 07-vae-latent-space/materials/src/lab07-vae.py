# Source of lab07-vae(.ipynb / -solution.ipynb). Build: python -X utf8 scripts/py2nb.py <this file>
# 跟著投影片做：每一格都有 id（S1、A1…C3），投影片上的「▶ 筆記本 XX」指的就是這一格。

# %% [markdown]
# # Lab L2-3：潛在空間的洞，和把洞補起來的 VAE（D2-3）
#
# **需求單 #D2-3**（虛構公司：曜嶼電子，行銷科技組）：第四天要在一張 T4 上大量生成 512px 商品圖。
# 直接在像素上生成太貴；Stable Diffusion 先用 **VAE** 把影像壓小，再在小空間裡生成。今天先弄懂 VAE。
#
# 跟著投影片做。每一格左上角有一行 `# ▶ 代號`，投影片會說「跑 A5」或「寫 A2」，你就找這個代號。
#
# | 代號 | 做什麼 | 你要做的事 |
# |---|---|---|
# | S1 | 環境 | 跑 |
# | A1–A5 | Part A：Fashion-MNIST；VAE 的重參數化、KL 損失；同一個網路訓練成 AE 與 VAE | A2、A3 要自己寫（`TODO`） |
# | B1–B3 | Part B：2 維潛在空間的散佈圖、取點解碼的網格、取樣與內插 | B3 要自己寫（`TODO`） |
# | C1–C3 | Part C：Stable Diffusion 的 VAE（512×512 → 4×64×64）、潛在表示的 4 個通道、記憶檢查 | C1 要自己寫（`TODO`） |
#
# 寫 `TODO` 的格：把投影片上的提示框交給 AI agent（或照提示自己寫），寫完逐行讀懂。卡住就打開 `-solution.ipynb`。
#
# > T4 實跑（2026-11-26）：見 `research/lab-runs.md`；投影片引用的輸出在 `materials/outputs/`。

# %% S1
# 環境
%pip install -q -U diffusers accelerate
import torch, time, platform, random
import numpy as np
import matplotlib.pyplot as plt
print("torch", torch.__version__, "| python", platform.python_version())
device = "cuda" if torch.cuda.is_available() else "cpu"
if device == "cuda":
    free, total = torch.cuda.mem_get_info()
    print("GPU:", torch.cuda.get_device_name(0), f"| 可用 VRAM {free/1e9:.1f} / {total/1e9:.1f} GB")
SEED = 0
random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)
EPOCHS = 15         # 沒有 GPU：改成 3

# %% [markdown]
# ## Part A：資料與模型
# ### Fashion-MNIST
# 10 類衣物與鞋包的 28×28 灰階照片（Zalando，MIT 授權），用來代替型錄縮圖：小、快、看得出好壞。

# %% A1
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

tf = transforms.ToTensor()                       # 0–1
train_ds = datasets.FashionMNIST("data/download", train=True, download=True, transform=tf)
test_ds = datasets.FashionMNIST("data/download", train=False, download=True, transform=tf)
CLASSES = ["T-shirt", "Trouser", "Pullover", "Dress", "Coat", "Sandal", "Shirt", "Sneaker", "Bag", "Ankle boot"]
train_loader = DataLoader(train_ds, batch_size=128, shuffle=True)
X_test = torch.stack([test_ds[i][0] for i in range(len(test_ds))])     # [10000, 1, 28, 28]
y_test = test_ds.targets.clone()
print("訓練", len(train_ds), "張｜測試", len(test_ds), "張｜一張", tuple(X_test[0].shape))

fig, ax = plt.subplots(2, 8, figsize=(12, 3.4))
for i, a in enumerate(ax.flat):
    a.imshow(X_test[i, 0], cmap="gray"); a.set_title(CLASSES[y_test[i]], fontsize=9); a.axis("off")
plt.tight_layout(); plt.savefig("fmnist_samples.png", dpi=120); plt.show()

# %% [markdown]
# ### 同一個網路，兩種訓練
# - **AE**：編碼器輸出一個點 z，解碼器還原（D2-1 的做法）
# - **VAE**：編碼器輸出一團雲的**中心 μ** 和**寬度 σ**（程式裡存 log σ²，叫 `logvar`）；z 從雲裡抽
#
# 重參數化（reparameterization）：`z = μ + σ · ε`，ε 從標準常態分布抽。隨機性放在 ε，梯度才流得回 μ 和 σ。

# %% A2
import torch.nn as nn
import torch.nn.functional as F

class VAE(nn.Module):
    def __init__(self, latent=2, variational=True):
        super().__init__()
        self.variational = variational
        self.enc = nn.Sequential(nn.Flatten(), nn.Linear(784, 512), nn.ReLU(), nn.Linear(512, 256), nn.ReLU())
        self.mu = nn.Linear(256, latent)
        self.logvar = nn.Linear(256, latent)
        self.dec = nn.Sequential(nn.Linear(latent, 256), nn.ReLU(), nn.Linear(256, 512), nn.ReLU(),
                                 nn.Linear(512, 784), nn.Sigmoid())

    def encode(self, x):
        h = self.enc(x)
        return self.mu(h), self.logvar(h)

    def decode(self, z):
        return self.dec(z).view(-1, 1, 28, 28)

    def forward(self, x):
        mu, logvar = self.encode(x)
        if not self.variational:
            return self.decode(mu), mu, logvar           # AE：直接用中心點
        # >>> TODO: 重參數化：std = exp(0.5 * logvar)；eps 和 std 一樣大、從標準常態抽；z = mu + std * eps
        std = torch.exp(0.5 * logvar)
        eps = torch.randn_like(std)
        z = mu + std * eps
        # <<< TODO
        return self.decode(z), mu, logvar

# %% [markdown]
# **損失 ＝ 重建 ＋ beta × KL**：重建和 D2-1 一樣；KL 量每一團雲和標準常態分布差多遠。

# %% A3
def loss_fn(x_hat, x, mu, logvar, beta=1.0):
    """回傳 (總損失, 重建, KL)，都是「每張圖」的平均。"""
    recon = F.binary_cross_entropy(x_hat, x, reduction="sum") / len(x)
    # >>> TODO: KL（每一維的雲和標準常態分布差多遠）＝ -0.5 × Σ(1 + logvar − mu² − exp(logvar))，再除以張數
    kl = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp()) / len(x)
    # <<< TODO
    return recon + beta * kl, recon, kl

# %% [markdown]
# **訓練迴圈**：和 D1-3 的五行迴圈一樣，只是多印「重建」和「KL」兩欄。AE ＝ `variational=False`、`beta=0`。

# %% A4
def train(model, beta, name):
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    t0 = time.time()
    for epoch in range(1, EPOCHS + 1):
        model.train(); tot = rec = kls = 0.0
        for xb, _ in train_loader:
            xb = xb.to(device)
            x_hat, mu, logvar = model(xb)
            loss, r, k = loss_fn(x_hat, xb, mu, logvar, beta)
            opt.zero_grad(); loss.backward(); opt.step()
            tot += loss.item() * len(xb); rec += r.item() * len(xb); kls += k.item() * len(xb)
        n = len(train_ds)
        if epoch in (1, EPOCHS) or epoch % 5 == 0:
            print(f"{name} epoch {epoch:2d}  總 {tot/n:7.2f} ＝ 重建 {rec/n:7.2f} ＋ {beta}×KL {kls/n:5.2f}  ({time.time()-t0:.0f}s)")
    return model

# %% [markdown]
# 開始訓練兩次（AE、VAE）。**等待時**：在投影片「練習：KL 會讓散佈圖變成什麼樣子？」寫下預測，先別執行 B1。

# %% A5
ae = train(VAE(variational=False).to(device), beta=0.0, name="AE ")
vae = train(VAE(variational=True).to(device), beta=1.0, name="VAE")

# %% [markdown]
# ## Part B：潛在空間
# ### 潛在空間長什麼樣子？
# 把 10,000 張測試圖編碼成 2 維的點（VAE 用中心 μ），依類別上色。
# 第二張圖只畫 VAE：每一張圖其實是一團雲（中心 μ、寬度 σ），畫成 μ ± 1σ 的橢圓。
# 雲很小，所以右邊放大中間一小塊：看相鄰的雲有沒有疊在一起。疊在一起，中間就沒有洞。

# %% B1
from matplotlib.collections import EllipseCollection

@torch.no_grad()
def embed(model):                                # 回傳每張圖的 μ 和 logvar
    model.eval()
    out = [model.encode(X_test[i:i + 1000].to(device)) for i in range(0, len(X_test), 1000)]
    return torch.cat([m.cpu() for m, _ in out]), torch.cat([lv.cpu() for _, lv in out])

(Z_ae, _), (Z_vae, LV_vae) = embed(ae), embed(vae)     # AE 沒有用到 logvar，不畫雲
fig, ax = plt.subplots(1, 2, figsize=(12, 5.2))
for a, Z, t in zip(ax, [Z_ae, Z_vae], ["AE (no KL)", "VAE (with KL)"]):
    s = a.scatter(Z[:, 0], Z[:, 1], c=y_test, cmap="tab10", s=2)
    a.set_title(t); a.set_xlabel("z1"); a.set_ylabel("z2")
fig.legend(s.legend_elements()[0], CLASSES, loc="center right", fontsize=8)
plt.tight_layout(rect=(0, 0, 0.9, 1)); plt.savefig("latent_scatter.png", dpi=120); plt.show()
for name, Z in [("AE ", Z_ae), ("VAE", Z_vae)]:
    print(f"{name} 潛在座標範圍：z1 {Z[:,0].min():7.1f} ～ {Z[:,0].max():6.1f}｜z2 {Z[:,1].min():7.1f} ～ {Z[:,1].max():6.1f}")

S_vae = torch.exp(0.5 * LV_vae)                                  # σ ＝ exp(0.5 × logvar)
c = Z_vae.median(0).values.numpy(); r = 0.3                      # 右圖放大：中間 0.6 × 0.6 的小方塊
fig, ax = plt.subplots(1, 2, figsize=(12, 5.6))
for a in ax:                                                     # 每一張圖一個橢圓：寬 2σ1、高 2σ2（μ ± 1σ）
    a.add_collection(EllipseCollection(
        (2 * S_vae[:, 0]).numpy(), (2 * S_vae[:, 1]).numpy(), np.zeros(len(S_vae)), units="xy",
        offsets=Z_vae.numpy(), offset_transform=a.transData,
        facecolors=plt.cm.tab10(y_test.numpy()), edgecolors="none", alpha=0.35))
    a.set_aspect("equal"); a.set_xlabel("z1"); a.set_ylabel("z2")
ax[0].set_xlim(Z_vae[:, 0].min() - 0.3, Z_vae[:, 0].max() + 0.3); ax[0].set_ylim(Z_vae[:, 1].min() - 0.3, Z_vae[:, 1].max() + 0.3)
ax[0].add_patch(plt.Rectangle(c - r, 2 * r, 2 * r, fill=False, ec="k", lw=1.5))
ax[0].set_title("VAE: 10,000 clouds (mu +/- 1 sigma)")
ax[1].set_xlim(c[0] - r, c[0] + r); ax[1].set_ylim(c[1] - r, c[1] + r)
ax[1].scatter(Z_vae[:, 0], Z_vae[:, 1], c="k", s=2)            # 黑點：中心 μ
ax[1].set_title("zoom: the black box (dots = mu)")
plt.tight_layout(); plt.savefig("latent_clouds.png", dpi=120); plt.show()
print(f"VAE 雲的寬度 σ（10,000 張的中位數）：z1 {S_vae[:,0].median():.2f}｜z2 {S_vae[:,1].median():.2f}")

# %% [markdown]
# ### 隨便取點解碼：洞在哪裡？
# 在 [-3, 3] × [-3, 3] 的方格上每隔一段取一個點，交給解碼器。
# AE 的點可能根本不在這個範圍（看上一格印出的範圍）——這就是「洞」：沒有資料的地方，解碼器沒學過。

# %% B2
@torch.no_grad()
def decode_grid(model, n=12, r=3.0):
    model.eval()
    g = torch.linspace(-r, r, n)
    z = torch.stack(torch.meshgrid(g, -g, indexing="xy"), -1).view(-1, 2).to(device)
    imgs = model.decode(z).cpu().view(n, n, 28, 28)
    return imgs.permute(0, 2, 1, 3).reshape(n * 28, n * 28)

fig, ax = plt.subplots(1, 2, figsize=(12, 6))
for a, m, t in zip(ax, [ae, vae], ["AE: decode z in [-3,3]^2", "VAE: decode z in [-3,3]^2"]):
    a.imshow(decode_grid(m), cmap="gray"); a.set_title(t); a.axis("off")
plt.tight_layout(); plt.savefig("latent_grid.png", dpi=120); plt.show()

# %% [markdown]
# **生成新商品**：從標準常態分布抽 z，交給 VAE 的解碼器。**內插**：兩件商品的 μ 之間取 10 個點。

# %% B3
@torch.no_grad()
def sample(model, n=16):
    model.eval()
    # >>> TODO: z 從標準常態分布抽（n × 2），交給 decode
    z = torch.randn(n, 2, device=device)
    return model.decode(z).cpu()
    # <<< TODO

torch.manual_seed(1)
S = sample(vae)
i, j = 0, 1                                   # 測試集第 0 張（Ankle boot）和第 1 張（Pullover）
with torch.no_grad():
    za, zb = Z_vae[i].to(device), Z_vae[j].to(device)
    strip = vae.decode(torch.stack([za + (zb - za) * t for t in torch.linspace(0, 1, 10, device=device)])).cpu()
fig, ax = plt.subplots(2, 1, figsize=(12, 3.6))
ax[0].imshow(torch.cat(list(S[:, 0]), 1), cmap="gray"); ax[0].set_title("VAE samples (z ~ N(0, I))"); ax[0].axis("off")
ax[1].imshow(torch.cat(list(strip[:, 0]), 1), cmap="gray"); ax[1].set_title(f"interpolate {CLASSES[y_test[i]]} -> {CLASSES[y_test[j]]}"); ax[1].axis("off")
plt.tight_layout(); plt.savefig("samples_interp.png", dpi=120); plt.show()

# %% [markdown]
# ## Part C：Stable Diffusion 的 VAE
# ### 512 × 512 照片能壓多小？
# SD1.5 的 VAE（`AutoencoderKL`）：3 × 512 × 512 → **4 × 64 × 64** 的潛在表示，再還原。
# 照片：台北街景（lumoplank，CC0，Wikimedia Commons）；招牌上的小字最能看出壓縮損失。也可以換成你自己拍的照片。

# %% C1
import io, urllib.request
from PIL import Image
from diffusers import AutoencoderKL

URL = "https://commons.wikimedia.org/wiki/Special:FilePath/Night_markets_of_Taipei_-_TaipeiNM4948.jpg?width=1024"
req = urllib.request.Request(URL, headers={"User-Agent": "gai-course-lab/1.0"})
photo = Image.open(io.BytesIO(urllib.request.urlopen(req).read())).convert("RGB")
w, h = photo.size; s = min(w, h)
photo = photo.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)).resize((512, 512))

dtype = torch.float16 if device == "cuda" else torch.float32
sd_vae = AutoencoderKL.from_pretrained("stable-diffusion-v1-5/stable-diffusion-v1-5", subfolder="vae", torch_dtype=dtype).to(device)
x = transforms.ToTensor()(photo).unsqueeze(0).to(device, dtype) * 2 - 1      # SD 的 VAE 吃 −1～1

if device == "cuda":
    torch.cuda.reset_peak_memory_stats(); torch.cuda.synchronize()
t0 = time.time()
with torch.no_grad():
    # >>> TODO: 編碼取 latent_dist 的平均（.mode()）；再解碼回影像（.sample）
    lat = sd_vae.encode(x).latent_dist.mode()
    x_rec = sd_vae.decode(lat).sample
    # <<< TODO
if device == "cuda":
    torch.cuda.synchronize()
sec = time.time() - t0

x01, r01 = (x.float() + 1) / 2, ((x_rec.float() + 1) / 2).clamp(0, 1)
mse = F.mse_loss(r01, x01).item()
print("輸入 ", tuple(x.shape), "→ 潛在", tuple(lat.shape), "→ 還原", tuple(x_rec.shape))
print(f"數字個數：{x[0].numel():,} → {lat[0].numel():,}，少了 {x[0].numel() / lat[0].numel():.0f} 倍")
print(f"PSNR {10 * np.log10(1 / mse):.1f} dB｜編碼＋解碼 {sec:.2f} 秒")
if device == "cuda":
    print(f"VRAM 峰值 {torch.cuda.max_memory_allocated()/1e9:.2f} GB")

fig, ax = plt.subplots(1, 3, figsize=(15, 5.4))
ax[0].imshow(x01[0].permute(1, 2, 0).cpu()); ax[0].set_title("input 512x512")
ax[1].imshow(r01[0].permute(1, 2, 0).cpu()); ax[1].set_title("after VAE round trip")
ax[2].imshow((r01 - x01).abs()[0].mean(0).cpu(), cmap="inferno"); ax[2].set_title("|difference|")
for a in ax: a.axis("off")
plt.tight_layout(); plt.savefig("sd_vae_roundtrip.png", dpi=120); plt.show()

# %% [markdown]
# ### 潛在表示長什麼樣子？
# 4 × 64 × 64 的潛在表示有 4 個通道，各畫成一張 64 × 64 的灰階圖。先猜：還看得出街景的輪廓嗎？

# %% C2
# 潛在表示的 4 個通道，各畫成一張灰階圖（64 × 64）
L = lat[0].float().cpu()
fig, ax = plt.subplots(2, 2, figsize=(6, 6.2))
for c, a in enumerate(ax.flat):
    a.imshow(L[c], cmap="gray"); a.set_title(f"latent channel {c} (64x64)"); a.axis("off")
plt.tight_layout(); plt.savefig("sd_latent_channels.png", dpi=120); plt.show()
print("每個通道的數值範圍：", "｜".join(f"ch{c} {L[c].min():.1f}～{L[c].max():.1f}" for c in range(4)))

# %% [markdown]
# ### 回到 B3 的取樣：記憶檢查（風險）——生成的圖是不是抄訓練集？
# 對每張生成的圖，找訓練集裡像素距離最近的一張。距離很小、長得一模一樣 → 模型在「背」訓練資料。

# %% C3
X_train = train_ds.data.float().div(255).view(len(train_ds), -1)      # [60000, 784]
with torch.no_grad():
    d = torch.cdist(S.view(len(S), -1), X_train)                     # [16, 60000]
    dist, idx = d.min(dim=1)
fig, ax = plt.subplots(2, 8, figsize=(12, 3.4))
for k in range(8):
    ax[0, k].imshow(S[k, 0], cmap="gray"); ax[0, k].axis("off")
    ax[1, k].imshow(X_train[idx[k]].view(28, 28), cmap="gray"); ax[1, k].set_title(f"d={dist[k]:.1f}", fontsize=9); ax[1, k].axis("off")
ax[0, 0].set_title("generated", loc="left"); plt.tight_layout(); plt.savefig("nearest.png", dpi=120); plt.show()
print("生成圖到最近訓練圖的平均距離 %.2f（距離接近 0 而且長得一模一樣 → 在背訓練資料）" % dist.mean())
