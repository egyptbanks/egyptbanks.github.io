# -*- coding: utf-8 -*-
# HDB: Super Saving, Daily Plus current, Accumulative Saving: official product pages read 4 Dec 2026 (rates are published as text tables).
import json, io
D = "4 ديسمبر 2026"
def j4(a): return f"شهري {a[0]} / ربع سنوي {a[1]} / نصف سنوي {a[2]} / سنوي {a[3]}"
SUPER = [("من 150,000 إلى 999,999 جم","10.00%"),("من 1,000,000 إلى 4,999,999 جم","12.00%"),("من 5,000,000 إلى 9,999,999 جم","13.00%"),("من 10,000,000 إلى 14,999,999 جم","14.00%"),("من 15,000,000 إلى 19,999,999 جم","14.50%"),("أكثر من 20,000,000 جم","15.50%")]
DAILY = [("من 150,000 إلى 499,999 جم","9.00%"),("من 500,000 إلى 999,999 جم","10.00%"),("من 1,000,000 إلى 4,999,999 جم","11.00%"),("من 5,000,000 إلى 9,999,999 جم","13.00%"),("من 10,000,000 إلى 19,999,999 جم","14.50%"),("أكثر من 20,000,000 جم","15.50%")]
ACC = [("من 3,000 إلى 10,000 جم",("1.50%","1.75%","1.75%","1.75%")),("من 10,001 إلى 100,000 جم",("2.50%","2.75%","3.00%","3.25%")),("من 100,001 إلى 1,000,000 جم",("3.25%","3.50%","3.75%","4.00%")),("أكثر من 1,000,000 جم",("4.25%","4.50%","4.75%","5.00%"))]
for path in ("preview/egp_extra.json", "data/egp_extra.json", "data/knowledge_base.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d["products"]:
        i = p["id"]
        if i == "hdb-super-saving":
            p["tiers"] = [{"label": l, "rate": r + " سنوياً"} for l, r in SUPER]; p["headlineRate"] = 15.5
            p["rateDisplay"] = "من 10.00% حتى 15.50% سنوياً (حسب الشريحة)"; p["rateTypeLabel"] = "حسب الشريحة"
            p["payout"] = "يومي"; p["minAmount"] = "100,000 جم لفتح الحساب، ويبدأ احتساب العائد من 150,000 جم"; p["periodicFees"] = "40 جنيهاً سنوياً"
            p["notes"] = ["العائد يُحتسب على الرصيد اليومي ويُضاف يومياً", "فتح الحساب مجاناً"]
        elif i == "hdb-dailyplus-current":
            p["tiers"] = [{"label": l, "rate": r + " سنوياً"} for l, r in DAILY]; p["headlineRate"] = 15.5
            p["rateDisplay"] = "من 9.00% حتى 15.50% سنوياً (حسب الشريحة)"; p["rateTypeLabel"] = "حسب الشريحة"
            p["payout"] = "يومي"; p["minAmount"] = "يبدأ احتساب العائد من 150,000 جم"
            p["notes"] = ["حساب جاري بعائد يُحتسب ويُصرف يومياً"]
        elif i == "hdb-accumulative-saving":
            p["tiers"] = [{"label": l, "rate": j4(a)} for l, a in ACC]; p["headlineRate"] = 5.0
            p["rateDisplay"] = "من 1.50% حتى 5.00% سنوياً (حسب الشريحة ودورية الصرف)"; p["rateTypeLabel"] = "شرائح تصاعدية"
            p["payout"] = "شهري أو ربع سنوي أو نصف سنوي أو سنوي"; p["minAmount"] = "500 جم لفتح الحساب، ويبدأ احتساب العائد من 3,000 جم"; p["periodicFees"] = "40 جنيهاً سنوياً"
            p["notes"] = ["يُحتسب العائد على أقل رصيد دائن خلال الشهر ابتداءً من الشهر التالي للإيداع", "مصاريف فتح الحساب 60 جنيهاً"]
        else: continue
        p["reviewedDate"] = D
        p.pop("rankNote", None)
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("hdb updated")
