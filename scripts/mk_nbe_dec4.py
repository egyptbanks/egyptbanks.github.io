# -*- coding: utf-8 -*-
# NBE Extra Tawfeer + Future savings: official product pages read 4 Dec 2026.
import json, io
def j4(a): return f"شهري {a[0]} / ربع سنوي {a[1]} / نصف سنوي {a[2]} / سنوي {a[3]}"
for path in ("preview/egp_extra.json", "data/egp_extra.json", "data/knowledge_base.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d["products"]:
        if p["id"] == "nbe-acc-extra":
            p["tiers"] = [{"label": "من 50,000 إلى 500,000 جم", "rate": "شهري 13% / سنوي 14%"}, {"label": "من 500,001 إلى 2,000,000 جم", "rate": "شهري 16% / سنوي 17%"}, {"label": "أكثر من 2,000,000 جم", "rate": "شهري 17% / سنوي 18%"}]
            p["headlineRate"] = 17.0; p["rateDisplay"] = "من 13.00% حتى 18.00% سنوياً (حسب الشريحة)"; p["reviewedDate"] = "4 ديسمبر 2026"
        if p["id"] == "nbe-acc-future":
            p["tiers"] = [{"label": "حتى 3,000 جم", "rate": j4(("0%","0%","0%","0%"))},
                          {"label": "من 3,001 إلى 100,000 جم", "rate": j4(("8.25%","8.30%","8.35%","8.45%"))},
                          {"label": "من 100,001 إلى 1,000,000 جم", "rate": j4(("8.50%","8.60%","8.65%","8.75%"))}]
            p["headlineRate"] = 8.75; p["rateDisplay"] = "من 8.25% حتى 8.75% سنوياً (حسب الشريحة ودورية الصرف)"; p["reviewedDate"] = "4 ديسمبر 2026"
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("nbe updated")
# NBE small saver: official page 4 Dec 2026.
SM = [("حتى 3,000 جم","0%"),("من 3,001 إلى 30,000 جم","9.75%"),("من 30,001 إلى 50,000 جم","8.75%"),("من 50,001 إلى 100,000 جم","8.00%"),("أكثر من 100,000 جم","7.50%")]
for path in ("preview/egp_extra.json", "data/egp_extra.json", "data/knowledge_base.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d["products"]:
        if p["id"] == "nbe-acc-smallsaver":
            p["tiers"] = [{"label": l, "rate": r} for l, r in SM]; p["headlineRate"] = 9.75
            p["rateDisplay"] = "من 7.50% حتى 9.75% سنوياً (حسب الشريحة)"; p["reviewedDate"] = "4 ديسمبر 2026"
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("nbe smallsaver updated")
# NBE USD deposits: official pages read 4 Dec 2026.
V = {"usd-nbe-varied-1y": [4.76606,4.78501,4.81363,4.87156], "usd-nbe-varied-3y": [4.46606,4.48501,4.51363,4.57156]}
EV = [("أسبوع",1.00),("شهر",4.13689),("شهرين",4.19280),("3 شهور",4.24870),("6 شهور",4.51452),("9 شهور",4.61804),("سنة",4.87156)]
for path in ("preview/usd.json", "data/usd.json", "data/knowledge_base.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d["products"]:
        if p["id"] in V:
            v = V[p["id"]]
            p["tiers"] = [{"label": "صرف " + a, "rate": "%.5f%%" % b} for a, b in zip(["شهري", "ربع سنوي", "نصف سنوي", "سنوي"], v)]
            p["headlineRate"] = v[0]; p["rateDisplay"] = f"{v[0]:.5f}% سنوياً مع الصرف الشهري"; p["reviewedDate"] = "4 ديسمبر 2026"
        if p["id"] == "usd-nbe-end-of-term":
            p["tiers"] = [{"label": a, "rate": "%.5f%%" % b} for a, b in EV]
            p["headlineRate"] = 4.87156; p["rateDisplay"] = "من 1.00% حتى 4.87156% سنوياً (حسب المدة)"; p["reviewedDate"] = "4 ديسمبر 2026"
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("nbe usd updated")
