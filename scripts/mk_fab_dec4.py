# -*- coding: utf-8 -*-
# FAB Misr completeness batch (4 Dec 2026) from the official conventional interest-rate PDF.
import json, io
PDF = "https://www.fabmisr.com.eg/-/media/Project/FAB2/Fab2/data/media/interest-rate/Conventional_Interest_rate.pdf"
SRC = "ملف أسعار العائد الرسمي (PDF) — بنك أبوظبي الأول مصر"
REV = "4 ديسمبر 2026"
NOTE_PDF = "الملف الرسمي لا يطبع تاريخ سريان؛ تاريخ إنشاء الملف 19 نوفمبر 2026"
def base(id, cat, name, **k):
    d = dict(id=id, bankId="FAB", category=cat, name=name, periodicFees="غير متاح في المصدر", sourceLabel=SRC, sourceType="نشرة رسمية", sourceUrl=PDF, reviewedDate=REV, calcNA=True)
    d.update(k); return d
def tiers(rows): return [{"label": l, "rate": f"{r:.2f}% سنوياً"} for l, r in rows]
def band(a, b): return f"من {a:,} إلى {b:,} جم" if b else f"{a:,} جم فأكثر"
def acct(id, name, rows, payout, minopen, calcmin, extra=None):
    paying = [(a, b, r) for a, b, r in rows if r > 0]
    hi = max(r for _, _, r in rows); lo = min(r for _, _, r in paying)
    d = base(id, "accounts", name, rateType="variable", rateTypeLabel="حسب الشريحة (أدنى رصيد شهري)", headlineRate=hi,
             rateDisplay=f"من {lo:.2f}% حتى {hi:.2f}% سنوياً (حسب الشريحة)", duration="مفتوح (مرن)", payout=payout, minAmount=minopen,
             notes=[NOTE_PDF, "لا عائد على الشرائح الأقل من أول شريحة مذكورة", "الملف لا يوضح هل الشريحة تُطبق على كامل الرصيد أم على الجزء"],
             returnBy="tier", calcMin=calcmin, tiers=tiers([(band(a, b), r) for a, b, r in paying]))
    if extra: d.update(extra)
    return d
new = [
 acct("fab-digital-esaver", "حساب توفير Digital E-saver بالجنيه المصري", [(0,9999,0),(10000,49999,3.0),(50000,99999,13.5),(100000,499999,14.0),(500000,9999999,16.25),(10000000,None,17.0)], "شهري", "غير متاح في المصدر", 10000),
 acct("fab-daily-saver", "حساب توفير Daily Saver بالجنيه المصري (صرف يومي)", [(0,99999,0),(100000,249999,7.0),(250000,499999,11.5),(500000,1999999,12.5),(2000000,4999999,14.0),(5000000,9999999,14.5),(10000000,19999999,15.0),(20000000,None,15.5)], "يومي", "غير متاح في المصدر", 100000),
 acct("fab-stepup-plus", "حساب توفير Step-Up Plus بالجنيه المصري", [(0,49999,0),(50000,99999,5.0),(100000,499999,7.0),(500000,1999999,12.0),(2000000,9999999,13.0),(10000000,None,12.0)], "شهري", "غير متاح في المصدر", 50000),
 acct("fab-stepup", "حساب توفير Step-Up بالجنيه المصري (صرف شهري)", [(0,19999,0),(20000,99999,2.0),(100000,499999,3.0),(500000,None,9.5)], "شهري", "غير متاح في المصدر", 20000,
      {"notes": [NOTE_PDF, "لا عائد على الرصيد الأقل من 20,000 جم", "الملف يعرض الحساب نفسه بصرف ربع سنوي (2.25% / 3.25% / 10.00%) وسنوي (2.50% / 3.50% / 11.00%)", "الملف لا يوضح هل الشريحة تُطبق على كامل الرصيد أم على الجزء"]}),
 acct("fab-interest-current", "حساب جاري ذو عائد متدرج بالجنيه المصري", [(0,19999,0),(20000,49999,0.5),(50000,99999,1.25),(100000,499999,1.75),(500000,999999,2.25),(1000000,None,2.5)], "شهري", "غير متاح في المصدر", 20000),
]
for id, name, who in (("fab-alaoula-women", "حساب الأولى للمرأة", "للمرأة"), ("fab-ping-youth", "حساب PING للشباب", "للشباب"), ("fab-determination", "حساب ذوي الهمم", "لذوي الهمم")):
    q = id == "fab-ping-youth"
    new.append(base(id, "accounts", name + " (توفير بالجنيه)", rateType="fixed", rateTypeLabel="ثابت", headlineRate=5.0, rateDisplay="5.00% سنوياً (يُصرف " + ("ربع سنوياً" if q else "شهرياً") + ")",
        duration="مفتوح (مرن)", payout="ربع سنوي" if q else "شهري", minAmount="بدون حد أدنى" if q else "1,000 جم", notes=[NOTE_PDF, "حساب توفير للفئات الخاصة (" + who + ")"]))
def cert(id, name, rate_rows, dur, minamt, notes):
    hi = max(r for _, r in rate_rows)
    return base(id, "certificates", name, rateType="fixed", rateTypeLabel="ثابت", headlineRate=hi, rateDisplay="حتى %.2f%% سنوياً (حسب دورية الصرف)" % hi,
        duration=dur, payout="شهري أو ربع سنوي أو نصف سنوي أو سنوي", minAmount=minamt, notes=[NOTE_PDF] + notes, tiers=tiers(rate_rows))
PAYS = ["شهري", "ربع سنوي", "نصف سنوي", "سنوي"]
new += [
 cert("fab-cd-4y", "شهادة ادخار بالجنيه بعائد ثابت (4 سنوات)", list(zip(PAYS, [10.0,10.10,10.25,10.50])), "4 سنوات", "غير متاح في المصدر", ["الملف لا يذكر حداً أدنى لهذه الشهادة"]),
 cert("fab-cd-5y", "شهادة ادخار بالجنيه بعائد ثابت (5 سنوات)", list(zip(PAYS, [10.0,10.10,10.25,10.50])), "5 سنوات", "غير متاح في المصدر", ["الملف لا يذكر حداً أدنى لهذه الشهادة"]),
]
cum3 = base("fab-cum-3y", "certificates", "شهادة ادخار تراكمية بالجنيه (3 سنوات)", rateType="fixed", rateTypeLabel="ثابت", headlineRate=13.40, rateDisplay="13.40% سنوياً (عند الاستحقاق)", duration="3 سنوات", payout="عند الاستحقاق", minAmount="5,000 جم", notes=[NOTE_PDF])
cum5 = base("fab-cum-5y", "certificates", "شهادة ادخار تراكمية بالجنيه (5 سنوات)", rateType="fixed", rateTypeLabel="ثابت", headlineRate=10.0, rateDisplay="10.00% سنوياً (عند الاستحقاق)", duration="5 سنوات", payout="عند الاستحقاق", minAmount="5,000 جم", notes=[NOTE_PDF])
new += [cum3, cum5]
ex = json.load(io.open("preview/egp_extra.json", encoding="utf-8"))
have = {p["id"] for p in ex["products"]}
for p in ex["products"]:
    if p["id"] == "fab-prosper-fixed":
        p.update(headlineRate=18.25, rateDisplay="حتى 18.25% سنوياً (حسب دورية الصرف)", tiers=tiers(list(zip(PAYS, [17.75,18.0,18.2,18.25]))), sourceLabel=SRC, sourceUrl=PDF, reviewedDate=REV, notes=[NOTE_PDF]); p.pop("calcNA", None)
    if p["id"] == "fab-advance-fixed":
        p.update(headlineRate=19.25, rateDisplay="حتى 19.25% سنوياً (حسب دورية الصرف)", tiers=tiers(list(zip(PAYS, [18.75,19.0,19.2,19.25]))), sourceLabel=SRC, sourceUrl=PDF, reviewedDate=REV, notes=[NOTE_PDF]); p.pop("calcNA", None)
    if p["id"] == "fab-advantage-floating":
        p.update(sourceLabel=SRC, sourceUrl=PDF, reviewedDate=REV)
ex["products"] += [p for p in new if p["id"] not in have]
io.open("preview/egp_extra.json", "w", encoding="utf-8").write(json.dumps(ex, ensure_ascii=False, indent=1))
us = json.load(io.open("preview/usd.json", encoding="utf-8"))
havu = {p["id"] for p in us["products"]}
usd = [
 dict(id="usd-fab-cd-individual", bankId="FAB", category="certificates", name="شهادة ادخار بالدولار للأفراد بعائد ثابت (3 سنوات)", rateType="fixed", rateTypeLabel="ثابت", headlineRate=4.2, rateDisplay="4.20% سنوياً (يُصرف شهرياً)", duration="3 سنوات", payout="شهري", minAmount="1,000 دولار", redemption="غير متاح في المصدر", notes=[NOTE_PDF], tiers=None, sourceLabel=SRC, sourceType="نشرة رسمية", sourceUrl=PDF, reviewedDate=REV, periodicFees="غير متاح في المصدر"),
 dict(id="usd-fab-cd-prosper", bankId="FAB", category="certificates", name="شهادة Prosper بالدولار بعائد ثابت (3 سنوات)", rateType="fixed", rateTypeLabel="ثابت", headlineRate=4.4, rateDisplay="4.40% سنوياً (يُصرف شهرياً)", duration="3 سنوات", payout="شهري", minAmount="100,000 دولار", redemption="غير متاح في المصدر", notes=[NOTE_PDF], tiers=None, sourceLabel=SRC, sourceType="نشرة رسمية", sourceUrl=PDF, reviewedDate=REV, periodicFees="غير متاح في المصدر"),
]
us["products"] += [p for p in usd if p["id"] not in havu]
io.open("preview/usd.json", "w", encoding="utf-8").write(json.dumps(us, ensure_ascii=False, indent=1))
print("FAB added", len([p for p in new if p['id'] not in have]), "egp +", len([p for p in usd if p['id'] not in havu]), "usd")
