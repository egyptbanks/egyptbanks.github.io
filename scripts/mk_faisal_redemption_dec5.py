# -*- coding: utf-8 -*-
# Faisal Islamic Bank redemption terms, read on the official English pages via cloud browser (config-b) 5 Dec 2026 00:15-00:18 Cairo. Preview only.
F4 = "يمكن استرداد الشهادة قبل تاريخ الاستحقاق بعد مرور 6 أشهر على الأقل من تاريخ الشراء، دون أي خصم من قيمة الشهادة."
F3 = "يمكن استرداد قيمة الشهادة قبل تاريخ الاستحقاق بعد مرور 6 أشهر على الأقل من تاريخ الشراء، وفقاً للائحة الاسترداد المعلنة من البنك."
MAP = {"faisal-4y": F4, "faisal-3y": F3, "faisal-izdihar-5y": F3}
DATE = "5 ديسمبر 2026"
import json, io, re
for path in ("preview/egp_extra.json","preview/usd.json"):
    d = json.load(io.open(path, encoding="utf-8")); n = 0
    for p in d.get("products", []):
        if p.get("id") in MAP:
            p["redemption"] = MAP[p["id"]]; p["reviewedDate"] = DATE; n += 1
    ov = d.get("overrides", {})
    for pid in MAP:
        if pid in ov:
            ov[pid]["redemption"] = MAP[pid]; ov[pid]["reviewedDate"] = DATE; n += 1
    io.open(path,"w",encoding="utf-8").write(json.dumps(d,ensure_ascii=False,indent=1))
    print(path, n)
mask = lambda s: re.sub(r"\d+(?:\.\d+)?", "#", s)
m = json.load(io.open("scripts/en_data_map.json", encoding="utf-8"))
m[mask(F4)] = "The certificate can be redeemed before maturity after at least 6 months from the purchase date, with no deduction from the certificate's value."
m[mask(F3)] = "The certificate value can be redeemed before maturity after at least 6 months from the purchase date, in accordance with the bank's announced redemption rules."
io.open("scripts/en_data_map.json","w",encoding="utf-8").write(json.dumps(m,ensure_ascii=False,indent=1))
