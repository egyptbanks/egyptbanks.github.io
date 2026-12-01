# Expected-return enablement (preview). Idempotent. Run BEFORE mk_en.py in the UI pipeline.
# The round-3/4 generators flagged every added product calcNA=True (blanket default). A product keeps calcNA only when the
# official source gives no usable number: no rate, or a bare ceiling ("up to X%") with no tiers, or a rate net of an unpublished deduction.
import json, re
CEIL = re.compile(r"حتى|يصل|لا يقل|غير منشور|دون")
KEEP = {"nbe-aman", "nbe-inv-c"}
UPFRONT = {"ub-upfront": [{"label": None, "pct": 40}],
           "kfh-mostakbal": [{"label": "3 سنوات", "pct": 34}, {"label": "4 سنوات", "pct": 39}]}
n_clear = n_keep = 0
for path in ("preview/egp_extra.json", "preview/usd.json"):
    d = json.load(open(path, encoding="utf-8"))
    for p in d["products"]:
        if p["id"] in UPFRONT: p["upfrontPct"] = UPFRONT[p["id"]]
        if not p.get("calcNA"): continue
        hr = p.get("headlineRate")
        ok = isinstance(hr, (int, float)) and hr > 0
        if p["id"] in KEEP or not ok or (not p.get("tiers") and CEIL.search(p.get("rateDisplay", ""))):
            n_keep += 1; continue
        p.pop("calcNA"); n_clear += 1
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("fix_calc cleared", n_clear, "kept NA", n_keep)
