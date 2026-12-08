# Source of lab18-mini-gpt(.ipynb / -solution.ipynb). Build: python -X utf8 scripts/py2nb.py <this file>

# %% [markdown]
# # Lab L5-2：模型怎麼「寫」出一封回覆？（D5-2）
#
# **需求單 #D5-2**（虛構公司：曜嶼電子，客服中心）：把回覆交給模型寫之前，主管要先懂它怎麼「寫」，並拿到一張樣本表和建議的旋鈕設定。
#
# 跟著投影片做：每一格第一行的 `# ▶ A1` 就是投影片上的格子編號。
#
# | 部分 | 格子 | 做什麼 |
# |---|---|---|
# | A | A1–A3 | 真的模型 Qwen2.5-0.5B：下一個 token 的機率、`generate()` 的旋鈕、模型裡面有幾層 |
# | B | B1–B5 | 迷你 GPT（講師訓練好的權重）：形狀、一句話＝64 題、**寫**遮罩、4 個訓練階段、拿掉遮罩 |
# | C | C1–C4 | **寫** top-k；樣本表；KV cache；流暢 ≠ 正確 |
# | D | D1 | ○ 選修：自己訓練迷你 GPT |
#
# 執行階段：**CPU 就可以**（T4 比較快）。不用訓練：B 部分載入講師訓練好的權重。資料是課程用模板產生的**合成**客服回覆，沒有真實個資。

# %% S1
# 環境與資料
import json, math, os, time, platform, glob, subprocess, urllib.request
import numpy as np
import matplotlib.pyplot as plt
import torch, torch.nn as nn, torch.nn.functional as F
import transformers
from matplotlib import font_manager
# Colab 預設沒有中文字型：安裝 Noto CJK，否則圖上的中文會變成方框
NOTO = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
if not glob.glob(NOTO) and platform.system() == "Linux":
    subprocess.run("apt-get -qq install -y fonts-noto-cjk > /dev/null", shell=True)
for f in glob.glob(NOTO):
    font_manager.fontManager.addfont(f)
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
if platform.system() == "Windows":
    plt.rcParams["font.family"] = "Microsoft JhengHei"
print("torch", torch.__version__, "| transformers", transformers.__version__, "| python", platform.python_version())
device = "cuda" if torch.cuda.is_available() else "cpu"
print("裝置：", torch.cuda.get_device_name(0) if device == "cuda" else "CPU")
SEED = 0

RAW = "https://raw.githubusercontent.com/LinTzuYu0925/GAI_tutorial/main/18-mini-gpt/materials"
def fetch(name):
    """課程資料的路徑：筆記本旁有 data/、data_upload/ 就用（zip／git 下載），沒有就從 GitHub 下載（Colab）"""
    folder = "data_upload" if name.startswith("minigpt_") else "data"   # 講師權重在 data_upload/，語料在 data/
    local = os.environ.get("LAB_DATA_DIR") or (folder if os.path.exists(os.path.join(folder, name)) else None)
    if local:
        return os.path.join(local, name)
    path = os.path.join("data_download", name)
    if not os.path.exists(path):
        os.makedirs("data_download", exist_ok=True)
        urllib.request.urlretrieve(f"{RAW}/{folder}/{name}", path)
    return path

# %% [markdown]
# ## A. 真的模型：Qwen2.5-0.5B
# 寫字＝**預測**下一個 token、**抽**一個、**接上去**，再來一次。先看一個真的 0.5B 開放模型，在一句客服回覆後面，覺得下一個 token 是什麼。
#
# **先猜再跑**：「您好，關於您的耳機左耳沒有聲音，我們」後面，第一名會是什麼？機率大概幾成？

# %% A1
from transformers import AutoTokenizer, AutoModelForCausalLM
QWEN = "Qwen/Qwen2.5-0.5B-Instruct"
qtok = AutoTokenizer.from_pretrained(QWEN)
qwen = AutoModelForCausalLM.from_pretrained(QWEN, dtype=torch.float16 if device == "cuda" else torch.float32).to(device).eval()
PROMPT = "您好，關於您的耳機左耳沒有聲音，我們"
ids = qtok(PROMPT, return_tensors="pt").to(device)
with torch.no_grad():
    logits = qwen(**ids).logits[0, -1].float()       # 最後一個位置：每個 token 一個分數（logits）
probs = torch.softmax(logits, dim=-1)                # softmax：分數 → 機率（加起來 = 1）
top = torch.topk(probs, 10)
words = [qtok.decode([i]) for i in top.indices.tolist()]
print(f"{'token':10s} {'logit':>7s} {'機率':>6s}")
for w, i, p in zip(words, top.indices.tolist(), top.values.tolist()):
    print(f"{w!r:10s} {logits[i].item():7.2f} {p:6.3f}")

def bars_at(T):
    """同一排 logits，除以溫度 T 再 softmax：前 10 名的機率"""
    return torch.softmax(logits / T, dim=-1)[top.indices].cpu().numpy()

fig, axes = plt.subplots(1, 3, figsize=(13, 4.4), sharey=True)
for ax, T in zip(axes, [0.5, 1.0, 1.5]):
    ax.bar(range(10), bars_at(T), color="#2f5fd0")
    ax.set_xticks(range(10), words, rotation=60, fontsize=15); ax.set_title(f"溫度 T = {T}", fontsize=16)
axes[0].set_ylabel("機率")
plt.suptitle(f"「{PROMPT}」的下一個 token（Qwen2.5-0.5B-Instruct）"); plt.tight_layout()
plt.savefig("qwen_next_token.png", dpi=150); plt.show()

# %% [markdown]
# `generate()` 就是把「預測、抽一個、接上去」跑很多次。旋鈕都是它的參數：
# - `do_sample=True`：照機率抽；`False`：永遠選第一名（每次都一樣）
# - `temperature`、`top_p`、`top_k`：改那一排機率（C 部分會打開來看）

# %% A2
def write(seed, **knobs):
    torch.manual_seed(seed)
    with torch.no_grad():
        out = qwen.generate(**ids, max_new_tokens=40, pad_token_id=qtok.eos_token_id, **knobs)
    return qtok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True).replace("\n", " ")

for seed in [0, 1, 2]:
    print(f"抽樣 seed={seed}：", PROMPT + write(seed, do_sample=True, temperature=0.7, top_p=0.9))
print("不抽樣（每次一樣）：", PROMPT + write(0, do_sample=False))

# %% [markdown]
# 剛才呼叫的模型裡面有什麼？讀它的設定檔（config），再數一數參數都放在哪裡。

# %% A3
cfg = qwen.config
print("層數（區塊）       ", cfg.num_hidden_layers)
print("每層的頭數         ", cfg.num_attention_heads, "（K、V 只有", cfg.num_key_value_heads, "組：GQA，附錄）")
print("向量維度           ", cfg.hidden_size)
print("MLP 中間層寬度     ", cfg.intermediate_size, f"（約 {cfg.intermediate_size / cfg.hidden_size:.1f} 倍）")
print("詞彙表大小         ", cfg.vocab_size, "→ 最後一支向量會變成這麼多個分數")
print("輸出矩陣和嵌入共用 ", cfg.tie_word_embeddings)

groups = {"嵌入／輸出（查表）": 0, "注意力": 0, "MLP": 0, "LayerNorm": 0}
seen = set()
for name, p in qwen.named_parameters():
    if p.data_ptr() in seen:          # 共用的矩陣只算一次
        continue
    seen.add(p.data_ptr())
    key = ("注意力" if "self_attn" in name else "MLP" if ".mlp." in name
           else "LayerNorm" if "norm" in name else "嵌入／輸出（查表）")
    groups[key] += p.numel()
total = sum(groups.values())
for k, v in groups.items():
    print(f"{k:12s} {v/1e6:7.1f} M  {v/total:6.1%}")
print(f"{'合計':12s} {total/1e6:7.1f} M")

# %% [markdown]
# ## B. 迷你 GPT：一模一樣的零件，小很多
# 資料：5,606 封**合成**繁中客服回覆（課程用模板產生）。每個字就是一個 token。
# 下面的 `MiniGPT` 和 Qwen 是同一種結構：嵌入 →（注意力 → MLP）× 4 → 每個字一個分數。

# %% B1
text = open(fetch("replies.txt"), encoding="utf-8").read()
chars = sorted(set(text))
VOCAB = len(chars)
stoi = {c: i for i, c in enumerate(chars)}
itos = {i: c for c, i in stoi.items()}
encode = lambda s: [stoi[c] for c in s]
decode = lambda l: "".join(itos[i] for i in l)
data = torch.tensor(encode(text), dtype=torch.long)
n = int(0.9 * len(data))
train_data, val_data = data[:n], data[n:]
print(f"{len(text):,} 個字、{VOCAB} 種字（含換行）")

BLOCK = 64                                   # 一次最多看幾個字（context 長度）
N_EMBD, N_HEAD, N_LAYER, DROPOUT = 128, 4, 4, 0.1

USE_MASK = True
def causal_mask(att):                        # B3 會換成你寫的版本
    return att

class Head(nn.Module):
    """一個注意力頭：L17 的 attention()，再加上遮罩"""
    def __init__(self, hs):
        super().__init__()
        self.query = nn.Linear(N_EMBD, hs, bias=False)
        self.key = nn.Linear(N_EMBD, hs, bias=False)
        self.value = nn.Linear(N_EMBD, hs, bias=False)
        self.drop = nn.Dropout(DROPOUT)
    def forward(self, x):                                            # x: [B, T, C]
        q, k, v = self.query(x), self.key(x), self.value(x)          # 各 [B, T, hs]
        att = q @ k.transpose(-2, -1) / math.sqrt(k.shape[-1])       # 分數方格 [B, T, T]
        if USE_MASK:
            att = causal_mask(att)
        return self.drop(torch.softmax(att, dim=-1)) @ v             # [B, T, hs]

class MultiHead(nn.Module):
    """多頭：幾張方格各算各的，接起來，再混合一次"""
    def __init__(self):
        super().__init__()
        self.heads = nn.ModuleList([Head(N_EMBD // N_HEAD) for _ in range(N_HEAD)])
        self.proj = nn.Linear(N_EMBD, N_EMBD)
    def forward(self, x):
        return self.proj(torch.cat([h(x) for h in self.heads], dim=-1))

class Block(nn.Module):
    """一個區塊：注意力給一支 ΔE、MLP 再給一支 ΔE，各自加回去（殘差）"""
    def __init__(self):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(N_EMBD), nn.LayerNorm(N_EMBD)
        self.attn = MultiHead()
        self.mlp = nn.Sequential(nn.Linear(N_EMBD, 4 * N_EMBD),     # 每一列問一個問題
                                 nn.ReLU(),                          # 只留「是」
                                 nn.Linear(4 * N_EMBD, N_EMBD),     # 每個「是」加一個方向
                                 nn.Dropout(DROPOUT))
    def forward(self, x):
        x = x + self.attn(self.ln1(x))       # E′ = E + ΔE（注意力：向量彼此交流）
        x = x + self.mlp(self.ln2(x))        # 再加一支 ΔE（MLP：每個向量自己問問題）
        return x

def sinusoidal(T, C):
    """正弦位置編碼：和 L11 的時間嵌入同一個公式，「第幾步」換成「第幾個字」"""
    pos = torch.arange(T).float()[:, None]
    i = torch.arange(0, C, 2).float()[None, :]
    ang = pos / (10000 ** (i / C))
    pe = torch.zeros(T, C)
    pe[:, 0::2], pe[:, 1::2] = torch.sin(ang), torch.cos(ang)
    return pe

class MiniGPT(nn.Module):
    def __init__(self):
        super().__init__()
        self.tok = nn.Embedding(VOCAB, N_EMBD)                                    # 查表（L17）
        self.register_buffer("pos", sinusoidal(BLOCK, N_EMBD), persistent=False)  # 位置條紋
        self.blocks = nn.Sequential(*[Block() for _ in range(N_LAYER)])
        self.ln_f = nn.LayerNorm(N_EMBD)
        self.unembed = nn.Linear(N_EMBD, VOCAB)                                   # 每個字一個分數
    def forward(self, idx, targets=None):
        T = idx.shape[1]
        x = self.tok(idx) + self.pos[:T]                                          # [B, T, C]
        logits = self.unembed(self.ln_f(self.blocks(x)))                          # [B, T, VOCAB]
        loss = None if targets is None else F.cross_entropy(logits.view(-1, VOCAB), targets.view(-1))
        return logits, loss

model = MiniGPT().to(device).eval()
print(f"參數 {sum(p.numel() for p in model.parameters()):,}（A3 的 Qwen 是它的約 {total / sum(p.numel() for p in model.parameters()):,.0f} 分之一）")

# 形狀檢查：一句 64 個字走過第一個區塊（和投影片的練習對答案）
x_ids = data[:BLOCK][None].to(device)                     # [1, 64]
with torch.no_grad():
    E = model.tok(x_ids) + model.pos[:BLOCK]
    h0 = model.blocks[0].attn.heads[0]
    xn = model.blocks[0].ln1(E)
    q, k = h0.query(xn), h0.key(xn)
    att = q @ k.transpose(-2, -1)
    hidden = model.blocks[0].mlp[1](model.blocks[0].mlp[0](E))
    out = model.blocks[0](E)
    logits_all, _ = model(x_ids)
for name, t in [("輸入 token 編號", x_ids), ("嵌入＋位置 E", E), ("一個頭的 q", q), ("一個頭的分數方格", att),
                ("MLP 中間層", hidden), ("區塊輸出", out), ("logits", logits_all)]:
    print(f"{name:14s} {str(tuple(t.shape)):>16s}")

# %% B2
BATCH = 64
def get_batch(split):
    d = train_data if split == "train" else val_data
    ix = torch.randint(len(d) - BLOCK - 1, (BATCH,))
    x = torch.stack([d[i:i + BLOCK] for i in ix])
    y = torch.stack([d[i + 1:i + BLOCK + 1] for i in ix])   # 答案＝往右錯開一格
    return x.to(device), y.to(device)

torch.manual_seed(SEED)
xb, yb = get_batch("train")
print("一批：x", tuple(xb.shape), "y", tuple(yb.shape), f"→ 一次考 {xb.numel():,} 題")
print("輸入：", decode(xb[0, :16].tolist()))
print("答案：", decode(yb[0, :16].tolist()))
for t in range(4):
    print(f"  看到「{decode(xb[0, :t + 1].tolist())}」→ 要猜「{decode([yb[0, t].item()])}」")

# %% [markdown]
# ### 遮罩：每個字只能看前面
# 分數方格 `att` 是 [T, T]：第 i 列是第 i 個字去看每一個字。右上三角（後面的字）換成 −inf，softmax 之後就是 0（L17 第 21 頁）。

# %% B3
def causal_mask(att):
    """att: [..., T, T] 分數方格 → 右上三角（後面的字）換成 -inf"""
    T = att.shape[-1]
    tril = torch.tril(torch.ones(T, T, device=att.device))   # 下三角是 1：可以看；右上是 0：不能看
    # >>> TODO: 照投影片的提示詞寫一行：tril 是 0 的位置換成 -inf
    att = att.masked_fill(tril == 0, float("-inf"))
    # <<< TODO
    return att

print("4 個字、分數都是 0 的方格，遮罩後 softmax：")
print(torch.softmax(causal_mask(torch.zeros(4, 4)), dim=-1))

# %% [markdown]
# ## 4 個訓練階段（講師訓練好的權重）
# 講師用同一份語料、同一個 `MiniGPT` 訓練 2000 步，存下第 0、100、500、2000 步的權重。
#
# **先猜再跑**：第 0 步（還沒學）會寫出什麼？第 100 步呢？

# %% B4
def filter_logits(logits, temperature=1.0):     # C1 會換成有 top-k、top-p 的完整版
    return torch.softmax(logits / temperature, dim=-1)

@torch.no_grad()
def generate(prompt, n=80, **knobs):
    """預測、抽一個、接上去，跑 n 次"""
    idx = torch.tensor([encode(prompt)], device=device)
    for _ in range(n):
        logits, _ = model(idx[:, -BLOCK:])
        probs = filter_logits(logits[0, -1], **knobs)
        nxt = torch.multinomial(probs, 1)
        idx = torch.cat([idx, nxt[None]], dim=1)
    return decode(idx[0].tolist())

def load(name):
    sd = torch.load(fetch(name), map_location=device)
    model.load_state_dict({k: v.float() for k, v in sd.items()})
    model.eval()

@torch.no_grad()
def val_loss(iters=20):
    torch.manual_seed(123)
    return torch.stack([model(*get_batch("val"))[1] for _ in range(iters)]).mean().item()

START = "您好，"
for step in [0, 100, 500, 2000]:
    load(f"minigpt_step{step:04d}.pt")
    torch.manual_seed(SEED)
    l = val_loss()
    torch.manual_seed(SEED)
    print(f"第 {step:4d} 步｜loss {l:.3f}（平均給正確答案 {math.exp(-l):.0%} 把握）｜", generate(START, n=60).split("\n")[0])

hist = json.load(open(fetch("minigpt_history.json"), encoding="utf-8"))
s = [h["step"] for h in hist["history"]]
plt.figure(figsize=(7, 3.6))
plt.plot(s, [h["train"] for h in hist["history"]], label="train")
plt.plot(s, [h["val"] for h in hist["history"]], "--", label="val")
plt.axhline(math.log(VOCAB), color="#b8b8b8", ls=":", label=f"亂猜 ln({VOCAB})")
for st in [0, 100, 500, 2000]:
    plt.axvline(st, color="#d9a400", lw=0.8)
plt.xlabel("訓練步數"); plt.ylabel("cross-entropy"); plt.legend(); plt.title("講師訓練的迷你 GPT：loss 曲線")
plt.tight_layout(); plt.savefig("minigpt_loss.png", dpi=150); plt.show()

# %% [markdown]
# ### 拿掉遮罩會怎樣？
# 講師用**沒有遮罩**的 `MiniGPT` 另外訓練了 300 步（每個字都看得到後面的答案）。
#
# **從輸出回答**：它的 loss 比第 2000 步還低，為什麼寫出來的字反而更差？

# %% B5
USE_MASK = False
load("minigpt_nomask.pt")
print(f"沒有遮罩（訓練 300 步）｜loss {val_loss():.3f}")
torch.manual_seed(SEED)
print("樣本：", generate(START, n=60).split("\n")[0])
USE_MASK = True
load("minigpt_step2000.pt")
print("已改回：USE_MASK = True、第 2000 步的權重")

# %% [markdown]
# ## C. 三個旋鈕，作用在同一排 logits 上
# - **溫度 T**：logits 除以 T 再 softmax（T 小 → 更尖、更保守；T 大 → 更平、更亂；T → 0 就是永遠選第一名）
# - **top-k**：只留分數最高的 k 個
# - **top-p**：機率由高到低累加，留到總和剛好超過 p 為止

# %% C1
def filter_logits(logits, temperature=1.0, top_k=None, top_p=None):
    """logits: [VOCAB] → 套用三個旋鈕後的機率 [VOCAB]"""
    logits = logits / temperature
    if top_k is not None:
        # >>> TODO: 照投影片的提示詞寫兩行：找出第 k 高的分數 kth；比 kth 小的換成 -inf
        kth = torch.topk(logits, top_k).values[-1]
        logits = logits.masked_fill(logits < kth, float("-inf"))
        # <<< TODO
    probs = torch.softmax(logits, dim=-1)
    if top_p is not None:                       # top-p 已經寫好：拿來和 top-k 比
        sp, si = torch.sort(probs, descending=True)
        drop = (torch.cumsum(sp, dim=-1) - sp) >= top_p
        sp[drop] = 0
        probs = torch.zeros_like(probs).scatter(0, si, sp)
        probs = probs / probs.sum()
    return probs

p = torch.tensor([0.5, 0.2, 0.15, 0.1, 0.05])
print("top-k=2  留下：", filter_logits(torch.log(p), top_k=2))
print("top-p=0.8 留下：", filter_logits(torch.log(p), top_p=0.8))

# %% C2
# 樣本表：每種設定寫一段，再抽 20 段量「照抄率」
SETTINGS = [
    ("T=0.5", dict(temperature=0.5)),
    ("T=1.0", dict(temperature=1.0)),
    ("T=2.0", dict(temperature=2.0)),
    ("T=2.0, top-k=5", dict(temperature=2.0, top_k=5)),
    ("T=2.0, top-p=0.9", dict(temperature=2.0, top_p=0.9)),
]
train_sents = set(s for line in text.splitlines() for s in line.split("。") if s)
def copy_rate(kn, n=20, length=100):
    """照抄率：寫出的完整句子裡，有幾成和訓練資料一字不差"""
    torch.manual_seed(SEED)
    outs = [generate(START, n=length, **kn).split("\n")[0] for _ in range(n)]
    sents = [s for o in outs for s in o.split("。")[:-1]]      # 最後一段可能沒寫完，不算
    return sum(s in train_sents for s in sents) / max(len(sents), 1)

for name, kn in SETTINGS:
    torch.manual_seed(SEED)
    sample = generate(START, n=60, **kn).split("\n")[0]
    print(f"【{name:16s}】照抄率 {copy_rate(kn):4.0%}｜{sample}")
print("照抄率太高＝只會背；太低＝亂寫。像不像、對不對，要用眼睛看。")

# %% [markdown]
# ### KV cache：為什麼生成會變快
# 每多寫一個 token，前面每個 token 的 K、V 都一樣（有遮罩，後面的字不會改變前面）。存起來就不用每次重算。

# %% C3
q_ids = qtok("請寫一段客服回覆，說明耳機保固與維修流程。", return_tensors="pt").to(device)
for use_cache in [True, False]:
    if device == "cuda":
        torch.cuda.synchronize()
    t0 = time.time()
    with torch.no_grad():
        qwen.generate(**q_ids, max_new_tokens=100, min_new_tokens=100, do_sample=False,
                      use_cache=use_cache, pad_token_id=qtok.eos_token_id)
    if device == "cuda":
        torch.cuda.synchronize()
    print(f"use_cache={use_cache}: 100 個 token {time.time()-t0:.2f} 秒")

# %% [markdown]
# ### 流暢 ≠ 正確：對照產品規格
#
# | 產品 | 規格（課程設定） |
# |---|---|
# | 藍牙耳機 | 有 App；保固 1 年 |
# | 行動電源 | 20000mAh；可帶上飛機、不能托運；**沒有 App** |
# | 智慧手錶 | 防水 5ATM；支援 iPhone 和 Android 的 App |
# | 掃地機器人 | 有 App，可排程 |
# | 電熱水壺 | 保溫 40～100 度；**沒有 App、不防水** |
# | 筆電散熱座 | USB 供電；**沒有 App** |

# %% C4
torch.manual_seed(1)
new_sents = []
for _ in range(30):
    for s in generate(START, n=160, temperature=1.3).split("\n")[0].split("。")[:-1]:
        if s and s not in train_sents:
            new_sents.append(s)
print("模型拼出來、訓練資料裡沒有的句子（對照上面的規格，哪些是錯的？）：")
for s in sorted(set(new_sents))[:15]:
    print("・", s + "。")
print("訓練資料本身就寫錯的句子出現幾次：", text.count("電熱水壺支援 iPhone 和 Android"))

# %% [markdown]
# ## D. ○ 選修：自己訓練迷你 GPT
# 講師的權重就是這樣來的（完整版是 `materials/src/train_checkpoints.py`）。CPU 上 300 步約 2 分鐘；T4 可以把 `STEPS` 改成 2000。訓練的是新的 `my_model`，不會動到上面的 `model`。

# %% D1
STEPS = 300
torch.manual_seed(SEED)
my_model = MiniGPT().to(device)
opt = torch.optim.AdamW(my_model.parameters(), lr=1e-3)
t0 = time.time()
for step in range(STEPS + 1):
    x, y = get_batch("train")
    _, loss = my_model(x, y)                  # 每個位置都猜下一個字：cross-entropy
    opt.zero_grad(set_to_none=True)
    loss.backward()
    opt.step()
    if step % 100 == 0:
        print(f"step {step:4d} | train loss {loss.item():.3f} | {time.time()-t0:.0f}s")
