# -*- coding: utf-8 -*-
# AAIB short-term deposits: official page publishes tenors/currencies but no rate -> "غير متاح".
# Approved by the user 4 Dec 2026 ("انشر بغير متاح").
import json, io

PROD = {
 "id": "dep-aaib-short-term",
 "bankId": "AAIB",
 "category": "deposits",
 "name": "الودائع قصيرة الأجل",
 "rateType": "variable",
 "rateTypeLabel": "غير متاح",
 "headlineRate": None,
 "rateDisplay": "غير متاح (الصفحة الرسمية لا تنشر المعدل)",
 "duration": "من أسبوع إلى سنة",
 "payout": "حسب المدة المتفق عليها",
 "minAmount": "غير متاح في المصدر",
 "periodicFees": "غير متاح في المصدر",
 "sourceLabel": "صفحة المنتج الرسمية — AAIB",
 "sourceType": "نشرة رسمية",
 "sourceUrl": "https://aaib.com/deposits/short-term-deposit",
 "reviewedDate": "4 ديسمبر 2026",
 "notes": [
  "متاحة بالجنيه المصري واليورو والجنيه الإسترليني والدولار الأمريكي",
  "متاحة للأفراد والشركات",
  "مدد ثابتة من أسبوع إلى سنة مع خيارات تجديد متعددة",
  "يمكن الحصول على تسهيلات ائتمانية بضمان الوديعة"
 ],
 "subtitle": "متعددة العملات"
}

EN = {
 "الودائع قصيرة الأجل": "Short-term deposits",
 "من أسبوع إلى سنة": "One week to one year",
 "حسب المدة المتفق عليها": "Per the agreed tenor",
 "متعددة العملات": "Multiple currencies",
 "متاحة بالجنيه المصري واليورو والجنيه الإسترليني والدولار الأمريكي": "Available in EGP, EUR, GBP and USD",
 "متاحة للأفراد والشركات": "Available to individuals and companies",
 "مدد ثابتة من أسبوع إلى سنة مع خيارات تجديد متعددة": "Fixed tenors from one week to one year with several renewal options",
 "يمكن الحصول على تسهيلات ائتمانية بضمان الوديعة": "A secured facility can be obtained against the deposit",
}

for path in ("preview/egp_extra.json", "data/egp_extra.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    ids = {p["id"] for p in d["products"]}
    if PROD["id"] not in ids:
        d["products"].append(dict(PROD))
        print(path, "added")
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))

e = json.load(io.open("scripts/en_data_map.json", encoding="utf-8"))
miss = [k for k in EN if k not in e]
for k in miss:
    e[k] = EN[k]
io.open("scripts/en_data_map.json", "w", encoding="utf-8").write(json.dumps(e, ensure_ascii=False, indent=1))
print("en.json added", len(miss), "of", len(EN))
