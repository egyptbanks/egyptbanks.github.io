#!/usr/bin/env python3
"""Fail when a Banque Misr row sourced from the price bulletin cites an older
edition than scripts/bm_bulletin.py records. Islamic (Kanana) rows and rows
sourced from product pages are checked against their own document instead."""
import json, sys
from bm_bulletin import BM_BULLETIN_DATE
FILES = ("data/knowledge_base.json", "data/egp_extra.json", "data/usd.json", "data/fx.json")
bad = []
for f in FILES:
    try:
        d = json.load(open(f, encoding="utf-8"))
    except FileNotFoundError:
        continue
    for p in d.get("products", []):
        if p.get("bankId") != "BM":
            continue
        u = (p.get("sourceUrl") or "")
        if "nterest-rates-AR" not in u or "Islamic" in u:
            continue
        sl = p.get("sourceLabel") or ""
        if BM_BULLETIN_DATE not in sl:
            bad.append((p["id"], sl[:60]))
if bad:
    print("BM rows citing an older bulletin than %s:" % BM_BULLETIN_DATE)
    for i, s in bad:
        print("  %s :: %s" % (i, s))
    sys.exit(1)
print("BM bulletin dates consistent with %s" % BM_BULLETIN_DATE)
