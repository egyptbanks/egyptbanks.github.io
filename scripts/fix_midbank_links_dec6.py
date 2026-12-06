# -*- coding: utf-8 -*-
# 6 Dec 2026: MIDBANK renamed the two certificate slugs ("بالجنية المصري", was "بالجنيه المصري"),
# so the source links on both cards returned 404. Verified the live pages again today
# (rates unchanged: Elite 18.00/19.00/19.25/20.00, Plus 20.50/21.00, min 100,000, effective 6 Dec 2026),
# so only the links and the review date move.
import json, io
FIX = {
 "midb-elite-3y": "https://www.midbank.com.eg/ar/personal/deposits/شهادة-ميد-إيليت-الثلاثية-ذات-العائد-الثابت-بالجنية-المصري/",
 "midb-plus-3y":  "https://www.midbank.com.eg/ar/personal/deposits/شهادة-ميد-بلس-الثلاثية-ذات-العائد-المتغير-بالجنية-المصري/",
}
for path in ("preview/egp_extra.json", "data/egp_extra.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    n = 0
    for p in d["products"]:
        if p.get("id") in FIX:
            p["sourceUrl"] = FIX[p["id"]]
            p["reviewedDate"] = "6 ديسمبر 2026"
            n += 1
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
    print(path, "patched", n)
