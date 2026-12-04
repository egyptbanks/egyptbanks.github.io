import json, io
# ALBARAKA platinum CD: official page says variable per CBE corridor rate and publishes no margin.
# The previous "corridor - 0.50%" claim is not on the page -> replace with the neutral published wording.
NEW = "غير متاح (عائد متغير مرتبط بسعر الكوريدور المعلن من البنك المركزي، والصفحة لا تنشر الهامش)"
for path in ("preview/egp_extra.json", "data/egp_extra.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d.get("products", []):
        if p.get("id") == "baraka-platinum-3y" and p.get("rateDisplay") != NEW:
            print(path, "before:", p.get("rateDisplay"))
            p["rateDisplay"] = NEW
            p["headlineRate"] = None
            p["tiers"] = None
            print(path, "after:", p.get("rateDisplay"))
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
