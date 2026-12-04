# -*- coding: utf-8 -*-
# Faisal source links: drop the /ar/ prefix, which the site's firewall blocks. User approved 5 Dec 2026 00:22. Preview only.
import json, io
OLD = "https://www.faisalbank.com.eg/ar/"
NEW = "https://www.faisalbank.com.eg/"
def fix(o, n=[0]):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and v.startswith(OLD):
                o[k] = NEW + v[len(OLD):]; n[0] += 1
            else:
                fix(v, n)
    elif isinstance(o, list):
        for v in o: fix(v, n)
    return n[0]
for path in ("preview/egp_extra.json", "preview/usd.json"):
    d = json.load(io.open(path, encoding="utf-8")); c = 0
    for p in d.get("products", []):
        if (p.get("id") or "").startswith("faisal"): c += fix(p)
    ov = d.get("overrides") or {}
    for pid, v in ov.items():
        if pid.startswith("faisal"): c += fix(v)
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
    print(path, "urls replaced:", c)
