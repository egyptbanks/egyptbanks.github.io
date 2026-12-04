# -*- coding: utf-8 -*-
# MIDBANK redemption terms, read in the cloud browser (config-c) 5 Dec 2026 00:10-00:12 Cairo. Preview only.
import json, io, re
CERT_AR = "لا يمكن استرداد الشهادة قبل مرور 6 أشهر من تاريخ اليوم التالي للشراء، ويتم الاسترداد وفقاً لجدول الاسترداد المعلن من البنك."
CERT_EN = "The certificate cannot be redeemed before 6 months from the day after purchase; redemption follows the redemption schedule announced by the bank."
TD_AR = "يمكن سحب جزء من الوديعة أثناء سريانها دون المساس بباقي قيمتها، ويستمر الجزء المتبقي بنفس السعر حتى تاريخ الاستحقاق."
TD_EN = "Part of the deposit can be withdrawn during its term without affecting the rest of its value; the remainder keeps the same rate until maturity."
MAP = {"midb-cashnow-3y":CERT_AR,"midb-elite-3y":CERT_AR,"midb-master-3y":CERT_AR,"midb-plus-3y":CERT_AR,"midb-smart-3y":CERT_AR,
       "usd-midb-cd-3y":CERT_AR,"usd-midb-cd-5y":CERT_AR,"midb-td-egp":TD_AR,"usd-midb-td":TD_AR}
DATE = "5 ديسمبر 2026"
for path in ("preview/egp_extra.json","preview/usd.json"):
    d = json.load(io.open(path, encoding="utf-8")); n = 0
    for p in d.get("products", []):
        if p.get("id") in MAP:
            p["redemption"] = MAP[p["id"]]; p["reviewedDate"] = DATE; n += 1
    ov = d.get("overrides", {})
    for pid in MAP:
        if pid in ov:
            ov[pid]["redemption"] = MAP[pid]; ov[pid]["reviewedDate"] = DATE; n += 1
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
    print(path, n)
mask = lambda s: re.sub(r"\d+(?:\.\d+)?", "#", s)
m = json.load(io.open("scripts/en_data_map.json", encoding="utf-8"))
m[mask(CERT_AR)] = CERT_EN; m[mask(TD_AR)] = TD_EN
io.open("scripts/en_data_map.json", "w", encoding="utf-8").write(json.dumps(m, ensure_ascii=False, indent=1))
