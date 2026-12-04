# -*- coding: utf-8 -*-
# EBANK re-verified 4 Dec 2026 against ebank.com.eg/market-updates (page dated 3 Dec 2026).
# Only change: USD "El-Motamyeza" variable CD index rates (1M 4.85441, 3M 4.95743). All other EBANK numbers matched.
import json, io
OLD = "الأرقام كما هي مطبوعة في صفحة Market Updates بتاريخ 30 نوفمبر 2026"
NEW = "الأرقام كما هي مطبوعة في صفحة Market Updates بتاريخ 3 ديسمبر 2026"
for path in ("preview/egp_extra.json", "preview/usd.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d["products"]:
        if p["bankId"] != "EBANK": continue
        p["notes"] = [NEW if n == OLD else n for n in p.get("notes", [])]
        p["reviewedDate"] = "4 ديسمبر 2026"
        if p["id"] == "usd-ebank-motamyeza-3y":
            p["headlineRate"] = 4.95743
            p["rateDisplay"] = "حتى 4.95743% سنوياً"
            p["tiers"] = [{"label": "شهري", "rate": "4.85441% سنوياً"}, {"label": "كل 3 أشهر", "rate": "4.95743% سنوياً"}]
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
p = "scripts/en_round4.json"
e = json.load(io.open(p, encoding="utf-8"))
e["pairs"].update({
 NEW: "Figures as printed on the Market Updates page dated 3 Dec 2026",
 "حتى 4.95743% سنوياً": "Up to 4.95743% per year",
 "4.85441% سنوياً": "4.85441% per year",
 "4.95743% سنوياً": "4.95743% per year",
})
json.dump(e, io.open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("ebank ok")
