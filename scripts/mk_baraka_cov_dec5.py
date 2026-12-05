# -*- coding: utf-8 -*-
"""Al Baraka coverage batch (preview only, 5 Dec 2026).

Source pages read today (5 Dec 2026):
  https://www.albaraka.com.eg/ar/personal/cds/            (شهادات وصكوك: قوائم المنتجات + جدول الشهادات الأخرى)
  https://www.albaraka.com.eg/ar/personal/tds/            (ودائع لأجل: Edge, 6m/1y, الودائع المتغيرة, أوعية العملات الأجنبية)
  https://www.albaraka.com.eg/ar/personal/savings-account/
  https://www.albaraka.com.eg/ar/personal/i-save/  monthlysavingaccount  quarterly-saving-account
  https://www.albaraka.com.eg/ar/personal/saving-account-within-egp-usd   (التوفير الاستثماري: صرف كل 6 أشهر)
  https://www.albaraka.com.eg/ar/personal/multi-advanced-saving-account    (عائد مميز وجوائز: صرف سنوي)
  https://www.albaraka.com.eg/ar/personal/sanaa-saving-account  kol-elnas-saving-account  youth-saving-account
  https://www.albaraka.com.eg/ar/personal/current-account/  albaraka-daily-investment-account  yomi-plus  non-profit-current-account
  https://www.albaraka.com.eg/ar/personal/edge-tds/  tds_six_monthly  diamondusdcd
No rate is invented: any product whose rate the bank does not publish is entered as غير متاح.
"""
import json, io, sys
sys.path.insert(0, "scripts")
from cov_lib import save

REV = "5 ديسمبر 2026"
NA = "غير متاح (الصفحة الرسمية تنشر المدة ودورية الصرف والحد الأدنى دون معدل العائد)"
NA_TD = "غير متاح (الصفحة الرسمية تنشر اسم الوعاء والحد الأدنى فقط دون معدل العائد)"
REDEEM_TD = "الاسترداد قبل مرور شهر من ربط الوديعة: خصم 100% من العائد؛ بعد مرور شهر: خصم 80% من العائد"
REDEEM_EDGE = "الاسترداد قبل مرور شهر من ربط الوديعة: خصم 100% من العائد؛ بعد مرور شهر: خصم 90% من العائد"
SRC_CD = "الموقع الرسمي لبنك البركة مصر — صفحة الشهادات والصكوك"
URL_CD = "https://www.albaraka.com.eg/ar/personal/cds/"
SRC_TD = "الموقع الرسمي لبنك البركة مصر — صفحة وديعة البركة لأجل للأفراد"
URL_TD = "https://www.albaraka.com.eg/ar/personal/tds/"
NOTE_MATURITY = "العائد يُصرف عند نهاية المدة ويُحسب على أساس سنوي"
NOTE_SHARIA = "منتج متوافق مع أحكام الشريعة الإسلامية (حسب الصفحة الرسمية)"

EGP = []

def cert(id, name, dur, payout, minamt, note, cat="certificates", rate=None, disp=NA, src=SRC_CD, url=URL_CD):
    return dict(id=id, bankId="ALBARAKA", category=cat, name=name, rateType="variable", rateTypeLabel="متغير",
                headlineRate=rate, rateDisplay=disp, duration=dur, payout=payout, minAmount=minamt,
                periodicFees="غير متاح في المصدر", sourceLabel=src, sourceType="نشرة رسمية", sourceUrl=url,
                reviewedDate=REV, notes=[note, NOTE_SHARIA], islamic=True, calcNA=True, subtitle=dur)

# ---------- 1) شهادات وصكوك بالجنيه المصري (الجدول الرسمي لا ينشر معدلاً) ----------
EGP += [
 cert("baraka-quartet-cd", "الشهادة الرباعية", "4 سنوات", "صرف شهري", "1,000 جم ومضاعفاتها",
      "المدة مستخرجة من اسم الشهادة ومن قائمة مدد شهادات الجنيه المصري على نفس الصفحة (3 و4 و5 و7 و10 سنوات)؛ الصفحة لا تنشر معدل العائد"),
 cert("baraka-sebaiya-cd", "الشهادة السباعية", "7 سنوات", "صرف في نهاية المدة", "1,000 جم ومضاعفاتها",
      "المدة مستخرجة من اسم الشهادة ومن قائمة مدد شهادات الجنيه المصري على نفس الصفحة؛ الصفحة لا تنشر معدل العائد"),
 cert("baraka-sakk-3y", "صك البركة 3 سنوات", "3 سنوات", "صرف ربع سنوي", "1,000 جم ومضاعفاتها",
      "الصفحة الرسمية تنشر المدة ودورية الصرف والحد الأدنى فقط دون معدل العائد"),
 cert("baraka-multi-benefit-3y", "وثيقة متعددة المزايا 3 سنوات", "3 سنوات", "ربع سنوي أو سنوي أو نهاية المدة",
      "5,000 جم ومضاعفاتها", "الصفحة الرسمية تنشر المدة ودورية الصرف والحد الأدنى فقط دون معدل العائد"),
 cert("baraka-sakk-10y", "صك البركة 10 سنوات", "10 سنوات", "ربع سنوي أو نصف سنوي أو سنوي أو نهاية المدة",
      "1,000 جم ومضاعفاتها", "الصفحة الرسمية تنشر المدة ودورية الصرف والحد الأدنى فقط دون معدل العائد"),
 cert("baraka-barakat-3y", "شهادة البركات 3 سنوات", "3 سنوات", "نصف سنوي أو سنوي أو نهاية المدة",
      "1,000 جم ومضاعفاتها", "الصفحة الرسمية تنشر المدة ودورية الصرف والحد الأدنى فقط دون معدل العائد"),
]

# ---------- 2) الودائع المتغيرة: كل مدة منشورة كوديعة مستقلة بحد أدنى ومعدل ----------
VAR = [("7d", "وديعة البركة لأجل 7 أيام", "7 أيام", 1.50, "100,000 جم"),
       ("14d", "وديعة البركة لأجل 14 يوم", "14 يوم", 2.00, "50,000 جم"),
       ("1m", "وديعة البركة لأجل شهر", "شهر", 3.25, "10,000 جم"),
       ("1m-premium", "وديعة شهر مميزة", "شهر", 6.25, "100,000 جم"),
       ("2m", "وديعة البركة لأجل شهرين", "شهرين", 5.00, "5,000 جم"),
       ("3m", "وديعة البركة لأجل 3 شهور", "3 شهور", 5.50, "500 جم"),
       ("6m-var", "وديعة البركة لأجل 6 أشهر", "6 أشهر", 5.75, "500 جم"),
       ("1y-var", "وديعة البركة لأجل سنة", "سنة", 6.00, "500 جم"),
       ("2y-var", "وديعة البركة لأجل سنتين", "سنتين", 6.50, "500 جم")]
for k, name, dur, rate, mn in VAR:
    EGP.append(dict(id="baraka-td-" + k, bankId="ALBARAKA", category="deposits", name=name, rateType="variable",
                    rateTypeLabel="متغير (عائد نهاية المدة)", headlineRate=rate,
                    rateDisplay="%.2f%% سنوياً يُصرف عند نهاية المدة" % rate, duration=dur, payout="عند نهاية المدة",
                    minAmount=mn, periodicFees="غير متاح في المصدر", redemption=REDEEM_TD,
                    sourceLabel=SRC_TD, sourceType="نشرة رسمية", sourceUrl=URL_TD, reviewedDate=REV,
                    notes=[NOTE_MATURITY, NOTE_SHARIA], islamic=True, subtitle=dur))

# ---------- 3) حسابات التوفير (شرائح منشورة) ----------
def tiers(rows):
    return [{"label": l, "rate": "%.2f%% سنوياً" % r} for l, r in rows]

def acct(id, name, disp, rate, dur, payout, mn, notes, tiers_rows=None, calcMin=None, label="متغير حسب شريحة الرصيد", src=None, url=None):
    d = dict(id=id, bankId="ALBARAKA", category="accounts", name=name, rateType="variable", rateTypeLabel=label,
             headlineRate=rate, rateDisplay=disp, duration=dur, payout=payout, minAmount=mn,
             periodicFees="غير متاح في المصدر", sourceLabel=src, sourceType="نشرة رسمية", sourceUrl=url,
             reviewedDate=REV, notes=notes + [NOTE_SHARIA], islamic=True, subtitle="حساب توفير")
    if tiers_rows:
        d["tiers"] = tiers(tiers_rows); d["returnBy"] = "tier"; d["calcMin"] = calcMin
    return d

MON = [("من 5 آلاف جم حتى أقل من 50 ألف جم", 6.00), ("من 50 ألف جم حتى أقل من 500 ألف جم", 9.00),
       ("من 500 ألف جم حتى أقل من مليون جم", 11.00), ("من مليون جم حتى أقل من 3 مليون جم", 12.00),
       ("من 3 مليون جم حتى أقل من 5 مليون جم", 13.00), ("من 5 مليون جم حتى أقل من 10 مليون جم", 13.50),
       ("من 10 مليون جم حتى أقل من 50 مليون جم", 14.75), ("من 50 مليون جم فأكثر", 16.00)]
QR = [("من 1,000 جم حتى أقل من 5 آلاف جم", 1.25), ("من 5 آلاف جم حتى أقل من 50 ألف جم", 4.25),
      ("من 50 ألف جم حتى أقل من مليون جم", 6.25), ("من مليون جم حتى أقل من 5 مليون جم", 8.25),
      ("من 5 مليون جم حتى أقل من 10 مليون جم", 9.75), ("من 10 مليون جم فأكثر", 11.25)]
SEMI = [("من 0 جم حتى أقل من 5 آلاف جم", 0.0), ("من 5 آلاف جم حتى أقل من 50 ألف جم", 0.25),
        ("من 50 ألف جم حتى أقل من مليون جم", 1.25), ("من مليون جم حتى أقل من 5 مليون جم", 3.25),
        ("من 5 مليون جم حتى أقل من 10 مليون جم", 4.75), ("من 10 مليون جم فأكثر", 6.25)]
ANN = [("من 1,000 جم حتى أقل من 5 آلاف جم", 9.75), ("من 5 آلاف جم حتى أقل من 50 ألف جم", 10.75),
       ("من 50 ألف جم حتى أقل من مليون جم", 11.75), ("من مليون جم حتى أقل من 5 مليون جم", 12.75),
       ("من 5 مليون جم حتى أقل من 10 مليون جم", 14.75), ("من 10 مليون جم حتى أقل من 15 مليون جم", 16.75),
       ("من 15 مليون جم حتى أقل من 20 مليون جم", 17.75), ("من 20 مليون جم فأكثر", 20.75)]

EGP.append(acct("baraka-sav-i-save", "حساب توفير I-Save",
    "12.00% سنوياً متغير من أول 5,000 جم", 12.0, "مفتوح (مرن)", "يُضاف بنهاية الشهر", "5,000 جم",
    ["يُحتسب العائد يومياً ويُضاف بنهاية الشهر", "الحساب بالجنيه المصري"],
    label="متغير", src="الموقع الرسمي لبنك البركة مصر — صفحة حساب I-Save", url="https://www.albaraka.com.eg/ar/personal/i-save/"))
EGP.append(acct("baraka-sav-monthly", "حساب التوفير الشهري",
    "من 6.00% حتى 16.00% سنوياً حسب شريحة الرصيد (يُضاف شهرياً)", 16.0, "مفتوح (مرن)", "يُضاف بنهاية الشهر",
    "5,000 جم", ["يُحتسب العائد على أدنى رصيد خلال الشهر ويُضاف بنهاية الشهر", "الشرائح والمعدلات كما هي منشورة اعتباراً من 1 مايو 2026"],
    tiers_rows=MON, calcMin=5000, src="الموقع الرسمي لبنك البركة مصر — صفحة حساب التوفير الشهري",
    url="https://www.albaraka.com.eg/ar/personal/monthlysavingaccount/"))
EGP.append(acct("baraka-sav-quarterly", "حساب التوفير الربع سنوي",
    "من 1.25% حتى 11.25% سنوياً حسب شريحة الرصيد (يُضاف ربع سنوياً)", 11.25, "مفتوح (مرن)", "يُضاف ربع سنوي",
    "1,000 جم لفتح الحساب ولاحتساب العائد",
    ["يُحتسب العائد على أقل رصيد خلال الشهر ويُضاف ربع سنوياً على نفس الحساب", "الشرائح والمعدلات كما هي منشورة اعتباراً من 1 مايو 2025"],
    tiers_rows=QR, calcMin=1000, src="الموقع الرسمي لبنك البركة مصر — صفحة حساب التوفير ربع السنوي",
    url="https://www.albaraka.com.eg/ar/personal/quarterly-saving-account"))
EGP.append(acct("baraka-sav-semi", "حساب التوفير الاستثماري (نصف سنوي)",
    "من 0.00% حتى 6.25% سنوياً حسب شريحة الرصيد (يُضاف كل 6 أشهر)", 6.25, "مفتوح (مرن)", "يُضاف كل 6 أشهر",
    "3,000 جم وما يعادلها بالعملات الأخرى",
    ["يُحتسب العائد على أقل رصيد خلال الشهر ويُضاف كل 6 أشهر على نفس الحساب",
     "الشرائح والمعدلات كما هي منشورة اعتباراً من 1 أكتوبر 2025", "الحساب متاح بالجنيه المصري وبما يعادله من العملات الأخرى"],
    tiers_rows=SEMI, calcMin=5000, src="الموقع الرسمي لبنك البركة مصر — صفحة التوفير الاستثماري بالعملة المحلية والدولار",
    url="https://www.albaraka.com.eg/ar/personal/saving-account-within-egp-usd"))
EGP.append(acct("baraka-sav-annual", "حساب التوفير السنوي (عائد مميز وجوائز)",
    "من 9.75% حتى 20.75% سنوياً حسب شريحة الرصيد (يُضاف مرة واحدة سنوياً)", 20.75, "مفتوح (مرن)",
    "يُضاف مرة واحدة سنوياً", "1,000 جم",
    ["يُحتسب العائد على أقل رصيد خلال الشهر ويُضاف مرة واحدة سنوياً على نفس الحساب",
     "الشرائح والمعدلات كما هي منشورة اعتباراً من 1 مايو 2025"],
    tiers_rows=ANN, calcMin=1000, src="الموقع الرسمي لبنك البركة مصر — صفحة حساب التوفير ذو العائد المميز والجوائز",
    url="https://www.albaraka.com.eg/ar/personal/multi-advanced-saving-account"))
FLAT = [("من 0 حتى أقل من 3 آلاف جم", 0.0), ("من 3 آلاف جم فأكثر", 13.00)]
EGP.append(acct("baraka-sav-sanaa", "حساب صنعة (النشاط الاقتصادي)",
    "13.00% سنوياً متغير من أول 3,000 جم", 13.0, "مفتوح (مرن)", "يُضاف شهرياً",
    "1,000 جم لفتح الحساب (25 دولار للأجانب)، ويبدأ احتساب العائد من 3,000 جم",
    ["يُحتسب العائد على أقل رصيد خلال الشهر ويُضاف شهرياً على نفس الحساب",
     "الحساب متاح بالجنيه المصري والدولار والريال السعودي والجنيه الإسترليني واليورو"],
    tiers_rows=FLAT, calcMin=3000, src="الموقع الرسمي لبنك البركة مصر — صفحة حساب صنعة",
    url="https://www.albaraka.com.eg/ar/personal/sanaa-saving-account"))
EGP.append(acct("baraka-sav-kol-elnas", "حساب مبسط الأشخاص الطبيعية (كل الناس)",
    "13.00% سنوياً متغير من أول 3,000 جم", 13.0, "مفتوح (مرن)", "يُضاف شهرياً",
    "500 جم لفتح الحساب (25 دولار للأجانب)، ويبدأ احتساب العائد من 3,000 جم",
    ["يُحتسب العائد على أقل رصيد خلال الشهر ويُضاف شهرياً على نفس الحساب",
     "الحساب متاح بالجنيه المصري والدولار والريال السعودي والجنيه الإسترليني واليورو"],
    tiers_rows=FLAT, calcMin=3000, src="الموقع الرسمي لبنك البركة مصر — صفحة حساب مبسط الأشخاص الطبيعية",
    url="https://www.albaraka.com.eg/ar/personal/kol-elnas-saving-account"))
EGP.append(acct("baraka-sav-youth", "حساب التوفير للشباب",
    "13.00% سنوياً متغير من أول 3,000 جم", 13.0, "مفتوح (مرن)", "يُضاف شهرياً",
    "3,000 جم لاحتساب العائد",
    ["يُحتسب العائد على أقل رصيد خلال الشهر ويُضاف شهرياً على نفس الحساب"],
    tiers_rows=FLAT, calcMin=3000, src="الموقع الرسمي لبنك البركة مصر — صفحة حساب التوفير للشباب",
    url="https://www.albaraka.com.eg/ar/personal/youth-saving-account"))

# ---------- 4) الحسابات الجارية ----------
CUR = [("من 0 حتى أقل من 50 ألف جم", 0.0), ("من 50 ألف جم حتى أقل من 500 ألف جم", 4.00),
       ("من 500 ألف جم حتى أقل من مليون جم", 6.00), ("من مليون جم حتى أقل من 5 مليون جم", 9.75),
       ("من 5 مليون جم حتى أقل من 10 مليون جم", 11.50), ("من 10 مليون جم حتى أقل من 50 مليون جم", 12.50),
       ("من 50 مليون حتى أقل من 200 مليون جم", 14.50), ("من 200 مليون جم فأكثر", 15.50)]
PLUS = [("من 0 حتى أقل من 50 ألف جم", 0.0), ("من 50 ألف جم حتى أقل من 500 ألف جم", 3.50),
        ("من 500 ألف جم حتى أقل من مليون جم", 5.50), ("من مليون جم حتى أقل من 5 مليون جم", 9.25),
        ("من 5 مليون جم حتى أقل من 10 مليون جم", 11.00), ("من 10 مليون جم حتى أقل من 50 مليون جم", 12.00),
        ("من 50 مليون حتى أقل من 200 مليون جم", 14.00), ("من 200 مليون جم فأكثر", 15.00)]

def cur(id, name, disp, rate, payout, mn, notes, rows, src, url):
    d = acct(id, name, disp, rate, "مفتوح (مرن)", payout, mn, notes, tiers_rows=rows, calcMin=50000, src=src, url=url)
    d["subtitle"] = "حساب جاري"
    return d

EGP.append(cur("baraka-daily-invest", "حساب البركة اليومي استثماري",
    "من 4.00% حتى 15.50% سنوياً حسب شريحة الرصيد (يُضاف بنهاية الشهر)", 15.5, "يُضاف بنهاية الشهر",
    "50,000 جم لاحتساب العائد",
    ["يُحتسب العائد يومياً على رصيد الإقفال اليومي ويُضاف بنهاية الشهر", "الشرائح والمعدلات كما هي منشورة اعتباراً من 1 مايو 2026"],
    CUR, "الموقع الرسمي لبنك البركة مصر — صفحة حساب البركة اليومي استثماري",
    "https://www.albaraka.com.eg/ar/personal/albaraka-daily-investment-account/"))
EGP.append(cur("baraka-yawmi-plus", "حساب يومي بلس",
    "من 3.50% حتى 15.00% سنوياً حسب شريحة الرصيد (يُضاف يومياً)", 15.0, "يُضاف يومياً",
    "50,000 جم لاحتساب العائد",
    ["يُحتسب العائد ويُضاف يومياً على نفس الحساب", "الشرائح والمعدلات كما هي منشورة اعتباراً من 1 مايو 2026"],
    PLUS, "الموقع الرسمي لبنك البركة مصر — صفحة حساب يومي بلس",
    "https://www.albaraka.com.eg/ar/personal/yawmi-plus-account/"))
EGP.append(dict(id="baraka-current-nointerest", bankId="ALBARAKA", category="accounts", name="حساب جاري بدون عائد",
    rateType="fixed", rateTypeLabel="بدون عائد", headlineRate=0, rateDisplay="بدون عائد",
    duration="مفتوح (مرن)", payout="لا يوجد", minAmount="غير متاح في المصدر",
    periodicFees="غير متاح في المصدر", sourceLabel="الموقع الرسمي لبنك البركة مصر — صفحة حساب جاري بدون عائد",
    sourceType="نشرة رسمية", sourceUrl="https://www.albaraka.com.eg/ar/personal/non-profit-current-account/",
    reviewedDate=REV, notes=["حساب جاري بلا عائد مع كشف حساب ربع سنوي (حسب الصفحة الرسمية)", NOTE_SHARIA],
    islamic=True, calcNA=True, subtitle="حساب جاري"))

# ---------- 5) أوعية العملات الأجنبية ----------
USD = [dict(id="usd-baraka-vessel", bankId="ALBARAKA", category="deposits", name="وعاء وديعة بالدولار الأمريكي",
    rateType="variable", rateTypeLabel="غير متاح", headlineRate=None, rateDisplay=NA_TD,
    duration="من شهر إلى سنتين (7 مدد)", payout="غير متاح في المصدر", minAmount="500 دولار أمريكي",
    periodicFees="غير متاح في المصدر", redemption=REDEEM_TD, sourceLabel=SRC_TD, sourceType="نشرة رسمية",
    sourceUrl=URL_TD, reviewedDate=REV,
    notes=["المدد المنشورة: شهر، شهران، 3 أشهر، 6 أشهر، 9 أشهر، سنة، سنتان", "الحد الأدنى المنشور 500 دولار لكل مدة", NOTE_SHARIA],
    islamic=True, calcNA=True, subtitle="من شهر إلى سنتين")]

# ---------- save ----------
# remove the two aggregate rows replaced by granular products (preview only)
for path in ("preview/egp_extra.json",):
    d = json.load(io.open(path, encoding="utf-8"))
    before = len(d["products"])
    d["products"] = [p for p in d["products"] if p["id"] not in ("baraka-td-variable", "baraka-savings")]
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
    print(path, "removed", before - len(d["products"]))

save(EGP, USD)

# stamp the existing USD certificate against its own product page (verified today)
d = json.load(io.open("preview/usd.json", encoding="utf-8"))
for p in d["products"]:
    if p["id"] == "usd-baraka-cd-3y":
        p["sourceUrl"] = "https://www.albaraka.com.eg/ar/personal/diamondusdcd/"
        p["sourceLabel"] = "الموقع الرسمي لبنك البركة مصر — صفحة الشهادة الماسية بالدولار"
        p["reviewedDate"] = REV
        p["notes"] = ["عائد متغير 4.50% يصرف شهرياً", "مدة الشهادة 3 سنوات والحد الأدنى للشراء 100 دولار ومضاعفاتها", NOTE_SHARIA]
io.open("preview/usd.json", "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("ok")
