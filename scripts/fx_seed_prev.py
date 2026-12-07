"""One-off seed: derive each BM banknote rate's last DIFFERENT recorded value from the git history of data/knowledge_base.json (all values came from the official BM bulletin)."""
import json, subprocess
revs = subprocess.check_output(["git","log","--reverse","--format=%H","--","data/knowledge_base.json"], text=True).split()
prev = {}; last = {}
for r in revs:
    try: kb = json.loads(subprocess.check_output(["git","show",f"{r}:data/knowledge_base.json"], text=True, stderr=subprocess.DEVNULL))
    except Exception: continue
    for c in kb.get("fxRates", {}).get("BM", {}).get("currencies", []):
        p = c.get("cash") or {}
        for f in ("buy","sell"):
            v = p.get(f)
            try: float(v)
            except Exception: continue
            k = (c["code"], f)
            if k in last and float(last[k]) != float(v): prev[k] = last[k]
            last[k] = v
kb = json.load(open("data/knowledge_base.json"))
n = 0
for c in kb["fxRates"]["BM"]["currencies"]:
    for f in ("buy","sell"):
        if (c["code"], f) in prev:
            c.setdefault("prev", {}).setdefault("cash", {})[f] = prev[(c["code"], f)]; n += 1
json.dump(kb, open("data/knowledge_base.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("seeded", n, len(revs))
