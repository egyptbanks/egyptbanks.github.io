# -*- coding: utf-8 -*-
# IDB early-redemption penalty tables, from the official deposits/certificates page
# https://www.idb.com.eg/الخدمات/خدمات-الأفراد/الحسابات-والودائع/الودائع-والشهادات/
# Preview only until the user says "انشر".
import json, io

DEV = "الاسترداد بعد 6 أشهر. عند الاسترداد قبل الاستحقاق يُعاد احتساب العائد المستحق على الشهور الكاملة المنقضية فقط، بسعر الشهادة ناقص هامش (خصم من العائد لا من أصل المبلغ): 2% في الستة أشهر المكملة للسنة الأولى، ثم 1.75% في السنة الثانية، ثم 1% من السنة الثالثة حتى الخامسة"
USD = "الاسترداد بعد 6 أشهر؛ وغرامة الاسترداد 1.20% من الشهر السابع حتى تاريخ الاستحقاق"
STAR = "الاسترداد بعد 6 أشهر؛ وغرامة الاسترداد 8.00% من الشهر السابع حتى نهاية السنة الأولى، و7.00% خلال السنة الثانية، و6.00% خلال السنة الثالثة"
TD = "يمكن استرداد الوديعة قبل نهايتها وفق قواعد الاسترداد المطبقة بالبنك، دون جدول نسب منشور على الصفحة"

TARGET = {
 "idb-development-3y-var": DEV,
 "idb-development-5y-var": DEV,
 "idb-ikhtiyarak-3y": STAR,
 "idb-star-3y": STAR,
 "idb-td": TD,
 "usd-idb-development-3y": USD,
}

EN = {
 "الاسترداد بعد # أشهر؛ وقبل الاستحقاق يُحتسب العائد على الشهور الكاملة بسعر الشهادة ناقص هامش #% في الستة أشهر المكملة للسنة الأولى، ثم #% في السنة الثانية، ثم #% من السنة الثالثة حتى الخامسة":
   "Redemption after # months; before maturity the return is paid on full months at the certificate rate less a margin of #% in the six months completing year one, then #% in year two, then #% from year three to year five",
 "الاسترداد بعد # أشهر؛ وغرامة الاسترداد #% من الشهر السابع حتى تاريخ الاستحقاق":
   "Redemption after # months; early-redemption penalty #% from the seventh month to maturity",
 "الاسترداد بعد # أشهر؛ وغرامة الاسترداد #% من الشهر السابع حتى نهاية السنة الأولى، و#% خلال السنة الثانية، و#% خلال السنة الثالثة":
   "Redemption after # months; early-redemption penalty #% from the seventh month to the end of year one, #% in year two, #% in year three",
 "يمكن استرداد الوديعة قبل نهايتها وفق قواعد الاسترداد المطبقة بالبنك، دون جدول نسب منشور على الصفحة":
   "The deposit can be redeemed before maturity under the bank's redemption rules; the page publishes no penalty table",
}

for path in ("preview/egp_extra.json", "preview/usd.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d.get("products", []):
        if p.get("id") in TARGET and p.get("redemption") != TARGET[p["id"]]:
            print(path, p["id"], "was:", (p.get("redemption") or "NONE")[:40])
            p["redemption"] = TARGET[p["id"]]
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))

m = json.load(io.open("scripts/en_data_map.json", encoding="utf-8"))
added = 0
for k, v in EN.items():
    if k not in m:
        m[k] = v; added += 1
io.open("scripts/en_data_map.json", "w", encoding="utf-8").write(json.dumps(m, ensure_ascii=False, indent=1))
print("en keys added", added)
