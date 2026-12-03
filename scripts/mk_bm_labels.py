#!/usr/bin/env python3
"""BM cards stored in data/knowledge_base.json: point source label + review date at the 1 Dec 2026 bulletin (preview/egp_extra.json overrides only; numbers untouched).
Verified 3 Dec 2026: every rate on these cards appears in the bulletin PDF printed 1 Dec 2026 (17 pages, Interest-rates-AR.pdf)."""
import json
IDS = ["bm-ibn-misr-annual","bm-ibn-misr-monthly","bm-youmati-certificate","bm-triple-variable-monthly","bm-super-cash-saving","bm-super-cash-current","bm-cumulative-3y","dep-bm-flexplus-end","dep-bm-flexplus-monthly","dep-bm-flexplus-upfront","bm-regular-savings","bm-aman-misryeen","bm-mumken-savings","bm-monjez-savings","bm-youth-savings","bm-pensioner-current"]
LAB = "نشرة أسعار العائد الرسمية لبنك مصر (1 ديسمبر 2026)"
p = "preview/egp_extra.json"
ex = json.load(open(p, encoding="utf-8"))
for i in IDS:
    o = ex["overrides"].setdefault(i, {})
    o["sourceLabel"] = LAB; o["reviewedDate"] = "1 ديسمبر 2026"
json.dump(ex, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("overrides set", len(IDS))
