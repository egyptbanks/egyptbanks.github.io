# -*- coding: utf-8 -*-
"""Coverage sweep group 1 (preview only, 5 Dec 2026): EGPOST, AREB, FAISAL, AIB.

Pages read today:
  https://egyptpost.gov.eg/ar-eg/home/information-services/<خدمة-الحسابات-الجارية>/   (جاري بدون عائد، فضي، ذهبي)
  https://egyptpost.gov.eg/ar-eg/home/information-services/<فتح-حساب-توفير>/          (توفير 6 / 6.25 / 7)
  https://www.eal-bank.com/VI/home_ar.asp?p=certshow&kind=2   (شهادات متغيرة + الكنز الدولارية المتغير)
  https://www.eal-bank.com/VI/home_ar.asp?p=certshow&kind=3   (حسابات: تصاعدي، جاري 502000، توفير مميز/عادي/إلكتروني، توفير بالدولار/اليورو/الإسترليني)
  https://www.faisalbank.com.eg/Retail/Accounts                        (باب رزق، شباب فيصل، جاري بالاطلاع)
  https://www.faisalbank.com.eg/Retail/Account-Return-Rates            (لا ينشر عائدًا لهذه الحسابات)
  https://www.aib.com.eg/ar/aib-certificates  https://www.aib.com.eg/accounts  https://www.aib.com.eg/ar/deposits
Individuals only: corporate-only products (AREB ودائع الأشخاص الاعتبارية، EGPOST غير متاح) are not added.
"""
import json, io, sys
sys.path.insert(0, "scripts")
from cov_lib import save

REV = "5 ديسمبر 2026"
NA_ACC = "غير متاح (الصفحة الرسمية لا تنشر معدل العائد لهذا الحساب)"
SHARIA = "منتج متوافق مع أحكام الشريعة الإسلامية (حسب الصفحة الرسمية)"

def tiers(rows, suffix="% سنوياً"):
    return [{"label": l, "rate": (("%.2f" % r) + suffix) if isinstance(r, (int, float)) else r} for l, r in rows]

EGP, USD = [], []

# ---------------- EGPOST: الحسابات الجارية ----------------
EP_SRC = "الموقع الرسمي للبريد المصري — صفحة الحسابات الجارية"
EP_URL = "https://egyptpost.gov.eg/ar-eg/home/information-services/%D8%AE%D8%AF%D9%85%D8%A9-%D8%A7%D9%84%D8%AD%D8%B3%D8%A7%D8%A8%D8%A7%D8%AA-%D8%A7%D9%84%D8%AC%D8%A7%D8%B1%D9%8A%D8%A9/"
for pid, nm, mn, extra in (
    ("ep-current-nointerest", "حساب جاري بدون عائد", "غير متاح في المصدر", []),
    ("ep-current-silver", "حساب جاري فضي", "غير متاح في المصدر", ["عائد يومي يُضاف على رصيد الإغلاق اليومي (الصفحة لا تنشر النسبة)"]),
    ("ep-current-gold", "حساب جاري ذهبي", "10,000 جم", ["عائد يومي يُضاف على رصيد الإغلاق اليومي (الصفحة لا تنشر النسبة)", "الحد الأدنى لفتح الحساب 10,000 جم"]),
):
    EGP.append(dict(id=pid, bankId="EGPOST", category="accounts", name=nm, rateType="variable",
        rateTypeLabel="غير متاح" if pid != "ep-current-nointerest" else "بدون عائد",
        headlineRate=None, rateDisplay=NA_ACC if pid != "ep-current-nointerest" else "بدون عائد",
        duration="مفتوح (مرن)", payout="يومي" if pid == "ep-current-silver" or pid == "ep-current-gold" else "لا يوجد",
        minAmount=mn, periodicFees="غير متاح في المصدر", sourceLabel=EP_SRC, sourceType="نشرة رسمية",
        sourceUrl=EP_URL, reviewedDate=REV, notes=extra, islamic=False, calcNA=True, subtitle="حساب جاري"))

# ---------------- AREB: حسابات ----------------
AR_SRC = "الموقع الرسمي للبنك العقاري المصري العربي — صفحة حسابات العائد"
AR_URL = "https://www.eal-bank.com/VI/home_ar.asp?p=certshow&kind=3"
ASC = [("من 3 آلاف جم حتى 100 ألف جم", 4.75), ("أكثر من 100 ألف حتى 250 ألف جم", 5.75),
       ("أكثر من 250 ألف حتى 400 ألف جم", 6.00), ("أكثر من 400 ألف جم", 6.50)]
CUR = [("من 100 ألف حتى مليون جم", 2.25), ("أكثر من مليون حتى 3 مليون جم", 3.25),
       ("أكثر من 3 مليون حتى 5 مليون جم", 4.25), ("أكثر من 5 مليون جم", 5.25)]
ELEC = [("شهر واحد", "4.50% شهري — 5.25% سنوي"), ("3 أشهر", "4.75% ربع سنوي"), ("6 أشهر", "5.00% نصف سنوي")]
AR_NOTE = "الأسعار منشورة في صفحة البنك سارية من 1 ديسمبر 2026"

def ar(id, name, disp, rate, payout, mn, notes, rows=None, calcMin=None, subtitle="حساب"):
    d = dict(id=id, bankId="AREB", category="accounts", name=name, rateType="variable",
             rateTypeLabel="متغير حسب شريحة الرصيد" if rows else "متغير",
             headlineRate=rate, rateDisplay=disp, duration="مفتوح (مرن)", payout=payout, minAmount=mn,
             periodicFees="غير متاح في المصدر", sourceLabel=AR_SRC, sourceType="نشرة رسمية", sourceUrl=AR_URL,
             reviewedDate=REV, notes=notes + [AR_NOTE], islamic=False, subtitle=subtitle)
    if rows:
        d["tiers"] = tiers(rows); d["returnBy"] = "tier"; d["calcMin"] = calcMin
    return d

EGP.append(ar("areb-ascending-502002", "حساب العائد التصاعدي (502002)",
    "من 4.75% حتى 6.50% سنوياً حسب شريحة الرصيد (يُضاف شهرياً)", 6.5, "شهري",
    "3,000 جم", ["يُحتسب العائد يومياً ويُضاف شهرياً", "شرائح الصفحة الرسمية: 3 آلاف–100 ألف 4.75%، 100–250 ألف 5.75%، 250–400 ألف 6.00%، أكثر من 400 ألف 6.50%"],
    rows=ASC, calcMin=3000))
EGP.append(ar("areb-current-502000", "حساب جاري بعائد (502000)",
    "من 2.25% حتى 5.25% سنوياً حسب شريحة الرصيد (يُضاف شهرياً)", 5.25, "شهري",
    "100,000 جم", ["يُحتسب العائد شهرياً على شريحة الرصيد", "شرائح الصفحة الرسمية: 100 ألف–مليون 2.25%، 1–3 مليون 3.25%، 3–5 مليون 4.25%، أكثر من 5 مليون 5.25%"],
    rows=CUR, calcMin=100000, subtitle="حساب جاري"))
EGP.append(ar("areb-savings-premium", "حساب التوفير المميز", "4.75% سنوياً", 4.75, "شهري", "غير متاح في المصدر", []))
EGP.append(ar("areb-savings-regular", "حساب التوفير العادي", NA_ACC, None, "غير متاح في المصدر", "غير متاح في المصدر",
    ["الصفحة تعرض الحساب دون جدول عائد"], subtitle="حساب توفير"))
_el = ar("areb-savings-electronic", "حساب التوفير الإلكتروني",
    "من 4.50% حتى 5.00% حسب المدة ودورية الصرف (كما هي منشورة)", None, "شهري أو ربع سنوي أو نصف سنوي",
    "غير متاح في المصدر", ["الجدول الرسمي: شهر واحد 4.50% شهري و5.25% سنوي، 3 أشهر 4.75% ربع سنوي، 6 أشهر 5.00% نصف سنوي"],
    subtitle="حساب توفير")
_el.pop("calcNA", None); _el["calcNA"] = True
_el["tiers"] = [{"label": l, "rate": r} for l, r in ELEC]
EGP.append(_el)
USD.append(dict(id="usd-areb-savings", bankId="AREB", category="accounts", name="حساب توفير بالدولار الأمريكي",
    rateType="variable", rateTypeLabel="متغير", headlineRate=2.6, rateDisplay="2.60% سنوياً (يُضاف شهرياً)",
    duration="مفتوح (مرن)", payout="شهري", minAmount="غير متاح في المصدر", periodicFees="غير متاح في المصدر",
    sourceLabel=AR_SRC, sourceType="نشرة رسمية", sourceUrl=AR_URL, reviewedDate=REV,
    notes=["العائد منشور في صفحة الحسابات الرسمية ساري من 1 ديسمبر 2026"], islamic=False, subtitle="حساب توفير"))
USD.append(dict(id="usd-areb-kanz-variable", bankId="AREB", category="certificates",
    name="شهادة الكنز الدولارية ذات عائد متغير", rateType="variable", rateTypeLabel="متغير",
    headlineRate=None, rateDisplay="غير متاح (الصفحة الرسمية تعرض الشهادة دون جدول عائد)",
    duration="غير متاح في المصدر", payout="غير متاح في المصدر", minAmount="غير متاح في المصدر",
    periodicFees="غير متاح في المصدر", sourceLabel="الموقع الرسمي للبنك العقاري المصري العربي — صفحة الشهادات ذات العائد المتغير",
    sourceType="نشرة رسمية", sourceUrl="https://www.eal-bank.com/VI/home_ar.asp?p=certshow&kind=2",
    reviewedDate=REV, notes=["الصفحة تعرض عنوان الشهادة وجدولًا بلا نسب"], islamic=False, calcNA=True,
    subtitle="غير متاح"))

# ---------------- FAISAL: حسابات ----------------
FA_SRC = "الموقع الرسمي لبنك فيصل الإسلامي — صفحة الحسابات الجارية والاستثمارية"
FA_URL = "https://www.faisalbank.com.eg/Retail/Accounts"
for pid, nm, sub in (("faisal-bab-rezq", "حساب باب رزق أفراد", "حساب استثماري"),
                     ("faisal-youth", "حساب شباب فيصل", "حساب استثماري"),
                     ("faisal-current", "حساب جاري بالاطلاع", "حساب جاري")):
    EGP.append(dict(id=pid, bankId="FAISAL", category="accounts", name=nm, rateType="variable",
        rateTypeLabel="غير متاح", headlineRate=None, rateDisplay=NA_ACC, duration="مفتوح (مرن)",
        payout="غير متاح في المصدر", minAmount="غير متاح في المصدر", periodicFees="غير متاح في المصدر",
        sourceLabel=FA_SRC, sourceType="نشرة رسمية", sourceUrl=FA_URL, reviewedDate=REV,
        notes=["صفحة معدلات العائد الرسمية تنشر الشهادات وحساب الاستثمار الحر فقط، دون عائد لهذا الحساب"],
        islamic=True, calcNA=True, subtitle=sub))

# ---------------- AIB ----------------
AIB_ACC = "https://www.aib.com.eg/accounts"
EGP.append(dict(id="aib-youth-monthly", bankId="AIB", category="accounts",
    name="حساب التوفير الشهري للشباب", rateType="variable", rateTypeLabel="متغير (أعلى من الحساب الشهري)",
    headlineRate=13.0, rateDisplay="13.00% سنوياً (معدل التوفير الشهري 12% + 1% كما تنص الصفحة الرسمية)",
    duration="مفتوح (مرن)", payout="شهري", minAmount="غير متاح في المصدر", periodicFees="غير متاح في المصدر",
    sourceLabel="الموقع الرسمي للمصرف العربي الدولي — صفحة الحسابات", sourceType="نشرة رسمية",
    sourceUrl=AIB_ACC, reviewedDate=REV,
    notes=["الصفحة الرسمية تنص أن العائد أعلى بنسبة 1% من عائد حساب التوفير الشهري العادي (12%)"],
    islamic=False, subtitle="حساب توفير"))
EGP.append(dict(id="aib-time-deposit", bankId="AIB", category="deposits", name="ودائع لأجل بالجنيه والعملات",
    rateType="variable", rateTypeLabel="غير متاح", headlineRate=None,
    rateDisplay="غير متاح (الصفحة الرسمية تنشر المدد دون معدلات)",
    duration="من أسبوع و1 و2 و3 و6 و9 أشهر وسنة", payout="عند الاستحقاق أو شهري حسب الاتفاق",
    minAmount="غير متاح في المصدر", periodicFees="غير متاح في المصدر",
    sourceLabel="الموقع الرسمي للمصرف العربي الدولي — صفحة الودائع", sourceType="نشرة رسمية",
    sourceUrl="https://www.aib.com.eg/ar/deposits", reviewedDate=REV,
    notes=["الصفحة تنشر المدد والعملات (جنيه، دولار، يورو، إسترليني) دون جدول معدلات"], islamic=False,
    calcNA=True, subtitle="وديعة لأجل"))

# ---------------- correction: AIB EGP certificate rate on the live page ----------------
d = json.load(io.open("preview/egp_extra.json", encoding="utf-8"))
for p in d["products"]:
    if p["id"] == "aib-variable-3y":
        p["headlineRate"] = 14.5
        p["rateDisplay"] = "14.50% شهرياً — 14.75% ربع سنوياً"
        p["reviewedDate"] = REV
        p["notes"] = ["العائد يُعدَّل في يوم العمل التالي لتعديل سعر الكوريدور من البنك المركزي",
                      "الصفحة الرسمية اليوم (5 ديسمبر 2026) تنشر 14.50% شهرياً و14.75% ربع سنوياً، وكان عندنا 17.50% و18.00%"]
io.open("preview/egp_extra.json", "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))

save(EGP, USD)
