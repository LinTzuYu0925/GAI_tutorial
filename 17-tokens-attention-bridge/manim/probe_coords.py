"""M2 用的 2D 座標：和 lab C1 同樣的 8 句、同樣的模型，算每一層「果」的向量，投影到 2D。
執行（講師本機 CPU）：python manim/probe_coords.py  → manim/data/probe.json
每一層：8 個向量減平均 → PCA 取 2 維 → 除以 8 個向量（896 維）的均方根長度，讓各層可以比較；
再把每一層轉到和第 12 層同一個方向（正交 Procrustes），動畫才不會亂轉。第 0 層 8 個向量一樣，全部在原點。"""
import json, os, sys
import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

sys.stdout.reconfigure(encoding="utf-8")
QWEN = "Qwen/Qwen2.5-0.5B-Instruct"
BRAND = ["我用了三年的手機，品牌是蘋果", "這台筆電的牌子是蘋果", "我新買的智慧手錶是蘋果", "客人說他的平板是蘋果"]
FRUIT = ["水果禮盒裡的蘋果", "冰箱裡放了一週的蘋果", "果園寄來的一箱蘋果", "早餐吃了一顆蘋果"]
REF = 12

tok = AutoTokenizer.from_pretrained(QWEN)
model = AutoModelForCausalLM.from_pretrained(QWEN, dtype=torch.float32).eval()
H = []
for s in BRAND + FRUIT:
    with torch.no_grad():
        hs = model(tok(s, return_tensors="pt").input_ids, output_hidden_states=True).hidden_states
    H.append(torch.stack([h[0, -1] for h in hs]).numpy())
H = np.stack(H)                                   # [8, 25, 896]

coords = []
for L in range(H.shape[1]):
    V = H[:, L] - H[:, L].mean(0)
    rms = np.sqrt((V ** 2).sum(1).mean())
    if rms < 1e-5:
        coords.append(np.zeros((8, 2)))
        continue
    _, _, vt = np.linalg.svd(V, full_matrices=False)
    coords.append(V @ vt[:2].T / rms)
for L in list(range(REF - 1, 0, -1)) + list(range(REF + 1, H.shape[1])):
    nb = L + 1 if L < REF else L - 1
    u, _, w = np.linalg.svd(coords[L].T @ coords[nb])
    coords[L] = coords[L] @ (u @ w)
if coords[REF][:4, 0].mean() < 0:                 # 手機品牌放右邊
    coords = [c * np.array([-1, 1]) for c in coords]
json.dump({"model": QWEN, "brand": BRAND, "fruit": FRUIT,
           "layers": [np.round(c, 4).tolist() for c in coords]},
          open(os.path.join(os.path.dirname(__file__), "data", "probe.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
for L in [0, 1, 2, 4, 8, 12]:
    c = coords[L]
    print(L, "brand mean", c[:4].mean(0).round(2), "fruit mean", c[4:].mean(0).round(2))
