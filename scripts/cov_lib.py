# -*- coding: utf-8 -*-
# Shared helpers for completeness-audit batches (preview only). Adds products to preview/egp_extra.json / usd.json idempotently.
import json, io
REV = "4 ديسمبر 2026"
def P(bank, id, cat, name, src_label, src_url, rate, disp, dur, payout, minamt, notes=None, **k):
    d = dict(id=id, bankId=bank, category=cat, name=name, rateType=k.pop("rateType", "fixed"), rateTypeLabel=k.pop("rateTypeLabel", "ثابت"),
             headlineRate=rate, rateDisplay=disp, duration=dur, payout=payout, minAmount=minamt, periodicFees="غير متاح في المصدر",
             sourceLabel=src_label, sourceType="نشرة رسمية", sourceUrl=src_url, reviewedDate=REV, notes=notes or [], calcNA=True)
    d.update(k); return d
def tiers(rows): return [{"label": l, "rate": f"{r:.2f}% سنوياً"} for l, r in rows]
def save(egp=(), usd=()):
    for path, items in (("preview/egp_extra.json", egp), ("preview/usd.json", usd)):
        if not items: continue
        d = json.load(io.open(path, encoding="utf-8")); have = {p["id"]: i for i, p in enumerate(d["products"])}
        for p in items:
            if p["id"] in have: d["products"][have[p["id"]]] = p
            else: d["products"].append(p)
        io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
    print("saved", len(egp), "egp", len(usd), "usd")
