# Source of lab04-checkpoint-gradio(.ipynb / -solution.ipynb). Build: python -X utf8 scripts/py2nb.py <this file>
# 跟著投影片做：每一格都有 id（S1、A1…C5），投影片上的「▶ 筆記本 XX」指的就是這一格。

# %% [markdown]
# # Lab L1-4：斷線不怕、主管點得到（D1-4）
#
# **需求單 #D1-4**（虛構公司：曜嶼電子，資訊部）：Colab 斷線害我們白訓練一天；主管要一個自己點得到的展示。
#
# 跟著投影片做。每一格左上角有一行 `# ▶ 代號`，投影片會說「跑 A6」或「寫 C2」，你就找這個代號。
#
# | 代號 | 做什麼 | 你要做的事 |
# |---|---|---|
# | S1 | 環境 | 跑 |
# | A1–A8 | Part A：檢查點與續訓 | A3、A4 要自己寫（`TODO`） |
# | B1–B4 | Part B：Hub 與 VRAM | B2 要自己寫（`TODO`） |
# | C1–C5 | Part C：網格與 Gradio | C2 要自己寫（`TODO`） |
#
# 寫 `TODO` 的格：把 `...` 換成程式碼。卡住就看投影片上的「對答案」，或打開 `-solution.ipynb`。
#
# > 狀態：本筆記本尚未在 Colab T4 實跑（見 `research/lab-runs.md`）。

# %% S1
# 第 1 格：環境
%pip install -q -U transformers gradio
import torch, os, gc, platform
print("torch", torch.__version__, "| python", platform.python_version())
device = "cuda" if torch.cuda.is_available() else "cpu"
if device == "cuda":
    free, total = torch.cuda.mem_get_info()
    print("GPU:", torch.cuda.get_device_name(0), f"| 可用 VRAM {free/1e9:.1f} / {total/1e9:.1f} GB")
torch.manual_seed(0)

# %% [markdown]
# ## Part A：檢查點存到 Google Drive
# 第一次會跳出授權視窗。沒有 Drive（或不想授權）：自動改存在 `/content/ckpt`（斷線就會消失，只能練習流程）。

# %% A1
try:
    from google.colab import drive
    drive.mount("/content/drive")
    CKPT_DIR = "/content/drive/MyDrive/GAI/ckpt"
except Exception as e:
    print("沒有掛載 Drive：", e)
    CKPT_DIR = "ckpt"
os.makedirs(CKPT_DIR, exist_ok=True)
CKPT = os.path.join(CKPT_DIR, "cifar_cnn_ckpt.pt")
print("檢查點路徑：", CKPT)

# %% A2
# D1-3 的模型與資料（每個 deck 自帶一份，不從別的 Lab import）
import torch.nn as nn
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1), nn.ReLU(), nn.Conv2d(32, 32, 3), nn.ReLU(), nn.MaxPool2d(2), nn.Dropout(0.25),
            nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(), nn.Conv2d(64, 64, 3), nn.ReLU(), nn.MaxPool2d(2), nn.Dropout(0.25))
        self.classifier = nn.Sequential(nn.Flatten(), nn.Linear(64 * 6 * 6, 512), nn.ReLU(), nn.Dropout(0.5), nn.Linear(512, 10))
    def forward(self, x):
        return self.classifier(self.features(x))

tf = transforms.ToTensor()
train_ds = datasets.CIFAR10("data/download", train=True, download=True, transform=tf)
test_ds = datasets.CIFAR10("data/download", train=False, download=True, transform=tf)
train_loader = DataLoader(train_ds, batch_size=64, shuffle=True, num_workers=2)
test_loader = DataLoader(test_ds, batch_size=256, num_workers=2)
CLASSES = train_ds.classes
loss_fn = nn.CrossEntropyLoss()

def train_one_epoch(model, optimizer):
    model.train()
    for x, y in train_loader:
        x, y = x.to(device), y.to(device)
        loss = loss_fn(model(x), y)
        optimizer.zero_grad(); loss.backward(); optimizer.step()
    return loss.item()

@torch.no_grad()
def evaluate(model):
    model.eval(); correct = 0
    for x, y in test_loader:
        correct += (model(x.to(device)).argmax(1) == y.to(device)).sum().item()
    return correct / len(test_ds)

# %% A3
# 寫：存檔。檢查點要存三樣東西：模型權重、優化器狀態、epoch（另外把 history 也存）。
def save_ckpt(epoch, model, optimizer, history):
    # >>> TODO: 用 torch.save 存一個 dict：放 epoch、model.state_dict()、optimizer.state_dict()、history；存到 CKPT
    # 提示：這是 PyTorch 筆記本的 A3 格（只改這一格，其他格不要動）。
    # 提示：寫函式 save_ckpt(epoch, model, optimizer, history)：
    # 提示：用 torch.save 存一個 dict 到全域變數 CKPT，dict 有四個 key：epoch、model（model.state_dict()）、optimizer（optimizer.state_dict()）、history。
    # 提示：函式不回傳東西。請逐行用中文註解，說明為什麼要存這三樣。
    torch.save({"epoch": epoch, "model": model.state_dict(), "optimizer": optimizer.state_dict(), "history": history}, CKPT)
    # <<< TODO

# %% A4
# 寫：續訓。有檢查點就載入，回傳 (下一個要跑的 epoch, history)；沒有就回傳 (1, [])。
def load_ckpt(model, optimizer):
    # >>> TODO: 如果 CKPT 存在：用 torch.load 讀回來，把 model、optimizer 的狀態放回去，印出「找到檢查點」，回傳 (存檔的 epoch + 1, 存檔的 history)；否則回傳 (1, [])
    if os.path.exists(CKPT):
        ck = torch.load(CKPT, map_location=device)
        model.load_state_dict(ck["model"])
        optimizer.load_state_dict(ck["optimizer"])
        print(f"找到檢查點：從 epoch {ck['epoch'] + 1} 接著訓練")
        return ck["epoch"] + 1, ck["history"]
    return 1, []
    # <<< TODO

# %% A5
# 看：訓練迴圈。每跑完一個 epoch 就呼叫 save_ckpt；stop_after 用來模擬斷線。
EPOCHS = 4

def run_training(stop_after=None):
    model = Net().to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    start_epoch, history = load_ckpt(model, optimizer)
    for epoch in range(start_epoch, EPOCHS + 1):
        last_loss = train_one_epoch(model, optimizer)
        acc = evaluate(model)
        history.append([epoch, last_loss, acc])
        save_ckpt(epoch, model, optimizer, history)
        print(f"epoch {epoch}  test acc {acc:.3f}  → 已存 {CKPT}")
        if stop_after is not None and epoch >= stop_after:
            print("（模擬斷線：停在這裡。下一格不要設 stop_after，會接著跑）")
            break
    return model, history

# %% A6
# 跑：模擬斷線。前兩個 epoch 跑完後停下。
model, history = run_training(stop_after=2)

# %% A7
# 跑：接著跑。應該印出「找到檢查點：從 epoch 3 接著訓練」。
model, history = run_training(stop_after=None)

# %% A8
# 選跑：重新開始一次乾淨的練習（刪掉檢查點）。
# os.remove(CKPT)

# %% [markdown]
# ## Part B：Hugging Face Hub 與 VRAM
# ### 模型倉庫裡有什麼？

# %% B1
from huggingface_hub import list_repo_files, model_info
REPO = "Qwen/Qwen2.5-0.5B-Instruct"
for f in list_repo_files(REPO):
    print(" ", f)
card = model_info(REPO).card_data
print("license:", card.get("license") if card else "（模型卡沒有填）")

# %% [markdown]
# ### 先估算，再實測
# 權重的記憶體 ≈ 參數量 × 每個參數的位元組（fp32 = 4，fp16 = 2）。先用投影片的練習頁手算，再寫 `est_gb` 核對。

# %% B2
# 寫：估算函式。
def est_gb(n_params, nbytes):
    # >>> TODO: 回傳 參數量 × 每個參數的位元組 ÷ 1e9（單位 GB）
    return n_params * nbytes / 1e9
    # <<< TODO

print("0.5B 參數、fp16 的估算：", est_gb(0.5e9, 2), "GB（投影片的練習頁應該也是這個數字）")

# %% B3
# 看：實測函式。載入模型、量峰值 VRAM、再刪掉。
from transformers import AutoModelForCausalLM

def measure(dtype):
    gc.collect(); torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()
    m = AutoModelForCausalLM.from_pretrained(REPO, dtype=dtype).to("cuda")
    n = sum(p.numel() for p in m.parameters())
    peak = torch.cuda.max_memory_allocated() / 1e9
    del m; gc.collect(); torch.cuda.empty_cache()
    return n, peak

# %% B4
# 跑：fp32 與 fp16 各量一次，對照估算（B2）與實測（B3）。
if device == "cuda":
    rows = []
    for name, dtype, nbytes in [("fp32", torch.float32, 4), ("fp16", torch.float16, 2)]:
        n, peak = measure(dtype)
        est = est_gb(n, nbytes)
        rows.append((name, n, est, peak))
        print(f"{name}: 參數 {n/1e6:.0f}M | 估算 {est:.2f} GB | 實測峰值 {peak:.2f} GB")
else:
    print("沒有 GPU：只能算估算值（參數量 × 位元組），無法實測 VRAM")

# %% [markdown]
# ## Part C：樣本網格與 Gradio 網頁
# 主管看不懂數字，但看得懂一排圖。之後每一個生成模型都用網格來判斷好壞。

# %% C1
# 跑：印 16 張測試圖的預測（用 A7 訓練好的 model）。
import matplotlib.pyplot as plt
x, y = next(iter(test_loader))
with torch.no_grad():
    model.eval(); pred = model(x[:16].to(device)).argmax(1).cpu()
fig, axes = plt.subplots(2, 8, figsize=(14, 4))
for ax, img, t, p in zip(axes.flat, x[:16], y[:16], pred):
    ax.imshow(img.permute(1, 2, 0))            # CHW → HWC 給 matplotlib
    ax.set_title(f"{CLASSES[p]}\n(true: {CLASSES[t]})", fontsize=8, color="green" if p == t else "red")
    ax.axis("off")
plt.tight_layout(); plt.show()

# %% C2
# 寫：predict。把一張 PIL 圖變成 {類別: 機率}。
@torch.no_grad()
def predict(img):
    # >>> TODO: 把 PIL 圖轉 RGB、縮成 32×32、用 tf 變成 tensor、加 batch 維度、搬到 device；model.eval() 後跑 model，softmax 後回傳 {類別名稱: 機率}
    model.eval()
    x = tf(img.convert("RGB").resize((32, 32))).unsqueeze(0).to(device)
    p = torch.softmax(model(x), dim=1)[0].cpu()
    return {CLASSES[i]: float(p[i]) for i in range(10)}
    # <<< TODO

# %% C3
# 跑：拿一張灰階的 800×600 圖測試 predict。機率加起來應該是 1。
from PIL import Image
gray = Image.new("L", (800, 600), color=128)
out = predict(gray)
print(out)
print("機率總和：", round(sum(out.values()), 4))

# %% C4
# 跑：Gradio 網頁。share=True 會產生一個暫時的公開網址。
import gradio as gr

demo = gr.Interface(
    fn=predict,
    inputs=gr.Image(type="pil", label="上傳一張圖"),
    outputs=gr.Label(num_top_classes=3, label="前 3 名"),
    title="曜嶼電子（虛構）分類器展示",
    description="CIFAR-10 代替公司的瑕疵影像。模型：D1-3 移植的 CNN。",
)
demo.launch(share=True)   # share=True 產生一個暫時的公開網址（有效期限依 Gradio 版本，見官方文件）

# %% C5
# 跑：稽核。故意把模型切到訓練模式，同一張圖跑兩次 predict，結果應該一樣。
model.train()                                         # 故意切到訓練模式（Dropout 會開）
img = transforms.ToPILImage()(test_ds[0][0])          # 一張測試圖
a = predict(img)
b = predict(img)
print("兩次結果相同？", a == b)
