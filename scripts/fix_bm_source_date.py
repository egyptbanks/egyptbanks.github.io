# 22 Dec 2026 (Mohamed, via main): BM's official bulletin (https://www.banquemisr.com/-/media/Interest-rates/Interest-rates-AR.pdf)
# is now the 20 December 2026 issue. A page whose published figures match that issue must cite it, not the 13
# December issue. Only products verified against the 20 Dec PDF go in VERIFIED below.
import json, os
VERIFIED = {
    "bm-aman-misryeen",
    "bm-cumulative-3y",
    "bm-ibn-misr-annual",
    "bm-ibn-misr-monthly",
    "bm-monjez-savings",
    "bm-mumken-savings",
    "bm-payroll-plus",
    "bm-pensioner-current",
    "bm-qemma",
    "bm-regular-savings",
    "bm-super-cash-current",
    "bm-super-cash-saving",
    "bm-triple-variable-monthly",
    "bm-youth-savings",
    "dep-bm-egp-td-01",
    "dep-bm-egp-td-02",
    "dep-bm-egp-td-03",
    "dep-bm-egp-td-04",
    "dep-bm-egp-td-05",
    "dep-bm-egp-td-06",
    "dep-bm-egp-td-07",
    "dep-bm-egp-td-08",
    "dep-bm-egp-td-09",
    "dep-bm-egp-td-10",
    "dep-bm-egp-td-11",
    "dep-bm-flexplus-6m-end",
    "dep-bm-flexplus-6m-monthly",
    "dep-bm-flexplus-6m-upfront",
    "dep-bm-flexplus-9m-monthly",
    "dep-bm-flexplus-9m-upfront",
    # bm-youmati-certificate is NOT here: the 20 Dec bulletin does not print it at all (our 20.00% is from
    # the 13 Dec issue), so its source line stays until the bank says what happened to it.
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
