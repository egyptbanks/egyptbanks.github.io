# -*- coding: utf-8 -*-
# Audit round (master prompt phases C/D): stamp reviewedDate for products re-verified product-by-product against the bank's official page/sheet.
# usage: python3 scripts/mark_verified.py "4 ديسمبر 2026" ADCB KFH
import json, io, sys
date, banks = sys.argv[1], set(sys.argv[2:])
for path in ("preview/egp_extra.json", "preview/usd.json", "data/knowledge_base.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    n = 0
    for p in d["products"]:
        if p["bankId"] in banks and p.get("reviewedDate") != date:
            p["reviewedDate"] = date; n += 1
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
    print(path, n)
