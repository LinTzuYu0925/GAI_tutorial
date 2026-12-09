# Source of lab19-order-table(.ipynb / -solution.ipynb). Build: python -X utf8 scripts/py2nb.py <this file>
# 跟著投影片做：每一格左上角有 `# ▶ 代號`，投影片上的「▶ 筆記本 XX」指的就是這一格。
# 寫的格（TODO）：把投影片上的提示框交給 AI agent，請它寫；寫完逐行讀懂。

# %% [markdown]
# # Lab L5-3：雜亂訊息變成一張表——雲端 API 還是自架？（D5-3）
#
# **需求單 #D5-3**（虛構公司：曜嶼電子，客服中心＋資訊部／法務）：LINE、Email、門市電話、官網表單來的訂單訊息，格式五花八門，要整理成**一張表**。客服單裡有姓名和電話：法務擔心個資外流；資訊部要知道成本和速度。
#
# 同一個任務做三次：雲端 Gemini、自架 Qwen fp16、自架 Qwen 4-bit。三次都用同一份規則、同一個驗證、同一個對答案的程式。
#
# | 代號 | 做什麼 | 你要做的事 |
# |---|---|---|
# | S1 | 環境、讀 24 則訊息和我們的標準答案表 | 跑 |
# | A1–A3 | Part A：先看資料；送出前先遮個資 | A2 用 agent 寫（`TODO`） |
# | B1–B8 | Part B：雲端 Gemini：一次呼叫 → 成本 → 規則 → 驗證 → 批次 → 資料表 → 對答案 | B2、B4、B7 用 agent 寫 |
# | C1–C3 | Part C：自架 Qwen2.5-1.5B：fp16、4-bit，同一套流程 | 跑 |
# | D1–D2 | Part D：比較表 → 決策表；交付 Gradio 小工具 | 跑 |
#
# 執行階段：**T4 GPU**（4-bit 需要 GPU；沒有 GPU 也能跑 Part A、B）。資料是講師寫的**合成**訊息，姓名、電話都是假的。
#
# 回家作業（`lab19b-repair-table.ipynb`）是同一套步驟、換一份資料：今天每一格都看懂，回家就會做。

# %% S1
# 環境、資料、金鑰
%pip install -q google-genai python-dotenv bitsandbytes gradio
import json, os, re, time, platform, urllib.request, gc, io
import pandas as pd
import torch, transformers
print("torch", torch.__version__, "| transformers", transformers.__version__, "| pandas", pd.__version__, "| python", platform.python_version())
device = "cuda" if torch.cuda.is_available() else "cpu"
if device == "cuda":
    free, total = torch.cuda.mem_get_info()
    print("GPU:", torch.cuda.get_device_name(0), f"| 可用 VRAM {free/1e9:.1f} / {total/1e9:.1f} GB")

RAW = "https://raw.githubusercontent.com/LinTzuYu0925/GAI_tutorial/main/19-api-vs-self-host/materials/data_upload"
def read_text(name):
    local = os.environ.get("LAB_DATA_DIR") or ("data_upload" if os.path.exists(os.path.join("data_upload", name)) else None)  # 講師本機測試，或 zip／git 下載時筆記本旁的 data_upload/；Colab 從網址下載
    return open(os.path.join(local, name), encoding="utf-8").read() if local else \
        urllib.request.urlopen(f"{RAW}/{name}").read().decode("utf-8")

MSGS = [json.loads(line) for line in read_text("orders_messy.jsonl").splitlines() if line.strip()]
FIELDS = ["order_id", "product", "qty", "amount", "date", "city"]          # 我們要的六個欄位
COLUMNS = ["id", "channel"] + FIELDS + ["status"]                           # 資料表的欄位順序
gold_df = pd.read_csv(io.StringIO(read_text("orders_gold.csv")), dtype=str).astype({"qty": "Int64", "amount": "Int64"})
print(len(MSGS), "則訊息；標準答案表", gold_df.shape)

try:                                              # 金鑰方法 1：Colab 網頁版的密鑰（左側 🔑）
    from google.colab import userdata
    if userdata.get("GEMINI_API_KEY"):
        os.environ["GEMINI_API_KEY"] = userdata.get("GEMINI_API_KEY")
except Exception:
    pass
from dotenv import load_dotenv                    # 金鑰方法 2：.env 檔（VS Code 連 Colab 時上傳）
load_dotenv()
HAS_KEY = bool(os.environ.get("GEMINI_API_KEY"))
print("有金鑰" if HAS_KEY else "沒有金鑰：Part B 會跳過呼叫，只看講師的數字")

# %% [markdown]
# ## Part A：先看資料，再送出去
# 拿到資料先看：有哪些通路、金額和日期怎麼寫、哪幾則有姓名電話。**有個資的資料，送到雲端之前先在自己的電腦上遮掉。**

# %% A1
# 先看資料：通路、六則原文、寫法統計
print(pd.Series([m["channel"] for m in MSGS]).value_counts().to_string())
for m in MSGS[:6]:
    print(f'\n{m["id"]}｜{m["channel"]}｜收到 {m["received"]}\n  {m["text"]}')

def has_phone(s):
    """九個以上的數字連在一起（中間可以有 -、空白或括號）：多半是電話"""
    return bool(re.search(r"(\d[\s\-()]?){9,}", s))
print("\n含電話的訊息：", [m["id"] for m in MSGS if has_phone(m["text"])])
print("金額寫法：", [w for w in ["NT$", "元", "k", "仟", "千"] if any(w in m["text"] for m in MSGS)])
print("相對日期：", [m["id"] for m in MSGS if re.search("昨天|前天|上禮拜|上週|上個月", m["text"])])

# %% A2
# 寫：送出前遮個資
def mask_pii(text):
    """把電話、稱呼換成記號；其他文字不動"""
    # >>> TODO: 依序把手機、市話、稱呼換成 [電話]、[電話]、[姓名]（re.sub）
    # 手機：09 開頭共 10 碼，或 +886 開頭；中間可能有 - 或空白
    text = re.sub(r"(\+886[\s\-]?9|09)\d{2}[\s\-]?\d{3}[\s\-]?\d{3}", "[電話]", text)
    # 市話：0 開頭的 1～2 碼區碼（可能有括號），後面 7～8 碼，中間可能有 - 或空白
    text = re.sub(r"\(?0\d{1,2}\)?[\s\-]?\d{3,4}[\s\-]?\d{4}", "[電話]", text)
    # 稱呼：一個中文字加「先生」或「小姐」
    text = re.sub(r"[一-鿿](先生|小姐)", "[姓名]", text)
    # <<< TODO
    return text

# %% A3
# 檢查：遮完還有沒有電話？其他內容有沒有被改壞？
for m in MSGS:
    m["masked"] = mask_pii(m["text"])
left = [m["id"] for m in MSGS if has_phone(m["masked"])]
print("遮完還有電話的訊息：", left or "沒有")
for m in [MSGS[0], MSGS[1], MSGS[13]]:
    print(f'\n{m["id"]} 原文：{m["text"]}\n{m["id"]} 送出：{m["masked"]}')

# %% [markdown]
# ## Part B：雲端 Gemini
# 先送一則看看回來什麼、花多少 token；再定規則、驗證、批次送出，最後整理成資料表，和我們的標準答案表比對。
# 注意：免費額度的輸入可能被 Google 拿去改進產品，所以只送**遮過個資的合成**資料。免費額度有每分鐘／每天的請求上限，程式遇到就等一下再試。

# %% B1
# 一次呼叫：一則訊息 → 回覆＋usage
MODEL = "gemini-3.5-flash-lite"    # 免費額度可用；換模型前到 AI Studio 的價格頁確認
PRICE = {"gemini-3.5-flash-lite": (0.30, 2.50)}   # 美元／百萬 token（輸入, 輸出），付費層單價（2026-11 價格頁，用前請再查）
USAGE = []
if HAS_KEY:
    from google import genai
    client = genai.Client()                       # 自動讀 GEMINI_API_KEY

def gemini_generate(user_text, system="請把這則訂單訊息整理成 JSON。"):
    """送一次 → 回傳文字；usage 記到 USAGE。被限流就等 15、45 秒再試。"""
    for wait in (0, 15, 45):
        time.sleep(wait)
        try:
            it = client.interactions.create(
                model=MODEL,
                system_instruction=system,                         # 系統提示詞：角色與規則
                input=user_text,                                   # 這次要整理的訊息
                generation_config={"max_output_tokens": 4096},     # 回覆最多幾個 token
            )
            break
        except Exception as e:
            print("API 錯誤（可能是限流）：", str(e)[:80])
    else:
        return ""
    USAGE.append((it.usage.total_input_tokens, it.usage.total_output_tokens))
    return it.output_text

if HAS_KEY:
    one = gemini_generate(MSGS[0]["masked"])
    print("送出：", MSGS[0]["masked"]); print("回覆：", one); print("usage（輸入, 輸出）：", USAGE[-1])

# %% B2
# 寫：usage → 每 1,000 則的成本
def cost_per_1000(in_tok, out_tok, price_in, price_out):
    """平均每則的輸入、輸出 token → 每 1,000 則多少美元"""
    # >>> TODO: 每則成本＝輸入 token × 輸入單價 ÷ 100 萬 ＋ 輸出 token × 輸出單價 ÷ 100 萬；再乘 1,000
    per_msg = in_tok * price_in / 1e6 + out_tok * price_out / 1e6
    return per_msg * 1000
    # <<< TODO

if USAGE:
    print(f"B1 那一則：每 1,000 則約 {cost_per_1000(*USAGE[-1], *PRICE[MODEL]):.2f} 美元（只是一則的估計）")

# %% B3
# 看：規則寫清楚，表才整理得出來
CATALOG = ["AirMove 藍牙耳機", "NC700 降噪耳罩", "智慧手錶 S2", "20000mAh 行動電源",
           "65W 快充頭", "磁吸無線充電盤", "智慧檯燈 L1", "空氣清淨機 P3"]
STORES = {"信義店": "台北市", "西門店": "台北市", "板橋店": "新北市", "中和店": "新北市",
          "桃園站前店": "桃園市", "台中公益店": "台中市", "台南中西店": "台南市", "高雄巨蛋店": "高雄市"}
CITIES = ["台北市", "新北市", "桃園市", "台中市", "台南市", "高雄市", "基隆市", "新竹市", "嘉義市",
          "新竹縣", "苗栗縣", "彰化縣", "南投縣", "雲林縣", "嘉義縣", "屏東縣", "宜蘭縣", "花蓮縣",
          "台東縣", "澎湖縣", "金門縣", "連江縣"]
SYSTEM = f"""你是曜嶼電子的訂單資料整理助理。每一則訊息整理成一列，只輸出一個 JSON 陣列，不要任何其他文字。
每一列的格式：{{"id": "...", "order_id": ..., "product": ..., "qty": ..., "amount": ..., "date": ..., "city": ...}}
規則：
- 訊息沒提到的欄位填 null，不要猜。
- order_id：A 加 5 位數字，大寫、去掉符號（a-20455 → A20455）。發票號碼不是訂單編號。
- product：只能是這幾個名稱之一：{"、".join(CATALOG)}；兩種以上產品填「多項」。
- qty：訊息寫了數量才填整數（一顆、兩支、x2）；「多項」時填總數。
- amount：客人付的總金額，整數新台幣（NT$2,490、3.99k、壹仟貳佰玖拾 都換成數字）；沒寫就 null，不要用定價推算。
- date：購買日期 YYYY-MM-DD。「昨天」「上禮拜三」用這則訊息的收到日期換算；來電、寄信的日期不是購買日期；只知道月份或「上禮拜」就填 null。
- city：門市換成縣市（{"、".join(f"{k}＝{v}" for k, v in STORES.items())}）；訊息寫了地址或住哪裡就用它；寫「台」不寫「臺」，例如 台北市；都沒有就 null。"""

def build_prompt(batch):
    """一批訊息 → 一段輸入文字：每行「id｜收到日期｜遮過的訊息」"""
    lines = [f'{m["id"]}｜收到日期 {m["received"]}｜{m["masked"]}' for m in batch]
    return f"請整理下面 {len(batch)} 則訊息：\n" + "\n".join(lines)

CHECKS = {                                  # 每個欄位的值長什麼樣才算合格（None＝沒提到，一律合格）
    "order_id": lambda v: isinstance(v, str) and re.fullmatch(r"A\d{5}", v) is not None,
    "product":  lambda v: v in CATALOG + ["多項"],
    "qty":      lambda v: isinstance(v, int) and v > 0,
    "amount":   lambda v: isinstance(v, int) and v > 0,
    "date":     lambda v: isinstance(v, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", v) is not None,
    "city":     lambda v: v in CITIES,
}
print(SYSTEM)
print("\n--- build_prompt 的前兩則 ---\n" + build_prompt(MSGS[:2]))

# %% B4
# 寫：驗證一批回覆，只留合格的列
def parse_batch(text, ids):
    """模型的文字 → {id: 這一列的 dict}；格式壞掉回傳空 dict，不合格的列丟掉"""
    # >>> TODO: 去圍欄 → json.loads → 必須是 list → 逐列檢查 id、欄位、值（CHECKS）→ 合格的放進 good
    # 去掉 ```json … ``` 圍欄
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    # 解析；失敗就整批不收
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return {}
    # 一定要是一個陣列
    if not isinstance(data, list):
        return {}
    # 逐列檢查：id 是這批的、六個欄位都有、每個值是 None 或通過 CHECKS
    good = {}
    for row in data:
        if not isinstance(row, dict) or row.get("id") not in ids or not all(f in row for f in FIELDS):
            continue
        if all(row[f] is None or CHECKS[f](row[f]) for f in FIELDS):
            good[row["id"]] = {f: row[f] for f in FIELDS}
    return good
    # <<< TODO

# %% B5
# 跑：練習頁的那一批回覆，哪幾列會被收下？
practice = """```json
[{"id": "M01", "order_id": "A20391", "product": "AirMove 藍牙耳機", "qty": null, "amount": 2490, "date": "2026-11-11", "city": "台北市"},
 {"id": "M02", "order_id": null, "product": "S2 手錶", "qty": 2, "amount": null, "date": null, "city": "高雄市"},
 {"id": "M03", "order_id": "A20455", "product": "20000mAh 行動電源", "qty": 1, "amount": "1,290", "date": "2026-11-02", "city": "台中市"},
 {"id": "M04", "order_id": null, "product": "NC700 降噪耳罩", "qty": 1, "amount": 3990, "date": "2026-11-17", "city": "新北市"}]
```"""
got = parse_batch(practice, ["M01", "M02", "M03", "M04"])
for i in ["M01", "M02", "M03", "M04"]:
    print(i, "收下" if i in got else "退回")

# %% B6
# 跑：批次送出。一次 8 則；沒過的那幾則單獨再問一次，還是不行就交給人工
def extract_all(gen_fn, msgs, batch_size=8):
    """回傳 (results {id: dict}, to_human [id], stats)"""
    results, to_human, calls, t0 = {}, [], 0, time.time()
    for i in range(0, len(msgs), batch_size):
        batch = msgs[i:i + batch_size]
        got = parse_batch(gen_fn(build_prompt(batch)), [m["id"] for m in batch]); calls += 1
        results.update(got)
        for m in batch:
            if m["id"] in got:
                continue
            again = parse_batch(gen_fn(build_prompt([m])), [m["id"]]); calls += 1   # 這一則單獨再問一次
            if again:
                results.update(again)
            else:
                to_human.append(m["id"])
    stats = {"calls": calls, "secs": time.time() - t0}
    print(f"呼叫 {calls} 次、{stats['secs']:.0f} 秒；合格 {len(results)} 則，交給人工 {len(to_human)} 則 {to_human}")
    return results, to_human, stats

RESULTS = []    # Part D 的比較表
if HAS_KEY:
    USAGE.clear()
    res_api, human_api, st_api = extract_all(lambda u: gemini_generate(u, SYSTEM), MSGS)
    ins = sum(u[0] for u in USAGE) / len(MSGS); outs = sum(u[1] for u in USAGE) / len(MSGS)
    print(f"一次 8 則：平均每則輸入 {ins:.0f}、輸出 {outs:.0f} token")
    gemini_generate(build_prompt(MSGS[:1]), SYSTEM)                        # 對照：同一份 SYSTEM，一次只送一則
    print(f"一次 1 則：這一則輸入 {USAGE[-1][0]}、輸出 {USAGE[-1][1]} token（SYSTEM 每次都要再送一遍）")
    USAGE.pop()                                                             # 對照的這一次不算進成本

# %% B7
# 寫：整理成資料表
def to_table(results, to_human, msgs=MSGS):
    """每則訊息一列；合格的填欄位、status＝ok；沒過的欄位空著、status＝交給人工"""
    # >>> TODO: 每則一列（id、channel、六個欄位、status）→ DataFrame（COLUMNS 的順序）→ qty、amount 轉成可空的整數
    # 每則訊息一列：有結果就填六個欄位，沒有就全部空著、標「交給人工」
    rows = [{"id": m["id"], "channel": m["channel"],
             **(results.get(m["id"]) or {f: None for f in FIELDS}),
             "status": "ok" if m["id"] in results else "交給人工"} for m in msgs]
    # 變成 DataFrame，欄位照 COLUMNS 排
    df = pd.DataFrame(rows, columns=COLUMNS)
    # qty、amount 是整數，但可以是空的
    df = df.astype({"qty": "Int64", "amount": "Int64"})
    # <<< TODO
    return df

if HAS_KEY:
    df_api = to_table(res_api, human_api)
    df_api.to_csv("orders_clean.csv", index=False, encoding="utf-8-sig")   # utf-8-sig：Excel 打開中文不會亂碼
    print(df_api.head(10).to_string())

# %% B8
# 跑：和我們的標準答案表比對（程式我們寫好）
def compare(df, gold=gold_df, name=""):
    """逐格比對；印出每欄正確率、整列全對、編造（答案是空的、表裡卻有值）、漏掉；回傳數字和紅格子表"""
    m = df.set_index("id")[FIELDS].astype("string")
    g = gold.set_index("id").loc[m.index, FIELDS].astype("string")
    same = (m == g).fillna(False) | (m.isna() & g.isna())
    made_up = g.isna() & m.notna()
    missed = g.notna() & m.isna()
    acc = same.mean()
    print(f"【{name}】格子正確率 {same.values.mean():.1%}；整列全對 {same.all(axis=1).mean():.1%}；"
          f"編造 {int(made_up.values.sum())} 格；漏掉 {int(missed.values.sum())} 格")
    print("每欄正確率：", "、".join(f"{f} {acc[f]:.0%}" for f in FIELDS))
    wrong = [(i, f, m.at[i, f], g.at[i, f]) for i in m.index for f in FIELDS if not same.at[i, f]]
    print(f"錯的格子（{len(wrong)} 格）：")
    for i, f, a, b in wrong:
        print(f"  {i} {f}：表 {a if pd.notna(a) else '空'} ／ 答案 {b if pd.notna(b) else '空'}")
    show = m.fillna("—").astype(str)
    styled = show.style.apply(lambda col: ["background:#fde2e1;color:#b42318" if not s else "" for s in same[col.name]])
    score = {"格子正確率": float(same.values.mean()), "整列全對": float(same.all(axis=1).mean()),
             "編造格數": int(made_up.values.sum()), "交給人工": int((df["status"] != "ok").sum())}
    return score, styled

if HAS_KEY:
    score_api, styled_api = compare(df_api, name=f"雲端 {MODEL}")
    cost_api = cost_per_1000(ins, outs, *PRICE[MODEL])
    print(f"每 1,000 則約 {cost_api:.2f} 美元（付費層單價換算；免費額度本身不收費）")
    RESULTS.append({"方法": f"雲端 {MODEL}", **score_api, "秒／則": st_api["secs"] / len(MSGS), "VRAM GB": 0.0, "每千則美元": cost_api})
    try:
        display(styled_api)                       # 紅色＝和標準答案不一樣（筆記本裡才看得到表格）
    except NameError:
        pass

# %% [markdown]
# ## Part C：自架：Qwen2.5-1.5B-Instruct
# 同一份 `SYSTEM`、同一個 `build_prompt`、`parse_batch`、`to_table`、`compare`：只有「產生文字的函式」換掉。資料不出這台機器，所以送進去的訊息也可以不遮（今天為了公平，還是送遮過的）。

# %% C1
# 跑：chat template：把 system／user 包成模型訓練時看過的格式
from transformers import AutoTokenizer, AutoModelForCausalLM
HF_MODEL = os.environ.get("LAB_HF_MODEL", "Qwen/Qwen2.5-1.5B-Instruct")   # Apache-2.0；講師本機 CPU 測試可換成 0.5B
tok = AutoTokenizer.from_pretrained(HF_MODEL)
chat = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": build_prompt(MSGS[:2])}]
print(tok.apply_chat_template(chat, tokenize=False, add_generation_prompt=True)[-600:])   # 只印最後一段

def make_hf_generate(model, max_new_tokens=1024):
    @torch.no_grad()
    def gen(user_text):
        m = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user_text}]
        ids = tok.apply_chat_template(m, add_generation_prompt=True, return_tensors="pt", return_dict=True).to(model.device)
        out = model.generate(**ids, max_new_tokens=max_new_tokens, do_sample=False)   # 貪婪解碼：每次選機率最高的
        return tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True)
    return gen

GPU_PER_HOUR = 0.50    # 假設：一張 T4 等級 GPU 每小時 0.5 美元（請換成你查到的雲端報價）
def run_selfhost(name, **kw):
    """載入 → 同一套流程 → 資料表 → 對答案；回傳 (model, 資料表, 比較表的一列)"""
    if device == "cuda":
        torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()
    model = AutoModelForCausalLM.from_pretrained(HF_MODEL, **kw).eval()
    if device == "cuda":
        print(f"{name}：載入後 VRAM {torch.cuda.memory_allocated()/1e9:.2f} GB")
    res, human, st = extract_all(make_hf_generate(model), MSGS)
    df = to_table(res, human)
    score, styled = compare(df, name=name)
    sec = st["secs"] / len(MSGS)
    row = {"方法": name, **score, "秒／則": sec,
           "VRAM GB": torch.cuda.max_memory_allocated() / 1e9 if device == "cuda" else float("nan"),
           "每千則美元": sec * 1000 / 3600 * GPU_PER_HOUR}
    return model, df, row

# %% C2
# 跑：自架 fp16，同一套流程
model16, df16, row16 = run_selfhost("自架 fp16", dtype=torch.float16 if device == "cuda" else torch.float32, device_map=device)
RESULTS.append(row16)
print(df16.head(8).to_string())
del model16; gc.collect()
if device == "cuda":
    torch.cuda.empty_cache()

# %% C3
# 跑：同一個模型，4-bit（每個權重約 0.5 byte；bitsandbytes 需要 GPU）
if device == "cuda":
    from transformers import BitsAndBytesConfig
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
    model4, df4, row4 = run_selfhost("自架 4-bit", quantization_config=bnb, device_map="cuda")
    RESULTS.append(row4)
else:
    model4 = None
    print("沒有 GPU：跳過 4-bit")

# %% [markdown]
# ## Part D：比較表 → 決策表；交付

# %% D1
# 跑：三種做法並排（決策表的成本、延遲、品質三欄）
cols = ["方法", "格子正確率", "整列全對", "編造格數", "交給人工", "秒／則", "VRAM GB", "每千則美元"]
table = pd.DataFrame(RESULTS, columns=cols)
print(table.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
print("\n自架成本只算 GPU 租金（假設每小時", GPU_PER_HOUR, "美元），沒算人力與維運。個資、授權兩欄要讀條款，不是用量的。")

# %% D2
# 跑：交付：貼一則訊息 → 遮個資 → 一列資料表；不合格就交給人工
import gradio as gr
app_model = model4 if model4 is not None else AutoModelForCausalLM.from_pretrained(HF_MODEL, dtype=torch.float32).eval()
app_gen = make_hf_generate(app_model, max_new_tokens=256)

def app(text, received):
    m = {"id": "X1", "channel": "手動", "received": received, "text": text, "masked": mask_pii(text)}
    res, human, st = extract_all(app_gen, [m], batch_size=1)
    return m["masked"], to_table(res, human, msgs=[m]).drop(columns=["id", "channel"])

demo = gr.Interface(fn=app,
                    inputs=[gr.Textbox(label="訂單訊息", lines=4), gr.Textbox(label="收到日期", value="2026-11-18")],
                    outputs=[gr.Textbox(label="送進模型的文字（已遮個資）"), gr.Dataframe(label="整理成一列")],
                    title="曜嶼訂單整理小工具（示範，合成資料）",
                    examples=[[MSGS[0]["text"], MSGS[0]["received"]], [MSGS[2]["text"], MSGS[2]["received"]]])
if not os.environ.get("LAB_NO_LAUNCH"):
    demo.launch(share=True)
