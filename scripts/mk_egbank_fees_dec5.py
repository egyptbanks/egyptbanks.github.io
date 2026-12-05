# -*- coding: utf-8 -*-
# EGBANK redemption fees by year, read on the official deposits page (cloud browser, config-c) 5 Dec 2026. Preview only.
A3 = "لا يجوز استرداد الشهادة قبل مرور 6 أشهر من تاريخ الربط؛ وبعد ذلك تُطبق رسوم استرداد حسب السنة: 7.00% في السنة الأولى، و6.00% في السنة الثانية، و5.00% في السنة الثالثة (منشورة في صفحة البنك)."
A5 = "لا يجوز استرداد الشهادة قبل مرور 6 أشهر من تاريخ الربط؛ وبعد ذلك تُطبق رسوم استرداد حسب السنة: 5.00% في السنة الأولى، ثم 4.00%، 3.00%، 2.00%، 1.00% في السنوات الثانية إلى الخامسة (منشورة في صفحة البنك)."
AME = "لا يجوز استرداد الشهادة قبل مرور 6 أشهر من تاريخ الربط؛ وبعد ذلك تُطبق رسوم استرداد حسب السنة: 9.00% في السنة الأولى، و7.00% في السنة الثانية، و5.00% في السنة الثالثة (منشورة في صفحة البنك)."
APR = "لا يجوز استرداد الشهادة قبل مرور 6 أشهر من تاريخ الربط؛ وبعد ذلك تُطبق رسوم استرداد حسب السنة: 8.00% في السنة الأولى، و7.00% في السنة الثانية، و6.00% في السنة الثالثة (منشورة في صفحة البنك)."
ATH = "لا يجوز استرداد الشهادة قبل مرور 6 أشهر من تاريخ الربط؛ وبعد ذلك تُحسب رسوم الاسترداد كنسبة من إجمالي العائد: 75% من الشهر السابع حتى نهاية السنة الأولى، و65% في السنة الثانية، و55% في السنة الثالثة (منشورة في صفحة البنك)."
MAP = {"egbank-cd-now-3y": A3, "egbank-cd-5y": A5, "egbank-mega-saving-3y": AME, "egbank-premium-3y": APR, "egbank-tharwa-plus-3y": ATH}
EN = {
 A3: "The certificate cannot be redeemed before # months from the booking date; after that, redemption fees apply by year: #% in the first year, #% in the second year and #% in the third year (as published on the bank's page).",
 A5: "The certificate cannot be redeemed before # months from the booking date; after that, redemption fees apply by year: #% in the first year, then #%, #%, #% and #% in the second to fifth years (as published on the bank's page).",
 AME: "The certificate cannot be redeemed before # months from the booking date; after that, redemption fees apply by year: #% in the first year, #% in the second year and #% in the third year (as published on the bank's page).",
 APR: "The certificate cannot be redeemed before # months from the booking date; after that, redemption fees apply by year: #% in the first year, #% in the second year and #% in the third year (as published on the bank's page).",
 ATH: "The certificate cannot be redeemed before # months from the booking date; after that, redemption fees are a share of total interest: #% from the seventh month to the end of the first year, #% in the second year and #% in the third year (as published on the bank's page).",
}
DATE = "5 ديسمبر 2026"
import json, io, re
mask = lambda s: re.sub(r"\d+(?:\.\d+)?", "#", s)
for path in ("preview/egp_extra.json", "preview/usd.json"):
    d = json.load(io.open(path, encoding="utf-8")); n = 0
    for p in d.get("products", []):
        if p.get("id") in MAP:
            p["redemption"] = MAP[p["id"]]; p["reviewedDate"] = DATE; n += 1
    for pid, v in (d.get("overrides") or {}).items():
        if pid in MAP:
            v["redemption"] = MAP[pid]; v["reviewedDate"] = DATE; n += 1
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
    print(path, n)
m = json.load(io.open("scripts/en_data_map.json", encoding="utf-8")); ok = 0
for ar, en in EN.items():
    k = mask(ar)
    assert k.count("#") == en.count("#"), (k.count("#"), en.count("#"), en[:60])
    m[k] = en; ok += 1
io.open("scripts/en_data_map.json", "w", encoding="utf-8").write(json.dumps(m, ensure_ascii=False, indent=1))
print("en strings", ok)
