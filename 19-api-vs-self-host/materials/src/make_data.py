"""Write the synthetic data for deck 19 (lab and homework). Run: python -X utf8 make_data.py

Everything here is written by the course: no real customer, order, phone number or e-mail.
Phone numbers use a 000 block (0912-000-341) and e-mails use example.com so they cannot reach anyone.

Lab (lab19-order-table):      data_upload/orders_messy.jsonl (24 messages) + data_upload/orders_gold.csv (our answer table)
Homework (lab19b-repair-table): data_upload/repair_notes.jsonl (40 notes) + data_upload/repair_gold.csv
  (data_upload/, not data/: the root .gitignore ignores every data/ folder, and lab and homework data must be in git
   so Colab can download it from GitHub)

The answer tables are typed by hand next to each message and checked by the asserts below
(allowed values, date format, warranty = purchase date + 12 months is after the received date).
"""
import csv
import json
from datetime import date
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data"
OUT_UPLOAD = Path(__file__).resolve().parent.parent / "data_upload"

CATALOG = ["AirMove 藍牙耳機", "NC700 降噪耳罩", "智慧手錶 S2", "20000mAh 行動電源",
           "65W 快充頭", "磁吸無線充電盤", "智慧檯燈 L1", "空氣清淨機 P3"]
PRODUCTS = CATALOG + ["多項"]
CITIES = ["台北市", "新北市", "桃園市", "台中市", "台南市", "高雄市", "基隆市", "新竹市", "嘉義市",
          "新竹縣", "苗栗縣", "彰化縣", "南投縣", "雲林縣", "嘉義縣", "屏東縣", "宜蘭縣", "花蓮縣",
          "台東縣", "澎湖縣", "金門縣", "連江縣"]
ISSUES = ["充電／電池", "螢幕", "聲音", "進水", "外觀破損", "其他"]
N = None  # 「訊息沒提到」

# ---------------------------------------------------------------------------
# Lab: order messages. Fields: order_id, product, qty, amount, date, city
# 2026-11-18 is a Wednesday: 上禮拜三 = 11-11, 昨天 = 11-17, 前天 = 11-16.
# ---------------------------------------------------------------------------
ORDER_FIELDS = ["order_id", "product", "qty", "amount", "date", "city"]
ORDERS = [
    ("M01", "LINE", "2026-11-18",
     "哈囉～我上禮拜三在信義店買的 AirMove 耳機左耳沒聲音😭 單號 A20391，那時候刷了 NT$2,490，可以換嗎？陳小姐 0912-000-341",
     ("A20391", "AirMove 藍牙耳機", N, 2490, "2026-11-11", "台北市")),
    ("M02", "門市電話", "2026-11-18",
     "11/17 下午高雄巨蛋店來電：客人說買了兩支 S2 手錶，其中一支充不了電。沒有單號，金額沒講。回電 07-000-1234 林先生",
     (N, "智慧手錶 S2", 2, N, N, "高雄市")),
    ("M03", "Email", "2026-11-18",
     "您好，訂單編號：a-20455。本人於 2026/11/02 於官網訂購 20000 行充一顆，共新台幣壹仟貳佰玖拾元整，至今仍未收到，寄送地址為臺中市西屯區（以下略）。煩請協助查詢，謝謝。",
     ("A20455", "20000mAh 行動電源", 1, 1290, "2026-11-02", "台中市")),
    ("M04", "官網表單", "2026-11-18",
     "品項：降噪耳罩 NC700｜數量：1｜金額：3.99k｜購買日：昨天｜縣市：新北｜問題：右邊耳罩有雜音",
     (N, "NC700 降噪耳罩", 1, 3990, "2026-11-17", "新北市")),
    ("M05", "LINE", "2026-11-18",
     "行動電源跟耳機各買一個 一共3780 訂單A20512 板橋店拿的 可以開統編嗎",
     ("A20512", "多項", 2, 3780, N, "新北市")),
    ("M06", "Email", "2026-11-18",
     "我的 Airmov 耳機充電盒蓋子卡住打不開，請問怎麼處理？",
     (N, "AirMove 藍牙耳機", N, N, N, N)),
    ("M07", "官網表單", "2026-11-18",
     "訂單編號：A20533｜品項：65W 快充頭｜數量：2｜金額：1380｜購買日：2026-11-15｜縣市：桃園市｜問題：其中一個插上去沒反應",
     ("A20533", "65W 快充頭", 2, 1380, "2026-11-15", "桃園市")),
    ("M08", "門市電話", "2026-11-17",   # 星期二：上週六 = 11-14
     "西門店轉來：客人上週六買空氣清淨機 P3，濾網的塑膠膜拆不掉，付款 6,990。請回電王先生 0933-000-582。",
     (N, "空氣清淨機 P3", N, 6990, "2026-11-14", "台北市")),
    ("M09", "LINE", "2026-11-18",
     "請問 A20478 什麼時候會到？我買了3個豆腐頭",
     ("A20478", "65W 快充頭", 3, N, N, N)),
    ("M10", "Email", "2026-11-18",
     "客服您好：上個月 25 號在官網買了智慧檯燈 L1（訂單 A20366），金額 1,590 元，燈一直閃，想申請換貨。聯絡電話 (02)0000-5678，黃小姐",
     ("A20366", "智慧檯燈 L1", N, 1590, "2026-10-25", N)),
    ("M11", "官網表單", "2026-11-18",
     "訂單編號：A20540｜品項：磁吸無線充電盤｜數量：1｜金額：990｜購買日：2026-11-16｜縣市：台南市｜問題：手機放上去要對很久才充",
     ("A20540", "磁吸無線充電盤", 1, 990, "2026-11-16", "台南市")),
    ("M12", "門市電話", "2026-11-18",
     "台中公益店：有位小姐打來說前天買的無線充少了充電線，沒有單號，990 元，手機 0921 000 774",
     (N, "磁吸無線充電盤", N, 990, "2026-11-16", "台中市")),
    ("M13", "LINE", "2026-11-18",
     "耳罩跟手錶都要退 訂單 A20497 總共 8580",
     ("A20497", "多項", N, 8580, N, N)),
    ("M14", "Email", "2026-11-18",
     "Hi, order A20501. I bought 2 power banks on Nov 10 (NT$2,580 total) and one of them is swollen. I live in Kaohsiung. - Mr. Lee, +886 912 000 913",
     ("A20501", "20000mAh 行動電源", 2, 2580, "2026-11-10", "高雄市")),
    ("M15", "官網表單", "2026-11-18",
     "訂單編號：A20522｜品項：智慧手錶 S2｜數量：1｜金額：4590｜購買日：2026-11-12｜縣市：新竹市｜問題：錶帶斷了",
     ("A20522", "智慧手錶 S2", 1, 4590, "2026-11-12", "新竹市")),
    ("M16", "門市電話", "2026-11-18",
     "桃園站前店：客人問清淨機 P3 的濾網多久要換一次，請回電張先生 03-000-4567",
     (N, "空氣清淨機 P3", N, N, N, "桃園市")),
    ("M17", "LINE", "2026-11-18",
     "上禮拜在中和店買的L1檯燈 1590 單號A20470 燈座有裂痕 照片如下[圖片]",
     ("A20470", "智慧檯燈 L1", N, 1590, N, "新北市")),
    ("M18", "Email", "2026-11-20",
     "您好，我 11 月 3 日在台南中西店買了一台 NC700，價格 3,990 元，現在左耳沒有降噪效果。發票號碼 AB-12345678。",
     (N, "NC700 降噪耳罩", 1, 3990, "2026-11-03", "台南市")),
    ("M19", "官網表單", "2026-11-18",
     "訂單編號：A20515｜品項：空氣清淨機P3｜數量：1｜金額：NT$6,990｜購買日：11/09｜縣市：臺北｜問題：運轉聲音很大",
     ("A20515", "空氣清淨機 P3", 1, 6990, "2026-11-09", "台北市")),
    ("M20", "門市電話", "2026-11-18",
     "信義店：熟客說昨天買了 AirMove 跟 65W 充電頭，結帳 3180，回家發現充電頭是壞的。吳小姐 0910-000-265",
     (N, "多項", N, 3180, "2026-11-17", "台北市")),
    ("M21", "LINE", "2026-11-18",
     "我要取消訂單 A20549",
     ("A20549", N, N, N, N, N)),
    ("M22", "Email", "2026-11-18",
     "訂單A-20488 的手錶 S2 x2 已收到，但只收到一條充電線。付款金額四千五百九十元乘二，共九千一百八十元。收件地址：高雄市前鎮區（以下略）",
     ("A20488", "智慧手錶 S2", 2, 9180, N, "高雄市")),
    ("M23", "官網表單", "2026-11-18",
     "訂單編號：A20530｜品項：行動電源 20000｜數量：一｜金額：1290元｜購買日：2026年11月13日｜縣市：彰化縣｜問題：充不飽",
     ("A20530", "20000mAh 行動電源", 1, 1290, "2026-11-13", "彰化縣")),
    ("M24", "LINE", "2026-11-18",
     "你好 我在網路上看到你們的檯燈打折 是真的嗎",
     (N, "智慧檯燈 L1", N, N, N, N)),
]

# ---------------------------------------------------------------------------
# Homework: repair-intake notes. Fields: serial, product, issue, purchase_date, warranty, city
# All received 2026-11-25 (Wednesday): 昨天 = 11-24, 上禮拜五 = 11-20, 上週日 = 11-22, 上個月 = 10 月.
# warranty: 是 if purchase date + 12 months is after 2026-11-25; 否 if not; null if it cannot be told.
# ---------------------------------------------------------------------------
REPAIR_FIELDS = ["serial", "product", "issue", "purchase_date", "warranty", "city"]
RECEIVED_HW = "2026-11-25"
REPAIRS = [
    ("R01", "門市手寫", "S/N：480213｜品名：AirMove 耳機｜客訴：右耳無聲｜購買：2026.03.02｜門市：信義店｜客人：陳志明 0912-000-118",
     ("SN480213", "AirMove 藍牙耳機", "聲音", "2026-03-02", "是", "台北市")),
    ("R02", "LINE", "我的手錶 S2 螢幕整片黑掉 序號 sn-551 902 去年 12 月買的 在高雄巨蛋店",
     ("SN551902", "智慧手錶 S2", "螢幕", N, "是", "高雄市")),
    ("R03", "電話", "客人說清淨機 P3 開機不到十分鐘就自動關機，2024 年買的，序號 SN 300 775，地址 新北市板橋區文化路一段 000 號，電話 02-0000-3321",
     ("SN300775", "空氣清淨機 P3", "其他", N, "否", "新北市")),
    ("R04", "Email", "您好，我的行動電源（20000mAh）充到一半就發燙然後停止，序號 SN612044，購買日期 2026/10/30，在官網買的。聯絡信箱 amy.lin@example.com",
     ("SN612044", "20000mAh 行動電源", "充電／電池", "2026-10-30", "是", N)),
    ("R05", "門市手寫", "S/N：700918｜品名：NC700｜客訴：掉進馬桶，開不了機｜購買：2025.06.18｜門市：台中公益店",
     ("SN700918", "NC700 降噪耳罩", "進水", "2025-06-18", "否", "台中市")),
    ("R06", "LINE", "豆腐頭插上去沒反應 上禮拜五在西門店買的 序號看不到",
     (N, "65W 快充頭", "充電／電池", "2026-11-20", "是", "台北市")),
    ("R07", "電話", "檯燈 L1 燈罩裂開，客人說剛收到就這樣，昨天官網訂的，序號 SN-208-341，回電黃小姐 0933-000-907",
     ("SN208341", "智慧檯燈 L1", "外觀破損", "2026-11-24", "是", N)),
    ("R08", "Email", "To the service team: my S2 watch (serial SN771205) got wet while swimming and now the screen fogs up. I bought it on 2026-08-14 at your Tainan store. - Kevin Wu, kevin.wu@example.com",
     ("SN771205", "智慧手錶 S2", "進水", "2026-08-14", "是", "台南市")),
    ("R09", "門市手寫", "S/N：515530｜品名：無線充電盤｜客訴：手機放上去不會充｜購買：（客人忘記）｜門市：桃園站前店｜客人：張雅婷 0921-000-640",
     ("SN515530", "磁吸無線充電盤", "充電／電池", N, N, "桃園市")),
    ("R10", "LINE", "耳機盒子的蓋子斷掉了😢 序號SN480577 今年1月15號買的",
     ("SN480577", "AirMove 藍牙耳機", "外觀破損", "2026-01-15", "是", N)),
    ("R11", "電話", "中和店：客人送修清淨機 P3，運轉時有很大的嗡嗡聲，序號 SN300912，購買日 2025/12/05",
     ("SN300912", "空氣清淨機 P3", "聲音", "2025-12-05", "是", "新北市")),
    ("R12", "Email", "客服您好，我在 2025 年 11 月 10 日買的 NC700 降噪耳罩，最近左邊完全沒有聲音，序號 SN701233。寄件地址：台北市大安區復興南路一段 000 號 8 樓，林怡君收",
     ("SN701233", "NC700 降噪耳罩", "聲音", "2025-11-10", "否", "台北市")),
    ("R13", "門市手寫", "S/N：613308｜品名：行充 20000｜客訴：外殼膨脹｜購買：2026.11.01｜門市：台南中西店",
     ("SN613308", "20000mAh 行動電源", "充電／電池", "2026-11-01", "是", "台南市")),
    ("R14", "LINE", "你好 想問手錶的錶帶可以單買嗎",
     (N, "智慧手錶 S2", N, N, N, N)),
    ("R15", "電話", "板橋店：客人的 AirMove 耳機充不進電，序號 SN482 090，2025 年 12 月 24 日買的，電話 (02)0000-7788",
     ("SN482090", "AirMove 藍牙耳機", "充電／電池", "2025-12-24", "是", "新北市")),
    ("R16", "門市手寫", "S/N：209915｜品名：L1 檯燈｜客訴：觸控沒反應｜購買：2024.12.20｜門市：西門店｜客人：吳建宏",
     ("SN209915", "智慧檯燈 L1", "其他", "2024-12-20", "否", "台北市")),
    ("R17", "Email", "Hello，我的 65W 充電頭插著插著冒煙了！很危險，序號 SN850041，上個月 3 號在官網買的，請盡快處理。電話 0910-000-552",
     ("SN850041", "65W 快充頭", "充電／電池", "2026-10-03", "是", N)),
    ("R18", "LINE", "清淨機P3 濾網那邊的蓋子摔破了 序號SN301 456 前年買的 我住台中",
     ("SN301456", "空氣清淨機 P3", "外觀破損", N, "否", "台中市")),
    ("R19", "門市手寫", "S/N：552087｜品名：手錶S2｜客訴：螢幕觸控失靈｜購買：2026.05.09｜門市：高雄巨蛋店｜客人：郭家豪 0955-000-213",
     ("SN552087", "智慧手錶 S2", "螢幕", "2026-05-09", "是", "高雄市")),
    ("R20", "電話", "客人說耳罩戴的時候會有沙沙聲，NC700，序號 SN702 456，發票日期 2026/02/27，台南中西店買的",
     ("SN702456", "NC700 降噪耳罩", "聲音", "2026-02-27", "是", "台南市")),
    ("R21", "Email", "您好，無線充電盤的指示燈一直閃紅燈、不能充電，序號：sn 516 220，購買日期：2025/11/28（官網），收件地址：桃園市中壢區中正路 000 號，聯絡人：蔡佩珊 peishan.tsai@example.com",
     ("SN516220", "磁吸無線充電盤", "充電／電池", "2025-11-28", "是", "桃園市")),
    ("R22", "LINE", "AirMove左耳進水之後就沒聲音了 序號SN483 301 在桃園站前店買的 大概半年前",
     ("SN483301", "AirMove 藍牙耳機", "進水", N, "是", "桃園市")),
    ("R23", "門市手寫", "S/N：614002｜品名：20000mAh 行動電源｜客訴：USB-C 孔斷掉｜購買：2026.09.30｜門市：中和店",
     ("SN614002", "20000mAh 行動電源", "外觀破損", "2026-09-30", "是", "新北市")),
    ("R24", "電話", "信義店：客人的檯燈 L1 燈一直閃，序號 SN210 078，說是去年雙十一買的",
     ("SN210078", "智慧檯燈 L1", "其他", "2025-11-11", "否", "台北市")),
    ("R25", "Email", "Dear CS, the P3 purifier makes a loud rattling noise. Serial: SN-302-118. Purchased Oct 2, 2026 online. Address: 新竹市東區光復路二段 000 號. Thanks, Grace",
     ("SN302118", "空氣清淨機 P3", "聲音", "2026-10-02", "是", "新竹市")),
    ("R26", "門市手寫", "S/N：（看不清楚）｜品名：耳機｜客訴：充電盒不會亮｜購買：2026.07.07｜門市：台中公益店｜客人：李宗翰 0987-000-334",
     (N, "AirMove 藍牙耳機", "充電／電池", "2026-07-07", "是", "台中市")),
    ("R27", "LINE", "錶殼裂了 S2 序號SN553 640 我記得是2025年10月買的",
     ("SN553640", "智慧手錶 S2", "外觀破損", N, "否", N)),
    ("R28", "電話", "客人問 NC700 的耳墊可以換嗎、要不要錢？請回電周先生 0937-000-819",
     (N, "NC700 降噪耳罩", N, N, N, N)),
    ("R29", "Email", "您好，我的智慧檯燈 L1 放在窗邊被雨淋到，現在完全不會亮。序號 SN211 503，2026 年 4 月 18 日在西門店購買。",
     ("SN211503", "智慧檯燈 L1", "進水", "2026-04-18", "是", "台北市")),
    ("R30", "門市手寫", "S/N：851177｜品名：快充頭 65W｜客訴：插頭彎掉｜購買：2026.11.20｜門市：板橋店｜客人：林淑芬 0919-000-246｜地址：新北市板橋區縣民大道二段 000 號",
     ("SN851177", "65W 快充頭", "外觀破損", "2026-11-20", "是", "新北市")),
    ("R31", "LINE", "無線充好像壞了 放手機都沒反應 SN517 009 上週日在台南中西店買的",
     ("SN517009", "磁吸無線充電盤", "充電／電池", "2026-11-22", "是", "台南市")),
    ("R32", "電話", "高雄巨蛋店：客人的行動電源掉進水溝，撿起來後不能用，序號 SN615 730，2025/04/02 購買",
     ("SN615730", "20000mAh 行動電源", "進水", "2025-04-02", "否", "高雄市")),
    ("R33", "Email", "客服你好，AirMove 耳機講電話時對方說聽不到我的聲音，麥克風好像壞了，序號 SN484 418，購買日 2026-06-30，請聯絡 jason0630@example.com 或 0975-000-601",
     ("SN484418", "AirMove 藍牙耳機", "聲音", "2026-06-30", "是", N)),
    ("R34", "門市手寫", "S/N：303090｜品名：清淨機 P3｜客訴：螢幕顯示 E3 錯誤碼｜購買：2026.01.31｜門市：信義店",
     ("SN303090", "空氣清淨機 P3", "其他", "2026-01-31", "是", "台北市")),
    ("R35", "LINE", "L1檯燈底座摔裂 序號SN212 266 11/1 中和店買的",
     ("SN212266", "智慧檯燈 L1", "外觀破損", "2026-11-01", "是", "新北市")),
    ("R36", "電話", "客人說手錶 S2 充電時背面發燙、充不滿，序號 SN554 101，2025 年 8 月 8 日在官網買的，地址 宜蘭縣羅東鎮中正路 000 號，林先生 03-000-5521",
     ("SN554101", "智慧手錶 S2", "充電／電池", "2025-08-08", "否", "宜蘭縣")),
    ("R37", "Email", "您好：NC700 的頭帶斷裂，序號 SN703 590，2026 年 9 月 5 日在桃園站前店購買。",
     ("SN703590", "NC700 降噪耳罩", "外觀破損", "2026-09-05", "是", "桃園市")),
    ("R38", "門市手寫", "S/N：618842｜品名：行動電源｜客訴：無｜購買：2026.10.10｜門市：西門店｜備註：客人只是來問保固到什麼時候",
     ("SN618842", "20000mAh 行動電源", N, "2026-10-10", "是", "台北市")),
    ("R39", "LINE", "豆腐頭跟無線充都壞了 都不能充 一起在板橋店買的 上個月15號",
     (N, "多項", "充電／電池", "2026-10-15", "是", "新北市")),
    ("R40", "電話", "台中公益店：客人的耳罩 NC700 左邊沒聲音，序號 SN704 011，客人說是 2025 年 12 月 1 號買的，電話 0928-000-473 謝小姐",
     ("SN704011", "NC700 降噪耳罩", "聲音", "2025-12-01", "是", "台中市")),
]


def check_date(s):
    y, m, d = map(int, s.split("-"))
    return date(y, m, d)


def check_orders():
    assert len(ORDERS) == 24 and len({r[0] for r in ORDERS}) == 24
    for rid, ch, recv, text, g in ORDERS:
        oid, prod, qty, amt, dt, city = g
        assert oid is None or (len(oid) == 6 and oid[0] == "A" and oid[1:].isdigit()), rid
        assert prod is None or prod in PRODUCTS, rid
        assert qty is None or (isinstance(qty, int) and qty > 0), rid
        assert amt is None or (isinstance(amt, int) and amt > 0), rid
        assert dt is None or check_date(dt) <= check_date(recv), rid
        assert city is None or city in CITIES, rid


def check_repairs():
    assert len(REPAIRS) == 40 and len({r[0] for r in REPAIRS}) == 40
    received = check_date(RECEIVED_HW)
    for rid, ch, text, g in REPAIRS:
        sn, prod, issue, dt, wty, city = g
        assert sn is None or (len(sn) == 8 and sn.startswith("SN") and sn[2:].isdigit()), rid
        assert prod is None or prod in PRODUCTS, rid
        assert issue is None or issue in ISSUES, rid
        assert city is None or city in CITIES, rid
        assert wty in ("是", "否", None), rid
        if dt is not None:
            p = check_date(dt)
            assert p <= received, rid
            expiry = date(p.year + 1, p.month, p.day)          # 12 個月保固
            assert wty == ("是" if expiry > received else "否"), (rid, dt, wty)


def write(name_jsonl, name_csv, rows, fields, out=OUT):
    out.mkdir(exist_ok=True)
    with open(out / name_jsonl, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps({k: r[k] for k in ("id", "channel", "received", "text")}, ensure_ascii=False) + "\n")
    with open(out / name_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "channel"] + fields)
        for r in rows:
            w.writerow([r["id"], r["channel"]] + ["" if r["gold"][k] is None else r["gold"][k] for k in fields])
    print(f"wrote {name_jsonl} ({len(rows)} rows) and {name_csv}")


if __name__ == "__main__":
    check_orders()
    check_repairs()
    orders = [{"id": i, "channel": c, "received": r, "text": t, "gold": dict(zip(ORDER_FIELDS, g))}
              for i, c, r, t, g in ORDERS]
    repairs = [{"id": i, "channel": c, "received": RECEIVED_HW, "text": t, "gold": dict(zip(REPAIR_FIELDS, g))}
               for i, c, t, g in REPAIRS]
    write("orders_messy.jsonl", "orders_gold.csv", orders, ORDER_FIELDS, OUT_UPLOAD)
    write("repair_notes.jsonl", "repair_gold.csv", repairs, REPAIR_FIELDS, OUT_UPLOAD)
