# -*- coding: utf-8 -*-
"""Official-name rule: title = bank's exact official name; descriptor goes in `subtitle`. Usage: python3 scripts/naming.py  (applies scripts/naming_map.json)"""
import json, io, re
M = json.load(io.open("scripts/naming_map.json", encoding="utf-8"))   # id -> {name, sub, en, en_sub}
mask = lambda t: re.sub(r'\d[\d,\.]*', '#', t)
ui = {}
left = set(M)
for f in ["data/knowledge_base.json", "preview/egp_extra.json", "preview/usd.json"]:
    d = json.load(io.open(f, encoding="utf-8")); ch = False
    for p in d.get("products", []):
        r = M.get(p["id"])
        if not r: continue
        left.discard(p["id"]); ch = True
        p["name"] = r["name"]
        if r.get("sub"): p["subtitle"] = r["sub"]
        else: p.pop("subtitle", None)
        ui[mask(r["name"])] = mask(r["en"])
        if r.get("sub"): ui[mask(r["sub"])] = mask(r["en_sub"])
    if ch: json.dump(d, io.open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(ui, io.open("scripts/en_naming.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("applied", len(M) - len(left), "missing", sorted(left))
