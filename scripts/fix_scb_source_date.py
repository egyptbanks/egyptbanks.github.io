# 22 Dec 2026 (Mohamed, via main): every SCB rates page now prints «تم تحديثها فى: 22/12/2026 06:50 AM». Each of the
# 15 SCB products citing the 13/12 issue was checked against those four pages and every published rate is still
# printed there, so only the source line and the review date move. No number changes.
import json, os, re
DATE_OLD = "13/12/2026"
FILES = ("data/egp_extra.json", "preview/egp_extra.json", "data/egp_extra/SCB.json", "preview/egp_extra/SCB.json")
def rows(d):
    p = d.get("products")
    return p if isinstance(p, list) else list(p.values())
n = 0
for f in FILES:
    if not os.path.exists(f):
        continue
    d = json.load(open(f, encoding="utf-8"))
    for p in rows(d):
        lab = str(p.get("sourceLabel") or "")
        if p.get("bankId") == "SCB" and DATE_OLD in lab:
            p["sourceLabel"] = re.sub(r"13/12/2026 \d{2}:\d{2}", "22/12/2026 06:50", lab)
            p["reviewedDate"] = "22 ديسمبر 2026"
            n += 1
    for pid, o in (d.get("overrides") or {}).items():
        lab = str(o.get("sourceLabel") or "")
        if DATE_OLD in lab:
            o["sourceLabel"] = re.sub(r"13/12/2026 \d{2}:\d{2}", "22/12/2026 06:50", lab)
            o["reviewedDate"] = "22 ديسمبر 2026"
            n += 1
    json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("scb source date updated:", n)
