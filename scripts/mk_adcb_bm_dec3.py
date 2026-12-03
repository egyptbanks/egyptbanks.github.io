# -*- coding: utf-8 -*-
# Confirmed official changes, 3 Dec 2026 sweep:
#  ADCB Excellency 3y: monthly 19.00%, quarterly 19.25% (daily stopped) - adcb.com.eg rates page
#  BM triple variable monthly: 20.641% (November average, bulletin dated 1 Dec 2026)
import json, io

ex_path = "preview/egp_extra.json"
ex = json.load(io.open(ex_path, encoding="utf-8"))
for p in ex["products"]:
    if p["id"] == "adcb-excellency-3y":
        p["headlineRate"] = 19.25
        p["rateDisplay"] = "شهري 19.00% — ربع سنوي 19.25%"
        p["tiers"] = [
            {"label": "صرف شهري", "rate": "19.00% سنوياً"},
            {"label": "صرف ربع سنوي", "rate": "19.25% سنوياً"},
        ]
        p["reviewedDate"] = "3 ديسمبر 2026"
json.dump(ex, io.open(ex_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

kb_path = "data/knowledge_base.json"
kb = json.load(io.open(kb_path, encoding="utf-8"))
for p in kb["products"]:
    if p["id"] == "bm-triple-variable-monthly":
        p["headlineRate"] = 20.641
        p["rateDisplay"] = "20.641% سنوياً حالياً (يُصرف شهرياً)"
        p["sourceLabel"] = "نشرة أسعار العائد الرسمية لبنك مصر (1 ديسمبر 2026)"
        p["reviewedDate"] = "3 ديسمبر 2026"
json.dump(kb, io.open(kb_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("adcb-excellency-3y, bm-triple-variable-monthly updated")
