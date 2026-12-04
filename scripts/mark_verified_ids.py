# -*- coding: utf-8 -*-
# Stamp reviewedDate for specific product ids verified against official pages.
# usage: python3 scripts/mark_verified_ids.py "4 ديسمبر 2026" id1 id2 ...
import json, io, sys
date, ids = sys.argv[1], set(sys.argv[2:])
for path in ("preview/egp_extra.json", "preview/usd.json", "data/knowledge_base.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    n = []
    for p in d.get("products", []):
        if p.get("id") in ids and p.get("reviewedDate") != date:
            p["reviewedDate"] = date; n.append(p["id"])
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
    print(path, n)
