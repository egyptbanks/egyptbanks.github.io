import json, io
# HDB Golden USD certificate (usd-hdb-cd-3y): official page no longer publishes a rate.
# Standing rule: unconfirmed = غير متاح. Decision relayed by main 4 Dec 2026.
TARGET = "usd-hdb-cd-3y"
NOTE = "الصفحة الرسمية لا تنشر المعدل"
for path in ("preview/usd.json", "data/usd.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d.get("products", []):
        if p.get("id") == TARGET:
            before = (p.get("headlineRate"), p.get("rateDisplay"), bool(p.get("tiers")))
            p["headlineRate"] = None
            p["rateDisplay"] = "غير متاح (الصفحة الرسمية لا تنشر المعدل)"
            p["tiers"] = None
            p.pop("rankNote", None)
            notes = p.get("notes") or []
            if NOTE not in notes:
                notes.append(NOTE)
            p["notes"] = notes
            p["reviewedDate"] = "4 ديسمبر 2026"
            print(path, "before:", before, "after:", (p.get("headlineRate"), p.get("rateDisplay")))
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
