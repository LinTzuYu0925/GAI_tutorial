# Source of lab03a-pytorch-first-steps(.ipynb / -solution.ipynb). Build: python -X utf8 scripts/py2nb.py <this file>
# 跟著投影片做：每一格左上角有 `# ▶ 代號`，投影片上的「▶ 筆記本 XX」指的就是這一格。
# 寫的格（TODO）：把投影片上的提示框交給 AI agent，請它寫；寫完逐行讀懂。
# 把這個檔案改成你的內容（代號、格數、TODO 格），然後執行：
#   python -X utf8 scripts/py2nb.py <deck>/materials/src/lab03a-pytorch-first-steps.py
# 建置會印出「outputs kept / dropped」：只有程式沒變的格，才保留已記錄的實跑輸出。

# %% [markdown]
# # PyTorch 第一步
#
# | 代號 | 做什麼 | 你要做的事 |
# |---|---|---|
# | S1 | 環境 | 跑 |
# | A1–A6 | Part A：…… | A2、A4 用 agent 寫（`TODO`） |
# | B1–B2 | Part B：…… | B2 用 agent 寫（`TODO`） |
# | C1 | Part C：…… | 跑 |
#
# > 狀態：本筆記本尚未在 Colab T4 實跑（見 `research/lab-runs.md`）。

# %% S1
# 環境
import torch
device = "cuda" if torch.cuda.is_available() else "cpu"
print("torch", torch.__version__, "| device", device)
if device == "cuda":
    print("GPU:", torch.cuda.get_device_name(0))

# %% [markdown]
# ## Part A：……

# %% A1
# 讀資料或設定路徑（…… 換成你的內容）
x = 1

# %% A2
# 寫：……（一個函式，用 TODO 格）
def step(x):
    # >>> TODO: 回傳 x 加一（把提示框交給 agent，請它寫；寫完逐行讀懂）
    return x + 1
    # <<< TODO

# %% A3
# 跑：用 A2 的函式
y = step(x)
print("step(x) =", y)

# %% A4
# 寫：……（另一個 TODO 格）
def double(v):
    # >>> TODO: 回傳 v 乘二
    return v * 2
    # <<< TODO

# %% A5
# 看：把 A2、A4 串起來
def pipeline(v):
    return double(step(v))

# %% A6
# 跑：……（輸出要記錄在 materials/outputs/，投影片的 .expect 引用它）
print("pipeline(3) =", pipeline(3))

# %% [markdown]
# ## Part B：……

# %% B1
# 跑：……
values = [pipeline(i) for i in range(3)]
print("values =", values)

# %% B2
# 寫：……（TODO 格）
def total(vs):
    # >>> TODO: 回傳 vs 的總和
    return sum(vs)
    # <<< TODO

# %% [markdown]
# ## Part C：……

# %% C1
# 跑：……（最後一格：交付）
print("total =", total(values))
