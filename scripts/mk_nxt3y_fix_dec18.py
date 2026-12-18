# -*- coding: utf-8 -*-
# NXT 3-year fixed EGP certificate, re-read 18 Dec 2026 (cloud browser, config-b):
# https://www.banknxteg.com/personal/deposits/certificate-of-deposit/
# «شهادات الادخار الثلاثية ذات العائد الثابت بالجنية المصرى ... مدة الشهادة 3 سنوات ...
#  شهرى 19% ربع سنوى 19.25% نصف سنوي 19.75% سنوى 20.00%»
# The 18.00/18.25/18.50/18.75 block on the same page is the FOUR-year certificate (المدة: 4 سنوات),
# not this one. Correcting the 3-year card to the 3-year block.
import json, io
DATE = "18 ديسمبر 2026"
DISPLAY = "العائد السنوي الثابت حسب دورية الصرف: شهري 19.00%، ربع سنوي 19.25%، نصف سنوي 19.75%، سنوي 20.00% (وفق صفحة البنك)"
TIERS = [
    {"label": "صرف شهري", "rate": "19.00% سنوياً"},
    {"label": "صرف ربع سنوي", "rate": "19.25% سنوياً"},
    {"label": "صرف نصف سنوي", "rate": "19.75% سنوياً"},
    {"label": "صرف سنوي", "rate": "20.00% سنوياً"},
]
n = 0
for path in ("preview/egp_extra.json",):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d.get("products", []):
        if p.get("id") == "nxt-fixed-3y":
            p["tiers"] = TIERS
            p["headlineRate"] = 20.0
            p["rateDisplay"] = DISPLAY
            p["reviewedDate"] = DATE
            n += 1
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("touched", n)
m = json.load(io.open("scripts/en_data_map.json", encoding="utf-8"))
m[DISPLAY] = "Fixed annual yield by payout frequency: monthly 19.00%, quarterly 19.25%, semi-annual 19.75%, annual 20.00% (per the bank's page)"
io.open("scripts/en_data_map.json", "w", encoding="utf-8").write(json.dumps(m, ensure_ascii=False, indent=1))
print("map keys", len(m))
