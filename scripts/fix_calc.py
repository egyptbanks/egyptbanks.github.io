# Expected-return enablement (preview). Idempotent. Run BEFORE mk_en.py in the UI pipeline.
# The round-3/4 generators flagged every added product calcNA=True (blanket default). A product keeps calcNA only when the
# official source gives no usable number: no rate, or a bare ceiling ("up to X%") with no tiers, or a rate net of an unpublished deduction.
import json, re
CEIL = re.compile(r"حتى|يصل|لا يقل|غير منشور|دون")
KEEP = {"midb-saving","midb-prime-saving","midb-current-365","midb-td-egp","usd-midb-td","midb-smart-3y","midb-cashnow-3y","abk-short-term-deposit","abk-monthly-deposit","usd-egbank-cd-3y","abk-current-yield","egbank-super-savings","egbank-step-up","egbank-mint-savings","egbank-current-yield","usd-egbank-current-yield","arab-elite-savings", "arab-elite-current", "arab-digital-td", "nbe-aman", "nbe-inv-c", "fab-digital-esaver", "fab-daily-saver", "fab-stepup-plus", "fab-stepup", "fab-interest-current", "awb-wafa-daily", "awb-wafa-premium", "awb-wafa-saver", "awb-wafa-current","qnb-everyday-cash","qnb-tawfeer-plus"}  # FAB tiered: calculator off until the bank confirms how tiers apply (user 4 Dec)
UPFRONT = {"ub-pdf-td-upfront": [{"label": "12 شهراً", "pct": 12}, {"label": "18 شهراً", "pct": 18.5}],
           "ub-upfront": [{"label": None, "pct": 40}],
           "kfh-mostakbal": [{"label": "3 سنوات", "pct": 34}, {"label": "4 سنوات", "pct": 39}]}
PAY = re.compile(r"^(صرف |كل )?(يومي|شهري|ربع سنوي|نصف سنوي|سنوي|\d+ أشهر|عند الاستحقاق)")
n_clear = n_keep = n_pick = 0
for path in ("preview/egp_extra.json", "preview/usd.json"):
    d = json.load(open(path, encoding="utf-8"))
    for p in d["products"]:
        if p["id"] in UPFRONT:
            p["upfrontPct"] = UPFRONT[p["id"]]
            p["headlineRate"] = None  # a percent of face value paid once is not an annual rate: no ranking as "top"
            if p["id"] == "kfh-mostakbal": p["rateDisplay"] = "34% من قيمة الشهادة مقدماً (3 سنوات)، 39% (4 سنوات)"
            p["rankNote"] = "أساس الترتيب: غير متاح لأن العائد نسبة من قيمة الشهادة تُدفع مرة واحدة مقدماً وليس معدلاً سنوياً"
            p.pop("calcNA", None); continue
        if p.get("fcEnabled"): p["calcNA"] = True  # re-evaluate on rerun
        if not p.get("calcNA"): continue
        hr = p.get("headlineRate")
        ok = isinstance(hr, (int, float)) and hr > 0
        if p["id"] in KEEP or not ok or (not p.get("tiers") and CEIL.search(p.get("rateDisplay", ""))):
            n_keep += 1; continue
        p.pop("calcNA"); p["fcEnabled"] = True; n_clear += 1
        T = p.get("tiers") or []
        if len(T) >= 2 and all(PAY.match(str(t.get("label", ""))) for t in T) and len({t.get("rate") for t in T}) > 1:
            p["pickPayout"] = True; n_pick += 1
        else: p.pop("pickPayout", None)
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("fix_calc cleared", n_clear, "kept NA", n_keep, "pickPayout", n_pick)
