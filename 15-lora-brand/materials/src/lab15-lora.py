# Source of lab15-lora(.ipynb / -solution.ipynb). Build: python -X utf8 scripts/py2nb.py <this file>
# 跟著投影片做：每一格都有 id（S1、A1…D3），投影片上的「▶ 筆記本 XX」指的就是這一格。

# %% [markdown]
# # Lab L4-3：生成的圖必須是「我們的」產品——IP-Adapter vs DreamBooth-LoRA（D4-3）
#
# **需求單 #L15**（虛構公司：曜嶼電子，品牌部）：生成的圖必須是我們的產品。提示詞描述不出產品外觀，每次都不一樣。
#
# 順序：**便宜的先試，夠了就停**（槓桿階梯）。提示詞 → 參考照（IP-Adapter，不訓練）→ 微調（DreamBooth-LoRA，用官方訓練腳本）。
#
# | 代號 | 做什麼 | 你要做的事 |
# |---|---|---|
# | S1 | 環境、6 張產品照 | 跑 |
# | A1–A3 | Part A：只用提示詞；IP-Adapter 給一張參考照；scale 0.3／0.6／0.9 | A2 要自己寫（`TODO`） |
# | B1–B2 | Part B：下載官方訓練腳本、把配方卡寫成訓練參數；用官方腳本訓練 LoRA | B1 要自己寫（`TODO`） |
# | C1 | Part C：同一個 seed，LoRA 開／關 | 跑 |
# | D1–D3 | Part D：像不像產品 × 聽不聽提示詞；有沒有背下訓練照；交付並重新載入 | 跑 |
#
# 寫 `TODO` 的格：把投影片上的提示框交給 AI agent（或照提示自己寫），寫完逐行讀懂。
#
# > 執行階段請選 **T4 GPU**。**照片授權**：Google DreamBooth 資料集的 `backpack`（Unsplash 授權，攝影 @laurachouette；`references_and_licenses.txt`）。
# > 換成你自己的產品照：把 6～10 張照片放進 `my_photos/`，把 S1 的 `RAW_DIR` 改成 `"my_photos"`。**只用你有權使用的照片。**

# %% S1
# 環境
# 固定為講師在 Colab T4 實跑通過的版本；訓練腳本要和 diffusers 同一個版本。
%pip install -q diffusers==0.43.0 transformers==5.24.1 peft==0.21.2 accelerate
%pip uninstall -y -q torchao   # Colab 預裝的 torchao 太舊，peft 會拒絕（ImportError）；本實驗用不到
# 若看到 import 錯誤：執行階段 → 重新啟動工作階段，再從 S1 重跑。
import torch, time, platform, gc, os, glob, random, subprocess, urllib.request
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
import diffusers, transformers, peft
from matplotlib import font_manager
# Colab 預設沒有中文字型：安裝 Noto CJK，否則圖上的中文會變成方框
NOTO = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
if not glob.glob(NOTO) and platform.system() == "Linux":
    subprocess.run("apt-get -qq install -y fonts-noto-cjk > /dev/null", shell=True)
for f in glob.glob(NOTO):
    font_manager.fontManager.addfont(f)
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
print("torch", torch.__version__, "| diffusers", diffusers.__version__, "| transformers", transformers.__version__,
      "| peft", peft.__version__, "| python", platform.python_version())
device = "cuda" if torch.cuda.is_available() else "cpu"
dtype = torch.float16 if device == "cuda" else torch.float32
if device == "cuda":
    free, total = torch.cuda.mem_get_info()
    print("GPU:", torch.cuda.get_device_name(0), f"| 可用 VRAM {free/1e9:.1f} / {total/1e9:.1f} GB")
SEED = 0       # 生成用的 seed：想和隔壁同學比較時，改成你的座號
STEPS = 25     # 每張圖的步數（DPM-Solver）
MODEL = "stable-diffusion-v1-5/stable-diffusion-v1-5"
LORA_DIR = "lora_sks_backpack"        # 訓練好的 LoRA 存在這裡
SCENES = {
    "公園長椅": "on a wooden bench in a park",
    "雪山": "on a snowy mountain",
    "辦公室": "in a modern office, next to a laptop"}

# 產品照：下載 6 張，裁成正方形 512 × 512，存到 PHOTO_DIR（訓練腳本讀這個資料夾）
RAW_DIR = "data/download/backpack"
PHOTO_DIR = "data/backpack512"
if not os.path.isdir(RAW_DIR):
    os.makedirs(RAW_DIR)
    for i in range(6):
        url = f"https://raw.githubusercontent.com/google/dreambooth/main/dataset/backpack/{i:02d}.jpg"
        urllib.request.urlretrieve(url, f"{RAW_DIR}/{i:02d}.jpg")

def center_square(im, size=512):
    w, h = im.size; s = min(w, h)
    return im.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)).resize((size, size), Image.BICUBIC)

os.makedirs(PHOTO_DIR, exist_ok=True)
photos = [center_square(Image.open(p).convert("RGB")) for p in sorted(glob.glob(f"{RAW_DIR}/*.*"))]
for i, im in enumerate(photos):
    im.save(f"{PHOTO_DIR}/{i:02d}.png")

def show_row(imgs, titles, size=2.8, path=None):
    fig, axes = plt.subplots(1, len(imgs), figsize=(size * len(imgs), size + 0.5))
    for ax, im, t in zip(np.atleast_1d(axes), imgs, titles):
        ax.imshow(im); ax.set_title(t, fontsize=9); ax.axis("off")
    plt.tight_layout()
    if path: plt.savefig(path, dpi=100)
    plt.show()

def show_grid(rows, row_titles, col_titles, size=2.6, path=None):
    fig, axes = plt.subplots(len(rows), len(rows[0]), figsize=(size * len(rows[0]), size * len(rows) + 0.3))
    for i, row in enumerate(rows):
        for j, im in enumerate(row):
            ax = axes[i, j]; ax.imshow(im); ax.set_xticks([]); ax.set_yticks([])
            if i == 0: ax.set_title(col_titles[j], fontsize=10)
            if j == 0: ax.set_ylabel(row_titles[i], fontsize=10)
    plt.tight_layout()
    if path: plt.savefig(path, dpi=100)
    plt.show()

print(len(photos), "張產品照，每張", photos[0].size, "→", PHOTO_DIR)
show_row(photos, [f"訓練照 {i}" for i in range(len(photos))], size=2.2, path="train_photos.png")

# %% [markdown]
# ## A. 便宜的先試（A1–A3）
# 第一階：只用提示詞。第二階：給一張參考照（IP-Adapter，不用訓練）。

# %% A1
# 第一階：盡力描述我們的背包，生成 4 張（seed 0–3）。和 S1 的產品照比：顏色、前口袋、小徽章、背帶一樣嗎？
from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler
if device == "cuda": torch.cuda.reset_peak_memory_stats()
pipe = StableDiffusionPipeline.from_pretrained(MODEL, torch_dtype=dtype).to(device)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
pipe.set_progress_bar_config(disable=True)

def gen(prompt, seed=SEED, **kw):
    """生成一張圖：步數 STEPS、w＝7.5、用 seed 固定隨機性；其他參數（例如參考照）從 kw 傳進去"""
    return pipe(prompt, num_inference_steps=STEPS, guidance_scale=7.5,
                generator=torch.Generator(device).manual_seed(seed), **kw).images[0]

DESC_BASE = "a photo of a pinkish-red backpack with small round patches on the front pocket"
DESC = DESC_BASE + ", " + SCENES["公園長椅"]
t0 = time.time()
base = [gen(DESC, s) for s in range(4)]
print(f"4 張 {time.time()-t0:.1f}s | VRAM 峰值 {torch.cuda.max_memory_allocated()/1e9:.2f} GB" if device == "cuda" else "")
show_row(base, [f"只用提示詞 seed {s}" for s in range(4)], path="prompt_only.png")

# %% A2
# 第二階：IP-Adapter。給一張參考照，不用訓練（投影片第 8 頁問 AI 的三題）
REF = photos[0]                           # 參考照：第 1 張產品照
SCENE = "a backpack " + SCENES["雪山"]     # 新場景：雪山
# >>> TODO: 載入 IP-Adapter（h94/IP-Adapter，子資料夾 models，權重檔 ip-adapter_sd15.bin），參考照的份量設成 0.6
pipe.load_ip_adapter("h94/IP-Adapter", subfolder="models", weight_name="ip-adapter_sd15.bin")
pipe.set_ip_adapter_scale(0.6)
# <<< TODO
# >>> TODO: img_ip：用 gen 把 SCENE 和參考照 REF 一起交給 pipe 生成
img_ip = gen(SCENE, ip_adapter_image=REF)
# <<< TODO
show_row([REF, img_ip], ["參考照", "IP-Adapter scale 0.6：雪山"], size=3.2)

# %% A3
# 先猜再跑：scale 0.3／0.6／0.9 × 三個場景。哪一列最像我們的背包？哪一列最聽提示詞（場景換過去）？
ipa = {}
t0 = time.time()
for sc in [0.3, 0.6, 0.9]:
    pipe.set_ip_adapter_scale(sc)
    ipa[sc] = [gen("a backpack " + s, ip_adapter_image=REF) for s in SCENES.values()]
print(f"9 張 {time.time()-t0:.0f}s | VRAM 峰值 {torch.cuda.max_memory_allocated()/1e9:.2f} GB" if device == "cuda" else "")
show_grid([[REF] * 1 + ipa[sc] for sc in ipa], [f"scale {sc}" for sc in ipa], ["參考照"] + list(SCENES), path="ip_adapter_grid.png")
pipe.unload_ip_adapter()   # 卸下 IP-Adapter：pipe 回到原本的 SD1.5

# %% [markdown]
# ## B. 微調：DreamBooth-LoRA，用官方訓練腳本（B1–B2）
# 照投影片第 17–18 頁：把 README 的 LoRA 那一節貼給 AI，請它翻譯、照我們的資料調參數，再把回答填成參數表（**配方卡**）；B1 下載腳本、把這張表寫成參數；B2 訓練。
# 腳本是 diffusers 官方的 `examples/dreambooth/train_dreambooth_lora.py`，說明在同一個資料夾的 README：
# https://github.com/huggingface/diffusers/tree/v0.43.0/examples/dreambooth
# README 的 LoRA 範例有 `--push_to_hub`（上傳到 Hub）和 `--report_to="wandb"`（要登入）：**我們都不用**。

# %% B1
# 官方訓練腳本：從和已安裝 diffusers「同一個版本」的 tag 下載（main 上的版本要求更新的 diffusers）
SCRIPT_URL = f"https://raw.githubusercontent.com/huggingface/diffusers/v{diffusers.__version__}/examples/dreambooth/train_dreambooth_lora.py"
urllib.request.urlretrieve(SCRIPT_URL, "train_dreambooth_lora.py")
print("訓練腳本：", SCRIPT_URL)

# 配方卡 → 訓練參數（一個參數一個字串）
# >>> TODO: ARGS：照 README 的 LoRA 範例，把配方卡寫成訓練參數的清單
ARGS = [
    f"--pretrained_model_name_or_path={MODEL}",   # 基礎模型：SD1.5
    f"--instance_data_dir={PHOTO_DIR}",           # 資料：6 張產品照
    f"--output_dir={LORA_DIR}",                   # 存檔：LoRA 存在這裡
    '--instance_prompt="a photo of sks backpack"',  # 資料：識別字 sks ＋ 類別詞 backpack
    "--resolution=512",                           # 設定：512 × 512
    "--train_batch_size=1",                       # 設定：一次一張
    "--gradient_checkpointing",                   # 設定（T4）：梯度檢查點，用時間換記憶體
    "--mixed_precision=fp16",                     # 設定（T4）：fp16 混合精度
    "--learning_rate=1e-4",                       # 設定：學習率
    "--lr_scheduler=constant",                    # 設定：學習率固定
    "--lr_warmup_steps=0",                        # 設定：不暖身（預設 500 步，比我們訓練的步數還多）
    "--max_train_steps=400",                      # 設定：訓練 400 步
    "--rank=4",                                   # 訓練哪裡：LoRA，r＝4
    "--seed=0",                                   # 固定隨機性
]
# <<< TODO
CMD = " ".join(ARGS)
print("accelerate launch train_dreambooth_lora.py \\\n  " + " \\\n  ".join(ARGS))

# %% B2
# 訓練：pipe 先搬到 CPU，把 GPU 讓給訓練腳本；另開一個執行緒每秒讀一次 nvidia-smi，記下 GPU 用量最高多少
import threading
from safetensors.torch import load_file
pipe.to("cpu"); gc.collect(); torch.cuda.empty_cache()
peak, running = [0], [True]
def watch_gpu():
    while running[0]:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True).stdout.split()
        if out: peak[0] = max(peak[0], int(out[0]))
        time.sleep(1)
threading.Thread(target=watch_gpu, daemon=True).start()
t0 = time.time()
!accelerate launch train_dreambooth_lora.py {CMD}
running[0] = False
print(f"訓練（含載入模型）{time.time()-t0:.0f}s | nvidia-smi 看到的 GPU 用量最高 {peak[0]/1024:.2f} GB")
lora_file = f"{LORA_DIR}/pytorch_lora_weights.safetensors"
sd = load_file(lora_file)
print(f"LoRA 檔：{len(sd)} 個矩陣（A、B 各一半）、{sum(v.numel() for v in sd.values()):,} 個參數、{os.path.getsize(lora_file)/1e6:.1f} MB")

# %% [markdown]
# ## C. 前後對照（C1）
# 同一個 seed、同一句提示詞，只差 LoRA 開或關：差別就是 LoRA 學到的東西。
# 稽核：載入 LoRA 前先畫一張；之後把 LoRA 關掉再畫一次，兩張應該一模一樣（原本的 SD1.5 沒被改）。

# %% C1
pipe.to(device)
orig = gen("a photo of sks backpack " + SCENES["公園長椅"])      # 載入 LoRA 前：原本的 SD1.5
pipe.load_lora_weights(LORA_DIR)                               # 載入：diffusers 自動把 A、B 掛到對的層旁邊
rows = []
for s in SCENES.values():
    p = "a photo of sks backpack " + s
    pipe.disable_lora(); before = gen(p)
    pipe.enable_lora();  after = gen(p)
    rows.append((before, after))
pipe.disable_lora(); same = gen("a photo of sks backpack " + SCENES["公園長椅"]); pipe.enable_lora()
diff = np.abs(np.asarray(same).astype(int) - np.asarray(orig).astype(int)).max()
print(f"稽核：LoRA 關掉後 vs 載入 LoRA 前，最大像素差 {diff}（0＝原本的 SD1.5 沒被改）")
show_grid([[b for b, _ in rows], [a for _, a in rows]], ["LoRA 關", "LoRA 開"], list(SCENES), size=3.0, path="lora_before_after.png")

# %% [markdown]
# ## D. 量測與交付（D1–D3）
# 兩個問題要一起看：**像不像我們的產品**（和 6 張訓練照比 CLIP 影像相似度，取最像的那張）、
# **聽不聽提示詞**（CLIP 分數：圖和「a photo of a backpack ＋ 場景」的相似度 × 100，L14 學過）。

# %% D1
from transformers import CLIPModel, CLIPProcessor
clip = CLIPModel.from_pretrained("openai/clip-vit-base-patch32").to(device).eval()
proc = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

@torch.no_grad()
def img_emb(ims):
    px = proc(images=ims, return_tensors="pt").pixel_values.to(device)
    e = clip.visual_projection(clip.vision_model(pixel_values=px).pooler_output)   # 影像 → 512 維
    return e / e.norm(dim=-1, keepdim=True)

@torch.no_grad()
def txt_emb(texts):
    tok = proc(text=texts, return_tensors="pt", padding=True).to(device)
    e = clip.text_projection(clip.text_model(**tok).pooler_output)                 # 文字 → 512 維
    return e / e.norm(dim=-1, keepdim=True)

pipe.disable_lora()
prompt_only = [gen(DESC_BASE + ", " + s) for s in SCENES.values()]   # 第一階：只用提示詞，三個場景
pipe.enable_lora()
methods = {"只用提示詞": prompt_only, "IP-Adapter 0.3": ipa[0.3], "IP-Adapter 0.6": ipa[0.6],
           "IP-Adapter 0.9": ipa[0.9], "LoRA": [a for _, a in rows]}
E_train = img_emb(photos)
T = txt_emb([f"a photo of a backpack {s}" for s in SCENES.values()])
tt = E_train @ E_train.T; tt.fill_diagonal_(-1)
ref_line = tt.max(dim=1).values.mean().item()     # 參考線：每張訓練照和「其他張裡最像的」比，再平均
fig, ax = plt.subplots(figsize=(6.4, 4.4))
for (name, ims), c in zip(methods.items(), ["#888888", "#9ecae1", "#4292c6", "#08519c", "#e6550d"]):
    E = img_emb(ims)
    like = (E @ E_train.T).max(dim=1).values.cpu().numpy()
    score = (100 * (E * T).sum(dim=-1)).cpu().numpy()
    print(f"{name:14s}：像不像產品 {like.mean():.3f}（每張 {', '.join(f'{v:.2f}' for v in like)}）"
          f"｜聽不聽提示詞 {score.mean():.1f}（每張 {', '.join(f'{v:.1f}' for v in score)}）")
    ax.scatter(like, score, color=c, alpha=0.35, s=25)
    ax.scatter(like.mean(), score.mean(), color=c, s=120, edgecolor="black", label=name)
ax.axvline(ref_line, color="gray", ls="--", lw=1)
ax.text(ref_line, ax.get_ylim()[0], " 參考線（訓練照彼此）", color="gray", fontsize=8, va="bottom")
ax.set_xlabel("像不像我們的產品（和最像的訓練照，CLIP 影像相似度）")
ax.set_ylabel("聽不聽提示詞（CLIP 分數）")
ax.legend(fontsize=8, loc="best"); plt.tight_layout(); plt.savefig("measure_2d.png", dpi=110); plt.show()
print(f"參考線：訓練照和其他訓練照中最像的那張，平均相似度 {ref_line:.3f}")

# %% D2
# 有沒有背下來？每張 LoRA 生成圖，和它最像的那張訓練照並排
lora_imgs = [a for _, a in rows]
S = img_emb(lora_imgs) @ E_train.T
best = S.argmax(dim=1).tolist()
show_grid([lora_imgs, [photos[k] for k in best]], ["LoRA 生成", "最像的訓練照"],
          [f"{n}：{S[i, best[i]].item():.3f}" for i, n in enumerate(SCENES)], size=3.0, path="nearest_train.png")
print(f"參考線 {ref_line:.3f}：生成圖比參考線還像某一張訓練照（姿勢、背景都一樣），就要懷疑背下來了")

# %% D3
# 交付：LoRA 檔＋使用說明；再用一個「新建的」pipeline 載入，確認別人拿到也能用
note = f"""# LoRA：sks backpack（品牌部）

- 基礎模型：{MODEL}（授權 CreativeML OpenRAIL-M；商用前問法務）
- 用法：pipe.load_lora_weights("{LORA_DIR}")；提示詞寫「a photo of sks backpack, 場景……」
- 訓練（配方卡）：6 張自有產品照；LoRA r＝4；loss 是預測雜訊的 MSE；512px、lr 1e-4、400 步、fp16、梯度檢查點
- 驗收：像不像產品 × 聽不聽提示詞（D1）；和最像訓練照的相似度不超過參考線 {ref_line:.3f}（D2）
- 限制：只能加在 SD1.5 上；訓練照沒有的角度、細節不保證
"""
with open(f"{LORA_DIR}/README.md", "w", encoding="utf-8") as fh:
    fh.write(note)
del pipe; gc.collect(); torch.cuda.empty_cache()
fresh = StableDiffusionPipeline.from_pretrained(MODEL, torch_dtype=dtype).to(device)    # 模擬品牌部：從頭建一個 pipeline
fresh.scheduler = DPMSolverMultistepScheduler.from_config(fresh.scheduler.config)
fresh.set_progress_bar_config(disable=True)
fresh.load_lora_weights(LORA_DIR)
img = fresh("a photo of sks backpack on a sandy beach", num_inference_steps=STEPS, guidance_scale=7.5,
            generator=torch.Generator(device).manual_seed(SEED)).images[0]
for fn in sorted(os.listdir(LORA_DIR)):
    if os.path.isfile(f"{LORA_DIR}/{fn}"):
        print(f"{LORA_DIR}/{fn}  {os.path.getsize(f'{LORA_DIR}/{fn}')/1e6:.2f} MB")
show_row([img], ["新的 pipeline ＋ LoRA：海灘"], size=3.6, path="ship_reload.png")

# %% [markdown]
# ## 延伸（選做）
# 1. B1 把 `--max_train_steps` 改成 1200，重跑 B1、B2、C1、D1、D2：場景還換得過去嗎？「和最像的訓練照」怎麼變？（過度擬合）
# 2. 把 `--rank` 改成 16：LoRA 檔案多大？效果有差嗎？
# 3. 換成你自己的產品照（6～10 張、不同角度、不同背景）。
# 4. 真正的「乾淨 session」：執行階段 → 中斷並刪除執行階段之前，先把 `lora_sks_backpack/` 下載或存到雲端硬碟；重新連線後只跑 S1，再像 D3 那樣載入。
#
# ## 附錄（選讀）：腳本裡面的迴圈，自己寫是這樣
# 舊版筆記本的手寫版本（約 25 行，只看不跑）。和 L11 的訓練一樣：加雜訊 → U-Net 預測雜訊 → MSE。三個差別：
# 在 VAE 的潛在上（不是像素）、條件是「a photo of sks backpack」這句話、只有 LoRA 的 A、B 有梯度。
#
# ```python
# with torch.no_grad():                                   # 照片先編碼成潛在（VAE 只跑一次）
#     latents = pipe.vae.encode(px).latent_dist.sample() * pipe.vae.config.scaling_factor
#     text_emb = pipe.text_encoder(pipe.tokenizer("a photo of sks backpack", ...).input_ids)[0]
# unet.add_adapter(LoraConfig(r=4, lora_alpha=4, target_modules=["to_q", "to_k", "to_v", "to_out.0"]))
# opt = torch.optim.AdamW([p for p in unet.parameters() if p.requires_grad], lr=1e-4)   # 只有 A、B
# for step in range(400):
#     x0 = latents[torch.randint(0, len(latents), (1,))]          # 隨機挑一張照片的潛在
#     noise = torch.randn_like(x0)                                # 題目：雜訊
#     t = torch.randint(0, 1000, (1,), device=device)             # 隨機挑一個時間步
#     xt = noise_sched.add_noise(x0, noise, t)                    # 加雜訊
#     pred = unet(xt, t, encoder_hidden_states=text_emb).sample   # U-Net（＋LoRA）預測雜訊
#     loss = F.mse_loss(pred.float(), noise.float())              # 和 L11 一樣的 MSE
#     opt.zero_grad(); loss.backward(); opt.step()
# ```
