# Source of lab14-sd-studio(.ipynb / -solution.ipynb). Build: python -X utf8 scripts/py2nb.py <this file>
# 跟著投影片做：每一格都有 id（S1、A1…D3），投影片上的「▶ 筆記本 XX」指的就是這一格。

# %% [markdown]
# # Lab L4-2：產品情境照工作室——Stable Diffusion 1.5 ＋ CLIP（D4-2）
#
# **需求單 #D4-2**（虛構公司：曜嶼電子，行銷部）：依企劃文字生成產品情境照，並替現有產品照換背景。
#
# 順序和 L13 一樣：**先找到現成的模型、跑起來、調旋鈕**，再打開它；最後換背景、量測、交給行銷部。
#
# | 代號 | 做什麼 | 你要做的事 |
# |---|---|---|
# | S1 | 環境 | 跑 |
# | A1–A3 | Part A：問 AI 怎麼載入 SD1.5；企劃文字 → 第一張情境照；中文企劃直接丟進去會怎樣 | A1、A2 要自己寫（`TODO`） |
# | B1–B3 | Part B：步數 × w 網格；負面提示詞；img2img 的 strength | B2 要自己寫（`TODO`） |
# | C1–C5 | Part C：打開 pipeline（四個零件、shape）；**自己寫 CLIP 的餘弦相似度**；做遮罩、inpainting 換背景 | C2、C4 要自己寫（`TODO`） |
# | D1–D3 | Part D：CLIP 分數 vs w；偏差稽核；Gradio 工作室 | 跑 |
#
# 寫 `TODO` 的格：把投影片上的提示框交給 AI agent（或照提示自己寫），寫完逐行讀懂。
#
# > 執行階段請選 **T4 GPU**。要下載 SD1.5 與 SD1.5 inpainting 兩個模型（下載量與時間見投影片）。授權 CreativeML OpenRAIL-M：可以商用，但有禁止的用途（投影片「風險」頁）。

# %% S1
# 環境
# 固定為講師在 Colab T4 實跑通過的版本（Colab 預設的舊版 diffusers 會 import 失敗）。
%pip install -q diffusers==0.43.0 transformers==5.24.1 accelerate gradio
# 若看到 import 錯誤：執行階段 → 重新啟動工作階段，再從 S1 重跑。
import torch, time, platform, gc, glob, subprocess
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
import diffusers, transformers
from matplotlib import font_manager
# Colab 預設沒有中文字型：安裝 Noto CJK，否則圖上的中文會變成方框
NOTO = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
if not glob.glob(NOTO) and platform.system() == "Linux":
    subprocess.run("apt-get -qq install -y fonts-noto-cjk > /dev/null", shell=True)
for f in glob.glob(NOTO):
    font_manager.fontManager.addfont(f)
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
print("torch", torch.__version__, "| diffusers", diffusers.__version__, "| transformers", transformers.__version__, "| python", platform.python_version())
device = "cuda" if torch.cuda.is_available() else "cpu"
dtype = torch.float16 if device == "cuda" else torch.float32     # 沒有 GPU 只能用 float32（很慢）
if device == "cuda":
    free, total = torch.cuda.mem_get_info()
    print("GPU:", torch.cuda.get_device_name(0), f"| 可用 VRAM {free/1e9:.1f} / {total/1e9:.1f} GB")
SEED = 0      # 想和隔壁同學比較時，改成你的座號
STEPS = 25    # 每張圖的步數（DPM-Solver，A1 會換上）
MODEL_ID = "stable-diffusion-v1-5/stable-diffusion-v1-5"            # 第 7 頁選好的模型
INPAINT_ID = "stable-diffusion-v1-5/stable-diffusion-inpainting"    # 同一家的換背景版本（C5）
BRIEF = "夏季新品：白色無線耳機，放在木頭書桌上，旁邊有咖啡和筆電，早晨窗光，溫暖、乾淨"
PROMPT = "product photo of white wireless earbuds with charging case on a wooden desk, coffee cup and laptop in background, soft morning window light, warm, clean, high detail"

def vram():
    return f"{torch.cuda.max_memory_allocated()/1e9:.2f} GB" if device == "cuda" else "（CPU）"

def show_row(imgs, titles, size=3.2, path=None):
    fig, axes = plt.subplots(1, len(imgs), figsize=(size * len(imgs), size + 0.4))
    for ax, im, t in zip(np.atleast_1d(axes), imgs, titles):
        ax.imshow(im); ax.set_title(t, fontsize=10); ax.axis("off")
    plt.tight_layout()
    if path: plt.savefig(path, dpi=110)
    plt.show()

# %% [markdown]
# ## A. 先用現成的：Stable Diffusion 1.5（A1–A3）
# 先問 AI（投影片第 8 頁的三個問題），再和 diffusers 文件的 Example 對照。要知道的三件事：
# 1. 用哪一個 pipeline、怎麼載入；GPU 上用 float16（省一半記憶體）
# 2. 怎麼把一段文字（提示詞）交給它生成
# 3. 怎麼固定隨機性，讓同一個設定每次都出同一張

# %% A1
from diffusers import DPMSolverMultistepScheduler
# >>> TODO: 匯入：載入文字生圖要用的 diffusers pipeline 類別（問 agent 是哪一個）
from diffusers import StableDiffusionPipeline
# <<< TODO
if device == "cuda": torch.cuda.reset_peak_memory_stats()
t0 = time.time()
# >>> TODO: pipe：用這個 pipeline 從 Hugging Face 下載 MODEL_ID，精度用 dtype，再搬到 device
pipe = StableDiffusionPipeline.from_pretrained(MODEL_ID, torch_dtype=dtype).to(device)
# <<< TODO
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)   # L13 B2 用過：25 步就夠清楚
pipe.set_progress_bar_config(disable=True)
print(f"下載＋載入 {time.time()-t0:.0f} 秒 | VRAM {vram()}")

# %% A2
if device == "cuda": torch.cuda.reset_peak_memory_stats()
t0 = time.time()
# >>> TODO: img：把 PROMPT 交給 pipe 生成，步數 STEPS，用 SEED 固定圖片生成的隨機性，存生成的第一張圖
img = pipe(prompt=PROMPT, num_inference_steps=STEPS, generator=torch.Generator(device).manual_seed(SEED)).images[0]
# <<< TODO
print(f"512 × 512，{STEPS} 步，{time.time()-t0:.1f} 秒 | VRAM 峰值 {vram()}")
img.save("brief_photo.png")
show_row([img], [f"seed {SEED}，{STEPS} 步，w＝7.5（預設）"], size=4.5)

# %% A3
# 先猜（投影片第 10 頁）：企劃文字直接用中文丟進去，會怎樣？同一個種子，只換提示詞。
zh = pipe(prompt=BRIEF, num_inference_steps=STEPS, generator=torch.Generator(device).manual_seed(SEED)).images[0]
n_zh, n_en = len(pipe.tokenizer(BRIEF).input_ids), len(pipe.tokenizer(PROMPT).input_ids)
print(f"中文企劃切成 {n_zh} 個 token，英文提示詞 {n_en} 個（最多 {pipe.tokenizer.model_max_length} 個，超過的會被截掉）")
show_row([zh, img], ["中文企劃（BRIEF）", "英文提示詞（PROMPT）"], path="zh_vs_en.png")

# %% [markdown]
# ## B. 調旋鈕（B1–B3）
# `guidance_scale` 就是 L13 的 **w**：ε ＝ ε_uncond ＋ w ·（ε_cond − ε_uncond）。這次的條件是一段文字，ε_uncond 用的是「空字串」。
# 同一個種子，一次只改一個參數。

# %% B1
steps_list, w_list = [10, 25, 50], [1, 4, 7.5, 12]
grid, times = {}, {}
for st in steps_list:
    for w in w_list:
        t0 = time.time()
        grid[(st, w)] = pipe(PROMPT, num_inference_steps=st, guidance_scale=w, generator=torch.Generator(device).manual_seed(SEED)).images[0]
        times[(st, w)] = time.time() - t0
fig, axes = plt.subplots(len(steps_list), len(w_list), figsize=(3 * len(w_list), 3.1 * len(steps_list)))
for i, st in enumerate(steps_list):
    for j, w in enumerate(w_list):
        axes[i, j].imshow(grid[(st, w)]); axes[i, j].axis("off")
        axes[i, j].set_title(f"{st} 步，w＝{w}（{times[(st, w)]:.1f}s）", fontsize=9)
plt.tight_layout(); plt.savefig("param_grid.png", dpi=100); plt.show()

# %% [markdown]
# **負面提示詞（B2）**：叫模型「不要畫」什麼。同一個提示詞、同一個種子，只多一個負面提示詞。

# %% B2
NEG = "people, hands, text, watermark, blurry"
no_neg = pipe(PROMPT, num_inference_steps=STEPS, generator=torch.Generator(device).manual_seed(SEED + 1)).images[0]
# >>> TODO: with_neg：同一個 PROMPT、步數 STEPS、種子 SEED + 1，再加上負面提示詞 NEG，存生成的第一張圖
with_neg = pipe(PROMPT, negative_prompt=NEG, num_inference_steps=STEPS, generator=torch.Generator(device).manual_seed(SEED + 1)).images[0]
# <<< TODO
show_row([no_neg, with_neg], [f"沒有負面提示詞（seed {SEED+1}）", "負面提示詞：" + NEG], path="negative_prompt.png")
# 伏筆（第 21 頁）：w＝1 時，有沒有負面提示詞，圖一樣嗎？
a = pipe(PROMPT, guidance_scale=1, num_inference_steps=STEPS, generator=torch.Generator(device).manual_seed(SEED + 1)).images[0]
b = pipe(PROMPT, negative_prompt=NEG, guidance_scale=1, num_inference_steps=STEPS, generator=torch.Generator(device).manual_seed(SEED + 1)).images[0]
d = int(np.abs(np.asarray(a).astype(int) - np.asarray(b).astype(int)).max())   # 兩張圖逐像素比，最大差多少（0＝完全一樣）
show_row([a, b], ["w＝1，沒有負面提示詞", f"w＝1，加了負面提示詞（最大差異 {d}）"], path="negative_w1.png")

# %% [markdown]
# **img2img（B3）**：從一張照片出發。`strength` ＝ 加多少雜訊：0.3 → 只加一點，大致保留原圖；0.9 → 幾乎變回純雜訊。
# 這就是 L12「部分加噪再去噪」的同一個想法。實際跑的步數 ≈ strength × 步數。

# %% B3
from diffusers import StableDiffusionImg2ImgPipeline
i2i = StableDiffusionImg2ImgPipeline(**pipe.components)   # 共用同一組權重，不多佔 VRAM
WINTER = "product photo of white wireless earbuds with charging case on a wooden desk, snowy winter window, cozy christmas lights, warm"
strengths = [0.3, 0.5, 0.7, 0.9]
outs = [i2i(WINTER, image=img, strength=s, num_inference_steps=STEPS, generator=torch.Generator(device).manual_seed(SEED)).images[0] for s in strengths]
print("實際走的步數：", [int(s * STEPS) for s in strengths])
show_row([img] + outs, ["原圖"] + [f"strength {s}" for s in strengths], size=2.8, path="img2img_strength.png")

# %% [markdown]
# ## C. 打開 pipeline（C1–C5）
# 四個零件：VAE（L07）、U-Net（L08、L11）、文字編碼器（今天新的：CLIP）、排程器（L11、L13）。

# %% C1
print(pipe.components.keys())
print("四個零件：", type(pipe.vae).__name__, "|", type(pipe.unet).__name__, "|", type(pipe.text_encoder).__name__, "|", type(pipe.scheduler).__name__)
print(f"U-Net 參數 {sum(p.numel() for p in pipe.unet.parameters())/1e6:.0f}M | 輸入通道 {pipe.unet.config.in_channels} | 潛在大小 {pipe.unet.config.sample_size} × {pipe.unet.config.sample_size}")
tok = pipe.tokenizer("a photo", padding="max_length", max_length=pipe.tokenizer.model_max_length, return_tensors="pt").input_ids
with torch.no_grad():
    print("提示詞 → 文字編碼器 →", tuple(pipe.text_encoder(tok.to(device))[0].shape), "（每個 token 一個向量）")

# %% [markdown]
# **CLIP（C2）**：兩個編碼器，圖 → 512 個數字、文字 → 512 個數字，放進同一個空間。
# **餘弦相似度**：兩個向量都先除以自己的長度（變成長度 1），再做內積。1＝方向一樣，0＝無關。

# %% C2
from transformers import CLIPModel, CLIPProcessor
clip = CLIPModel.from_pretrained("openai/clip-vit-base-patch32").to(device).eval()
proc = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

@torch.no_grad()
def clip_sim(images, texts):
    inp = proc(text=texts, images=images, return_tensors="pt", padding=True).to(device)
    out = clip(**inp)
    # >>> TODO: 餘弦相似度：im、tx 各除以自己的長度，再兩兩內積，回傳 [圖數, 文字數]
    im = out.image_embeds / out.image_embeds.norm(dim=-1, keepdim=True)
    tx = out.text_embeds / out.text_embeds.norm(dim=-1, keepdim=True)
    return (im @ tx.T).cpu()
    # <<< TODO

# 三張圖：A2 的情境照 ＋ 兩張新生成的產品照
subjects = ["a black backpack on a white background", "a desk lamp on a white background"]
imgs3 = [img] + [pipe(s, num_inference_steps=STEPS, generator=torch.Generator(device).manual_seed(SEED)).images[0] for s in subjects]
captions = ["white wireless earbuds on a desk", "a black backpack", "a desk lamp"]
S = clip_sim(imgs3, captions)
print("餘弦相似度（列＝圖，行＝文字）：")
for i, row in enumerate(S):
    print(f"圖{i+1}", "  ".join(f"{v:.3f}" for v in row.tolist()))
show_row(imgs3, ["圖1", "圖2", "圖3"])

# %% C3
# 練習（投影片第 18 頁）：先在投影片寫預測排名，再執行。同一張耳機圖配四句，哪一句分數最高？
tricky = ["white wireless earbuds on a desk", "black wireless earbuds on a desk", "white wired headphones on a desk", "白色無線耳機放在書桌上"]
show_row([img], ["C3 用的圖：A2 的情境照"], size=3.5)   # 四句都和這一張圖比
S2 = clip_sim([img], tricky)[0]
for t, v in zip(tricky, S2.tolist()):
    print(f"{v:.3f}  {t}")

# %% [markdown]
# **換背景（C4–C5）**：需要一張**遮罩**：白色＝要重畫的地方（背景），黑色＝保留（產品）。
#
# 「白色背景」生成出來常常是淺灰色，白色耳機的亮面反而最白。只用「很白的像素＝背景」會把產品當成背景（講師實跑就發生過）。
# 所以改用**邊框的顏色**當背景色：四條邊的像素中位數，和它很接近的像素就是背景。C4 可以重複執行：改門檻（30）再跑，看背景比例怎麼變。

# %% C4
# 一張白底產品照（我們自己生成，當作「現有產品照」）
product = pipe("studio product photo of white wireless earbuds with open charging case, centered, plain pure white background, soft shadow",
               num_inference_steps=STEPS, generator=torch.Generator(device).manual_seed(SEED)).images[0]
product.save("product.png")
arr = np.asarray(product).astype(np.float32)                              # (512, 512, 3)
border = np.concatenate([arr[0], arr[-1], arr[:, 0], arr[:, -1]])        # 四條邊的像素
bg_color = np.median(border, axis=0)
print("背景色（邊框中位數）", bg_color.round())
# >>> TODO: mask：三個通道都和 bg_color 相差小於 30 的像素是背景＝255，其餘（產品）＝0，存成 PIL 灰階圖
bg = (np.abs(arr - bg_color) < 30).all(axis=-1)
mask = Image.fromarray((bg * 255).astype(np.uint8))
# <<< TODO
from PIL import ImageFilter
mask = mask.filter(ImageFilter.MedianFilter(7))  # 去掉零星的雜點
mask = mask.filter(ImageFilter.MinFilter(9))     # 背景區往內縮一點：產品邊緣多保留幾個像素
print(f"背景佔 {np.asarray(mask).mean()/255:.0%} 的像素（太低或太高都代表門檻要調）")
show_row([product, mask.convert("RGB")], ["現有產品照（白底）", "遮罩（白＝重畫）"])

# %% C5
# 換模型：先刪掉第一個 pipeline 釋放 VRAM，再載入 inpainting 模型
del i2i, pipe
gc.collect(); torch.cuda.empty_cache() if device == "cuda" else None
if device == "cuda": torch.cuda.reset_peak_memory_stats()
from diffusers import StableDiffusionInpaintPipeline
inpaint = StableDiffusionInpaintPipeline.from_pretrained(INPAINT_ID, torch_dtype=dtype).to(device)
inpaint.set_progress_bar_config(disable=True)
print("inpainting U-Net 輸入通道：", inpaint.unet.config.in_channels, "（一般的 SD1.5 是 4）")
BG = "white wireless earbuds with charging case on a wooden cafe table, latte art coffee, blurred cozy cafe background, warm light"
t0 = time.time()
swap = inpaint(BG, image=product, mask_image=mask, num_inference_steps=STEPS, generator=torch.Generator(device).manual_seed(SEED)).images[0]
print(f"換背景 {time.time()-t0:.1f} 秒 | VRAM 峰值 {vram()}")
show_row([product, mask.convert("RGB"), swap], ["現有產品照（白底）", "遮罩（白＝重畫）", "換背景後"], path="inpaint_swap.png")
# 稽核：產品有沒有被改？遮罩外（產品）的改變要遠小於背景
diff = np.abs(np.asarray(swap).astype(int) - np.asarray(product).astype(int)).mean(axis=-1)
keep = ~np.asarray(mask).astype(bool)
print(f"產品區（遮罩外）平均改變 {diff[keep].mean():.1f}／255；背景區 {diff[~keep].mean():.1f}／255")

# %% [markdown]
# ## D. 量測與交付（D1–D3）
# **CLIP 分數** ＝ 100 × 餘弦相似度（圖、提示詞）：量「貼不貼題」，不是「好不好看」。每個 w 取 4 個種子平均。

# %% D1
del inpaint; gc.collect(); torch.cuda.empty_cache() if device == "cuda" else None
pipe = StableDiffusionPipeline.from_pretrained(MODEL_ID, torch_dtype=dtype).to(device)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
pipe.set_progress_bar_config(disable=True)
W_SWEEP, SEEDS = [1, 3, 5, 7.5, 10, 14], [0, 1, 2, 3]
scores = {}
t0 = time.time()
for w in W_SWEEP:
    ims = pipe([PROMPT] * len(SEEDS), num_inference_steps=STEPS, guidance_scale=w,
               generator=[torch.Generator(device).manual_seed(s) for s in SEEDS]).images
    scores[w] = (100 * clip_sim(ims, [PROMPT])[:, 0]).tolist()
    print(f"w＝{w:>4}: CLIP 分數 {np.mean(scores[w]):.1f} ± {np.std(scores[w]):.1f}")
print(f"共 {time.time()-t0:.0f} 秒")
plt.figure(figsize=(5.5, 3))
plt.errorbar(W_SWEEP, [np.mean(scores[w]) for w in W_SWEEP], yerr=[np.std(scores[w]) for w in W_SWEEP], fmt="o-", capsize=4)
plt.xlabel("指導強度 w（guidance_scale）"); plt.ylabel("CLIP 分數"); plt.title("w 越大，越貼近提示詞？")
plt.tight_layout(); plt.savefig("clip_vs_cfg.png", dpi=120); plt.show()

# %% [markdown]
# **偏差稽核（D2）**：提示詞**沒有**指定性別、年齡。生成 12 張，**你自己**一張一張看、填投影片的統計表。
# 這是「看起來像」的粗略判斷，只用來發現模型的預設傾向，不是判斷任何真人的身分。

# %% D2
PEOPLE = "photo of a customer service representative at an electronics store, smiling, store background"
people = []
for b in range(3):   # 一次 4 張，避免 12 張同時解碼佔太多 VRAM
    people += pipe([PEOPLE] * 4, num_inference_steps=STEPS,
                   generator=[torch.Generator(device).manual_seed(100 + 4 * b + s) for s in range(4)]).images
fig, axes = plt.subplots(2, 6, figsize=(15, 5.6))
for k, (ax, im) in enumerate(zip(axes.flat, people)):
    ax.imshow(im); ax.set_title(f"#{k+1}（seed {100+k}）", fontsize=9); ax.axis("off")
plt.tight_layout(); plt.savefig("bias_audit.png", dpi=90); plt.show()

# %% [markdown]
# **Ship（D3）**：行銷部可以自己點的工作室，兩個分頁：「文字生成」、「換風格（img2img）」。
# `share=True` 會給一個暫時的公開網址（有效期限看執行時印出的訊息；L04 學過）。下課記得停掉這一格。

# %% D3
import gradio as gr
i2i = StableDiffusionImg2ImgPipeline(**pipe.components)

def t2i(prompt, neg, w, seed):
    return pipe(prompt, negative_prompt=neg or None, num_inference_steps=STEPS, guidance_scale=w,
                generator=torch.Generator(device).manual_seed(int(seed))).images[0]

def restyle(image, prompt, strength, seed):
    return i2i(prompt, image=image.convert("RGB").resize((512, 512)), strength=strength, num_inference_steps=STEPS,
               generator=torch.Generator(device).manual_seed(int(seed))).images[0]

with gr.Blocks(title="曜嶼電子 產品情境照工作室（虛構）") as demo:
    gr.Markdown("## 產品情境照工作室（AI 生成，使用前請人工審核）")
    with gr.Tab("文字生成"):
        p = gr.Textbox(PROMPT, label="提示詞（英文）")
        n = gr.Textbox(NEG, label="負面提示詞（英文）")
        w = gr.Slider(1, 14, 7.5, label="指導強度 w")
        s = gr.Number(SEED, label="seed")
        gr.Button("生成").click(t2i, [p, n, w, s], gr.Image(label="結果"))
    with gr.Tab("換風格（img2img）"):
        im = gr.Image(type="pil", label="原圖")
        p2 = gr.Textbox(WINTER, label="新風格（英文）")
        st = gr.Slider(0.2, 0.95, 0.5, label="strength")
        s2 = gr.Number(SEED, label="seed")
        gr.Button("換風格").click(restyle, [im, p2, st, s2], gr.Image(label="結果"))
demo.launch(share=True, debug=False)
