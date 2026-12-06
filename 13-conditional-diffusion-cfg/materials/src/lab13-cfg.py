# Source of lab13-cfg(.ipynb / -solution.ipynb). Build: python -X utf8 scripts/py2nb.py <this file>
# 跟著投影片做：每一格都有 id（S1、A1…D1），投影片上的「▶ 筆記本 XX」指的就是這一格。

# %% [markdown]
# # Lab L4-1：指定生成第 k 類：找到有引導的條件擴散模型，自己寫 CFG 那一行（D4-1）
#
# **需求單 #D4-1**（虛構公司：曜嶼電子，行銷組）：給一個類別名稱（背包、咖啡杯、跑鞋、茶壺），就生成那一類的示意圖。
#
# 順序和 L11 一樣：**先找到現成的模型、跑起來、調旋鈕**，再打開它；最後在 L11 C5 的迴圈裡多寫**一行**：CFG。
#
# | 代號 | 做什麼 | 你要做的事 |
# |---|---|---|
# | S1 | 環境 | 跑 |
# | A1–A3 | Part A：問 AI 怎麼載入 `facebook/DiT-XL-2-256`；四個類別各生成 4 張；清單外的名稱會怎樣 | A1、A2 要自己寫（`TODO`） |
# | B1–B2 | Part B：調 guidance_scale（w）；調步數與排程器 | B1 要自己寫（`TODO`） |
# | C1–C2 | Part C：打開 pipeline（類別嵌入、「沒有類別」的編號）；**自己寫取樣迴圈裡的 CFG 那一行**，和 pipeline 對答案 | C2 要自己寫（`TODO`）：這就是學習評量（b） |
# | D1 | Part D：交給行銷組的圖、存檔 | 跑 |
#
# 寫 `TODO` 的格：把投影片上的提示框交給 AI agent（或照提示自己寫），寫完逐行讀懂。**C2 那一行要能不靠 AI 口頭說明**（學習評量口試）。
#
# > 執行階段請選 **T4 GPU**。權重約 3.3 GB，第一次下載約半分鐘。授權 CC BY-NC 4.0：本課非營利、課堂可用；**不能拿來商用**。

# %% S1
# 環境
%pip install -q diffusers
import torch, os, time, json, platform
import numpy as np
import matplotlib.pyplot as plt
import diffusers
print("torch", torch.__version__, "| diffusers", diffusers.__version__, "| python", platform.python_version())
device = "cuda" if torch.cuda.is_available() else "cpu"
dtype = torch.float16 if device == "cuda" else torch.float32     # 沒有 GPU 只能用 float32（很慢）
if device == "cuda":
    free, total = torch.cuda.mem_get_info()
    print("GPU:", torch.cuda.get_device_name(0), f"| 可用 VRAM {free/1e9:.1f} / {total/1e9:.1f} GB")
SEED = 0
MODEL_ID = "facebook/DiT-XL-2-256"             # 第 7 頁選好的權重
CLASSES = ["backpack", "coffee mug", "running shoe", "teapot"]   # 需求單的四個類別（ImageNet 的名稱）
N_PER_CLASS = 4      # 沒有 GPU：改成 1
STEPS = 50           # 預設步數；沒有 GPU：改成 10
RESULTS = {}

def sync():
    if device == "cuda": torch.cuda.synchronize()

def show_rows(rows, titles, fname, size=2.0):
    """rows: list of image lists (numpy, 0–1)"""
    n = max(len(r) for r in rows)
    fig, ax = plt.subplots(len(rows), n, figsize=(size * n, size * len(rows) + 0.3), squeeze=False)
    for i, (r, t) in enumerate(zip(rows, titles)):
        for j in range(n):
            ax[i, j].axis("off")
            if j < len(r): ax[i, j].imshow(r[j])
        ax[i, 0].set_title(t, loc="left", fontsize=10)
    plt.tight_layout(); plt.savefig(fname, dpi=100); plt.show()

# %% [markdown]
# ## A. 先用現成的：DiT-XL/2（A1–A3）
# 模型卡只有論文摘要。先問 AI（投影片第 8 頁的三個問題），再和 diffusers 文件 `DiTPipeline.__call__` 底下的 Example 對照。要知道的三件事：
# 1. 怎麼載入：`DiTPipeline.from_pretrained(...)`，GPU 上用 `torch_dtype=torch.float16`（省一半記憶體）
# 2. 類別怎麼給：ImageNet 的 1000 類，用 `pipe.get_label_ids([...])` 把**名稱清單**變成編號
# 3. 主要旋鈕：`guidance_scale`（預設 4）、`num_inference_steps`（預設 50）

# %% A1
# >>> TODO: 匯入：載入這個模型要用的 diffusers pipeline 類別（問 agent 是哪一個）
from diffusers import DiTPipeline
# <<< TODO
if device == "cuda": torch.cuda.reset_peak_memory_stats()
t0 = time.time()
# >>> TODO: pipe：用這個 pipeline 從 Hub 下載 MODEL_ID，精度用 dtype，再搬到 device
pipe = DiTPipeline.from_pretrained(MODEL_ID, torch_dtype=dtype).to(device)
# <<< TODO
RESULTS["load_seconds"] = round(time.time() - t0, 1)
RESULTS["params_transformer"] = sum(p.numel() for p in pipe.transformer.parameters())
RESULTS["params_vae"] = sum(p.numel() for p in pipe.vae.parameters())
print(f"下載＋載入 {RESULTS['load_seconds']} 秒")
print(f"去噪網路（transformer）參數 {RESULTS['params_transformer']:,}｜VAE 參數 {RESULTS['params_vae']:,}")
if device == "cuda":
    RESULTS["load_vram_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
    print(f"VRAM {RESULTS['load_vram_gb']} GB")

# %% A2
# >>> TODO: ids：先把 CLASSES 這些名稱換成模型認得的類別編號（問 agent 用 pipe 的哪一個方法）
ids = pipe.get_label_ids(CLASSES)            # 一定要給「清單」，不能給一個字串
# <<< TODO
print(dict(zip(CLASSES, ids)))
RESULTS["label_ids"] = dict(zip(CLASSES, ids))
labels = [i for i in ids for _ in range(N_PER_CLASS)]
pipe(class_labels=labels[:1], num_inference_steps=2, output_type="np")    # 暖機一次（第一次呼叫比較慢，不計時）
if device == "cuda": torch.cuda.reset_peak_memory_stats()
sync(); t0 = time.time()
# >>> TODO: imgs：再把 labels 交給 pipe 生成，步數 STEPS，用 SEED 固定圖片生成的隨機性，輸出成 numpy 陣列，存生成的圖片
imgs = pipe(class_labels=labels, num_inference_steps=STEPS, generator=torch.manual_seed(SEED), output_type="np").images
# <<< TODO
sync(); RESULTS["four_classes_seconds"] = round(time.time() - t0, 1)
if device == "cuda": RESULTS["four_classes_vram_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
print(f"{len(labels)} 張 × {STEPS} 步（w＝4）：{RESULTS['four_classes_seconds']} 秒")
show_rows([list(imgs[k * N_PER_CLASS:(k + 1) * N_PER_CLASS]) for k in range(len(CLASSES))], CLASSES, "four_classes.png")

# %% A3
# 清單外的名稱：模型只認得訓練過的 1000 類
try:
    pipe.get_label_ids(["our brand sneaker"])
except ValueError as e:
    print("ValueError:", str(e).splitlines()[0])       # 只印第一行：它只說「不存在」；正確的名稱要查 pipe.labels（下一行）
print("模型認得的名稱有", len(pipe.labels), "個（同一類常有好幾個名稱）；例如：",
      [k for k in pipe.labels if "shoe" in k or "mug" in k])

# %% [markdown]
# ## B. 調旋鈕（B1–B2）
# **guidance_scale（w）**：有多「聽話」。同一個種子（同一個起點雜訊），只改 w。先猜：w＝1 和 w＝8 差在哪？

# %% B1
W_LIST = [1, 2, 4, 8]
shoe = [ids[CLASSES.index("running shoe")]] * 4
rows = []
for w in W_LIST:
    sync(); t0 = time.time()
    # >>> TODO: out：用 pipe 生成 shoe，guidance_scale 設成 w、步數 STEPS；每一圈都用 SEED 固定圖片生成的隨機性；輸出成 numpy 陣列，存生成的圖片
    out = pipe(class_labels=shoe, guidance_scale=w, num_inference_steps=STEPS,
               generator=torch.manual_seed(SEED), output_type="np").images
    # <<< TODO
    sync(); RESULTS[f"w{w}_seconds"] = round(time.time() - t0, 1)
    rows.append(list(out))
    print(f"w＝{w}：4 張 {RESULTS[f'w{w}_seconds']} 秒")
show_rows(rows, [f"running shoe, w={w}" for w in W_LIST], "w_grid.png")

# %% [markdown]
# **步數與排程器（B2）**：L11 學過：網路不變，換排程器就能少走幾步。DiT 預設是 DDIM 50 步；換成 DPM-Solver 只走 25 步。

# %% B2
from diffusers import DPMSolverMultistepScheduler
ddim = pipe.scheduler                                          # 先存起來，C2 要用回預設的
pipe.scheduler = DPMSolverMultistepScheduler.from_config(ddim.config)
sync(); t0 = time.time()
fast = pipe(class_labels=labels, num_inference_steps=25, generator=torch.manual_seed(SEED), output_type="np").images
sync(); RESULTS["dpm25_seconds"] = round(time.time() - t0, 1)
pipe.scheduler = ddim
print(f"DPM-Solver 25 步：{len(labels)} 張 {RESULTS['dpm25_seconds']} 秒（DDIM {STEPS} 步：{RESULTS['four_classes_seconds']} 秒）")
show_rows([list(imgs[:N_PER_CLASS]), list(fast[:N_PER_CLASS])], [f"backpack, DDIM {STEPS} steps", "backpack, DPM-Solver 25 steps"], "steps.png")

# %% [markdown]
# ## C. 打開 pipeline（C1–C2）
# 和 L11 一樣有**去噪網路**（這裡叫 `transformer`）和**排程器**；多了一個 **VAE**（L07）：在壓過的小圖（32 × 32 × 4）上去噪，最後解碼成 256 × 256。
# 類別怎麼進去？**類別嵌入**：一張查表，每個類別一列向量。

# %% C1
print(pipe)
for name, m in pipe.transformer.named_modules():
    if isinstance(m, torch.nn.Embedding):
        print("類別嵌入：", name, tuple(m.weight.shape))
        RESULTS["class_table_rows"] = m.weight.shape[0]
NULL = 1000     # 1000 類用了 0～999；第 1001 列（編號 1000）＝「沒有類別」：訓練時偶爾把類別藏起來（label dropout）
cfg = pipe.transformer.config
print("transformer 輸入通道", cfg.in_channels, "｜輸出通道", cfg.out_channels, "（前 4 個是雜訊，後 4 個是變異數）｜小圖大小", cfg.sample_size)

# %% [markdown]
# **自己寫 CFG 那一行（C2）**：L11 C5 的迴圈，每一步多做一件事：
# 1. 同一張髒圖，網路猜**兩次**：有類別（ε_cond）、沒有類別（ε_uncond，編號 1000）
# 2. **CFG 那一行**：ε ＝ ε_uncond ＋ w·(ε_cond − ε_uncond)
# 3. 排程器用混好的 ε 走一步
#
# 同一個種子，結果要和 `pipe(...)` 一模一樣。

# %% C2
@torch.no_grad()
def my_sample(class_ids, w=4.0, steps=STEPS, seed=SEED):
    tr, sch, vae = pipe.transformer, pipe.scheduler, pipe.vae
    B = len(class_ids)
    y = torch.tensor(class_ids, device=device)
    y_null = torch.full((B,), NULL, device=device)                 # 1000＝「沒有類別」
    x = torch.randn(B, 4, 32, 32, generator=torch.manual_seed(seed), dtype=tr.dtype).to(device)   # 起點：純雜訊（壓過的小圖）
    sch.set_timesteps(steps)
    for t in sch.timesteps:
        out = tr(torch.cat([x, x]), timestep=t.expand(2 * B).to(device),
                 class_labels=torch.cat([y, y_null])).sample        # 一次猜兩個：前半有類別、後半沒有
        eps_c, eps_u = out[:, :4].chunk(2)                           # 前 4 個通道是雜訊
        # >>> TODO: eps：從沒條件的猜測 eps_u 出發，朝「知道類別多出來的方向」（eps_c 減 eps_u）走 w 倍
        eps = eps_u + w * (eps_c - eps_u)
        # <<< TODO
        x = sch.step(eps, t, x).prev_sample                          # 排程器走一步（和 L11 C5 一樣）
    img = vae.decode(x / vae.config.scaling_factor).sample          # 解碼回 256 × 256
    return (img / 2 + 0.5).clamp(0, 1).cpu().permute(0, 2, 3, 1).float().numpy()

check = ids[:2]
mine = my_sample(check, w=4)
ref = pipe(class_labels=check, guidance_scale=4, num_inference_steps=STEPS, generator=torch.manual_seed(SEED), output_type="np").images
RESULTS["my_cfg_max_abs_diff"] = float(np.abs(mine - ref).max())
print(f"自己的 CFG 迴圈 vs pipe(...)：最大差異 {RESULTS['my_cfg_max_abs_diff']}")
show_rows([list(mine), list(ref)], ["my loop (my CFG line)", "pipe(...)"], "my_cfg_vs_pipe.png", size=2.4)

# %% [markdown]
# ## D. 交給行銷組（D1）
# 選一個 w（看 B1 的網格），每個類別生成 4 張，存成一張圖，寫下理由。

# %% D1
W_SHIP = 4      # 改成你建議的 w
ship = my_sample(labels, w=W_SHIP)
show_rows([list(ship[k * N_PER_CLASS:(k + 1) * N_PER_CLASS]) for k in range(len(CLASSES))],
          [f"{c}, w={W_SHIP}" for c in CLASSES], "ship.png")
if device == "cuda": RESULTS["gpu"] = torch.cuda.get_device_name(0)
RESULTS.update(torch=torch.__version__, diffusers=diffusers.__version__, python=platform.python_version(), seed=SEED, w_ship=W_SHIP)
json.dump(RESULTS, open("results.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(RESULTS, ensure_ascii=False))
