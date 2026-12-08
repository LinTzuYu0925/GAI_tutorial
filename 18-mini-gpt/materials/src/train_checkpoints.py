# 講師用：訓練迷你 GPT，存 4 個訓練階段＋「拿掉遮罩」的權重（fp16），給 lab18 的 B4、B5 載入。
# 模型程式必須和 lab18-mini-gpt.py 的 B1 格一模一樣（load_state_dict 用 strict，不一樣就會報錯）。
# 執行：python -X utf8 18-mini-gpt/materials/src/train_checkpoints.py   （CPU 約 13 分鐘）
import json, math, os, sys, time, platform
import torch, torch.nn as nn, torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "..", "data_upload")   # 講師權重：不在 .gitignore 的 data/ 裡，才進得了 repo
os.makedirs(OUT, exist_ok=True)
torch.set_num_threads(os.cpu_count())

text = open(os.path.join(DATA, "replies.txt"), encoding="utf-8").read()
chars = sorted(set(text)); VOCAB = len(chars)
stoi = {c: i for i, c in enumerate(chars)}
data = torch.tensor([stoi[c] for c in text], dtype=torch.long)
n = int(0.9 * len(data)); train_data, val_data = data[:n], data[n:]
BLOCK, BATCH = 64, 64
N_EMBD, N_HEAD, N_LAYER, DROPOUT = 128, 4, 4, 0.1
SEED, LR, STEPS, STAGES, NOMASK_STEPS = 0, 1e-3, 2000, [0, 100, 500, 2000], 300

def get_batch(split, g):
    d = train_data if split == "train" else val_data
    ix = torch.randint(len(d) - BLOCK - 1, (BATCH,), generator=g)
    return torch.stack([d[i:i + BLOCK] for i in ix]), torch.stack([d[i + 1:i + BLOCK + 1] for i in ix])

# ---- 和 lab B1 相同 ----
USE_MASK = True
def causal_mask(att):
    T = att.shape[-1]
    return att.masked_fill(torch.tril(torch.ones(T, T, device=att.device)) == 0, float("-inf"))

class Head(nn.Module):
    def __init__(self, hs):
        super().__init__()
        self.query = nn.Linear(N_EMBD, hs, bias=False)
        self.key = nn.Linear(N_EMBD, hs, bias=False)
        self.value = nn.Linear(N_EMBD, hs, bias=False)
        self.drop = nn.Dropout(DROPOUT)
    def forward(self, x):
        q, k, v = self.query(x), self.key(x), self.value(x)
        att = q @ k.transpose(-2, -1) / math.sqrt(k.shape[-1])
        if USE_MASK:
            att = causal_mask(att)
        return self.drop(torch.softmax(att, dim=-1)) @ v

class MultiHead(nn.Module):
    def __init__(self):
        super().__init__()
        self.heads = nn.ModuleList([Head(N_EMBD // N_HEAD) for _ in range(N_HEAD)])
        self.proj = nn.Linear(N_EMBD, N_EMBD)
    def forward(self, x):
        return self.proj(torch.cat([h(x) for h in self.heads], dim=-1))

class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(N_EMBD), nn.LayerNorm(N_EMBD)
        self.attn = MultiHead()
        self.mlp = nn.Sequential(nn.Linear(N_EMBD, 4 * N_EMBD), nn.ReLU(), nn.Linear(4 * N_EMBD, N_EMBD), nn.Dropout(DROPOUT))
    def forward(self, x):
        x = x + self.attn(self.ln1(x))
        x = x + self.mlp(self.ln2(x))
        return x

def sinusoidal(T, C):
    pos = torch.arange(T).float()[:, None]
    i = torch.arange(0, C, 2).float()[None, :]
    ang = pos / (10000 ** (i / C))
    pe = torch.zeros(T, C); pe[:, 0::2], pe[:, 1::2] = torch.sin(ang), torch.cos(ang)
    return pe

class MiniGPT(nn.Module):
    def __init__(self):
        super().__init__()
        self.tok = nn.Embedding(VOCAB, N_EMBD)
        self.register_buffer("pos", sinusoidal(BLOCK, N_EMBD), persistent=False)
        self.blocks = nn.Sequential(*[Block() for _ in range(N_LAYER)])
        self.ln_f = nn.LayerNorm(N_EMBD)
        self.unembed = nn.Linear(N_EMBD, VOCAB)
    def forward(self, idx, targets=None):
        T = idx.shape[1]
        x = self.tok(idx) + self.pos[:T]
        logits = self.unembed(self.ln_f(self.blocks(x)))
        loss = None if targets is None else F.cross_entropy(logits.view(-1, VOCAB), targets.view(-1))
        return logits, loss
# ---- 以上和 lab B1 相同 ----

@torch.no_grad()
def estimate(model, split, iters=20):
    model.eval(); g = torch.Generator().manual_seed(123)
    l = torch.stack([model(*get_batch(split, g))[1] for _ in range(iters)]).mean().item()
    model.train(); return l

def save(model, name):
    sd = {k: v.half() for k, v in model.state_dict().items()}
    torch.save(sd, os.path.join(OUT, name))
    print("  saved", name, f"{os.path.getsize(os.path.join(OUT, name))/1e6:.2f} MB", flush=True)

def train(steps, stages, prefix):
    torch.manual_seed(SEED); g = torch.Generator().manual_seed(SEED)
    model = MiniGPT(); opt = torch.optim.AdamW(model.parameters(), lr=LR)
    hist, t0 = [], time.time()
    for step in range(steps + 1):
        if step % 100 == 0:
            tr, va = estimate(model, "train"), estimate(model, "val")
            hist.append({"step": step, "train": round(tr, 4), "val": round(va, 4), "sec": round(time.time() - t0, 1)})
            print(f"{prefix} step {step:5d} | train {tr:.3f} | val {va:.3f} | {time.time()-t0:.0f}s", flush=True)
        if step in stages:
            save(model, f"{prefix}_step{step:04d}.pt" if prefix == "minigpt" else f"{prefix}.pt")
        if step == steps:
            break
        x, y = get_batch("train", g)
        _, loss = model(x, y)
        opt.zero_grad(set_to_none=True); loss.backward(); opt.step()
    return hist, time.time() - t0

print("torch", torch.__version__, "| python", platform.python_version(), "| threads", torch.get_num_threads())
print(f"{len(text):,} 字、{VOCAB} 種字；參數 {sum(p.numel() for p in MiniGPT().parameters()):,}", flush=True)
hist, sec = train(STEPS, STAGES, "minigpt")
USE_MASK = False
hist_nm, sec_nm = train(NOMASK_STEPS, [NOMASK_STEPS], "minigpt_nomask")
json.dump({"seed": SEED, "steps": STEPS, "lr": LR, "batch": BATCH, "block": BLOCK, "train_sec": round(sec, 1),
           "torch": torch.__version__, "device": "cpu", "history": hist,
           "nomask": {"steps": NOMASK_STEPS, "train_sec": round(sec_nm, 1), "history": hist_nm}},
          open(os.path.join(OUT, "minigpt_history.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"done: {sec:.0f}s + nomask {sec_nm:.0f}s")
