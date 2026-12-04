# -*- coding: utf-8 -*-
# HDB Golden USD certificate: user approved publishing the published rates (شهري 3.85% / ربع سنوي 4.05%)
# and the redemption schedule (2% / 1.5% / 1.25%) - official page read 5 Dec 2026, user said "انشر" 01:08.
import json, io

RATE = "شهري 3.85% — ربع سنوي 4.05% (عائد ثابت طوال مدة الشهادة)"
RED = ("يمكن استرداد الشهادة بعد مرور 6 أشهر من تاريخ الشراء مع خصم نسبة من سعر العائد: "
       "2.00% من بعد 6 أشهر حتى نهاية السنة الأولى، و1.50% في السنة الثانية، و1.25% في السنة الثالثة "
       "(جدول الاسترداد المنشور في صفحة البنك).")
TIERS = [{"label": "صرف شهري", "rate": "3.85%"}, {"label": "صرف ربع سنوي", "rate": "4.05%"}]
NOTES = ["تُجدد تلقائياً ما لم يفد العميل برغبته في عدم التجديد",
         "الاسترداد بعد 6 أشهر من الشراء",
         "أسعار العائد منشورة في جدول الصفحة: شهري 3.85% وربع سنوي 4.05%"]
DATE = "5 ديسمبر 2026"

for path in ("preview/usd.json",):
    d = json.load(io.open(path, encoding="utf-8"))
    n = 0
    for p in d.get("products", []):
        if p["id"] == "usd-hdb-cd-3y":
            p["headlineRate"] = 4.05
            p["rateDisplay"] = RATE
            p["tiers"] = TIERS
            p["redemption"] = RED
            p["notes"] = NOTES
            p["reviewedDate"] = DATE
            n += 1
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
    print(path, "patched", n)
