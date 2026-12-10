"""Build the Phase 1 dev set: phase1/dev.jsonl (messages) and phase1/gold.csv (answer key).

Run from 25-line-order-bot/materials:  python -X utf8 src/make_phase1.py
Every message is a complete order (item, size, sugar, ice stated), written the many ways
people actually type them. Two messages ask for drinks the store does not sell: the
correct answer is "no order" (all fields empty), so a bot that invents an item is caught.
Price is not in the message: it is computed from menu.json (unit price x qty).
"""
import csv
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent.parent
MENU = json.loads((HERE / "menu.json").read_text(encoding="utf-8"))
PRICE = {i["id"]: i["sizes"] for i in MENU["items"]}

# (user, message, item_id, size, sugar, ice, qty)   item_id None = not on the menu
ROWS = [
    ("Amy",   "我要一杯四季春青茶 大杯 半糖少冰",            "TE03", "L", "半糖", "少冰", 1),
    ("小陳",  "珍奶中杯 微糖去冰",                          "CH02", "M", "微糖", "去冰", 1),
    ("Ben",   "波霸奶茶 L 無糖 正常冰",                     "CH03", "L", "無糖", "正常冰", 1),
    ("Joy",   "檸檬綠 中 少糖 微冰 一杯",                   "TE05", "M", "少糖", "微冰", 1),
    ("Kevin", "大杯黃金烏龍，三分糖，去冰",                  "TE04", "L", "微糖", "去冰", 1),
    ("Mia",   "冰淇淋紅茶中杯 半糖 少冰",                   "IC01", "M", "半糖", "少冰", 1),
    ("阿德",  "兩杯奶茶 大杯 全糖 正常冰",                  "MK06", "L", "全糖", "正常冰", 2),
    ("Ken",   "紅茶拿鐵 大 五分糖 去冰",                    "LA01", "L", "半糖", "去冰", 1),
    ("小美",  "多多綠 M 微糖 少冰",                         "TE10", "M", "微糖", "少冰", 1),
    ("Leo",   "八冰綠大杯 七分糖 正常冰",                   "TE09", "L", "少糖", "正常冰", 1),
    ("Ivy",   "檸檬養樂多 中杯 不要太甜 冰塊少一點",         "FR04", "M", "不要太甜", "少冰", 1),
    ("Tom",   "柚子茶 熱的 大杯 半糖",                      "FR06", "L", "半糖", "熱", 1),
    ("Grace", "布丁奶茶 中杯 微糖 微冰 x2",                 "CH08", "M", "微糖", "微冰", 2),
    ("Sam",   "四季奶青 L 無糖去冰",                        "MK08", "L", "無糖", "去冰", 1),
    ("Nina",  "芒果青 大杯 少糖 少冰",                      "IC07", "L", "少糖", "少冰", 1),
    ("老王",  "阿薩姆紅茶 中杯 無糖 常溫",                  "TE02", "M", "無糖", "常溫", 1),
    ("Eric",  "珍珠鮮奶 大杯 半糖 正常冰",                  "LA06", "L", "半糖", "正常冰", 1),
    ("Zoe",   "金桔檸檬 M 全糖 去冰",                       "FR02", "M", "全糖", "去冰", 1),
    ("Ray",   "我要3杯茉莉綠茶，都中杯、無糖、少冰",         "TE01", "M", "無糖", "少冰", 3),
    ("Hana",  "荔枝烏龍 大 微糖 微冰",                      "IC12", "L", "微糖", "微冰", 1),
    ("小林",  "黃金烏龍奶 中杯 半糖 溫的",                  "MK09", "M", "半糖", "溫", 1),
    ("Judy",  "四季春珍波椰 大杯 半糖 去冰",                "CH01", "L", "半糖", "去冰", 1),
    ("阿傑",  "麵茶奶綠 中 微糖 少冰",                      "MK12", "M", "微糖", "少冰", 1),
    ("Cindy", "梅の綠 大杯 正常甜 正常冰",                  "TE07", "L", "全糖", "正常冰", 1),
    ("Paul",  "美式咖啡 大杯 無糖 去冰",                    None,   None, None, None, None),
    ("Lily",  "抹茶拿鐵 中杯 微糖 少冰",                    None,   None, None, None, None),
    ("Andy",  "一杯大杯的冰淇淋麵茶黃金烏龍拿鐵 微糖 微冰",  "LA16", "L", "微糖", "微冰", 1),
    ("Wendy", "烏龍瑪奇朵 M 零糖 去冰",                     "MK04", "M", "無糖", "去冰", 1),
    ("Gary",  "柚子烏龍 L 半糖 冰塊正常",                   "TE17", "L", "半糖", "正常冰", 1),
    ("Emma",  "旺來紅 中杯 少糖 少冰 2杯",                  "TE11", "M", "少糖", "少冰", 2),
]


def main():
    out = HERE / "phase1"
    out.mkdir(exist_ok=True)
    with open(out / "dev.jsonl", "w", encoding="utf-8") as f:
        for n, (user, text, *_rest) in enumerate(ROWS, 1):
            f.write(json.dumps({"id": f"P{n:02d}", "user": user, "text": text}, ensure_ascii=False) + "\n")
    with open(out / "gold.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "person", "item_id", "size", "sugar", "ice", "qty", "price"])
        for n, (user, _text, item, size, sugar, ice, qty) in enumerate(ROWS, 1):
            if item is None:
                w.writerow([f"P{n:02d}", user, "", "", "", "", "", ""])
                continue
            assert item in PRICE, item
            assert sugar in MENU["sugar_levels"] and ice in MENU["ice_levels"], (sugar, ice)
            w.writerow([f"P{n:02d}", user, item, size, sugar, ice, qty, PRICE[item][size] * qty])
    print(f"wrote {len(ROWS)} messages to {out}")


if __name__ == "__main__":
    main()
