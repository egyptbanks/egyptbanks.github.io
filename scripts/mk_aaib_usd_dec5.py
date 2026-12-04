# -*- coding: utf-8 -*-
# AAIB USD short-term deposit: official page read 5 Dec 2026 (browser, config-h).
# The page lists tenors one week to one year and currencies EGP/EUR/GBP/USD but publishes no rates,
# so the product is added with "غير متاح" for the rate and the calculator closed (calcNA).
import json, io

NEW = {
 "id": "usd-aaib-short-deposit",
 "bankId": "AAIB",
 "category": "deposits",
 "name": "وديعة قصيرة الأجل بالدولار — العربي الأفريقي",
 "rateType": "fixed",
 "rateTypeLabel": "غير متاح",
 "headlineRate": None,
 "rateDisplay": "غير متاح (الصفحة الرسمية تذكر المدد والعملات ولا تنشر نسبة)",
 "duration": "من أسبوع إلى سنة",
 "payout": "غير متاح في المصدر",
 "minAmount": "غير متاح في المصدر",
 "periodicFees": "غير متاح في المصدر",
 "sourceLabel": "صفحة المنتج الرسمية — AAIB",
 "sourceType": "نشرة رسمية",
 "sourceUrl": "https://aaib.com/deposits/short-term-deposit",
 "reviewedDate": "5 ديسمبر 2026",
 "notes": [
  "مدد من أسبوع إلى سنة مع خيارات تجديد متعددة",
  "متاحة بالجنيه المصري واليورو والجنيه الإسترليني والدولار",
  "للأفراد والشركات",
  "يمكن الحصول على تسهيل مضمون بهذه الوديعة"
 ],
 "calcNA": True,
 "tiers": None,
 "rankNote": "أساس الترتيب: غير متاح (الصفحة الرسمية لا تنشر نسبة)",
 "subtitle": "بالدولار الأمريكي"
}

path = "preview/usd.json"
d = json.load(io.open(path, encoding="utf-8"))
ids = {p["id"] for p in d["products"]}
if NEW["id"] in ids:
    for i, p in enumerate(d["products"]):
        if p["id"] == NEW["id"]:
            d["products"][i] = NEW
    print("updated")
else:
    d["products"].append(NEW)
    print("added")
io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("total usd products", len(d["products"]))
