# -*- coding: utf-8 -*-
# SAIB Ahlan deposit: official time-deposits page read 4 Dec 2026 (tiers changed; 50M tier no longer listed).
import json, io
T = [("شهر — شريحة 1.5 مليون جم","15.50"),("شهر — شريحة 5 ملايين جم","16.50"),("شهر — شريحة 20 مليون جم","16.75"),
     ("3 شهور","16.00"),("6 شهور","16.50"),("12 شهر (شهري)","15.75"),("12 شهر (آخر المدة)","16.75")]
for path in ("preview/egp_extra.json","data/knowledge_base.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d["products"]:
        if p["id"] == "dep-saib-ahlan":
            p["tiers"] = [{"label": l, "rate": r + "% سنويًا"} for l, r in T]
            p["headlineRate"] = 16.0
            p["rateDisplay"] = "حتى 16.75% سنوي (12 شهر، آخر المدة)"
            p["reviewedDate"] = "4 ديسمبر 2026"
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("saib ahlan updated")
# SAIB Flexi Save: official saving-accounts page read 4 Dec 2026 (tiers differ from earlier data).
FT = [("من 15,000 إلى 149,999 جم","13.50"),("من 150,000 إلى 999,999 جم","15.75"),("من 1,000,000 إلى 1,499,999 جم","16.25"),
      ("من 1,500,000 إلى 4,999,999 جم","16.75"),("من 5,000,000 إلى 249,999,999 جم","17.50"),("من 250,000,000 جم فأكثر","18.50")]
for path in ("preview/egp_extra.json","data/egp_extra.json","data/knowledge_base.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d["products"]:
        if p["id"] == "saib-flexi-save":
            p["tiers"] = [{"label": l, "rate": r + "% سنوياً"} for l, r in FT]
            p["headlineRate"] = 18.5
            p["rateDisplay"] = "من 13.50% حتى 18.50% سنوياً (حسب الشريحة)"
            p["reviewedDate"] = "4 ديسمبر 2026"
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("saib flexi updated")
