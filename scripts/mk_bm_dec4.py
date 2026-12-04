# -*- coding: utf-8 -*-
# Banque Misr Islamic (Kenana) products: official bulletin "last distribution 30/11/2026" (Islamic-liabilities PDF, read 4 Dec 2026).
import json, io
D = "4 ديسمبر 2026"
def r4(a): return f"{a[0]}% شهري — {a[1]}% ربع سنوي — {a[2]}% نصف سنوي — {a[3]}% سنوي"
SAV = [("أكثر من 10,000 حتى 50,000 جم",("10.25","10.5","10.625","10.75")),("أكثر من 50,000 حتى 250,000 جم",("10.75","11.0","11.125","11.25")),("أكثر من 250,000 حتى 500,000 جم",("11.25","11.5","11.625","11.75")),("أكثر من 500,000 جم",("11.75","12.0","12.125","12.25"))]
PER = [("أكثر من 10,000 حتى 50,000 جم",("8.875","9.0","9.125","9.25")),("أكثر من 50,000 حتى 250,000 جم",("9.375","9.5","9.625","9.75")),("أكثر من 250,000 حتى 500,000 جم",("9.875","10.0","10.125","10.25")),("أكثر من 500,000 جم",("10.375","10.5","10.625","10.75"))]
MON = [("من 3,000 حتى 5,000 جم","9.75"),("أكثر من 5,000 حتى 50,000 جم","10.25"),("أكثر من 50,000 حتى 250,000 جم","10.75"),("أكثر من 250,000 حتى 500,000 جم","11.25"),("أكثر من 500,000 حتى مليون جم","11.75")]
DAILY = [("من 50,000 حتى 100,000 جم","9.0"),("أكثر من 100,000 حتى 500,000 جم","9.25"),("أكثر من 500,000 حتى أقل من مليون جم","12.25"),("من مليون حتى أقل من 2 مليون جم","13.25"),("من 2 مليون حتى أقل من 10 مليون جم","14.0"),("من 10 مليون حتى أقل من 30 مليون جم","14.75"),("من 30 مليون حتى أقل من 100 مليون جم","15.75"),("من 100 مليون جم فأكثر","16.0")]
def fix_src(p): p["sourceLabel"] = p["sourceLabel"].replace("28/10/2026", "30/11/2026"); p["reviewedDate"] = D
def egp(p):
    i = p["id"]
    if i == "isl-bm-kenana-savings":
        p["tiers"] = [{"label": l, "rate": r4(a)} for l, a in SAV]; p["headlineRate"] = 12.25
        p["rateDisplay"] = "من 10.25% حتى 11.75% شهرياً (12.25% سنوياً في أعلى شريحة)"
    elif i == "isl-bm-kenana-plus-periodic":
        p["tiers"] = [{"label": l, "rate": r4(a)} for l, a in PER]; p["headlineRate"] = 10.75
        p["rateDisplay"] = "من 8.875% شهرياً حتى 10.375% شهرياً (10.75% سنوياً في أعلى شريحة)"
    elif i == "isl-bm-kenana-monjez":
        p["tiers"] = [{"label": l, "rate": r + "% شهري"} for l, r in MON]; p["headlineRate"] = 11.75
        p["rateDisplay"] = "من 9.75% حتى 11.75% شهرياً"
    elif i == "isl-bm-kenana-plus-daily":
        p["tiers"] = [{"label": l, "rate": r + "% سنويًا"} for l, r in DAILY]; p["headlineRate"] = 16.0
        p["rateDisplay"] = "من 9.00% حتى 16.00% سنوياً (حسب الشريحة)"
    elif i == "isl-bm-kenana-youth":
        p["tiers"] = [{"label": "من 500 إلى 20,000 جم", "rate": "11.75% شهري — 12.00% ربع سنوي — 12.125% نصف سنوي — 12.25% سنوي"}]; p["headlineRate"] = 12.25
        p["rateDisplay"] = "11.75% شهرياً — 12.25% سنوياً"
    elif i == "isl-bm-kenana-momken":
        p["headlineRate"] = 12.75; p["rateDisplay"] = "12.75% شهرياً"
    elif i == "isl-bm-kenana-cert-quarterly":
        p["headlineRate"] = 18.5; p["rateDisplay"] = "18.50% سنوياً مع الصرف الربع سنوي"
    elif i == "isl-bm-kenana-cert-monthly":
        p["headlineRate"] = 18.6; p["rateDisplay"] = "18.60% سنوياً مع الصرف الشهري"
    else: return
    fix_src(p)
def usd(p):
    i = p["id"]
    if i == "isl-usd-bm-kenana-savings":
        p["headlineRate"] = 2.5; p["rateDisplay"] = "2.50% سنوياً (يُصرف نصف سنوي في 30/6 و31/12)"
    elif i == "isl-usd-bm-kenana-invest":
        p["headlineRate"] = 3.0; p["rateDisplay"] = "3.00% سنوياً (يُصرف نصف سنوي في 30/6 و31/12)"
    elif i == "isl-usd-bm-kenana-monjez":
        p["tiers"] = [{"label": "من 100 إلى 5,000 دولار", "rate": "2.20%"}, {"label": "أكثر من 5,000 إلى 10,000 دولار", "rate": "2.25%"}, {"label": "أكثر من 10,000 إلى 20,000 دولار", "rate": "2.30%"}]
        p["headlineRate"] = 2.3; p["rateDisplay"] = "من 2.20% حتى 2.30% سنوياً"
    elif i in ("isl-usd-bm-kenana-cert-m", "isl-usd-bm-kenana-cert-q"): pass
    else: return
    fix_src(p)
for path, fn in (("preview/egp_extra.json", egp), ("data/egp_extra.json", egp), ("preview/usd.json", usd), ("data/usd.json", usd)):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d["products"]: fn(p)
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("bm islamic updated")
