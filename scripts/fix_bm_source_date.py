# 22 Dec 2026 (Mohamed, via main): BM's official bulletin (https://www.banquemisr.com/-/media/Interest-rates/Interest-rates-AR.pdf)
# is now the 20 December 2026 issue. A page whose published figures match that issue must cite it, not the 13
# December issue. Only products verified against the 20 Dec PDF go in VERIFIED below.
import json, os
VERIFIED = {
    # dep-bm-flexplus-12m: Private 17.50 / Elite 17.25 / VIP 17.00 / Individual 16.75 - identical in the 20 Dec PDF
    "dep-bm-flexplus-12m",
}
OLD, NEW = "(13 ديسمبر 2026)", "(20 ديسمبر 2026)"
def rows(d):
    p = d.get("products")
    return p if isinstance(p, list) else list(p.values())
n = 0
for f in ("data/egp_extra.json", "preview/egp_extra.json", "data/egp_extra/BM.json", "preview/egp_extra/BM.json"):
    if not os.path.exists(f):
        continue
    d = json.load(open(f, encoding="utf-8"))
    for p in rows(d):
        if p.get("id") in VERIFIED and OLD in str(p.get("sourceLabel") or ""):
            p["sourceLabel"] = str(p["sourceLabel"]).replace(OLD, NEW)
            p["reviewedDate"] = "22 ديسمبر 2026"
            n += 1
    # the overrides table wins over the row when mk_pages merges the tree, so it carries the same fix
    for pid in VERIFIED:
        o = (d.get("overrides") or {}).get(pid)
        if o and OLD in str(o.get("sourceLabel") or ""):
            o["sourceLabel"] = str(o["sourceLabel"]).replace(OLD, NEW)
            o["reviewedDate"] = "22 ديسمبر 2026"
            n += 1
    json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("bm source date updated:", n)
