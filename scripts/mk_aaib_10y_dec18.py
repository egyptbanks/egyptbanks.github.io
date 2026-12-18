# -*- coding: utf-8 -*-
# AAIB Emerald 10-year CD, re-read 18 Dec 2026 (cloud browser, config-b):
# https://aaib.com/deposits/emerald-certificates-of-deposits
# table row 10 years: daily 10.25% | monthly 10.50% | quarterly 10.625% | semi-annual 10.75% | annual (bullet) 13.35% EAR
# Our card printed the quarterly tier as 10.63%; the bank prints 10.625%.
import json, io
DATE = "18 ديسمبر 2026"
n = 0
for path in ("preview/egp_extra.json",):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d.get("products", []):
        if p.get("id") == "aaib-emerald-10y":
            for t in p.get("tiers", []):
                if t.get("rate", "").startswith("10.63"):
                    t["rate"] = "10.625% سنوياً"
                    n += 1
            p["reviewedDate"] = DATE
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("tiers fixed:", n)
