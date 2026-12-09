# Source of lab19b-repair-table(.ipynb / -solution.ipynb). Build: python -X utf8 scripts/py2nb.py <this file>
# 回家作業（L19）。沒有格子代號（和 lab14b 一樣）：投影片用「第 N 步」指到筆記本裡的標題。
# 要寫的 TODO：給 AI agent 的提示詞放在「# 提示：」註解裡，學生版看得到。每一步都對應課堂 lab 的一格（A2、B3、B4…）。

# %% [markdown]
# # 回家作業 L19：維修中心的送修登記——自己做一次「雜亂訊息變成一張表」
#
# **需求單 #L19-遷移**（虛構公司：曜嶼電子，維修中心）：門市手寫單、LINE、電話、Email 來的送修登記，格式五花八門，要整理成**一張表**：序號、產品、問題類型、購買日期、還在不在保固、縣市。
# 限制：姓名、電話、Email、地址**不能送出公司**；用 Gemini 免費額度；整理不出來的交給人，不要亂猜。
#
# 課堂的 lab 做過一次（訂單訊息）。這次**換一份資料、換欄位**，步驟一樣，提示比較少：
#
# | 步驟 | 做什麼 | 對應課堂 lab | 你要做的事 |
# |---|---|---|---|
# | 0 | 環境、讀 40 則送修登記、金鑰 | S1 | 跑 |
# | 1 | 先看資料：通路、寫法、有哪些個資 | A1 | 回答投影片「作業 1／3」 |
# | 1-2 | 遮個資：電話之外，還有 **Email、地址、全名** | A2 | 自己寫（`TODO`） |
# | 2 | **規則自己寫**：新欄位的 `SYSTEM` | B3 | 自己寫（`TODO`），投影片「作業 2／3」 |
# | 3 | 每個欄位的檢查 `CHECKS`；批次送出、整理成資料表 | B4、B6、B7 | `CHECKS` 自己寫（`TODO`），其他跑 |
# | 4 | 和我們的標準答案表比對（程式我們寫好） | B8 | 跑 |
# | 5 | 錯最多的 6 則：為什麼錯？ | — | 跑；投影片「作業 3／3」選原因 |
# | 6 | （加分）只改一條規則，再量一次 | — | 改一行 |
#
# 寫 `TODO` 的格子：把整格（含 `# 提示：` 註解）交給 AI agent，寫完逐行讀懂。不知道怎麼寫，就打開課堂 lab 的解答，找對應的那一格。
#
# > 執行階段：**CPU 就可以**（不需要 T4）。需要 Gemini 金鑰（和課堂一樣：Colab 密鑰或 `.env`）。資料是講師寫的**合成**資料，姓名、電話、Email 都是假的。

# %%
# 第 0 步：環境、資料、金鑰
%pip install -q google-genai python-dotenv
import json, os, re, time, platform, urllib.request, io
from datetime import date
import pandas as pd
print("python", platform.python_version(), "| pandas", pd.__version__)

RAW = "https://raw.githubusercontent.com/LinTzuYu0925/GAI_tutorial/main/19-api-vs-self-host/materials/data_upload"
def read_text(name):
    local = os.environ.get("LAB_DATA_DIR") or ("data_upload" if os.path.exists(os.path.join("data_upload", name)) else None)
    return open(os.path.join(local, name), encoding="utf-8").read() if local else \
        urllib.request.urlopen(f"{RAW}/{name}").read().decode("utf-8")

NOTES = [json.loads(line) for line in read_text("repair_notes.jsonl").splitlines() if line.strip()]
FIELDS = ["serial", "product", "issue", "purchase_date", "warranty", "city"]   # 這次的六個欄位
COLUMNS = ["id", "channel"] + FIELDS + ["status"]
gold_df = pd.read_csv(io.StringIO(read_text("repair_gold.csv")), dtype=str)
print(len(NOTES), "則送修登記；標準答案表", gold_df.shape)

try:                                              # 金鑰方法 1：Colab 網頁版的密鑰（左側 🔑）
    from google.colab import userdata
    if userdata.get("GEMINI_API_KEY"):
        os.environ["GEMINI_API_KEY"] = userdata.get("GEMINI_API_KEY")
except Exception:
    pass
from dotenv import load_dotenv                    # 金鑰方法 2：.env 檔
load_dotenv()
assert os.environ.get("GEMINI_API_KEY"), "沒有金鑰：照課堂 lab 第 1 頁的兩種方法設定 GEMINI_API_KEY"

from google import genai
client = genai.Client()
MODEL = "gemini-3.5-flash-lite"
PRICE = {"gemini-3.5-flash-lite": (0.30, 2.50)}   # 美元／百萬 token（輸入, 輸出），付費層單價（2026-11，用前請再查）
USAGE = []
def gemini_generate(user_text, system):
    """和課堂 B1 一樣：送一次 → 回傳文字；usage 記到 USAGE；被限流就等一下再試"""
    for wait in (0, 15, 45):
        time.sleep(wait)
        try:
            it = client.interactions.create(model=MODEL, system_instruction=system, input=user_text,
                                            generation_config={"max_output_tokens": 4096})
            break
        except Exception as e:
            print("API 錯誤（可能是限流）：", str(e)[:80])
    else:
        return ""
    USAGE.append((it.usage.total_input_tokens, it.usage.total_output_tokens))
    return it.output_text

# %% [markdown]
# ## 第 1 步：先看資料
# 和課堂 A1 一樣：通路、幾則原文、各種寫法。答案填在投影片「作業 1／3」。

# %%
# 第 1 步：先看資料
print(pd.Series([n["channel"] for n in NOTES]).value_counts().to_string())
for n in NOTES[:6]:
    print(f'\n{n["id"]}｜{n["channel"]}｜收到 {n["received"]}\n  {n["text"]}')

def has_phone(s):
    return bool(re.search(r"(\d[\s\-()]?){9,}", s))
def has_email(s):
    return bool(re.search(r"[\w.\-]+@[\w\-]+\.[\w.]+", s))
def has_address(s):
    return bool(re.search(r"[一-鿿]{2}[縣市][一-鿿]{1,3}[區鎮鄉市][一-鿿\d]*[路街道]", s))
print("\n含電話：", [n["id"] for n in NOTES if has_phone(n["text"])])
print("含 Email：", [n["id"] for n in NOTES if has_email(n["text"])])
print("含地址：", [n["id"] for n in NOTES if has_address(n["text"])])
serials = [m.group(0) for n in NOTES for m in re.finditer(r"(?i)(s/n|sn)[\s：:\-]*\d{3}[\s\-]?\d{3}", n["text"])]
print("序號的寫法（數字都換成 9）：", sorted({re.sub(r"\d", "9", s) for s in serials}))

# %% [markdown]
# ## 第 1 步-2：遮個資
# 課堂 A2 只遮了電話和「X 先生／小姐」。這份資料還有 **Email**、**地址**、**「客人：陳志明」這種全名**。
# 地址要小心：**縣市要留下來**（表格要用），只遮後面的區、路、門牌。

# %%
# 第 1 步-2：遮個資
def mask_pii(text):
    """電話、Email、地址、姓名換成記號；縣市留著"""
    # >>> TODO: 遮個資（電話、Email、地址、姓名）
    # 提示：在第 1 步-2 的 TODO 寫「遮個資」：依序把五種個資換成記號，每一種一行（re.sub），結果都存回 text。
    # 提示：1. 手機換成 [電話]：09 開頭共 10 碼，或 +886 開頭；中間可能有 - 或空白（和課堂 A2 一樣）
    # 提示：2. 市話換成 [電話]：0 開頭 1～2 碼區碼（可能有括號），後面 7～8 碼（和課堂 A2 一樣）
    # 提示：3. Email 換成 [Email]
    # 提示：4. 地址：「兩個字＋縣或市」留下，後面的「區／鎮／鄉＋路／街／段／號／樓」換成 [地址]（例：新北市板橋區文化路一段 000 號 → 新北市[地址]）
    # 提示：5. 姓名：「客人：」「聯絡人：」後面的 2～3 個中文字，和「一個中文字＋先生／小姐」，都換成 [姓名]（標籤留著）
    # 提示：規則：只改這一格的 TODO；不要加 import；每行上面加一行中文註解。
    # 手機
    text = re.sub(r"(\+886[\s\-]?9|09)\d{2}[\s\-]?\d{3}[\s\-]?\d{3}", "[電話]", text)
    # 市話
    text = re.sub(r"\(?0\d{1,2}\)?[\s\-]?\d{3,4}[\s\-]?\d{4}", "[電話]", text)
    # Email
    text = re.sub(r"[\w.\-]+@[\w\-]+\.[\w.]+", "[Email]", text)
    # 地址：縣市留著，後面換掉
    text = re.sub(r"([一-鿿]{2}[縣市])[一-鿿]{1,3}[區鎮鄉市][一-鿿\d\s]*[路街道段][一-鿿\d\s]*(號|樓)?", r"\1[地址]", text)
    # 姓名：標籤後面的全名、X 先生／小姐
    text = re.sub(r"(客人|聯絡人)([：:]\s*)[一-鿿]{2,3}", r"\1\2[姓名]", text)
    text = re.sub(r"[一-鿿](先生|小姐)", "[姓名]", text)
    # <<< TODO
    return text

for n in NOTES:
    n["masked"] = mask_pii(n["text"])
print("遮完還有電話：", [n["id"] for n in NOTES if has_phone(n["masked"])] or "沒有")
print("遮完還有 Email：", [n["id"] for n in NOTES if has_email(n["masked"])] or "沒有")
print("遮完還有地址：", [n["id"] for n in NOTES if has_address(n["masked"])] or "沒有")
for i in [0, 2, 11, 20]:
    print(f'\n{NOTES[i]["id"]} 原文：{NOTES[i]["text"]}\n{NOTES[i]["id"]} 送出：{NOTES[i]["masked"]}')

# %% [markdown]
# ## 第 2 步：規則自己寫（投影片「作業 2／3」）
# 課堂 B3 的 `SYSTEM` 是寫好的。這次欄位不一樣，**規則要你寫**：模型只看得到你寫的規則，沒寫清楚的地方，它就會自己猜。
# 下面三個清單已經給你，請放進規則裡。

# %%
# 第 2 步：規則（SYSTEM）
CATALOG = ["AirMove 藍牙耳機", "NC700 降噪耳罩", "智慧手錶 S2", "20000mAh 行動電源",
           "65W 快充頭", "磁吸無線充電盤", "智慧檯燈 L1", "空氣清淨機 P3"]
ISSUES = ["充電／電池", "螢幕", "聲音", "進水", "外觀破損", "其他"]
STORES = {"信義店": "台北市", "西門店": "台北市", "板橋店": "新北市", "中和店": "新北市",
          "桃園站前店": "桃園市", "台中公益店": "台中市", "台南中西店": "台南市", "高雄巨蛋店": "高雄市"}
CITIES = ["台北市", "新北市", "桃園市", "台中市", "台南市", "高雄市", "基隆市", "新竹市", "嘉義市",
          "新竹縣", "苗栗縣", "彰化縣", "南投縣", "雲林縣", "嘉義縣", "屏東縣", "宜蘭縣", "花蓮縣",
          "台東縣", "澎湖縣", "金門縣", "連江縣"]
# >>> TODO: 寫 SYSTEM：角色、輸出格式（JSON 陣列）、每個欄位一條規則
# 提示：照課堂 B3 的 SYSTEM 改寫，存成 SYSTEM（一個 f-string）。要有：
# 提示：1. 角色：曜嶼電子的送修資料整理助理；每一則一列，只輸出一個 JSON 陣列，不要其他文字
# 提示：2. 每一列的格式：id 加上六個欄位 serial、product、issue、purchase_date、warranty、city
# 提示：3. 沒提到的欄位填 null，不要猜
# 提示：4. 每個欄位一條規則：serial 怎麼寫（SN 加 6 位數字，去掉空白和符號）；product 只能是 CATALOG 或「多項」；issue 只能是 ISSUES（同時有好幾個問題時哪個優先？沒有問題填 null）；purchase_date 的格式和相對日期怎麼換算；warranty 怎麼判斷（購買日加 12 個月，還沒超過收到日期＝是）；city 怎麼來（門市用 STORES，地址或住哪裡也算）
# 提示：規則：只寫 SYSTEM；用上面的四個清單（"、".join(...)），不要自己再打一次。
SYSTEM = f"""你是曜嶼電子的送修資料整理助理。每一則送修登記整理成一列，只輸出一個 JSON 陣列，不要任何其他文字。
每一列的格式：{{"id": "...", "serial": ..., "product": ..., "issue": ..., "purchase_date": ..., "warranty": ..., "city": ...}}
規則：
- 訊息沒提到、或看不出來的欄位填 null，不要猜。
- serial：SN 加 6 位數字，去掉空白和符號（S/N：480213、sn-551 902 → SN480213、SN551902）；看不清楚就 null。
- product：只能是這幾個名稱之一：{"、".join(CATALOG)}；兩種以上產品填「多項」。
- issue：只能是 {"、".join(ISSUES)} 之一。進水優先（進水後沒聲音也算進水）；發燙、膨脹、充不進電算 充電／電池；螢幕只算螢幕本身壞掉（黑、裂、觸控），螢幕顯示錯誤碼算 其他；只是詢問、沒有故障填 null。
- purchase_date：購買日期 YYYY-MM-DD。「昨天」「上禮拜五」「上個月 3 號」「去年雙十一」用收到日期換算；只知道年份、月份或「半年前」就填 null。
- warranty：保固 12 個月。購買日加 12 個月還沒超過收到日期＝"是"，超過＝"否"；購買日不完整但一定在 12 個月內（例如「半年前」）或一定超過（例如「前年」）也要判斷；完全不知道就 null。
- city：門市換成縣市（{"、".join(f"{k}＝{v}" for k, v in STORES.items())}）；有地址或寫了住哪裡就用它；寫「台」不寫「臺」，例如 台北市；官網買的又沒有地址就 null。"""
# <<< TODO
print(SYSTEM)

# %% [markdown]
# ## 第 3 步：每個欄位的檢查，然後批次送出、整理成資料表
# 課堂 B4 的 `parse_batch` 不用改：它用 `CHECKS` 檢查每個欄位。這次欄位換了，**`CHECKS` 要你寫**。

# %%
# 第 3 步-1：每個欄位的檢查（CHECKS）
# >>> TODO: 寫 CHECKS：六個欄位，每個一個 lambda，回傳 True＝合格
# 提示：照課堂 B3 的 CHECKS 改寫，存成 CHECKS（一個 dict，key 是 FIELDS 的六個欄位）。每個欄位一行：
# 提示：1. serial：字串，而且整個是 SN 加 6 位數字（re.fullmatch）
# 提示：2. product：在 CATALOG 裡，或是「多項」
# 提示：3. issue：在 ISSUES 裡
# 提示：4. purchase_date：字串，而且整個是 YYYY-MM-DD（re.fullmatch）
# 提示：5. warranty："是" 或 "否"
# 提示：6. city：在 CITIES 裡
# 提示：規則：只寫 CHECKS；None 不用處理（parse_batch 已經先放行 None）；不要加 import。
CHECKS = {
    "serial":        lambda v: isinstance(v, str) and re.fullmatch(r"SN\d{6}", v) is not None,
    "product":       lambda v: v in CATALOG + ["多項"],
    "issue":         lambda v: v in ISSUES,
    "purchase_date": lambda v: isinstance(v, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", v) is not None,
    "warranty":      lambda v: v in ("是", "否"),
    "city":          lambda v: v in CITIES,
}
# <<< TODO

# %%
# 第 3 步-2：和課堂一樣的工具（B3、B4、B6、B7 的解答）：不用改
def build_prompt(batch):
    lines = [f'{n["id"]}｜收到日期 {n["received"]}｜{n["masked"]}' for n in batch]
    return f"請整理下面 {len(batch)} 則送修登記：\n" + "\n".join(lines)

def parse_batch(text, ids):
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return {}
    if not isinstance(data, list):
        return {}
    good = {}
    for row in data:
        if not isinstance(row, dict) or row.get("id") not in ids or not all(f in row for f in FIELDS):
            continue
        if all(row[f] is None or CHECKS[f](row[f]) for f in FIELDS):
            good[row["id"]] = {f: row[f] for f in FIELDS}
    return good

def extract_all(gen_fn, notes, batch_size=8):
    results, to_human, calls, t0 = {}, [], 0, time.time()
    for i in range(0, len(notes), batch_size):
        batch = notes[i:i + batch_size]
        got = parse_batch(gen_fn(build_prompt(batch)), [n["id"] for n in batch]); calls += 1
        results.update(got)
        for n in batch:
            if n["id"] in got:
                continue
            again = parse_batch(gen_fn(build_prompt([n])), [n["id"]]); calls += 1
            if again:
                results.update(again)
            else:
                to_human.append(n["id"])
    print(f"呼叫 {calls} 次、{time.time() - t0:.0f} 秒；合格 {len(results)} 則，交給人工 {len(to_human)} 則 {to_human}")
    return results, to_human

def to_table(results, to_human, notes=NOTES):
    rows = [{"id": n["id"], "channel": n["channel"],
             **(results.get(n["id"]) or {f: None for f in FIELDS}),
             "status": "ok" if n["id"] in results else "交給人工"} for n in notes]
    return pd.DataFrame(rows, columns=COLUMNS)

USAGE.clear()
results, to_human = extract_all(lambda u: gemini_generate(u, SYSTEM), NOTES)
df = to_table(results, to_human)
df.to_csv("repair_clean.csv", index=False, encoding="utf-8-sig")
ins = sum(u[0] for u in USAGE) / len(NOTES); outs = sum(u[1] for u in USAGE) / len(NOTES)
cost = (ins * PRICE[MODEL][0] + outs * PRICE[MODEL][1]) / 1e6 * 1000
print(f"平均每則：輸入 {ins:.0f}、輸出 {outs:.0f} token → 每 1,000 則約 {cost:.2f} 美元（付費層單價換算）")
print(df.head(10).to_string())

# %% [markdown]
# ## 第 4 步：和我們的標準答案表比對（程式我們寫好，跑就好）
# 紅色的格子＝你的表和標準答案不一樣。**重點不是分數多高，而是說得出每個紅格子為什麼錯。**

# %%
# 第 4 步：對答案
def compare(df, gold=gold_df, name=""):
    m = df.set_index("id")[FIELDS].astype("string")
    g = gold.set_index("id").loc[m.index, FIELDS].astype("string")
    same = (m == g).fillna(False) | (m.isna() & g.isna())
    made_up = g.isna() & m.notna()
    missed = g.notna() & m.isna()
    acc = same.mean()
    print(f"【{name}】格子正確率 {same.values.mean():.1%}；整列全對 {same.all(axis=1).mean():.1%}；"
          f"編造 {int(made_up.values.sum())} 格；漏掉 {int(missed.values.sum())} 格；交給人工 {int((df['status'] != 'ok').sum())} 則")
    print("每欄正確率：", "、".join(f"{f} {acc[f]:.0%}" for f in FIELDS))
    wrong = [(i, f, m.at[i, f], g.at[i, f]) for i in m.index for f in FIELDS if not same.at[i, f]]
    print(f"錯的格子（{len(wrong)} 格）：")
    for i, f, a, b in wrong:
        print(f"  {i} {f}：表 {a if pd.notna(a) else '空'} ／ 答案 {b if pd.notna(b) else '空'}")
    styled = m.fillna("—").astype(str).style.apply(
        lambda col: ["background:#fde2e1;color:#b42318" if not s else "" for s in same[col.name]])
    return same, styled

same, styled = compare(df, name=MODEL)
try:
    display(styled)
except NameError:
    pass

# %% [markdown]
# ## 第 5 步：錯最多的 6 則，為什麼錯？
# 平均數會把問題藏起來：一定要看錯得最多的幾則。每一則：原文、送出的文字、你的表、標準答案。原因選在投影片「作業 3／3」。

# %%
# 第 5 步：錯最多的 6 則
worst = (~same).sum(axis=1).sort_values(ascending=False, kind="stable").head(6)
gi = gold_df.set_index("id")
di = df.set_index("id")
for rid, k in worst.items():
    n = next(x for x in NOTES if x["id"] == rid)
    print(f"\n{rid}（錯 {k} 格）｜{n['channel']}\n  原文：{n['text']}\n  送出：{n['masked']}")
    for f in FIELDS:
        a, b = di.at[rid, f], gi.at[rid, f]
        mark = "  " if same.at[rid, f] else "✗ "
        print(f"  {mark}{f:13s} 表 {a if pd.notna(a) else '空'} ／ 答案 {b if pd.notna(b) else '空'}")

# %% [markdown]
# ## 第 6 步（加分）：只改一條規則，再量一次
# 從第 5 步挑一個你覺得是「規則沒寫清楚」造成的錯，在 `EXTRA` 寫一條規則，只重跑這一格。
# 一次只改一件事，才知道是哪一條規則讓分數變好（或變差）。

# %%
# 第 6 步（加分）：加一條規則
EXTRA = "- 「去年雙十一」是去年的 11 月 11 日。"   # 改成你要加的規則
USAGE.clear()
results2, to_human2 = extract_all(lambda u: gemini_generate(u, SYSTEM + "\n" + EXTRA), NOTES)
same2, _ = compare(to_table(results2, to_human2), name="加一條規則之後")
print(f"格子正確率：{same.values.mean():.1%} → {same2.values.mean():.1%}")
