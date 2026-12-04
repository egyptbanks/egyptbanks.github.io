# -*- coding: utf-8 -*-
# SCB Islamic USD sukuk wakala: official page (updated rates) read 4 Dec 2026.
import json, io
terms = ["شهر", "3 شهور", "6 شهور", "سنة"]
bands = [("من 100 إلى 49,999 دولار", [2.83689, 2.4487, 2.61452, 2.32156]), ("من 50,000 إلى 149,999 دولار", [2.88689, 2.4987, 2.66452, 2.37156]),
         ("من 150,000 إلى 299,999 دولار", [2.93689, 2.5487, 2.71452, 2.42156]), ("من 300,000 إلى 499,999 دولار", [2.98689, 2.5987, 2.76452, 2.47156]),
         ("من 500,000 دولار فأكثر", [3.03689, 2.6487, 2.81452, 2.52156])]
for path in ("preview/usd.json", "data/usd.json", "data/knowledge_base.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d["products"]:
        if p["id"] in ("usd-scb-sukuk-wakala", "isl-usd-scb-sukuk-wakala"):
            p["tiers"] = [{"label": f"{b} — {t}", "rate": f"{r[i]:.5f}%"} for b, r in bands for i, t in enumerate(terms)]
            p["headlineRate"] = 3.03689
            p["rateDisplay"] = "من 2.32156% حتى 3.03689% سنوياً (حسب المدة والمبلغ)"
            p["reviewedDate"] = "4 ديسمبر 2026"
            print(path, p["id"])
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
