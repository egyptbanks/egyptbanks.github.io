# Round 4: banks added to the preview registry (preview only). Idempotent: replaces its own ids. Writes EN pairs to scripts/en_round4.json
import json
D = "30 نوفمبر 2026"
PAIRS = {}
def S(ar, en):
    if ar not in PAIRS: PAIRS[ar] = en
    return ar
E = []; U = []
def P(lst, i, bank, cat, name, rt, rtl, hr, rd, dur, pay, mn, lab, url, notes=(), tiers=(), **kw):
    n = lambda x: S(*x) if isinstance(x, tuple) else x
    d = dict(id=i, bankId=bank, category=cat, name=n(name), rateType=rt, rateTypeLabel=n(rtl), headlineRate=hr, rateDisplay=n(rd), duration=n(dur),
             payout=n(pay), minAmount=n(mn), periodicFees=S("غير متاح في المصدر", "Not available in the source"), sourceLabel=n(lab), sourceType=S("نشرة رسمية", "Official publication"),
             sourceUrl=url, reviewedDate=D, notes=[n(x) for x in notes], calcNA=True)
    if tiers: d["tiers"] = [{"label": n(a), "rate": n(b)} for a, b in tiers]
    d.update(kw); lst.append(d)
CERT, ACC, DEP = "certificates", "accounts", "deposits"
FIX = ("ثابت", "Fixed"); VCOR = ("متغير (مرتبط بسعر الكوريدور)", "Variable (linked to the corridor rate)")
TIER = ("متغير حسب الشريحة", "Variable by tier"); OPEN = ("مفتوح (مرن)", "Open (flexible)")
INDIV = ("للأفراد بالجنيه المصري فقط", "Individuals, Egyptian pounds only")
NOREDEEM6 = ("الاسترداد بعد 6 أشهر من الإصدار", "Redemption after 6 months from issue")
NAS = ("غير متاح في المصدر", "Not available in the source")
def lab(ar, en): return (f"صفحة المنتج الرسمية — {ar}", f"Official product page — {en}")
def tp(la, le, v):
    return ((la, le), (f"{v:.2f}% سنوياً", f"{v:.2f}% per year"))
def pc(v): return (f"{v}%", f"{v}%")
s3 = ("3 سنوات", "3 years"); s5 = ("5 سنوات", "5 years")
M_, Q_, Y_ = ("صرف شهري", "Monthly payout"), ("صرف ربع سنوي", "Quarterly payout"), ("صرف سنوي", "Annual payout")
NOTE_VAR = ("العائد متغير ويتبع سعر الكوريدور", "The return is variable and follows the corridor rate")

# ======================= ARAB BANK (ARAB) =======================
AB = "ARAB"; ABL = lab("البنك العربي", "Arab Bank")
ABU = "https://www.arabbank.com.eg/ar/mainmenu/%D8%A7%D9%84%D8%B5%D9%81%D8%AD%D8%A9-%D8%A7%D9%84%D8%B1%D8%A6%D9%8A%D8%B3%D9%8A%D8%A9/%D8%AE%D8%AF%D9%85%D8%A7%D8%AA-%D8%A7%D9%84%D8%A3%D9%81%D8%B1%D8%A7%D8%AF/%D8%A3%D8%B3%D8%B9%D8%A7%D8%B1-%D8%A7%D9%84%D8%B9%D8%A7%D8%A6%D8%AF-%D8%B9%D9%84%D9%89-%D9%85%D9%86%D8%AA%D8%AC%D8%A7%D8%AA-%D8%A7%D9%84%D8%A7%D9%88%D8%B9%D9%8A%D8%A9-%D8%A7%D9%84%D8%A7%D8%AF%D8%AE%D8%A7%D8%B1%D9%8A%D8%A9-%D9%84%D9%84%D8%B9%D9%85%D9%84%D8%A7%D8%A1-%D8%A7%D9%84%D8%A7%D9%81%D8%B1%D8%A7%D8%AF-%D8%A8%D8%A7%D9%84%D8%B9%D9%85%D9%84%D8%A9-%D8%A7%D9%84%D9%85%D8%AD%D9%84%D9%8A%D8%A9-%D9%88%D8%A7%D9%84%D8%B9%D9%85%D9%84%D8%A7%D8%AA-%D8%A7%D9%84%D8%A3%D8%AC%D9%86%D8%A8%D9%8A%D8%A9"
RED = ("يمكن استرداد الوثائق بالجنيه بعد 6 أشهر وبالدولار بعد شهر من الإصدار وفق جدول الاسترداد", "EGP certificates can be redeemed after 6 months and USD certificates after 1 month from issue, per the redemption schedule")
IND = ("للأفراد فقط (وثيقة الدولار الثابتة للأفراد والاعتباريين)", "Individuals only (the fixed USD certificate is for individuals and entities)")
def mnab(a, b): return (f"{a} / {b} جم (فئة الشهادة / الحد الأدنى كما تطبعها الصفحة)", f"EGP {a} / {b} (denomination / minimum as printed on the page)")
P(E, "arab-cd-3y-fixed", AB, CERT, ("الوثيقة الثلاثية ذات العائد الثابت (جنيه)", "3-year fixed-rate certificate (EGP)"), "fixed", FIX, 18.75,
  ("من 18.25% حتى 18.75% سنوياً حسب دورية الصرف", "From 18.25% up to 18.75% per year by payout frequency"), s3, ("يومي أو شهري أو سنوي", "Daily, monthly or annual"),
  mnab("1,000", "500,000"), ABL, ABU, [RED, IND], [tp("صرف يومي", "Daily payout", 18.25), tp(*M_, 18.50), tp(*Y_, 18.75)])
P(E, "arab-cd-3y-premium", AB, CERT, ("الوثيقة بريميوم الثلاثية ذات العائد الثابت (جنيه)", "Premium 3-year fixed-rate certificate (EGP)"), "fixed", FIX, 16.25,
  ("من 16.00% حتى 16.25% سنوياً", "From 16.00% up to 16.25% per year"), s3, ("يومي أو شهري", "Daily or monthly"),
  mnab("1,000", "10,000"), ABL, ABU, [RED, IND], [tp("صرف يومي", "Daily payout", 16.00), tp(*M_, 16.25)])
P(E, "arab-cd-5y-fixed", AB, CERT, ("الوثيقة الخماسية ذات العائد الثابت (جنيه)", "5-year fixed-rate certificate (EGP)"), "fixed", FIX, 15.25,
  ("من 15.00% حتى 15.25% سنوياً", "From 15.00% up to 15.25% per year"), s5, ("يومي أو شهري", "Daily or monthly"),
  mnab("1,000", "10,000"), ABL, ABU, [RED, IND], [tp("صرف يومي", "Daily payout", 15.00), tp(*M_, 15.25)])
P(E, "arab-cd-3y-maturity", AB, CERT, ("الوثيقة الثلاثية ذات العائد عند الاستحقاق (جنيه)", "3-year certificate with return at maturity (EGP)"), "fixed", FIX, 16.0,
  ("16.00% سنوياً (يُصرف عند الاستحقاق)", "16.00% per year (paid at maturity)"), s3, ("عند الاستحقاق", "At maturity"), mnab("1,000", "10,000"), ABL, ABU, [RED, IND])
for i, nm, nme, du in (("arab-cd-3y-floating", "الوثيقة الثلاثية ذات العائد اليومي المتغير (جنيه)", "3-year variable daily-return certificate (EGP)", s3),
                       ("arab-cd-5y-floating", "الوثيقة الخماسية المتغيرة ذات العائد اليومي (جنيه)", "5-year variable daily-return certificate (EGP)", s5)):
    P(E, i, AB, CERT, (nm, nme), "variable", VCOR, 20.25,
      ("20.25% سنوياً حالياً (وفقاً لسعر الإيداع المعلن في إطار الكوريدور بالبنك المركزي)", "Currently 20.25% per year (per the deposit rate announced within the CBE corridor)"), du, ("يومي", "Daily"),
      NAS, ABL, ABU, [RED, NOTE_VAR])
P(U, "usd-arab-cd-3y", AB, CERT, ("الوثيقة الثلاثية ذات العائد الثابت (دولار)", "3-year fixed-rate certificate (USD)"), "fixed", FIX, 4.05,
  ("من 4.00% حتى 4.05% سنوياً", "From 4.00% up to 4.05% per year"), s3, ("يومي أو شهري", "Daily or monthly"),
  ("1,000 / 1,000 دولار (فئة الشهادة / الحد الأدنى كما تطبعها الصفحة)", "USD 1,000 / 1,000 (denomination / minimum as printed on the page)"), ABL, ABU, [RED, IND],
  [tp("صرف يومي", "Daily payout", 4.00), tp(*M_, 4.05)])
ZERO = (("أقل من 100,000 جم", "Under EGP 100,000"), ("0.00% سنوياً", "0.00% per year"))
P(E, "arab-etawfeer", AB, ACC, ("حساب e-Tawfeer الرقمي (جنيه)", "e-Tawfeer digital account (EGP)"), "variable", TIER, 16.0,
  ("من 8.00% حتى 16.00% سنوياً حسب الشريحة (لا عائد على أقل من 100,000 جم)", "From 8.00% up to 16.00% per year by tier (no return below EGP 100,000)"), OPEN, ("يومي", "Daily"),
  ("10,001 جم لاحتساب العائد", "EGP 10,001 to earn a return"), ABL, ABU, [("فائدة سنوية تصرف يومياً على رصيد الإغلاق اليومي", "Annual rate paid daily on the daily closing balance")],
  [ZERO, tp("من 100,001 إلى 1,000,000 جم", "EGP 100,001 to 1,000,000", 8.00), tp("من 1,000,001 إلى 3,000,000 جم", "EGP 1,000,001 to 3,000,000", 10.00),
   tp("من 3,000,001 إلى 5,000,000 جم", "EGP 3,000,001 to 5,000,000", 11.00), tp("من 5,000,001 إلى 10,000,000 جم", "EGP 5,000,001 to 10,000,000", 12.00),
   tp("من 10,000,001 إلى 20,000,000 جم", "EGP 10,000,001 to 20,000,000", 13.00), tp("من 20,000,001 إلى 30,000,000 جم", "EGP 20,000,001 to 30,000,000", 14.00),
   tp("من 30,000,001 إلى 50,000,000 جم", "EGP 30,000,001 to 50,000,000", 15.00), tp("أكثر من 50,000,000 جم", "Over EGP 50,000,000", 16.00)])
P(E, "arab-saving-plus", AB, ACC, ("حساب Saving Plus الرقمي (جنيه)", "Saving Plus digital account (EGP)"), "variable", TIER, 17.0,
  ("من 11.50% حتى 17.00% سنوياً حسب الشريحة (لا عائد على أقل من 100,000 جم)", "From 11.50% up to 17.00% per year by tier (no return below EGP 100,000)"), OPEN, ("شهري", "Monthly"),
  ("10,001 جم لاحتساب العائد", "EGP 10,001 to earn a return"), ABL, ABU, [("فائدة سنوية تصرف شهرياً على أقل رصيد خلال الشهر", "Annual rate paid monthly on the lowest balance during the month")],
  [ZERO, tp("من 100,001 إلى 500,000 جم", "EGP 100,001 to 500,000", 11.50), tp("من 500,001 إلى 5,000,000 جم", "EGP 500,001 to 5,000,000", 13.00),
   tp("من 5,000,001 إلى 10,000,000 جم", "EGP 5,000,001 to 10,000,000", 14.50), tp("من 10,000,001 إلى 15,000,000 جم", "EGP 10,000,001 to 15,000,000", 16.00), tp("أكثر من 15,000,000 جم", "Over EGP 15,000,000", 17.00)])
P(E, "arab-savings", AB, ACC, ("حساب التوفير (جنيه)", "Savings account (EGP)"), "fixed", FIX, 2.0, ("2.00% سنوياً", "2.00% per year"), OPEN,
  ("شهري أو ربع سنوي أو نصف سنوي أو سنوي", "Monthly, quarterly, semi-annual or annual"), ("5,001 جم لاحتساب العائد", "EGP 5,001 to earn a return"), ABL, ABU,
  [("يُحتسب على أقل رصيد خلال الشهر", "Calculated on the lowest balance during the month")])
P(E, "arab-daily-account", AB, ACC, ("الحساب اليومي (جنيه)", "Daily account (EGP)"), "fixed", FIX, 4.5, ("4.50% سنوياً", "4.50% per year"), OPEN, ("يومي", "Daily"),
  ("1,000,000 جم لاحتساب العائد", "EGP 1,000,000 to earn a return"), ABL, ABU, [("يُحتسب على رصيد الإغلاق اليومي", "Calculated on the daily closing balance")])
P(E, "arab-dpe", AB, DEP, ("الوديعة اليومية ذات الشرائح المدرجة DPE (جنيه)", "Daily tiered deposit DPE (EGP)"), "variable", TIER, 15.75,
  ("من 10.00% حتى 15.75% سنوياً حسب الشريحة (لا عائد على أقل من 100,000 جم)", "From 10.00% up to 15.75% per year by tier (no return below EGP 100,000)"), NAS, ("شهري", "Monthly"),
  ("100,001 جم لاحتساب العائد", "EGP 100,001 to earn a return"), ABL, ABU, [("فائدة سنوية تصرف شهرياً على رصيد الإغلاق اليومي", "Annual rate paid monthly on the daily closing balance")],
  [ZERO, tp("من 100,000 إلى 1,000,000 جم", "EGP 100,000 to 1,000,000", 10.00), tp("من 1,000,001 إلى 10,000,000 جم", "EGP 1,000,001 to 10,000,000", 11.50),
   tp("من 10,000,001 إلى 30,000,000 جم", "EGP 10,000,001 to 30,000,000", 14.25), tp("أكثر من 30,000,000 جم", "Over EGP 30,000,000", 15.75)])
P(E, "arab-short-td", AB, DEP, ("الودائع قصيرة الأجل (جنيه)", "Short-term deposits (EGP)"), "fixed", FIX, 4.5,
  ("من 1.6875% حتى 4.50% سنوياً حسب المدة", "From 1.6875% up to 4.50% per year by tenor"), ("من أسبوع إلى 12 شهراً", "1 week to 12 months"), NAS, NAS, ABL, ABU, [],
  [(("أسبوع / أسبوعان", "1 or 2 weeks"), ("1.6875% سنوياً", "1.6875% per year")), (("شهر / شهران", "1 or 2 months"), ("4.0625% سنوياً", "4.0625% per year")),
   (("3 أشهر", "3 months"), ("4.25% سنوياً", "4.25% per year")), (("من 6 إلى 12 شهراً", "6 to 12 months"), ("4.50% سنوياً", "4.50% per year"))])

# ======================= ADIB (Islamic) =======================
AD = "ADIB"; ADL = lab("مصرف أبوظبي الإسلامي", "Abu Dhabi Islamic Bank"); ADU = "https://www.adib.eg/media/102003/LiabilitiesProductsRates-En_Ar_Website-November2026.pdf"
ADN = ("المصرف يطبع أن النسب المعروضة «متوقعة وتخضع للتسوية في تاريخ سداد الأرباح»", "The bank prints that these rates are \"expected rates subject to reconciliation at the profit payment date\"")
ADD = ("نشرة العوائد الرسمية بتاريخ 15 نوفمبر 2026", "Official rates sheet dated 15 November 2026")
EXP = ("ثابت (عائد متوقع)", "Fixed (expected return)")
def sk(i, nm, nme, vals, mat, mn, hr, dur):
    t = [tp(*M_, vals[0]), tp(*Q_, vals[1]), tp(*Y_, vals[2])]
    t.append((("عند الاستحقاق", "At maturity"), (f"{mat}% من قيمة الصك عند الاستحقاق", f"{mat}% of the certificate value at maturity")))
    P(E, i, AD, CERT, (nm, nme), "fixed", EXP, hr, (f"حتى {hr}% سنوياً حسب دورية الصرف", f"Up to {hr}% per year by payout frequency"), dur,
      ("شهري أو ربع سنوي أو سنوي أو عند الاستحقاق", "Monthly, quarterly, annual or at maturity"), mn, ADL, ADU, [ADN, ADD], t, islamic=True)
sk("adib-sukuk-3y-diamond", "صكوك الماسي (3 سنوات)", "Diamond sukuk (3 years)", (14.25, 14.50, 15.25), 45, ("1,000,000 جم ومضاعفات 10,000", "EGP 1,000,000 and multiples of 10,000"), 15.25, s3)
sk("adib-sukuk-3y-gold", "صكوك الذهبي (3 سنوات)", "Gold sukuk (3 years)", (13.50, 13.60, 13.75), 42, ("100,000 جم ومضاعفات 1,000", "EGP 100,000 and multiples of 1,000"), 13.75, s3)
sk("adib-sukuk-3y-retail", "صكوك التجزئة (3 سنوات)", "Retail sukuk (3 years)", (13.25, 13.40, 13.50), 40, ("1,000 جم ومضاعفات 1,000", "EGP 1,000 and multiples of 1,000"), 13.5, s3)
sk("adib-sukuk-5y-retail", "صكوك التجزئة (5 سنوات)", "Retail sukuk (5 years)", (12.50, 12.60, 13.00), 70, ("10,000 جم ومضاعفات 1,000", "EGP 10,000 and multiples of 1,000"), 13.0, s5)
sk("adib-sukuk-5y-diamond", "صكوك الماسي (5 سنوات)", "Diamond sukuk (5 years)", (15.00, 15.20, 16.00), 110, ("1,000,000 جم ومضاعفات 10,000", "EGP 1,000,000 and multiples of 10,000"), 16.0, s5)
P(E, "adib-sukuk-3y-alghina", AD, CERT, ("صكوك الغني (3 سنوات)", "Al Ghina sukuk (3 years)"), "fixed", EXP, 19.0, ("حتى 19.00% سنوياً حسب دورية الصرف", "Up to 19.00% per year by payout frequency"), s3,
  ("شهري أو ربع سنوي أو سنوي", "Monthly, quarterly or annual"), ("2,500,000 جم ومضاعفات 10,000", "EGP 2,500,000 and multiples of 10,000"), ADL, ADU, [ADN, ADD],
  [tp(*M_, 17.50), tp(*Q_, 17.75), tp(*Y_, 19.00)], islamic=True)
P(E, "adib-sukuk-3y-fortune", AD, CERT, ("صكوك الثروة ذات العائد الشهري (3 سنوات)", "Fortune sukuk, monthly return (3 years)"), "fixed", EXP, 16.0,
  ("16.00% سنوياً (صرف شهري)", "16.00% per year (monthly payout)"), s3, ("شهري", "Monthly"), ("2,000,000 جم ومضاعفات 10,000", "EGP 2,000,000 and multiples of 10,000"), ADL, ADU, [ADN, ADD], islamic=True)
P(E, "adib-sukuk-floating", AD, CERT, ("صكوك العائد المتغير", "Floating-return sukuk"), "variable", VCOR, 20.5,
  ("من 19.50% (شهري، سعر إيداع الكوريدور ناقص 0.50%) حتى 20.50% (شهري، بلس، زائد 0.50%)", "From 19.50% (monthly, corridor deposit rate minus 0.50%) up to 20.50% (monthly, Plus, plus 0.50%)"),
  NAS, ("شهري أو يومي", "Monthly or daily"), ("10,000 جم (العادي) / 100,000 جم (بلس)", "EGP 10,000 (standard) / EGP 100,000 (Plus)"), ADL, ADU, [ADN, ADD],
  [(("العائد المتغير: شهري", "Floating: monthly"), ("19.50% سنوياً", "19.50% per year")), (("المتغير بلس: يومي (+0.25%)", "Floating Plus: daily (+0.25%)"), ("20.25% سنوياً", "20.25% per year")),
   (("المتغير بلس: شهري (+0.50%)", "Floating Plus: monthly (+0.50%)"), ("20.50% سنوياً", "20.50% per year"))], islamic=True)
P(U, "usd-adib-sukuk-3y", AD, CERT, ("صكوك الدولار (3 سنوات)", "USD sukuk (3 years)"), "fixed", EXP, 4.30, ("من 4.25% حتى 4.30% سنوياً", "From 4.25% up to 4.30% per year"), s3,
  ("شهري أو ربع سنوي", "Monthly or quarterly"), ("1,000 دولار ومضاعفات 1,000", "USD 1,000 and multiples of 1,000"), ADL, ADU, [ADN, ADD], [tp(*M_, 4.25), tp(*Q_, 4.30)], islamic=True)
P(E, "adib-floating-wekala", AD, DEP, ("وكالة العائد المتغير لمدة سنة (جنيه)", "1-year floating wekala (EGP)"), "variable", VCOR, 14.8,
  ("من 12.60% حتى 14.80% سنوياً حسب الشريحة ودورية الصرف", "From 12.60% up to 14.80% per year by tier and payout"), ("سنة", "1 year"), ("شهري أو عند الاستحقاق", "Monthly or at maturity"),
  ("100,000 جم", "EGP 100,000"), ADL, ADU, [ADN, ADD],
  [(("عند الاستحقاق: من 100,000 إلى 999,999 جم", "At maturity: EGP 100,000 to 999,999"), ("13.80% سنوياً", "13.80% per year")), (("عند الاستحقاق: من مليون إلى 2.99 مليون جم", "At maturity: EGP 1M to 2.99M"), ("14.30% سنوياً", "14.30% per year")),
   (("عند الاستحقاق: 3 ملايين جم فأكثر", "At maturity: EGP 3M and above"), ("14.80% سنوياً", "14.80% per year")), (("شهري: من 100,000 إلى 999,999 جم", "Monthly: EGP 100,000 to 999,999"), ("12.60% سنوياً", "12.60% per year")),
   (("شهري: من مليون إلى 2.99 مليون جم", "Monthly: EGP 1M to 2.99M"), ("13.10% سنوياً", "13.10% per year")), (("شهري: 3 ملايين جم فأكثر", "Monthly: EGP 3M and above"), ("13.60% سنوياً", "13.60% per year"))], islamic=True)
P(E, "adib-mudaraba-td", AD, DEP, ("وديعة المضاربة الاستثمارية (جنيه)", "Mudaraba investment deposit (EGP)"), "fixed", EXP, 6.55,
  ("من 2.00% حتى 6.55% سنوياً حسب المدة (نطاق مطبوع لكل مدة)", "From 2.00% up to 6.55% per year by tenor (a range is printed for each tenor)"), ("من شهر إلى سنة", "1 month to 1 year"), NAS, NAS, ADL, ADU, [ADN, ADD],
  [(("شهر", "1 month"), ("2.00% - 2.05%", "2.00% - 2.05%")), (("شهران", "2 months"), ("5.00% - 5.05%", "5.00% - 5.05%")), (("3 أشهر", "3 months"), ("5.55% - 5.60%", "5.55% - 5.60%")),
   (("6 أشهر", "6 months"), ("5.75% - 5.80%", "5.75% - 5.80%")), (("12 شهراً", "12 months"), ("6.50% - 6.55%", "6.50% - 6.55%"))], islamic=True)
P(E, "adib-sfx-savings", AD, ACC, ("حساب توفير تغيير العملة SFX (جنيه)", "SFX FX savings account (EGP)"), "variable", TIER, 12.25,
  ("من 7.75% حتى 12.25% سنوياً حسب الشريحة", "From 7.75% up to 12.25% per year by tier"), OPEN, NAS, ("40,000 جم لفتح الحساب", "EGP 40,000 to open the account"), ADL, ADU, [ADN, ADD],
  [(("أقل من 40,000 جم", "Under EGP 40,000"), ("0.00%", "0.00%")), (("من 40,000 إلى 249,999 جم", "EGP 40,000 to 249,999"), ("7.75%", "7.75%")), (("من 250,000 إلى 499,999 جم", "EGP 250,000 to 499,999"), ("8.75%", "8.75%")),
   (("من 500,000 إلى 999,999 جم", "EGP 500,000 to 999,999"), ("9.75%", "9.75%")), (("من مليون إلى 2.99 مليون جم", "EGP 1M to 2.99M"), ("11.25%", "11.25%")), (("3 ملايين جم فأكثر", "EGP 3M and above"), ("12.25%", "12.25%"))], islamic=True)
GH = [("0 - 249,999", "0 - 249,999"), ("250,000 - 499,999", "250,000 - 499,999"), ("500,000 - 999,999", "500,000 - 999,999"), ("مليون - 1.99 مليون", "1M - 1.99M"),
      ("2 - 4.99 مليون", "2M - 4.99M"), ("5 - 9.99 مليون", "5M - 9.99M"), ("10 ملايين فأكثر", "10M and above")]
gs = [0.0, 5.0, 5.25, 7.0, 10.75, 12.5, 16.5]; gsp = [0.0, 6.0, 6.25, 8.0, 11.75, 13.5, 17.5]
fs = [8.25, 10.25, 12.25, 13.25, 14.25, 14.75, 15.25]; fsp = [9.25, 11.25, 13.25, 14.25, 15.25, 15.75, 16.25]
ds = [7.25, 9.25, 11.25, 13.25, 13.25, 13.75, 14.25]; dsp = [8.25, 10.25, 12.25, 14.25, 14.25, 14.75, 15.25]
tt = []
for n, ne, a, b in (("الغني", "Al Ghina", gs, gsp), ("الثروة", "Fortune", fs, fsp), ("الماسي", "Diamond", ds, dsp)):
    for (g, ge), x, y in zip(GH, a, b):
        tt.append(((f"{n}: {g} جم", f"{ne}: EGP {ge}"), (f"{x:.2f}% (بلس {y:.2f}%)", f"{x:.2f}% (Plus {y:.2f}%)")))
P(E, "adib-savings-ghina", AD, ACC, ("حسابات التوفير (الغني والثروة والماسي) وبلس", "Savings accounts (Al Ghina, Fortune, Diamond) and Plus"), "variable", TIER, 17.5,
  ("حتى 17.50% سنوياً حسب الشريحة والحساب", "Up to 17.50% per year by tier and account"), OPEN, NAS, ("250,000 جم لفتح الحساب", "EGP 250,000 to open the account"), ADL, ADU, [ADN, ADD], tt, islamic=True)

# ======================= KFH (Islamic) =======================
KF = "KFH"; KFL = lab("بيت التمويل الكويتي", "Kuwait Finance House"); KFU = "https://www.eg.kfh.com/wp-content/uploads/2026/11/Expected-Return-Rate-December-2026.pdf"
KFN = ("نشرة العائد المتوقع الرسمية لشهر ديسمبر 2026", "Official expected profit rates sheet for December 2026")
KFX = ("النشرة لا تحدد تاريخ سريان الشهادات، والأرقام كما هي مطبوعة", "The sheet does not state an effective date for the certificates; figures are as printed")
def kc(i, nm, nme, hr, dur, rows, mn=NAS, rtl=FIX, pay=("حسب الدورية المختارة", "By selected payout frequency")):
    P(E, i, KF, CERT, (nm, nme), "fixed" if rtl == FIX else "variable", rtl, hr,
      (f"حتى {hr}% سنوياً", f"Up to {hr}% per year") if hr else ("غير متاح (مرتبط بسعر الكوريدور)", "Not available (linked to the corridor rate)"), dur, pay, mn, KFL, KFU, [KFN, KFX], rows, islamic=True)
kc("kfh-bedaya-3y", "شهادة البداية (3 سنوات)", "Al Bedaya certificate (3 years)", 16.75, s3, [tp(*M_, 16.00), tp(*Q_, 16.25), tp("صرف نصف سنوي", "Semi-annual payout", 16.50), tp(*Y_, 16.75)])
kc("kfh-bedaya-5y", "شهادة البداية (5 سنوات)", "Al Bedaya certificate (5 years)", 9.0, s5, [tp(*M_, 8.25), tp(*Q_, 8.50), tp("صرف نصف سنوي", "Semi-annual payout", 8.75), tp(*Y_, 9.00)])
kc("kfh-aman-3y", "شهادة الأمان (3 سنوات)", "Al Aman certificate (3 years)", 20.0, s3,
   [(("السنة الأولى", "Year 1"), ("20% سنوياً (صرف شهري)", "20% per year (monthly payout)")), (("السنة الثانية", "Year 2"), ("17% سنوياً (صرف شهري)", "17% per year (monthly payout)")),
    (("السنة الثالثة", "Year 3"), ("16% سنوياً (صرف شهري)", "16% per year (monthly payout)"))], ("50,000 جم ومضاعفات 10,000", "EGP 50,000 and multiples of 10,000"), pay=("شهري", "Monthly"))
kc("kfh-safwa-3y", "شهادة الصفوة (3 سنوات)", "Al Safwa certificate (3 years)", 18.5, s3, [tp(*M_, 18.00), tp(*Q_, 18.25), tp(*Y_, 18.50)])
kc("kfh-kheir-3y", "شهادة الخير (3 سنوات)", "Al Kheir certificate (3 years)", None, s3,
   [(M_, ("سعر الكوريدور للإيداع ناقص 0.50%", "Corridor deposit rate minus 0.50%")), (Q_, ("سعر الكوريدور للإيداع", "Corridor deposit rate"))], rtl=VCOR)
kc("kfh-nukhba-3y", "شهادة النخبة (3 سنوات)", "Al Nukhba certificate (3 years)", None, s3,
   [(("صرف يومي", "Daily payout"), ("سعر الكوريدور للإيداع زائد 0.50%", "Corridor deposit rate plus 0.50%")), (M_, ("سعر الكوريدور للإيداع زائد 0.75%", "Corridor deposit rate plus 0.75%"))], rtl=VCOR)
kc("kfh-mostakbal", "شهادة المستقبل (عائد مقدم)", "Al Mostakbal certificate (return in advance)", 39.0, ("3 أو 4 سنوات", "3 or 4 years"),
   [(("3 سنوات", "3 years"), ("34% من قيمة الشهادة مقدماً", "34% of the certificate value paid in advance")), (("4 سنوات", "4 years"), ("39% من قيمة الشهادة مقدماً", "39% of the certificate value paid in advance"))],
   pay=("مقدماً (مرة واحدة)", "In advance (one-off)"))
P(U, "usd-kfh-tharwa", KF, CERT, ("شهادة الثروة الدولارية", "Al Tharwa USD certificate"), "fixed", FIX, 4.6, ("حتى 4.60% سنوياً", "Up to 4.60% per year"), ("3 أو 5 سنوات", "3 or 5 years"),
  ("شهري أو ربع سنوي", "Monthly or quarterly"), NAS, KFL, KFU, [KFN, KFX],
  [(("3 سنوات: صرف شهري", "3 years: monthly payout"), ("4.50% سنوياً", "4.50% per year")), (("3 سنوات: صرف ربع سنوي", "3 years: quarterly payout"), ("4.60% سنوياً", "4.60% per year")),
   (("5 سنوات: صرف شهري", "5 years: monthly payout"), ("4.00% سنوياً", "4.00% per year")), (("5 سنوات: صرف ربع سنوي", "5 years: quarterly payout"), ("4.10% سنوياً", "4.10% per year"))], islamic=True)
P(E, "kfh-upfront-td", KF, DEP, ("الوديعة المدفوعة مقدماً", "Upfront-paid deposit"), "fixed", FIX, 12.5, ("من 11.00% حتى 12.50% سنوياً حسب المدة", "From 11.00% up to 12.50% per year by tenor"),
  ("من شهر إلى 12 شهراً", "1 to 12 months"), ("مقدماً", "In advance"), NAS, KFL, KFU, [KFN],
  [(("شهر", "1 month"), ("11.00%", "11.00%")), (("3 أشهر", "3 months"), ("11.50%", "11.50%")), (("6 أشهر", "6 months"), ("12.00%", "12.00%")), (("12 شهراً", "12 months"), ("12.50%", "12.50%"))], islamic=True)
for i, nm, nme, hr, rd, rde, pay, pe in (("kfh-hassad", "حساب الحصاد", "Al Hassad account", 5.0, "5% سنوياً (من 5,000 جم، وأقل من ذلك 0%)", "5% per year (from EGP 5,000; 0% below)", "شهري", "Monthly"),
                                          ("kfh-saving-basic", "حساب التوفير الأساسي", "Basic savings account", 5.0, "5% سنوياً", "5% per year", "ربع سنوي", "Quarterly"),
                                          ("kfh-saving-future", "حساب توفير المستقبل", "Al Mostakbal savings account", 5.0, "5% سنوياً", "5% per year", "سنوي", "Annual"),
                                          ("kfh-saving-women", "حساب توفير السيدات", "Women's savings account", 6.0, "6% سنوياً", "6% per year", "شهري", "Monthly")):
    P(E, i, KF, ACC, (nm, nme), "fixed", FIX, hr, (rd, rde), OPEN, (pay, pe), NAS, KFL, KFU, [KFN], islamic=True)
P(E, "kfh-daily", KF, ACC, ("حساب التوفير اليومي", "Daily savings account"), "variable", TIER, 4.0, ("من 3.00% حتى 4.00% سنوياً حسب الشريحة", "From 3.00% up to 4.00% per year by tier"), OPEN, ("يومي", "Daily"),
  NAS, KFL, KFU, [KFN], [tp("من 1,000 إلى 100,000 جم", "EGP 1,000 to 100,000", 3.00), tp("من 100,000 إلى 400,000 جم", "EGP 100,000 to 400,000", 3.50), tp("أكثر من 400,000 جم", "Over EGP 400,000", 4.00)], islamic=True)

# ---- KFH accounts effective 1 Dec 2026 (in force today) + investment accounts, from the official Dec-2026 sheet page 1
def _kt(rows):
    out = []
    for la, le, v in rows: out.append(tp(la, le, v))
    return out
_E1 = ("سارية من 1 ديسمبر 2026 وفق النشرة", "Effective from 1 December 2026 per the sheet")
def kacc(i, nm, nme, pay, pe, rows, eff=True):
    hr = max(r[2] for r in rows)
    P(E, i, KF, ACC, (nm, nme), "variable", TIER, hr, (f"حتى {hr:g}% سنوياً حسب الشريحة" if hr != int(hr) else f"حتى {int(hr)}% سنوياً حسب الشريحة", f"Up to {hr:g}% per year by tier"), OPEN, (pay, pe), NAS, KFL, KFU,
      [KFN] + ([_E1] if eff else []), _kt(rows), islamic=True)
_lt = ("أقل من 100 ألف جم", "Less than EGP 100K", 0.0)
kacc("kfh-reward", "حساب مكافآتي", "Reward account", "شهري", "Monthly", [_lt, ("من 100 ألف إلى 5 مليون جم", "EGP 100K to 5M", 15.25), ("أكثر من 5 مليون جم", "Above EGP 5M", 16.0)])
kacc("kfh-fusion-monthly", "حساب توفير فيوجن (شهري)", "Fusion saving account (monthly)", "شهري", "Monthly", [_lt, ("من 100 ألف إلى 2 مليون جم", "EGP 100K to 2M", 7.5), ("من 2 إلى 5 مليون جم", "EGP 2M to 5M", 11.5), ("من 5 إلى 15 مليون جم", "EGP 5M to 15M", 13.0),
    ("من 15 إلى 30 مليون جم", "EGP 15M to 30M", 15.5), ("من 30 إلى 50 مليون جم", "EGP 30M to 50M", 16.75), ("من 50 إلى 100 مليون جم", "EGP 50M to 100M", 17.75), ("أكثر من 100 مليون جم", "Above EGP 100M", 18.25)])
kacc("kfh-fusion-annual", "حساب توفير فيوجن (سنوي)", "Fusion saving account (annual)", "سنوي", "Annual", [_lt, ("من 100 ألف إلى 2 مليون جم", "EGP 100K to 2M", 7.75), ("من 2 إلى 5 مليون جم", "EGP 2M to 5M", 12.75), ("من 5 إلى 15 مليون جم", "EGP 5M to 15M", 14.25),
    ("من 15 إلى 30 مليون جم", "EGP 15M to 30M", 16.75), ("من 30 إلى 50 مليون جم", "EGP 30M to 50M", 17.75), ("أكثر من 50 مليون جم", "Above EGP 50M", 18.0)])
kacc("kfh-elevate", "حساب بيزيد (استثمار)", "Elevate investment account", "يومي", "Daily", [_lt, ("من 100 ألف إلى مليون جم", "EGP 100K to 1M", 10.5), ("من 1 إلى 5 مليون جم", "EGP 1M to 5M", 13.0), ("من 5 إلى 10 مليون جم", "EGP 5M to 10M", 14.25),
    ("من 10 إلى 30 مليون جم", "EGP 10M to 30M", 15.25), ("من 30 إلى 50 مليون جم", "EGP 30M to 50M", 16.25), ("من 50 إلى 100 مليون جم", "EGP 50M to 100M", 17.5), ("أكثر من 100 مليون جم", "Above EGP 100M", 18.0)])
kacc("kfh-gold-investment", "حساب الذهب الاستثماري", "Gold investment account", "شهري", "Monthly", [("من 0 إلى 500 ألف جم", "EGP 0 to 500K", 0.0), ("من 500 ألف إلى 2 مليون جم", "EGP 500K to 2M", 10.5), ("من 2 إلى 5 مليون جم", "EGP 2M to 5M", 11.5),
    ("من 5 إلى 10 مليون جم", "EGP 5M to 10M", 12.5), ("أكثر من 10 مليون جم", "Above EGP 10M", 13.5)], eff=False)

# ======================= MASHREQ =======================
MS = "MASHREQ"; MSL = lab("مشرق", "Mashreq"); MU1 = "https://www.mashreq.com/en/egypt/neo/accounts/neo-saving-account/"; MU2 = "https://www.mashreq.com/en/egypt/neo/accounts/neo-highest-interest-saving-account/"
P(E, "mashreq-neo-saving", MS, ACC, ("حساب مشرق NEO للتوفير", "Mashreq NEO savings account"), "variable", TIER, 16.0, ("من 11% حتى 16% سنوياً حسب الشريحة", "From 11% up to 16% per year by tier"), OPEN, ("شهري", "Monthly"),
  ("بدون حد أدنى لفتح الحساب", "No minimum to open the account"), MSL, MU1, [("بالجنيه المصري فقط، ويُحتسب العائد يومياً ويُدفع شهرياً", "Egyptian pounds only; interest is calculated daily and paid monthly"),
  ("الصفحة لا تنشر عائداً لأقل من 5,000 جم", "The page does not publish a rate below EGP 5,000")],
  [tp("من 5,000 إلى 49,999 جم", "EGP 5,000 to 49,999", 11), tp("من 50,000 إلى 499,999 جم", "EGP 50,000 to 499,999", 12), tp("من 500,000 إلى 1,000,000 جم", "EGP 500,000 to 1,000,000", 16)])
P(E, "mashreq-neo-highest", MS, ACC, ("حساب مشرق NEO الأعلى عائداً", "Mashreq NEO highest-interest savings account"), "variable", TIER, 18.0, ("من 13% حتى 18% سنوياً حسب الشريحة", "From 13% up to 18% per year by tier"), OPEN, ("شهري", "Monthly"),
  ("بدون حد أدنى لفتح الحساب", "No minimum to open the account"), MSL, MU2, [("بالجنيه المصري فقط، ويُحسب العائد على أقل رصيد خلال الشهر", "Egyptian pounds only; calculated on the lowest balance during the month"),
  ("الصفحة لا تنشر عائداً لأقل من 50,000 جم", "The page does not publish a rate below EGP 50,000")],
  [tp("من 50,000 إلى 249,999 جم", "EGP 50,000 to 249,999", 13), tp("من 250,000 إلى 749,999 جم", "EGP 250,000 to 749,999", 15), tp("من 750,000 إلى 1,000,000 جم", "EGP 750,000 to 1,000,000", 18)])

# ======================= United Bank (UB) =======================
UB = "UB"; UBL = lab("المصرف المتحد", "United Bank"); UBU = "https://www.theubeg.com/retail-banking/certificates/egp-certificates"
P(E, "ub-tamayoz", UB, CERT, ("شهادة تميز بعائد ثابت (3 سنوات)", "Tamayoz fixed-return certificate (3 years)"), "fixed", FIX, 19.5, ("من 17.50% حتى 19.50% سنوياً حسب دورية الصرف", "From 17.50% up to 19.50% per year by payout frequency"), s3,
  ("يومي أو شهري أو نصف سنوي أو سنوي", "Daily, monthly, semi-annual or annual"), ("500,000 جم", "EGP 500,000"), UBL, UBU, [INDIV, NOREDEEM6],
  [tp("صرف يومي", "Daily payout", 17.50), tp(*M_, 19.00), tp("صرف نصف سنوي", "Semi-annual payout", 19.25), tp(*Y_, 19.50)])
P(E, "ub-upfront", UB, CERT, ("شهادة العائد المدفوع مقدماً (3 سنوات)", "Upfront-return certificate (3 years)"), "fixed", FIX, 40.0, ("40% من قيمة الشهادة تُدفع مقدماً عن كامل المدة", "40% of the certificate value paid in advance for the whole tenor"), s3,
  ("مقدماً", "In advance"), ("5,000 جم (فئة 1,000)", "EGP 5,000 (denomination 1,000)"), UBL, UBU, [INDIV, NOREDEEM6, ("العائد يُدفع في يوم العمل التالي للإصدار", "The return is paid the business day after issue")])
P(E, "ub-variable-3y", UB, CERT, ("الشهادة ثلاثية السنوات ذات العائد المتغير", "3-year variable-rate certificate"), "variable", VCOR, None,
  ("غير متاح (مرتبط بسعر الكوريدور والصفحة لا تنشر الهامش)", "Not available (linked to the corridor rate; the page does not publish the margin)"), s3, ("شهري", "Monthly"), ("5,000 جم", "EGP 5,000"), UBL, UBU,
  [("للأفراد فقط", "Individuals only"), NOREDEEM6, ("يمكن الاقتراض بضمانها حتى 90% من القيمة", "Borrowing against it up to 90% of the value")])

# ======================= Attijariwafa (AWB) =======================
AW = "AWB"; AWL = lab("التجاري وفا بنك", "Attijariwafa Bank Egypt"); AWU = "https://www.attijariwafabank.com.eg/ar/services/Retail/deposits/"
P(E, "awb-golden-3y", AW, CERT, ("شهادة الادخار الذهبية (3 سنوات)", "Golden savings certificate (3 years)"), "fixed", FIX, 19.2, ("من 19.00% حتى 19.20% سنوياً حسب دورية الصرف", "From 19.00% up to 19.20% per year by payout frequency"), s3,
  ("شهري أو ربع سنوي أو سنوي", "Monthly, quarterly or annual"), NAS, AWL, AWU + "3-year-golden-certificate",
  [("سعر العائد ثابت طوال المدة، ولا يمكن الكسر خلال أول 6 أشهر", "The rate is fixed for the whole tenor; no early redemption in the first 6 months"),
   ("جدول الاسترداد: 8% السنة الأولى، 7% الثانية، 6% الثالثة", "Redemption schedule: 8% year 1, 7% year 2, 6% year 3")], [tp(*M_, 19.00), tp(*Q_, 19.10), tp(*Y_, 19.20)])
P(E, "awb-golden-variable-3y", AW, CERT, ("شهادة الادخار الذهبية ذات العائد المتغير (3 سنوات)", "Golden variable-return savings certificate (3 years)"), "variable", VCOR, 20.75,
  ("من 19.25% حتى 20.75% سنوياً حسب دورية الصرف", "From 19.25% up to 20.75% per year by payout frequency"), s3, ("شهري أو ربع سنوي أو سنوي", "Monthly, quarterly or annual"), NAS, AWL,
  AWU + "3-years-golden-variable-interest-saving-certificate", [("العائد متغير بحسب سعر الإيداع الذي يقرره البنك المركزي", "The rate varies with the deposit rate set by the CBE"),
  ("للأفراد، ولا سحب خلال أول 6 أشهر", "Individuals; no withdrawal in the first 6 months")], [tp(*M_, 19.25), tp(*Q_, 19.75), tp(*Y_, 20.75)])
P(E, "awb-upfront", AW, CERT, ("شهادات الادخار ذات العائد المدفوع مقدماً", "Upfront-return savings certificates"), "fixed", FIX, None,
  ("غير متاح (الصفحة لا تنشر النسبة في النص)", "Not available (the page text does not publish the percentage)"), s3, ("مقدماً (يوم الربط الأول)", "In advance (first day)"), ("20,000 جم", "EGP 20,000"), AWL, AWU + "upfront-cd",
  [("يمكن الاقتراض بضمان الشهادة", "Borrowing against the certificate is possible")])

# ======================= AIB =======================
AI = "AIB"; AIL = lab("المصرف العربي الدولي", "Arab International Bank"); AIU = "https://www.aib.com.eg/ar/aib-certificates"
P(E, "aib-variable-3y", AI, CERT, ("شهادة الأفراد ذات العائد المتغير (3 سنوات)", "Individuals variable-return certificate (3 years)"), "variable", VCOR, 18.0, ("17.50% شهري — 18.00% ربع سنوي", "17.50% monthly, 18.00% quarterly"), s3,
  ("شهري أو ربع سنوي", "Monthly or quarterly"), ("1,000 جم ومضاعفاتها", "EGP 1,000 and multiples"), AIL, AIU,
  [("يُعدَّل العائد في يوم العمل التالي لتعديل سعر الكوريدور", "The rate is adjusted the business day after the corridor changes"), ("للأفراد الطبيعيين فقط، والاسترداد بعد 6 أشهر", "Natural persons only; redemption after 6 months")],
  [tp(*M_, 17.50), tp(*Q_, 18.00)])
P(U, "usd-aib-3y", AI, CERT, ("شهادة الأفراد بالدولار (3 سنوات)", "Individuals USD certificate (3 years)"), "fixed", FIX, 2.0, ("2.00% سنوياً (ربع سنوي)", "2.00% per year (quarterly)"), s3, ("ربع سنوي", "Quarterly"),
  ("1,000 دولار ومضاعفاتها وبحد أدنى 5,000 دولار", "USD 1,000 and multiples, minimum USD 5,000"), AIL, AIU, [("تصدر للأفراد الطبيعيين والاعتباريين", "Issued to natural persons and entities")])

# ======================= ADCB =======================
AC = "ADCB"; ACL = lab("بنك أبوظبي التجاري", "Abu Dhabi Commercial Bank"); ACU = "https://www.adcb.com.eg/adcb-accounts-and-deposits-rates/"
ACN = ("الجدول الرسمي لأسعار الشهادات والحسابات في الصفحة", "Official certificates and accounts rates table on the page")
P(E, "adcb-star-floating", AC, CERT, ("شهادة Star ذات العائد المتغير", "Star floating certificate"), "variable", VCOR, 20.5, ("20.50% سنوياً (شهري)", "20.50% per year (monthly)"), s3, ("شهري", "Monthly"), NAS, ACL, ACU, [ACN])
P(E, "adcb-variable-5y", AC, CERT, ("الشهادة المتغيرة (5 سنوات)", "5-year variable certificate"), "variable", VCOR, 19.75, ("19.75% سنوياً (شهري)، والصرف الربع سنوي موقوف", "19.75% per year (monthly); the quarterly payout is stopped"), s5, ("شهري", "Monthly"), NAS, ACL, ACU,
  [ACN, ("إصدارات 3، 7 سنوات المتغيرة موقوفة", "The 3-year and 7-year variable issues are stopped")])
P(E, "adcb-excellency-3y", AC, CERT, ("شهادة Excellency (3 سنوات)", "Excellency certificate (3 years)"), "fixed", FIX, 19.25, ("شهري 19.00% — ربع سنوي 19.25%", "Monthly 19.00% - quarterly 19.25%"), s3, ("شهري أو ربع سنوي", "Monthly or quarterly"),
  ("100,000 جم", "EGP 100,000"), ACL, ACU, [ACN, ("الصرف اليومي موقوف", "The daily payout is stopped")], [tp(*M_, 19.00), tp(*Q_, 19.25)])
P(E, "adcb-amwaly-3y", AC, CERT, ("شهادة أموالي بعائد ثابت (3 سنوات)", "Amwaly fixed-rate certificate (3 years)"), "fixed", FIX, 15.5, ("من 15.00% حتى 15.50% سنوياً", "From 15.00% up to 15.50% per year"), s3,
  ("شهري أو ربع سنوي أو سنوي", "Monthly, quarterly or annual"), ("10,000 جم", "EGP 10,000"), ACL, ACU, [ACN], [tp(*M_, 15.00), tp(*Q_, 15.25), tp(*Y_, 15.50)])
P(E, "adcb-senior-5y", AC, CERT, ("شهادة كبار السن بعائد ثابت (5 سنوات)", "Senior citizen fixed-rate certificate (5 years)"), "fixed", FIX, 12.5, ("12.50% سنوياً (شهري)", "12.50% per year (monthly)"), s5, ("شهري", "Monthly"), NAS, ACL, ACU, [ACN])
P(E, "adcb-fixed-5y", AC, CERT, ("الشهادات الثابتة (5 سنوات)", "Fixed certificates (5 years)"), "fixed", FIX, 8.25, ("من 8.00% حتى 8.25% سنوياً", "From 8.00% up to 8.25% per year"), s5, ("شهري أو ربع سنوي", "Monthly or quarterly"), NAS, ACL, ACU, [ACN],
  [tp(*M_, 8.00), tp(*Q_, 8.25)])
P(U, "usd-adcb-prime-3y", AC, CERT, ("شهادة Prime الثابتة بالدولار (3 سنوات)", "Prime fixed USD certificate (3 years)"), "fixed", FIX, 4.25, ("من 4.00% حتى 4.25% سنوياً", "From 4.00% up to 4.25% per year"), s3,
  ("شهري أو ربع سنوي", "Monthly or quarterly"), NAS, ACL, ACU, [ACN], [tp(*M_, 4.00), tp(*Q_, 4.25)])

# ======================= FAB Misr (FAB) =======================
FB = "FAB"; FBL = lab("بنك أبوظبي الأول مصر", "FAB Misr"); FBU = "https://www.fabmisr.com.eg/en/personal-banking/deposits/certificates-deposits"
FBN = ("الصفحة تعرض «حتى» نسبة واحدة ولا تفصل النسبة لكل دورية، لذلك لا تُعرض نسبة لكل دورية", "The page shows a single \"up to\" figure without a rate per frequency, so none is shown per frequency")
P(E, "fab-advantage-floating", FB, CERT, ("شهادة Advantage ذات العائد المتغير (3 سنوات)", "Advantage floating-rate certificate (3 years)"), "variable", VCOR, 20.25,
  ("20.25% سنوياً حالياً (سعر الكوريدور زائد 0.25%)، صرف شهري", "Currently 20.25% per year (corridor rate plus 0.25%), monthly payout"), s3, ("شهري", "Monthly"), ("1,000 جم", "EGP 1,000"), FBL, FBU,
  [("للأفراد بالجنيه فقط، والاسترداد بعد 6 أشهر، ويمكن الاقتراض حتى 90%", "Individuals, EGP only; redemption after 6 months; borrowing up to 90%")])
P(E, "fab-advance-fixed", FB, CERT, ("شهادة Advance ذات العائد الثابت (3 سنوات)", "Advance fixed-rate certificate (3 years)"), "fixed", FIX, 19.25, ("حتى 19.25% سنوياً", "Up to 19.25% per year"), s3,
  ("شهري أو ربع سنوي أو نصف سنوي أو سنوي", "Monthly, quarterly, semi-annual or annual"), ("100,000 جم", "EGP 100,000"), FBL, FBU, [FBN])
P(E, "fab-prosper-fixed", FB, CERT, ("شهادة Prosper ذات العائد الثابت (3 سنوات)", "Prosper fixed-rate certificate (3 years)"), "fixed", FIX, 18.25, ("حتى 18.25% سنوياً", "Up to 18.25% per year"), s3,
  ("شهري أو ربع سنوي أو نصف سنوي أو سنوي", "Monthly, quarterly, semi-annual or annual"), ("1,000 جم", "EGP 1,000"), FBL, FBU, [FBN])

# ======================= NBK =======================
NB = "NBK"; NBL = lab("بنك الكويت الوطني - مصر", "National Bank of Kuwait - Egypt")
P(E, "nbk-trio-3y", NB, CERT, ("شهادة تريو (3 سنوات)", "Trio certificate (3 years)"), "fixed", ("ثابت متناقص", "Fixed, decreasing"), 21.0,
  ("21% السنة الأولى، 16.75% الثانية، 12.75% الثالثة (صرف شهري)", "21% year 1, 16.75% year 2, 12.75% year 3 (monthly payout)"), s3, ("شهري", "Monthly"),
  ("10,000 جم ومضاعفات 1,000", "EGP 10,000 and multiples of 1,000"), NBL, "https://www.nbk.com/egypt/personal/deposits/certificate-of-deposit/trio-3-year-certificates-of-deposit.html",
  [("للأفراد عملاء البنك", "For the bank's individual customers")],
  [(("السنة الأولى", "Year 1"), ("21% سنوياً", "21% per year")), (("السنة الثانية", "Year 2"), ("16.75% سنوياً", "16.75% per year")), (("السنة الثالثة", "Year 3"), ("12.75% سنوياً", "12.75% per year"))])
P(E, "nbk-variable", NB, CERT, ("شهادة العائد المتغير (3، 5 سنوات)", "Variable-rate certificate (3 and 5 years)"), "variable", VCOR, None,
  ("غير متاح (الصفحة تذكر الهامش فوق أو تحت سعر الكوريدور ولا تنشر الرقم)", "Not available (the page gives the margin over or under the corridor rate, not a figure)"), ("3 أو 5 سنوات", "3 or 5 years"),
  ("شهري أو ربع سنوي أو نصف سنوي", "Monthly, quarterly or semi-annual"), ("1,000 جم ومضاعفاتها", "EGP 1,000 and multiples"), NBL,
  "https://www.nbk.com/egypt/personal/deposits/certificate-of-deposit/variable-certificate-of-deposit.html",
  [("3 سنوات: شهري سعر الكوريدور زائد 0.5%، ربع سنوي زائد 1%", "3 years: monthly corridor rate plus 0.5%, quarterly plus 1%"),
   ("5 سنوات: شهري ناقص 0.75%، ربع سنوي ناقص 0.50%، نصف سنوي ناقص 0.25%", "5 years: monthly minus 0.75%, quarterly minus 0.50%, semi-annual minus 0.25%")])

# ======================= Faisal Islamic (FAISAL) =======================
FA = "FAISAL"; FAL = lab("بنك فيصل الإسلامي", "Faisal Islamic Bank"); FAU = "https://www.faisalbank.com.eg/ar/Retail/Account-Return-Rates"
FAN = ("العائد المعروض هو العائد الفعلي المطبوع عن الربع المنتهي (الربع الثالث 2026) بحسب نتائج الأعمال، ويحدده البنك ثم يسوّيه؛ وليس عائداً محدداً للربع الجديد",
       "The figure shown is the actual return printed for the quarter just ended (Q3 2026), based on business results; the bank determines the results and then settles the return, and it is not fixed for the new quarter")
FAA = ("العائد السنوي غير متاح (لا نضرب العائد الربعي في 4)", "The annual return is not available (the quarterly figure is not multiplied by 4)")
def fa(i, cat, nm, nme, q, dur, pay, mn, url, extra=()):
    P(E, i, FA, cat, (nm, nme), "variable", ("عائد فعلي يحدده البنك (ربع سنوي)", "Actual return set by the bank (quarterly)"), None,
      (f"غير متاح (العائد السنوي). المطبوع عن الربع: {q}%", f"Not available (annual return). Printed for the quarter: {q}%"), dur, pay, mn, FAL, url, [FAN, FAA, *extra],
      [(("العائد الفعلي المطبوع عن الربع (ربع سنوي)", "Actual return printed for the quarter (quarterly)"), (f"{q}% ربع سنوي", f"{q}% quarterly"))], islamic=True)
FS = "https://www.faisalbank.com.eg/ar/Retail/Saving-Certificates"
fa("faisal-nama-7y", CERT, "شهادة نماء ذات العائد التراكمي (7 سنوات)", "Nama cumulative-return certificate (7 years)", 4.6, ("7 سنوات", "7 years"), ("تراكمي", "Cumulative"), ("1,000 جم", "EGP 1,000"), FS + "/Seven-year-saving-certificate-with-accumulative-return-Namaa")
fa("faisal-izdihar-5y", CERT, "شهادة إزدهار ذات العائد المتغير (5 سنوات)", "Izdihar variable-return certificate (5 years)", 4.5, s5, ("شهري", "Monthly"), NAS, FS)
fa("faisal-4y", CERT, "شهادة ادخار ذات العائد المتغير (4 سنوات)", "Variable-return savings certificate (4 years)", 3.25, ("4 سنوات", "4 years"), ("ربع سنوي", "Quarterly"), NAS, FS + "/Fourth-year-saving-certificate-with-variable-return")
fa("faisal-3y", CERT, "شهادة ادخار ذات العائد المتغير (3 سنوات)", "Variable-return savings certificate (3 years)", 4.3, s3, ("ربع سنوي", "Quarterly"), ("1,000 جم", "EGP 1,000"), FS + "/Three-year-saving-certificate-with-variable-return", [NOREDEEM6])
fa("faisal-free-investment", ACC, "حساب الاستثمار الحر (جنيه)", "Free investment account (EGP)", 1.2, OPEN, NAS, ("5,000 جم", "EGP 5,000"), FAU)

# ======================= EGBANK =======================
EG = "EGBANK"; EGL = lab("البنك المصري الخليجي", "Egyptian Gulf Bank")
EGU = "https://www.eg-bank.com/accounts?tab=deposits"
EGR = ("الاسترداد بعد 6 أشهر من الإصدار برسوم استرداد حسب السنة كما في الصفحة", "Redemption after 6 months from issue with a fee by year, as printed on the page")
EGI = ("للأفراد فقط", "Individuals only")
P(E, "egbank-cd-now-3y", EG, CERT, ("شهادة 3 سنوات بالجنيه (CD Now)", "3-year EGP certificate (CD Now)"), "fixed", FIX, 18.65,
  ("من 18.25% حتى 18.65% سنوياً حسب دورية الصرف", "From 18.25% up to 18.65% per year by payout frequency"), s3, ("يومي أو شهري أو ربع سنوي", "Daily, monthly or quarterly"),
  ("1,000 جم ومضاعفاتها", "EGP 1,000 and multiples"), EGL, EGU, [EGR, EGI], [tp("صرف يومي", "Daily payout", 18.25), tp(*M_, 18.50), tp(*Q_, 18.65)])
P(E, "egbank-tharwa-plus-3y", EG, CERT, ("شهادة ثروة بلس 3 سنوات بالجنيه", "Tharwa Plus 3-year EGP certificate"), "fixed", FIX, 18.0,
  ("18.00% ثابت في السنة الأولى، ثم متغير حسب كوريدور البنك المركزي في السنتين الثانية والثالثة (غير متاح)", "18.00% fixed in year 1, then floating on the CBE corridor in years 2 and 3 (not available)"), s3, M_,
  ("1,000 جم ومضاعفاتها", "EGP 1,000 and multiples"), EGL, EGU, [EGR, EGI], [tp("السنة الأولى", "Year 1", 18.0)])
P(E, "egbank-premium-3y", EG, CERT, ("شهادة بريميوم 3 سنوات بالجنيه", "Premium 3-year EGP certificate"), "fixed", FIX, 19.5,
  ("من 19.00% حتى 19.50% سنوياً حسب دورية الصرف", "From 19.00% up to 19.50% per year by payout frequency"), s3, ("شهري أو ربع سنوي أو نصف سنوي", "Monthly, quarterly or semi-annual"),
  ("مليون جم ومضاعفات 1,000", "EGP 1 million and multiples of 1,000"), EGL, EGU, [EGR, EGI], [tp(*M_, 19.0), tp(*Q_, 19.25), tp("صرف نصف سنوي", "Semi-annual payout", 19.5)])
P(E, "egbank-mega-saving-3y", EG, CERT, ("شهادة ميجا سيفينج 3 سنوات بالجنيه", "Mega Saving 3-year EGP certificate"), "fixed", FIX, 19.0,
  ("19.00% في السنة الأولى ثم يتناقص سنوياً", "19.00% in year 1, decreasing each year"), s3, ("شهري فقط", "Monthly only"),
  ("5 ملايين جم ومضاعفات 1,000", "EGP 5 million and multiples of 1,000"), EGL, EGU, [EGR, EGI], [tp("السنة الأولى", "Year 1", 19.0), tp("السنة الثانية", "Year 2", 17.0), tp("السنة الثالثة", "Year 3", 15.0)])
P(E, "egbank-cd-5y", EG, CERT, ("شهادة 5 سنوات بالجنيه", "5-year EGP certificate"), "fixed", FIX, 10.5,
  ("10.50% سنوياً صرف شهري", "10.50% per year, monthly payout"), s5, M_,
  ("500 جم ومضاعفاتها", "EGP 500 and multiples"), EGL, EGU, [EGR, EGI])
P(E, "egbank-advanced-interest-td", EG, DEP, ("ودائع الفائدة المقدمة بالجنيه", "Advanced-interest time deposits (EGP)"), "fixed", FIX, 5.23,
  ("من 4.20% حتى 5.23% بحسب المدة والشريحة كما تطبعها الصفحة", "From 4.20% up to 5.23% by tenor and tier, as printed on the page"), ("3 أشهر أو 6 أشهر أو سنة", "3 months, 6 months or 1 year"), ("فائدة مقدمة", "Interest paid in advance"),
  ("10,000 جم", "EGP 10,000"), EGL, EGU, [("للأفراد المصريين والأجانب", "Individuals, Egyptians and foreigners")],
  [tp("3 أشهر (أقل من مليون)", "3 months (under 1 million)", 4.75), tp("3 أشهر (مليون فأكثر)", "3 months (1 million and above)", 5.23),
   tp("6 أشهر (أقل من مليون)", "6 months (under 1 million)", 4.57), tp("6 أشهر (مليون فأكثر)", "6 months (1 million and above)", 5.02),
   tp("سنة (أقل من مليون)", "1 year (under 1 million)", 4.20), tp("سنة (مليون فأكثر)", "1 year (1 million and above)", 4.60)])
P(E, "egbank-time-deposit", EG, DEP, ("الودائع لأجل بالجنيه", "Time deposits (EGP)"), "fixed", FIX, 5.0,
  ("من 2.50% حتى 5.00% بحسب المدة", "From 2.50% up to 5.00% by tenor"), ("من أسبوع إلى سنة", "1 week to 1 year"), ("العائد يُصرف عند الاستحقاق", "Interest paid at maturity"),
  ("5,000 جم", "EGP 5,000"), EGL, EGU, [("للأفراد والشركات", "Individuals and companies")],
  [tp("أسبوع", "1 week", 2.5), tp("أسبوعان", "2 weeks", 2.5), tp("شهر", "1 month", 3.0), tp("شهران", "2 months", 3.0), tp("3 أشهر", "3 months", 3.5),
   tp("6 أشهر", "6 months", 4.0), tp("9 أشهر", "9 months", 4.5), tp("سنة", "1 year", 5.0)])

# ======================= EBANK =======================
EB = "EBANK"; EBL = lab("البنك المصري لتنمية الصادرات", "Export Development Bank of Egypt")
EBU = "https://ebank.com.eg/market-updates/"
EBN = ("الأرقام كما هي مطبوعة في صفحة Market Updates بتاريخ 30 نوفمبر 2026", "Figures as printed on the Market Updates page dated 30 Nov 2026")
EBR = ("الاسترداد بعد 6 أشهر من الإصدار وفق شروط كل شهادة", "Redemption after 6 months from issue, per each certificate's terms")
def tq(la, le, v): return ((la, le), (f"{v}% سنوياً", f"{v}% per year"))
m1, m3, m6, m12 = [("شهري", "Monthly"), ("كل 3 أشهر", "Every 3 months"), ("كل 6 أشهر", "Every 6 months"), ("سنوي", "Annual")]
def eb(i, cat, nm, rt, rtl, rows, dur, pay, mn, cur="EGP", extra=(), lst=None):
    hr = max(v for _, v in rows)
    t = [tq(a[0], a[1], v) for a, v in rows]
    P(lst if lst is not None else E, i, EB, cat, nm, rt, rtl, hr, (f"حتى {hr}% سنوياً" if len(rows) > 1 else f"{hr}% سنوياً", f"Up to {hr}% per year" if len(rows) > 1 else f"{hr}% per year"),
      dur, pay, mn, EBL, EBU, [EBN, *extra], t)
def rw(p, v, pre=None):
    return ((f"{pre}: {p[0]}" if pre else p[0], f"{pre_en[pre]}: {p[1]}" if pre else p[1]), v)
pre_en = {}
def R(rows): return [(a, v) for a, v in rows]
y3 = ("3 سنوات", "3 years"); y5 = ("5 سنوات", "5 years"); y7 = ("7 سنوات", "7 years")
mn100 = ("100,000 جم", "EGP 100,000"); MN = NAS
eb("ebank-elite-3y", CERT, ("شهادة إيليت 3 سنوات بالجنيه (ثابتة)", "Elite 3-year EGP certificate (fixed)"), "fixed", FIX,
   [(m1, 19.0), (m3, 19.25), (m12, 20.0)], y3, ("شهري أو ربع سنوي أو سنوي", "Monthly, quarterly or annual"), mn100, extra=[EBR])
eb("ebank-motamyeza-3y", CERT, ("شهادة المتميزة 3 سنوات بالجنيه (ثابتة)", "El-Motamyeza 3-year EGP certificate (fixed)"), "fixed", FIX,
   [(m1, 17.5), (m3, 18.0), (m6, 18.25), (m12, 18.5)], y3, ("شهري أو ربع سنوي أو نصف سنوي أو سنوي", "Monthly, quarterly, semi-annual or annual"), MN, extra=[EBR])
eb("ebank-fixed-5y", CERT, ("شهادة 5 سنوات بالجنيه (ثابتة)", "5-year EGP certificate (fixed)"), "fixed", FIX,
   [(m1, 10.5), (m3, 10.75), (m6, 10.85), (m12, 11.0)], y5, ("شهري أو ربع سنوي أو نصف سنوي أو سنوي", "Monthly, quarterly, semi-annual or annual"), MN, extra=[EBR])
eb("ebank-variable-3y", CERT, ("شهادة 3 سنوات بالجنيه (متغيرة)", "3-year EGP certificate (variable)"), "variable", VCOR,
   [(m1, 19.5), (m3, 19.75)], y3, ("شهري أو ربع سنوي", "Monthly or quarterly"), MN, extra=[EBR, NOTE_VAR])
eb("ebank-variable-plus-3y", CERT, ("شهادة المتغيرة بلس 3 سنوات بالجنيه", "Variable Plus 3-year EGP certificate"), "variable", VCOR,
   [(m1, 20.5)], y3, M_, mn100, extra=[EBR, NOTE_VAR])
eb("ebank-cumulative-5y-7y", CERT, ("شهادة تراكمية بالجنيه (5، 7 سنوات)", "EGP cumulative certificate (5 and 7 years)"), "fixed", FIX,
   [(("5 سنوات", "5 years"), 11.5), (("7 سنوات", "7 years"), 13.0)], ("5 أو 7 سنوات", "5 or 7 years"), ("تراكمي (عند الاستحقاق)", "Cumulative (at maturity)"), MN, extra=[EBR])
# USD certificates
eb("usd-ebank-motamyeza-3y", CERT, ("شهادة المتميزة 3 سنوات بالدولار (متغيرة)", "El-Motamyeza 3-year USD certificate (variable)"), "variable", VCOR,
   [(m1, 4.67987), (m3, 4.81202)], y3, ("شهري أو ربع سنوي", "Monthly or quarterly"), MN, extra=[EBR], lst=U)
eb("usd-ebank-fixed", CERT, ("شهادة بالدولار (ثابتة، 3، 5 سنوات)", "USD fixed certificate (3 and 5 years)"), "fixed", FIX,
   [(("3 سنوات", "3 years"), 2.25), (("5 سنوات", "5 years"), 2.25)], ("3 أو 5 سنوات", "3 or 5 years"), ("شهري أو ربع سنوي", "Monthly or quarterly"), MN, extra=[EBR], lst=U)
# Accounts
eb("ebank-saving-tiers", ACC, ("حساب التوفير بالشرائح (جنيه)", "EGP tiered saving account"), "variable", TIER,
   [(("من 250 ألف إلى مليون (صرف شهري)", "250K to 1 million (monthly)"), 11.0), (("أكثر من مليون حتى مليونين (صرف شهري)", "Above 1 to 2 million (monthly)"), 13.0), (("أكثر من مليونين (صرف شهري)", "Above 2 million (monthly)"), 17.0)],
   OPEN, M_, ("250,000 جم", "EGP 250,000"))
eb("ebank-saving-egp", ACC, ("حساب التوفير (جنيه)", "EGP saving account"), "variable", TIER,
   [(m1, 4.75), (m3, 5.0), (m6, 5.25), (m12, 6.0)], OPEN, ("حسب دورية الصرف", "By payout frequency"), MN)
eb("usd-ebank-saving", ACC, ("حساب التوفير (دولار)", "USD saving account"), "variable", TIER,
   [(m1, 0.40), (m3, 0.40), (m6, 0.42), (m12, 0.50)], OPEN, ("حسب دورية الصرف", "By payout frequency"), MN, lst=U)
eb("ebank-current-interest", ACC, ("الحساب الجاري الذي يمنح عائداً بالشرائح (أفراد، جنيه)", "Interest-bearing current account by tier (individuals, EGP)"), "variable", TIER,
   [(("500 ألف حتى أقل من مليون", "500K to under 1 million"), 9.75), (("مليون حتى أقل من مليونين", "1 to under 2 million"), 10.75), (("مليونان حتى أقل من 5 ملايين", "2 to under 5 million"), 11.75),
    (("5 ملايين حتى أقل من 10 ملايين", "5 to under 10 million"), 14.25), (("10 ملايين حتى أقل من 15 مليوناً", "10 to under 15 million"), 14.75), (("أكثر من 15 مليوناً", "Above 15 million"), 15.25)],
   OPEN, ("يومي", "Daily"), ("500,000 جم", "EGP 500,000"))
# Time deposits
tdr = [(("أسبوع", "1 week"), 2.25), (("شهر", "1 month"), 4.0), (("شهران", "2 months"), 4.25), (("3 أشهر", "3 months"), 4.5), (("6 أشهر", "6 months"), 4.5), (("9 أشهر", "9 months"), 4.5), (("سنة", "1 year"), 4.5)]
eb("ebank-td-egp", DEP, ("الودائع لأجل (جنيه)", "Time deposits (EGP)"), "fixed", FIX, tdr, ("من أسبوع إلى سنة", "1 week to 1 year"), ("حسب المدة", "By tenor"),
   ("5,000 جم (100,000 جم للأسبوع والأسبوعين)", "EGP 5,000 (EGP 100,000 for 1 to 2 weeks)"))
eb("usd-ebank-td", DEP, ("الودائع لأجل (دولار)", "Time deposits (USD)"), "fixed", FIX,
   [(("أسبوع", "1 week"), 1.4), (("شهر", "1 month"), 1.4009), (("شهران", "2 months"), 1.4009), (("3 أشهر", "3 months"), 1.5746), (("6 أشهر", "6 months"), 1.7593), (("9 أشهر", "9 months"), 1.9085), (("سنة", "1 year"), 1.9085)],
   ("من أسبوع إلى سنة", "1 week to 1 year"), ("حسب المدة", "By tenor"), MN, lst=U)

# ======================= IDB =======================
IB = "IDB"; IBL = lab("بنك التنمية الصناعية", "Industrial Development Bank")
IBS = "https://www.idb.com.eg/%D8%A7%D9%84%D8%AE%D8%AF%D9%85%D8%A7%D8%AA/%D8%AE%D8%AF%D9%85%D8%A7%D8%AA-%D8%A7%D9%84%D8%A3%D9%81%D8%B1%D8%A7%D8%AF/%D8%A7%D9%84%D8%AD%D8%B3%D8%A7%D8%A8%D8%A7%D8%AA-%D9%88%D8%A7%D9%84%D9%88%D8%AF%D8%A7%D8%A6%D8%B9/"
IBSV = IBS + "%D8%AD%D8%B3%D8%A7%D8%A8%D8%A7%D8%AA-%D8%A7%D9%84%D8%AA%D9%88%D9%81%D9%8A%D8%B1/"
IBD = IBS + "%D8%A7%D9%84%D9%88%D8%AF%D8%A7%D8%A6%D8%B9-%D9%88%D8%A7%D9%84%D8%B4%D9%87%D8%A7%D8%AF%D8%A7%D8%AA/"
IBR = ("الاسترداد بعد 6 أشهر من الإصدار مع غرامة استرداد حسب السنة كما في الصفحة", "Redemption after 6 months from issue with a fee by year, as printed on the page")
IBF = ("للأفراد الطبيعيين فقط", "Natural-person individuals only")
IBNA = ("العائد معلن بالبنك ولا تطبعه الصفحة (غير متاح)", "The rate is announced by the bank and not printed on the page (not available)")
def ibna(i, cat, nm, dur, pay, mn, extra=()):
    P(E, i, IB, cat, nm, "fixed", FIX, None, ("غير متاح (العائد معلن بالبنك ولا تطبعه الصفحة)", "Not available (the rate is announced by the bank and not printed on the page)"), dur, pay, mn, IBL, IBD, [IBNA, *extra])
P(E, "idb-star-saving", IB, ACC, ("حساب توفير ستار (جنيه)", "Star saving account (EGP)"), "variable", TIER, 13.0, ("من 5.00% حتى 13.00% بحسب الشريحة", "From 5.00% up to 13.00% by tier"), OPEN, M_,
  ("5,000 جم", "EGP 5,000"), IBL, IBSV, [("يُحسب على الحد الأدنى للرصيد خلال الشهر", "Applied to the minimum balance during the month")],
  [tp("أقل من 5 آلاف جم", "Under 5K", 5.0), tp("5 آلاف حتى أقل من 100 ألف", "5K to under 100K", 7.25), tp("100 ألف حتى أقل من 400 ألف", "100K to under 400K", 8.0),
   tp("400 ألف حتى أقل من مليون", "400K to under 1 million", 8.5), tp("مليون حتى أقل من 5 ملايين", "1 to under 5 million", 9.5), tp("5 ملايين حتى أقل من 10 ملايين", "5 to under 10 million", 10.75),
   tp("10 ملايين حتى أقل من 20 مليوناً", "10 to under 20 million", 11.5), tp("20 مليوناً فأكثر", "20 million and above", 13.0)])
P(U, "usd-idb-saving", IB, ACC, ("حساب توفير دولاري", "USD saving account"), "variable", TIER, 1.65, ("من 0.50% حتى 1.65% بحسب الرصيد ودورية الصرف", "From 0.50% up to 1.65% by balance and payout frequency"), OPEN, ("كل 6 أشهر أو سنوي", "Every 6 months or annual"),
  ("طبقاً للتعريفة المصرفية", "Per the bank tariff"), IBL, IBSV, [("يُطبق على الحد الأدنى للرصيد شهرياً", "Applied to the minimum balance each month")],
  [tp("أقل من 5 آلاف دولار (كل 6 أشهر)", "Under USD 5K (every 6 months)", 0.50), tp("أقل من 5 آلاف دولار (سنوي)", "Under USD 5K (annual)", 0.75),
   tp("5 آلاف دولار فأعلى (كل 6 أشهر)", "USD 5K and above (every 6 months)", 1.40), tp("5 آلاف دولار فأعلى (سنوي)", "USD 5K and above (annual)", 1.65)])
P(U, "usd-idb-development-3y", IB, CERT, ("شهادة التنمية بالدولار (3 سنوات)", "Development USD certificate (3 years)"), "fixed", FIX, 4.75, ("4.75% سنوياً صرف شهري", "4.75% per year, monthly payout"), s3, M_,
  ("500 دولار ومضاعفاتها", "USD 500 and multiples"), IBL, IBD, [IBR, IBF])
P(E, "idb-star-3y", IB, CERT, ("شهادة ستار ذات العائد المتدرج (3 سنوات)", "Star stepped-return certificate (3 years)"), "fixed", FIX, 21.0,
  ("21.00% السنة الأولى ثم 16.25% ثم 12.50%", "21.00% in year 1, then 16.25%, then 12.50%"), s3, M_, ("5,000 جم ومضاعفاتها", "EGP 5,000 and multiples"), IBL, IBD, [IBR, IBF],
  [tp("السنة الأولى", "Year 1", 21.0), tp("السنة الثانية", "Year 2", 16.25), tp("السنة الثالثة", "Year 3", 12.5)])
P(E, "idb-ikhtiyarak-3y", IB, CERT, ("شهادة اختيارك الثلاثية ذات العائد الثابت (جنيه)", "Ikhtiyarak 3-year fixed-return certificate (EGP)"), "fixed", FIX, 18.25,
  ("من 18.00% حتى 18.25% بحسب دورية الصرف", "From 18.00% up to 18.25% by payout frequency"), s3, ("شهري أو ربع سنوي", "Monthly or quarterly"), ("5,000 جم ومضاعفاتها", "EGP 5,000 and multiples"), IBL, IBD, [IBR, IBF],
  [tp(*M_, 18.0), tp(*Q_, 18.25)])
VARF = ("العائد = سعر الإيداع لليلة واحدة المعلن من البنك المركزي + هامش (الرقم غير متاح لأنه معادلة)", "Return = the CBE overnight deposit rate plus a margin (no number available because it is a formula)")
P(E, "idb-development-3y-var", IB, CERT, ("شهادة التنمية الثلاثية ذات العائد المتغير (جنيه)", "Development 3-year variable-return certificate (EGP)"), "variable", VCOR, None,
  ("غير متاح (سعر الإيداع لليلة واحدة + 0.50% شهري، + 0.75% ربع سنوي)", "Not available (overnight deposit rate + 0.50% monthly, + 0.75% quarterly)"), s3, ("شهري أو ربع سنوي", "Monthly or quarterly"), ("100 جم ومضاعفاتها", "EGP 100 and multiples"), IBL, IBD, [VARF, IBR])
P(E, "idb-development-5y-var", IB, CERT, ("شهادة التنمية الخماسية ذات العائد المتغير (جنيه)", "Development 5-year variable-return certificate (EGP)"), "variable", VCOR, None,
  ("غير متاح (سعر الإيداع السنوي للبنك المركزي شهري، + 0.25% ربع سنوي)", "Not available (the CBE annual deposit rate monthly, + 0.25% quarterly)"), s5, ("شهري أو ربع سنوي", "Monthly or quarterly"), ("500 جم ومضاعفاتها", "EGP 500 and multiples"), IBL, IBD, [VARF, IBR])
ibna("idb-td", DEP, ("الودائع لأجل (جنيه)", "Time deposits (EGP)"), ("من أسبوع إلى عام", "1 week to 1 year"), ("عند نهاية المدة", "At the end of the term"), ("1,000 جم", "EGP 1,000"))
ibna("idb-value-plus", DEP, ("وديعة فاليو بلس مدفوعة مقدماً (جنيه)", "Value Plus prepaid-interest deposit (EGP)"), ("3 أو 6 أو 12 شهراً", "3, 6 or 12 months"), ("العائد مقدماً", "Interest paid in advance"), ("100,000 جم", "EGP 100,000"))
ibna("idb-prime-12m", DEP, ("ودائع برايم 12 شهراً (جنيه)", "Prime 12-month deposits (EGP)"), ("12 شهراً", "12 months"), M_, ("100,000 جم", "EGP 100,000"))
ibna("idb-allegiance-18m", DEP, ("ودائع اليجانس 18 شهراً (جنيه)", "Allegiance 18-month deposits (EGP)"), ("18 شهراً", "18 months"), ("مقدماً أو في نهاية المدة", "In advance or at the end of the term"), ("100,000 جم", "EGP 100,000"))
ibna("idb-step-up-6m", DEP, ("ودائع ستيب أب 6 أشهر (جنيه)", "Step-up 6-month deposits (EGP)"), ("6 أشهر", "6 months"), M_, ("100,000 جم", "EGP 100,000"))

# ---- AIB accounts ----
AIA = "https://www.aib.com.eg/accounts"
AIM = ("العائد يُحسب على الحد الأدنى للرصيد خلال الشهر", "Interest is calculated on the minimum balance during the month")
P(E, "aib-saving-egp", AI, ACC, ("حساب التوفير للأفراد (جنيه)", "Individuals saving account (EGP)"), "variable", TIER, 13.0, ("من 12.00% حتى 13.00% بحسب دورية الصرف", "From 12.00% up to 13.00% by payout frequency"), OPEN,
  ("شهري أو ربع سنوي أو نصف سنوي أو سنوي", "Monthly, quarterly, semi-annual or annual"), ("200,000 جم (حد فتح الحساب للأفراد)", "EGP 200,000 (individuals' opening balance)"), AIL, AIA, [AIM],
  [tp(*M_, 12.0), tp(*Q_, 12.5), tp("صرف نصف سنوي", "Semi-annual payout", 12.75), tp(*Y_, 13.0)])
P(E, "aib-day-by-day", AI, ACC, ("حساب التوفير يوم بيوم (جنيه)", "Day by Day saving account (EGP)"), "variable", TIER, 9.0, ("حتى 9.00% سنوياً", "Up to 9.00% per year"), OPEN,
  ("يُحسب يومياً ويُصرف شهرياً", "Calculated daily and paid monthly"), ("10,000 جم للاحتساب", "EGP 10,000 to earn interest"), AIL, AIA)
P(E, "aib-golden-saving", AI, ACC, ("حساب التوفير الذهبي (جنيه)", "Golden saving account (EGP)"), "fixed", FIX, 14.0, ("14.00% سنوياً", "14.00% per year"), OPEN, M_,
  ("5 ملايين جم", "EGP 5 million"), AIL, AIA, [AIM, ("للأفراد فقط", "Individuals only")])
P(U, "usd-aib-saving", AI, ACC, ("حساب التوفير بالدولار للأفراد", "Individuals USD saving account"), "variable", TIER, 2.0, ("حتى 2.00% سنوياً", "Up to 2.00% per year"), OPEN,
  ("ربع سنوي أو نصف سنوي", "Quarterly or semi-annual"), ("10,000 دولار للاحتساب", "USD 10,000 to earn interest"), AIL, AIA)
P(U, "usd-aib-golden-saving", AI, ACC, ("حساب التوفير الذهبي (دولار)", "Golden saving account (USD)"), "fixed", FIX, 2.1, ("2.10% سنوياً", "2.10% per year"), OPEN, M_,
  ("5 ملايين دولار", "USD 5 million"), AIL, AIA, [AIM, ("للأفراد فقط", "Individuals only")])

# ---- ADCB completion ----
P(E, "adcb-fixed-7y", AC, CERT, ("الشهادات الثابتة (7 سنوات)", "Fixed certificates (7 years)"), "fixed", FIX, 8.25, ("من 8.00% حتى 8.25% سنوياً", "From 8.00% up to 8.25% per year"), ("7 سنوات", "7 years"), ("شهري أو ربع سنوي", "Monthly or quarterly"), NAS, ACL, ACU, [ACN],
  [tp(*M_, 8.00), tp(*Q_, 8.25)])
P(E, "adcb-fixed-10y", AC, CERT, ("الشهادات الثابتة (10 سنوات)", "Fixed certificates (10 years)"), "fixed", FIX, 7.25, ("من 7.00% حتى 7.25% سنوياً", "From 7.00% up to 7.25% per year"), ("10 سنوات", "10 years"), ("ربع سنوي أو سنوي", "Quarterly or annual"), NAS, ACL, ACU, [ACN],
  [tp(*Q_, 7.00), tp(*Y_, 7.25)])
P(E, "adcb-diamond-3y", AC, CERT, ("شهادة دايموند المتناقصة (3 سنوات)", "Decreasing Diamond certificate (3 years)"), "fixed", FIX, 8.5, ("8.50% السنة الأولى ثم 7.50% ثم 6.50%", "8.50% in year 1, then 7.50%, then 6.50%"), s3, Q_, NAS, ACL, ACU, [ACN],
  [tp("السنة الأولى", "Year 1", 8.5), tp("السنة الثانية", "Year 2", 7.5), tp("السنة الثالثة", "Year 3", 6.5)])
ACNT = ("الجدول الرسمي لأسعار الحسابات والودائع بالصفحة", "Official accounts and deposits rates table on the page")
def acr(i, cat, nm, rows, dur, pay, mn, lst=None, extra=()):
    hr = max(v for _, v in rows)
    P(lst if lst is not None else E, i, AC, cat, nm, "variable", TIER, hr, (f"حتى {hr}% سنوياً", f"Up to {hr}% per year"), dur, pay, mn, ACL, ACU, [ACNT, *extra], [tp(a[0], a[1], v) for a, v in rows])
def tr(a, b, v): return ((a, b), v)
acr("adcb-td-egp", DEP, ("الودائع لأجل (جنيه)", "Time deposits (EGP)"), [tr("أسبوع", "1 week", 10.0), tr("أسبوعان", "2 weeks", 10.0), tr("شهر", "1 month", 10.5), tr("3 أشهر", "3 months", 10.75), tr("6 أشهر", "6 months", 11.25), tr("12 شهراً", "12 months", 11.5)],
    ("من أسبوع إلى 12 شهراً", "1 week to 12 months"), ("حسب المدة", "By tenor"), NAS)
P(E, "adcb-premium-td-1y", AC, DEP, ("وديعة Premium لمدة سنة (جنيه)", "Premium 1-year time deposit (EGP)"), "fixed", FIX, 13.0, ("13.00% سنوياً", "13.00% per year"), ("سنة", "1 year"), M_, NAS, ACL, ACU, [ACNT])
P(U, "usd-adcb-first-green-td", AC, DEP, ("وديعة First Green بالدولار لمدة سنة (فائدة مقدمة)", "First Green 1-year USD deposit (interest upfront)"), "fixed", FIX, 1.0, ("1.00% سنوياً", "1.00% per year"), ("سنة", "1 year"), ("فائدة مقدمة", "Interest upfront"), NAS, ACL, ACU, [ACNT])
acr("adcb-monthly-saving", ACC, ("حساب التوفير الشهري (أفراد)", "Monthly saving account (individuals)"),
    [tr("فوق 10 آلاف حتى 50 ألف", "Above 10K to 50K", 3.25), tr("فوق 50 ألف حتى 100 ألف", "Above 50K to 100K", 3.5), tr("فوق 100 ألف حتى 500 ألف", "Above 100K to 500K", 3.75), tr("فوق 500 ألف حتى 750 ألف", "Above 500K to 750K", 4.0),
     tr("فوق 750 ألف حتى مليون", "Above 750K to 1M", 7.25), tr("فوق مليون حتى 5 ملايين", "Above 1M to 5M", 7.5), tr("فوق 5 ملايين حتى 10 ملايين", "Above 5M to 10M", 7.75), tr("فوق 10 ملايين حتى 25 مليوناً", "Above 10M to 25M", 9.0), tr("فوق 25 مليوناً", "Above 25M", 11.75)],
    OPEN, ("شهري (على أقل رصيد دائن)", "Monthly (on the lowest closing credit balance)"), NAS)
P(E, "adcb-tawfeer-plus", AC, ACC, ("حساب توفير بلس", "Tawfeer Plus saving account"), "variable", TIER, 9.5, ("من 8.50% حتى 9.50% بحسب دورية الصرف", "From 8.50% up to 9.50% by payout frequency"), OPEN, ("شهري أو ربع سنوي أو نصف سنوي أو سنوي", "Monthly, quarterly, semi-annual or annual"), NAS, ACL, ACU, [ACNT],
  [tp(*M_, 8.5), tp(*Q_, 8.75), tp("صرف نصف سنوي", "Semi-annual payout", 9.0), tp(*Y_, 9.5)])
acr("adcb-speed-up", ACC, ("حساب سبيد أب للتوفير", "Speed Up saving account"),
    [tr("حتى 10 آلاف", "0 to 10K", 0.0), tr("فوق 10 آلاف حتى 50 ألف", "Above 10K to 50K", 2.5), tr("فوق 50 ألف حتى 250 ألف", "Above 50K to 250K", 4.5), tr("فوق 250 ألف حتى 500 ألف", "Above 250K to 500K", 5.5), tr("فوق 500 ألف حتى مليون", "Above 500K to 1M", 6.5), tr("فوق مليون", "Above 1M", 7.5)],
    OPEN, ("حسب الشريحة", "By tier"), NAS)
acr("adcb-el-naharda", ACC, ("حساب النهاردة (أفراد)", "Al Naharda account (individuals)"),
    [tr("حتى 100 ألف", "Up to 100K", 0.0), tr("فوق 100 ألف حتى 250 ألف", "Above 100K to 250K", 2.5), tr("فوق 250 ألف حتى 500 ألف", "Above 250K to 500K", 2.75), tr("فوق 500 ألف حتى مليون", "Above 500K to 1M", 3.25), tr("فوق مليون حتى مليونين", "Above 1M to 2M", 3.75),
     tr("فوق مليونين حتى 3 ملايين", "Above 2M to 3M", 4.25), tr("فوق 3 ملايين حتى 4 ملايين", "Above 3M to 4M", 4.75), tr("فوق 4 ملايين حتى 5 ملايين", "Above 4M to 5M", 5.25), tr("فوق 5 ملايين", "Above 5M", 5.5)],
    OPEN, ("حسب الشريحة", "By tier"), NAS)
P(E, "adcb-aspire-daily", AC, ACC, ("حساب أسباير اليومي (أونلاين)", "Aspire Daily account (online)"), "variable", TIER, 14.0, ("14% فوق 50 ألف، و0% أقل من 50 ألف", "14% above 50K, 0% below 50K"), OPEN, ("يومي", "Daily"), NAS, ACL, ACU, [ACNT],
  [tp("أقل من 50 ألف", "Below 50K", 0.0), tp("فوق 50 ألف", "Above 50K", 14.0)])
P(E, "adcb-aspire-monthly", AC, ACC, ("حساب أسباير الشهري (أونلاين)", "Aspire Daily Monthly account (online)"), "variable", TIER, 15.5, ("15.5% فوق 50 ألف، و0% أقل من 50 ألف", "15.5% above 50K, 0% below 50K"), OPEN, M_, NAS, ACL, ACU, [ACNT],
  [tp("أقل من 50 ألف", "Below 50K", 0.0), tp("فوق 50 ألف", "Above 50K", 15.5)])
acr("adcb-daily-current", ACC, ("الحساب الجاري اليومي بعائد (أفراد)", "Interest-bearing daily current account (individuals)"),
    [tr("حتى 500 ألف", "Up to 500K", 0.0), tr("فوق 500 ألف حتى 750 ألف", "Above 500K to 750K", 3.25), tr("فوق 750 ألف حتى مليون", "Above 750K to 1M", 4.75), tr("فوق مليون حتى 5 ملايين", "Above 1M to 5M", 5.75), tr("فوق 5 ملايين حتى 10 ملايين", "Above 5M to 10M", 6.75),
     tr("فوق 10 ملايين حتى 15 مليوناً", "Above 10M to 15M", 7.75), tr("فوق 15 مليوناً", "Above 15M", 8.25)],
    OPEN, ("يومي ويُصرف شهرياً", "Daily, credited monthly"), NAS)

# ---- AWB completion ----
AWD = "https://www.attijariwafabank.com.eg/ar/services/Retail/deposits/"
P(E, "awb-variable-plus-3y", AW, CERT, ("شهادة الادخار بلس ذات العائد المتغير (3 سنوات)", "Plus variable-return savings certificate (3 years)"), "variable", VCOR, 20.5,
  ("سعر العائد الحالي 20.50% سنوياً صرف شهري (سعر إيداع المركزي + 0.50%)", "Current rate 20.50% per year, monthly payout (CBE deposit rate + 0.50%)"), s3, M_, ("مليون جم", "EGP 1 million"), AWL, AWD + "3-years-variable-plus-cd",
  [NOTE_VAR, ("غرامة الكسر بعد 6 أشهر: 10% ثم 8% ثم 6% حسب السنة", "Early-redemption fee after 6 months: 10%, 8%, 6% by year")])
P(U, "usd-awb-golden-3y", AW, CERT, ("شهادة الادخار الثلاثية بالدولار", "3-year USD savings certificate"), "fixed", FIX, 4.75, ("من 4.00% حتى 4.75% سنوياً حسب دورية الصرف", "From 4.00% up to 4.75% per year by payout frequency"), s3, ("شهري أو ربع سنوي أو سنوي", "Monthly, quarterly or annual"),
  ("1,000 دولار", "USD 1,000"), AWL, AWD + "usd-3-years-golden-cd", [("رسوم الاسترداد المبكر: 2% ثم 1.5% ثم 1% حسب السنة", "Early-redemption fee: 2%, 1.5%, 1% by year")],
  [tp(*M_, 4.0), tp(*Q_, 4.25), tp(*Y_, 4.75)])
AWN = ("الصفحة تقول سعراً ثابتاً تنافسياً ولا تطبع الرقم (غير متاح)", "The page says a competitive fixed rate but does not print the number (not available)")
P(E, "awb-flexi-3in1", AW, DEP, ("الوديعة لأجل Flexi 3 in 1", "Flexi 3 in 1 time deposit"), "fixed", FIX, None, ("غير متاح (الرقم غير مطبوع)", "Not available (the number is not printed)"), ("12 شهراً", "12 months"), Q_, NAS, AWL, AWD + "flexi-3-in-1-time-deposit",
  [AWN, ("لا غرامة على الاسترداد قبل الاستحقاق", "No fee for redemption before maturity")])
P(E, "awb-maxi-td", AW, DEP, ("الوديعة لأجل Maxi", "Maxi time deposit"), "fixed", FIX, None, ("غير متاح (الرقم غير مطبوع)", "Not available (the number is not printed)"), ("12 شهراً", "12 months"), NAS, NAS, AWL, AWD + "maxi-time-deposits",
  [AWN, ("رسوم الاسترداد المبكر 3% من المبلغ المسحوب", "Early-redemption fee 3% of the amount withdrawn")])

# ======================= ABK =======================
AK = "ABK"; AKL = lab("البنك الأهلي الكويتي - مصر", "Al Ahli Bank of Kuwait - Egypt")
AKB = "https://www.abkegypt.com/ar/Personal/Products/Accounts-and-Deposits/"
AKC = AKB + "Certificates/"; AKS = AKB + "Saving-Accounts/"
def akn(d): return (f"سعر ساري من {d[0]}", f"Rate effective from {d[1]}")
def ak(i, cat, nm, rt, rtl, rows, dur, pay, mn, url, eff, lst=None, extra=()):
    hr = max(v for _, v in rows)
    P(lst if lst is not None else E, i, AK, cat, nm, rt, rtl, hr, (f"حتى {hr}% سنوياً" if len(rows) > 1 else f"{hr}% سنوياً", f"Up to {hr}% per year" if len(rows) > 1 else f"{hr}% per year"), dur, pay, mn, AKL, url,
      [akn(eff), *extra], [tp(a[0], a[1], v) for a, v in rows])
D1 = ("1 نوفمبر 2026", "1 Nov 2026"); D16 = ("16 نوفمبر 2026", "16 Nov 2026"); D12 = ("12 يناير 2026", "12 Jan 2026"); D15 = ("15 فبراير 2026", "15 Feb 2026")
ARD = ("الاسترداد بعد 6 أشهر من الإصدار", "Redemption after 6 months from issue")
ak("abk-floating-3y", CERT, ("الشهادة ذات العائد المتغير (3 سنوات)", "Floating-return certificate (3 years)"), "variable", VCOR, [(("صرف يومي", "Daily payout"), 20.0), (M_, 20.5), (Q_, 20.0)], s3,
   ("يومي أو شهري أو ربع سنوي", "Daily, monthly or quarterly"), NAS, AKC + "Floating-Certificate", D1, extra=[ARD])
ak("abk-fixed-3y-mutamayeza", CERT, ("شهادة المتميزة الثابتة (3 سنوات)", "Mutamayeza fixed certificate (3 years)"), "fixed", FIX, [(("صرف يومي", "Daily payout"), 16.0), (M_, 19.0)], s3,
   ("يومي أو شهري", "Daily or monthly"), ("10,000 جم", "EGP 10,000"), AKC + "Fixed-Certificate-of-Deposit-in-EGP", D16, extra=[ARD])
ak("abk-fixed-3y-golden", CERT, ("الشهادة الذهبية الثابتة (3 سنوات)", "Golden fixed certificate (3 years)"), "fixed", FIX, [(Q_, 16.25)], s3, Q_, ("1,000 جم", "EGP 1,000"), AKC + "Fixed-Certificate-of-Deposit-in-EGP", D16, extra=[ARD])
ak("abk-fixed-4y", CERT, ("شهادة المتميزة الثابتة (4 سنوات)", "Mutamayeza fixed certificate (4 years)"), "fixed", FIX, [(M_, 14.0)], ("4 سنوات", "4 years"), M_, ("1,000 جم", "EGP 1,000"), AKC + "Fixed-Certificate-of-Deposit-in-EGP", D16, extra=[ARD])
ak("abk-fixed-5y", CERT, ("الشهادة الثابتة (5 سنوات)", "Fixed certificate (5 years)"), "fixed", FIX, [(("صرف يومي", "Daily payout"), 10.5), (M_, 13.0), (("عند الاستحقاق", "At maturity"), 10.5)], s5,
   ("يومي أو شهري أو عند الاستحقاق", "Daily, monthly or at maturity"), ("1,000 جم", "EGP 1,000"), AKC + "Fixed-Certificate-of-Deposit-in-EGP", D16, extra=[ARD])
ak("abk-decreasing-3y", CERT, ("الشهادة المتناقصة (3 سنوات)", "Decreasing certificate (3 years)"), "fixed", FIX,
   [(("صرف شهري: السنة الأولى", "Monthly payout: year 1"), 19.0), (("صرف شهري: السنة الثانية", "Monthly payout: year 2"), 15.0), (("صرف شهري: السنة الثالثة", "Monthly payout: year 3"), 11.0),
    (("صرف سنوي: السنة الأولى", "Annual payout: year 1"), 21.0), (("صرف سنوي: السنة الثانية", "Annual payout: year 2"), 16.5), (("صرف سنوي: السنة الثالثة", "Annual payout: year 3"), 12.0)], s3,
   ("شهري أو سنوي", "Monthly or annual"), ("1,000 جم", "EGP 1,000"), AKC + "Fixed-Certificate-of-Deposit-in-EGP", D16, extra=[ARD])
ak("abk-accumulated", CERT, ("الشهادة التراكمية (3، 7، 10 سنوات)", "Accumulated certificate (3, 7 and 10 years)"), "fixed", FIX,
   [(("3 سنوات", "3 years"), 15.77), (("7 سنوات", "7 years"), 10.40), (("10 سنوات", "10 years"), 9.59)], ("3 أو 7 أو 10 سنوات", "3, 7 or 10 years"), ("تراكمي (عند الاستحقاق)", "Cumulative (at maturity)"), NAS,
   AKC + "Accumulated-Certificate-of-Deposit-in-EGP", D12, extra=[ARD])
ak("usd-abk-fixed-3y", CERT, ("الشهادة الثابتة بالدولار (3 سنوات)", "Fixed USD certificate (3 years)"), "fixed", FIX, [(M_, 3.0)], s3, M_, ("500 دولار", "USD 500"),
   AKC + "Fixed-USD-Certificate-of-Deposit", ("غير متاح (التاريخ غير مطبوع)", "not available (the date is not printed)"), lst=U, extra=[ARD])
P(E, "abk-golden-saving", AK, ACC, ("حساب التوفير الذهبي (جنيه)", "Golden saving account (EGP)"), "variable", TIER, 18.0,
  ("حتى 18.00% سنوياً (شهري)", "Up to 18.00% per year (monthly)"), OPEN, ("صرف شهري", "Monthly payout"),
  ("5,000 جم (الاحتساب من 100,000 جم)", "EGP 5,000 (interest from EGP 100,000)"), AKL, AKS + "Golden-Saving-Account",
  [akn(("1 ديسمبر 2026", "1 December 2026")), ("للأفراد فقط، والفائدة على أقل رصيد خلال الشهر", "Individuals only; interest is calculated on the lowest balance during the month")],
  [tp("0 - 99,999 جم", "EGP 0 - 99,999", 0.0), tp("100,000 - 499,999 جم", "EGP 100,000 - 499,999", 12.0), tp("500,000 - 999,999 جم", "EGP 500,000 - 999,999", 13.0), tp("1,000,000 - 4,999,999 جم", "EGP 1,000,000 - 4,999,999", 15.0),
   tp("5,000,000 - 9,999,999 جم", "EGP 5,000,000 - 9,999,999", 16.0), tp("10,000,000 - 19,999,999 جم", "EGP 10,000,000 - 19,999,999", 16.75), tp("20,000,000 جم فأكثر", "EGP 20,000,000 and above", 18.0)])
ak("abk-saving", ACC, ("حساب التوفير (جنيه)", "Saving account (EGP)"), "variable", TIER, [(("حتى", "Up to"), 16.0)], OPEN, ("يومي أو شهري", "Daily or monthly"), ("5,000 جم", "EGP 5,000"), AKS + "Saving-Account", D15,
   extra=[("الشرائح غير مطبوعة", "The tiers are not printed")])
ak("abk-variable-saving", ACC, ("حساب التوفير المتغير (جنيه)", "Variable saving account (EGP)"), "variable", VCOR, [(("حتى", "Up to"), 14.25)], OPEN, M_, ("5,000 جم (الاحتساب من 10,000 جم)", "EGP 5,000 (interest from EGP 10,000)"), AKS + "Variable-Saving-Account", D1, extra=[NOTE_VAR])
ak("abk-future", ACC, ("حساب فيوتشر وفيوتشر بلس للشباب", "Future and Future Plus youth accounts"), "variable", TIER,
   [(("من 1,000 حتى 49,999", "1,000 to 49,999"), 5.0), (("من 50,000 حتى 99,999", "50,000 to 99,999"), 6.0), (("من 100,000 فأكثر", "100,000 and above"), 7.0)], OPEN, ("يومي", "Daily"), ("100 جم", "EGP 100"), AKS, D15,
   extra=[("فيوتشر للأعمار 15 إلى 21 وفيوتشر بلس من 21 إلى 26", "Future is for ages 15 to 21 and Future Plus for 21 to 26")])
ak("usd-abk-saving", ACC, ("حساب التوفير بالدولار", "USD saving account"), "variable", TIER, [(("حتى", "Up to"), 2.75)], OPEN, ("يومي", "Daily"), ("400 دولار", "USD 400"), AKS + "Saving-Account", ("غير متاح (التاريخ غير مطبوع)", "not available (the date is not printed)"), lst=U)

# ======================= AL BARAKA =======================
BK = "ALBARAKA"; BKL = lab("بنك البركة مصر", "Al Baraka Bank Egypt"); BKB = "https://www.albaraka.com.eg/ar/personal/"
def bk(i, cat, nm, rt, rtl, hr, rd, dur, pay, mn, url, extra=(), tiers=(), lst=None):
    P(lst if lst is not None else E, i, BK, cat, nm, rt, rtl, hr, rd, dur, pay, mn, BKL, url, list(extra), tiers, islamic=True)
BKV = ("العائد متغير", "The return is variable")
bk("baraka-elite-plus-3y", CERT, ("شهادة البركة إيليت بلس (3 سنوات)", "Al Baraka Elite Plus certificate (3 years)"), "variable", ("متغير", "Variable"), 17.5, ("17.50% سنوياً صرف شهري", "17.50% per year, monthly payout"), s3, M_, ("50,000 جم", "EGP 50,000"), BKB + "albaraka-elite-plus/", [BKV])
bk("baraka-elite-3y", CERT, ("شهادة البركة إيليت (3 سنوات)", "Al Baraka Elite certificate (3 years)"), "variable", ("متغير", "Variable"), 17.0, ("17.00% سنوياً صرف شهري", "17.00% per year, monthly payout"), s3, M_, ("1,000 جم", "EGP 1,000"), BKB + "al-baraka-bank-elite-cd/", [BKV])
bk("baraka-diamond-3y", CERT, ("شهادة البركة دايموند (3 سنوات)", "Al Baraka Diamond certificate (3 years)"), "variable", ("متغير", "Variable"), 17.25, ("لا يقل عن 17.25% سنوياً صرف سنوي", "Not less than 17.25% per year, annual payout"), s3, Y_, ("1,000 جم", "EGP 1,000"), BKB + "diamond-certificate/", [BKV])
bk("baraka-platinum-3y", CERT, ("شهادة البركة بلاتينيوم (3 سنوات)", "Al Baraka Platinum certificate (3 years)"), "variable", VCOR, None, ("غير متاح (سعر الكوريدور ناقص 0.50%)", "Not available (the corridor rate minus 0.50%)"), s3, M_, ("1,000 جم", "EGP 1,000"), BKB + "al-baraka-platinum-cd/", [NOTE_VAR])
bk("usd-baraka-cd-3y", CERT, ("شهادة البركة بالدولار (3 سنوات)", "Al Baraka USD certificate (3 years)"), "fixed", FIX, 4.5, ("4.50% سنوياً صرف شهري", "4.50% per year, monthly payout"), s3, M_, ("100 دولار", "USD 100"), BKB + "cds/", lst=U)
bk("baraka-savings", ACC, ("حسابات التوفير (شهري، ربع سنوي، نصف سنوي، سنوي)", "Saving accounts (monthly, quarterly, semi-annual, annual)"), "variable", ("متغير حسب الرصيد", "Variable by balance"), 16.0, ("عائد متغير يصل إلى 16% سنوياً", "Variable return of up to 16% per year"), OPEN,
   ("شهري أو ربع سنوي أو نصف سنوي أو سنوي", "Monthly, quarterly, semi-annual or annual"), NAS, BKB + "savings-account/", [("الشرائح غير مطبوعة، والنسبة من إعلان الصفحة", "The tiers are not printed; the figure is from the page's announcement"), ("للأفراد فقط", "Individuals only")])
bk("baraka-edge-td", DEP, ("ودائع Edge (جنيه)", "Edge deposits (EGP)"), "variable", ("متغير", "Variable"), 16.0, ("عائد يصل إلى 15.50% شهرياً أو 16.00% نهاية المدة", "Up to 15.50% paid monthly or up to 16.00% at the end of the term"), ("من شهر حتى سنة", "1 month up to 1 year"), ("شهري أو نهاية المدة", "Monthly or at the end of the term"), NAS, BKB + "tds/", [BKV],
   [tp("صرف شهري (حتى)", "Monthly payout (up to)", 15.5), tp("نهاية المدة (حتى)", "End of term (up to)", 16.0)])
bk("baraka-td-6m-1y", DEP, ("ودائع 6 أشهر وسنة ذات العائد الشهري (جنيه)", "6-month and 1-year monthly-return deposits (EGP)"), "variable", ("متغير", "Variable"), 13.75, ("عائد يصل إلى 13.75% شهرياً", "Up to 13.75% paid monthly"), ("6 أشهر أو سنة", "6 months or 1 year"), M_, NAS, BKB + "tds/", [BKV])
bk("baraka-td-variable", DEP, ("ودائع البركة لأجل المتغيرة (جنيه)", "Al Baraka variable time deposits (EGP)"), "variable", ("متغير", "Variable"), 6.5, ("من 1.50% حتى 6.50% بحسب المدة", "From 1.50% up to 6.50% by tenor"), ("من 7 أيام إلى سنتين", "7 days to 2 years"), ("عند نهاية المدة", "At the end of the term"), NAS, BKB + "tds/",
   [("الاسترداد قبل شهر يخصم 100% من العائد وبعده 80%", "Redemption within a month forfeits 100% of the return and after a month 80%")],
   [tp("7 أيام (من 100 ألف)", "7 days (from 100K)", 1.5), tp("14 يوماً (من 50 ألف)", "14 days (from 50K)", 2.0), tp("شهر (من 10 آلاف)", "1 month (from 10K)", 3.25), tp("شهر مميزة (من 100 ألف)", "Premium 1 month (from 100K)", 6.25),
    tp("شهران (من 5 آلاف)", "2 months (from 5K)", 5.0), tp("3 شهور (من 500 جم)", "3 months (from EGP 500)", 5.5), tp("6 أشهر (من 500 جم)", "6 months (from EGP 500)", 5.75), tp("سنة (من 500 جم)", "1 year (from EGP 500)", 6.0), tp("سنتان (من 500 جم)", "2 years (from EGP 500)", 6.5)])

# ======================= AREB (Egyptian Arab Land Bank) =======================
AR_ = "AREB"; ARL = lab("البنك العقاري المصري العربي", "Egyptian Arab Land Bank"); ARU = "https://www.eal-bank.com/VI/home_ar.asp?p="
def _vf(d, de): return (f"سارية من {d} وفق الصفحة", f"Valid from {de} per the page")
P(E, "areb-shomol-3y", AR_, CERT, ("شهادة الشمول بالجنيه المصري (3 سنوات)", "Inclusion certificate in EGP (3 years)"), "fixed", FIX, 11.25, ("11.00% شهرياً أو 11.25% ربع سنوي", "11.00% monthly or 11.25% quarterly"), s3, ("شهري أو ربع سنوي", "Monthly or quarterly"), ("1,000 جم", "EGP 1,000"), ARL, ARU + "certshow&kind=1",
  [_vf("1 نوفمبر 2026", "1 November 2026"), ("الاسترداد بعد 6 شهور، والتمويل بضمان الشهادة حتى 90% من الرصيد", "Redemption after 6 months; financing against the certificate up to 90% of the balance")],
  [tp(*M_, 11.0), tp(*Q_, 11.25)])
P(E, "areb-family-3y", AR_, CERT, ("شهادة العائلة ذات العائد المتغير (3 سنوات)", "Family variable-return certificate (3 years)"), "variable", VCOR, 19.5, ("19.50% شهرياً", "19.50% monthly"), s3, M_, NAS, ARL, ARU + "certshow&kind=2",
  [_vf("12 نوفمبر 2026", "12 November 2026"), ("العائد = آخر سعر كوريدور إيداع لليلة واحدة ناقص 0.75", "Return = the latest overnight corridor deposit rate minus 0.75")], [])
P(U, "usd-areb-kanz-fixed", AR_, CERT, ("شهادة الكنز الدولارية (3، 4، 5 سنوات)", "Al Kanz USD certificate (3, 4 and 5 years)"), "fixed", FIX, 2.25, ("من 2.23% حتى 2.25% سنوياً", "From 2.23% up to 2.25% per year"), ("3 أو 4 أو 5 سنوات", "3, 4 or 5 years"), ("شهري أو ربع سنوي", "Monthly or quarterly"), ("1,000 دولار", "USD 1,000"), ARL, ARU + "certshow&kind=1",
  [_vf("1 نوفمبر 2026", "1 November 2026"), ("الاسترداد بعد 12 شهراً، والتمويل بضمان الشهادة حتى 80% من الرصيد", "Redemption after 12 months; financing against the certificate up to 80% of the balance")],
  [tp("3 سنوات: شهري", "3 years: monthly", 2.23), tp("3 سنوات: ربع سنوي", "3 years: quarterly", 2.25), tp("4 سنوات: ربع سنوي", "4 years: quarterly", 2.25), tp("5 سنوات: ربع سنوي", "5 years: quarterly", 2.25)])

# ======================= ABE (Agricultural Bank of Egypt) =======================
AE = "ABE"; AEL = lab("البنك الزراعي المصري", "Agricultural Bank of Egypt"); AEU = "https://abe.com.eg/"
NOTE_ABE = ("الموقع الرسمي لا يؤرخ المعدلات المنشورة ولم يتسنَّ التأكد من تاريخ سريانها؛ الأرقام المعروضة هي المطبوعة على الموقع وقت المراجعة ويُعاد فحص الموقع دورياً",
            "The official website does not date its published rates and their effective date could not be confirmed; the figures shown are those printed on the site at the time of review, and the site is re-checked periodically")
NABE = ("غير متاح (الصفحة الرسمية لا تطبع نسبة العائد)", "Not available (the official page does not print the rate)")
RED6 = ("الاسترداد بعد 6 أشهر من الإصدار وفق القيم الاستردادية المقررة من البنك", "Redemption after 6 months from issue at the bank's set redemption values")
P(E, "abe-amman-3y", AE, CERT, ("شهادة الأمان الثلاثية ذات العائد الشهري الثابت (جنيه)", "Al Amman three-year fixed monthly-return certificate (EGP)"), "fixed", FIX, 10.5,
  ("10.50% شهرياً ثابتاً طوال مدة الشهادة", "10.50% paid monthly, fixed for the whole term"), s3, M_, ("500 جم", "EGP 500"), AEL, AEU + "al-amman_certificate_individuals.html",
  [NOTE_ABE, ("فئات الشهادة من 500 جم حتى مليون جنيه", "Denominations from EGP 500 up to one million"), RED6], [tp(*M_, 10.5)])
P(E, "abe-hassad-3y", AE, CERT, ("شهادة الحصاد الثلاثية ذات العائد الشهري الثابت (جنيه)", "Al Hassad three-year fixed monthly-return certificate (EGP)"), "fixed", FIX, None, NABE,
  s3, M_, ("1,000 جم", "EGP 1,000"), AEL, AEU + "al-hassad_certificate_individuals.html",
  [NOTE_ABE, RED6, ("الاقتراض بضمان الشهادة حتى 80% من قيمتها الاسمية بعائد مدين يزيد 2% عن سعر الشهادة", "Financing against the certificate up to 80% of its nominal value at a debit rate 2% above the certificate rate")])
P(E, "abe-namaa-5y", AE, CERT, ("شهادات النماء الخماسية ذات العائد الشهري الثابت (جنيه)", "Al Namaa five-year fixed monthly-return certificates (EGP)"), "fixed", FIX, None, NABE,
  s5, M_, ("1,000 جم", "EGP 1,000"), AEL, AEU + "al-namaa_certificate_individuals.html",
  [NOTE_ABE, ("فئات 1,000، 5,000، 10,000، 50,000، 100,000 جنيه", "Denominations EGP 1,000 / 5,000 / 10,000 / 50,000 / 100,000"), RED6])
P(E, "abe-tarkumia-1y", AE, CERT, ("الشهادة التراكمية السنوية (جنيه)", "Annual accumulative certificate (EGP)"), "fixed", FIX, None, NABE,
  ("سنة واحدة", "1 year"), ("شهري أو مع نهاية المدة", "Monthly or at the end of the term"), ("925 جم", "EGP 925"), AEL, AEU + "al-trkmeya_certificate.html",
  [NOTE_ABE, ("شهادة ذات عائد تراكمي، والاسترداد بعد 3 أشهر من الإصدار", "An accumulative-return certificate; redemption after 3 months from issue")])
P(E, "abe-saving-egp", AE, ACC, ("حساب التوفير للأفراد (جنيه)", "Individual saving account (EGP)"), "variable", ("متغير", "Variable"), None, NABE,
  OPEN, Q_, ("100 جم", "EGP 100"), AEL, AEU + "individual-saving-account.html",
  [NOTE_ABE, ("العائد معفى من الضرائب، والسحب والإيداع في أي وقت من أي فرع", "The return is tax-exempt; deposits and withdrawals at any time from any branch")])
P(E, "abe-saving-pension", AE, ACC, ("توفير المعاش (جنيه)", "Pension saving account (EGP)"), "variable", ("متغير", "Variable"), None, NABE,
  OPEN, M_, ("1,000 جم", "EGP 1,000"), AEL, AEU + "individual-saving-account.html", [NOTE_ABE])
P(U, "usd-abe-dollar-3y", AE, CERT, ("شهادة الدولار الثلاثية (دولار)", "Three-year USD certificate (USD)"), "fixed", FIX, 2.0,
  ("2.00% ربع سنوي", "2.00% paid quarterly"), s3, Q_, ("100 دولار", "USD 100"), AEL, AEU + "al-dollar_certificate.html",
  [NOTE_ABE, RED6], [tp(*Q_, 2.0)])
P(U, "usd-abe-saving-fx", AE, ACC, ("حساب التوفير بالعملات الأجنبية (دولار ويورو وإسترليني)", "Foreign-currency saving account (USD, EUR, GBP)"), "variable", ("متغير", "Variable"), None, NABE,
  OPEN, Y_, ("50 دولاراً / 20 يورو / 20 جنيهاً إسترلينياً", "USD 50 / EUR 20 / GBP 20"), AEL, AEU + "individual-saving-account.html", [NOTE_ABE])

# ======================= NXT (Bank NXT) =======================
NX = "NXT"; NXL = lab("بنك نكست", "Bank NXT"); NXU = "https://www.banknxteg.com/"
NOTE_NXT = ("الموقع الرسمي لا يؤرخ المعدلات المنشورة ولم يتسنَّ التأكد من تاريخ سريانها؛ الأرقام المعروضة هي المطبوعة على الموقع وقت المراجعة ويُعاد فحص الموقع دورياً",
            "The official website does not date its published rates and their effective date could not be confirmed; the figures shown are those printed on the site at the time of review, and the site is re-checked periodically")
NXT_EXP = ("معدل ربح متوقع ومتغير، يخضع للتسوية والتنضيض الحكمي بصفة دورية وفق نتائج الاستثمار الفعلية",
           "An expected, variable profit rate, subject to periodic settlement and final reconciliation based on actual investment results")
RED_NXT = ("الاسترداد بعد 6 أشهر من الإصدار وفق جدول الاسترداد المعلن من البنك", "Redemption after 6 months from issue per the bank's announced redemption schedule")
BORR95 = ("الاقتراض بضمان الشهادة حتى 95% من قيمتها الاسمية", "Borrowing against the certificate up to 95% of its nominal value")
REV3 = "3 ديسمبر 2026"
CU = NXU + "personal/deposits/certificate-of-deposit/"; SA = NXU + "personal/accounts/saving-account/"
TD = NXU + "personal/deposits/time-deposit/"; IC = NXU + "islamic/deposits/certificate-of-deposit/"
IA = NXU + "islamic/accounts/investment-accounts/"; IT = NXU + "islamic/deposits/time-deposit/"
SA_ = ("صرف نصف سنوي", "Semi-annual payout"); D_ = ("صرف يومي", "Daily payout")
P(E, "nxt-edge-3y", NX, CERT, ("شهادة NXT Edge الثلاثية ذات العائد المتغير (جنيه)", "NXT Edge three-year variable-return certificate (EGP)"), "variable", VCOR, 21.0,
  ("شهري 20.50% / ربع سنوي 21.00% حالياً (سعر إيداع البنك المركزي +0.5% / +1%) بحد أدنى مضمون 17.75%", "Currently 20.50% monthly / 21.00% quarterly (CBE deposit rate +0.5% / +1%) with a 17.75% guaranteed floor"),
  s3, ("شهري أو ربع سنوي", "Monthly or quarterly"), ("50,000 جم ومضاعفات 1,000", "EGP 50,000 and multiples of 1,000"), NXL, CU,
  [NOTE_NXT, ("العائد متغير مرتبط بسعر الإيداع المعلن من البنك المركزي مع حد أدنى مضمون 17.75%", "Variable return linked to the CBE announced deposit rate with a 17.75% guaranteed floor"), RED_NXT, BORR95],
  [tp(*M_, 20.5), tp(*Q_, 21.0)], reviewedDate=REV3)
P(E, "nxt-fixed-3y", NX, CERT, ("شهادة الادخار الثلاثية ذات العائد الثابت (جنيه)", "Three-year fixed-rate saving certificate (EGP)"), "fixed", FIX, 18.5,
  ("من 18.00% حتى 18.50% سنوياً حسب دورية الصرف", "From 18.00% up to 18.50% per year by payout frequency"), s3, ("شهري أو ربع سنوي أو نصف سنوي أو سنوي", "Monthly, quarterly, semi-annual or annual"),
  ("1,000 جم ومضاعفاتها", "EGP 1,000 and multiples"), NXL, CU, [NOTE_NXT, RED_NXT, BORR95],
  [tp(*M_, 18.0), tp(*Q_, 18.25), tp(*SA_, 18.35), tp(*Y_, 18.5)], reviewedDate=REV3)
P(E, "nxt-fixed-4y", NX, CERT, ("شهادة الادخار الرباعية ذات العائد الثابت (جنيه)", "Four-year fixed-rate saving certificate (EGP)"), "fixed", FIX, 18.75,
  ("من 18.00% حتى 18.75% سنوياً حسب دورية الصرف", "From 18.00% up to 18.75% per year by payout frequency"), ("4 سنوات", "4 years"), ("شهري أو ربع سنوي أو نصف سنوي أو سنوي", "Monthly, quarterly, semi-annual or annual"),
  ("1,000 جم ومضاعفاتها", "EGP 1,000 and multiples"), NXL, CU, [NOTE_NXT, RED_NXT],
  [tp(*M_, 18.0), tp(*Q_, 18.25), tp(*SA_, 18.5), tp(*Y_, 18.75)], reviewedDate=REV3)
P(E, "nxt-fixed-5y", NX, CERT, ("شهادة الادخار الخماسية ذات العائد الثابت (جنيه)", "Five-year fixed-rate saving certificate (EGP)"), "fixed", FIX, 12.75,
  ("من 12.25% حتى 12.75% سنوياً حسب دورية الصرف", "From 12.25% up to 12.75% per year by payout frequency"), s5, ("شهري أو ربع سنوي أو سنوي", "Monthly, quarterly or annual"),
  ("1,000 جم ومضاعفاتها", "EGP 1,000 and multiples"), NXL, CU, [NOTE_NXT, RED_NXT, BORR95],
  [tp(*M_, 12.25), tp(*Q_, 12.5), tp(*Y_, 12.75)], reviewedDate=REV3)
P(E, "nxt-variable-3y", NX, CERT, ("شهادة الادخار الثلاثية ذات العائد المتغير (جنيه)", "Three-year variable-return saving certificate (EGP)"), "variable", VCOR, 19.0,
  ("يصل إلى: يومي 18.75% / شهري 18.85% / ربع سنوي 19.00%", "Up to: 18.75% daily / 18.85% monthly / 19.00% quarterly"), s3, ("يومي أو شهري أو ربع سنوي", "Daily, monthly or quarterly"),
  ("10,000 جم ومضاعفات 1,000", "EGP 10,000 and multiples of 1,000"), NXL, CU, [NOTE_NXT, RED_NXT, BORR95], reviewedDate=REV3)
ZERO50 = (("أقل من 50,000 جم", "Under EGP 50,000"), ("0.00% سنوياً", "0.00% per year"))
P(E, "nxt-daily-win", NX, ACC, ("حساب التوفير اليومي Daily Win (جنيه)", "Daily Win daily saving account (EGP)"), "variable", TIER, 15.0,
  ("من 0.00% حتى 15.00% سنوياً حسب الشريحة (للعملاء الجدد من الأفراد)", "From 0.00% up to 15.00% per year by tier (new individual customers)"), OPEN, ("يومي", "Daily"),
  ("الحد الأدنى لاحتساب العائد 10,000 جم", "Minimum balance to earn a return: EGP 10,000"), NXL, SA,
  [NOTE_NXT, ("الفائدة تُضاف يومياً على الرصيد الختامي اليومي؛ شريحة ما يزيد عن المليون تُطبق فقط على الزيادة", "Interest is added daily on the daily closing balance; the over-one-million tier applies only to the excess")],
  [(("أقل من 10,000 جم", "Under EGP 10,000"), ("0.00% سنوياً", "0.00% per year")), tp("من 10,000 إلى 1,000,000 جم", "EGP 10,000 to 1,000,000", 15.0),
   (("أكثر من 1,000,000 جم (على الزيادة فقط)", "Over EGP 1,000,000 (on the excess only)"), ("12.00% سنوياً", "12.00% per year"))], reviewedDate=REV3)
P(E, "nxt-saving-plus-monthly", NX, ACC, ("حساب توفير بلس الشهري (جنيه)", "Savings Plus monthly account (EGP)"), "variable", TIER, 18.0,
  ("من 0.00% حتى 18.00% سنوياً حسب الشريحة (يُحتسب على أقل رصيد خلال الشهر)", "From 0.00% up to 18.00% per year by tier (calculated on the lowest monthly balance)"), OPEN, M_,
  ("5,000 جم لفتح الحساب (العائد من 50,000 جم)", "EGP 5,000 to open (return from EGP 50,000)"), NXL, SA, [NOTE_NXT],
  [ZERO50, tp("من 50,000 إلى 500,000 جم", "EGP 50,000 to 500,000", 13.0), tp("من 500,000 إلى 5,000,000 جم", "EGP 500,000 to 5,000,000", 16.5),
   tp("من 5,000,000 إلى 20,000,000 جم", "EGP 5,000,000 to 20,000,000", 17.0), tp("أكثر من 20,000,000 جم", "Over EGP 20,000,000", 18.0)], reviewedDate=REV3)
P(E, "nxt-saving-daily", NX, ACC, ("حساب التوفير اليومي (جنيه)", "Daily saving account (EGP)"), "variable", TIER, 15.25,
  ("من 0.00% حتى 15.25% سنوياً حسب الشريحة", "From 0.00% up to 15.25% per year by tier"), OPEN, ("يومي", "Daily"),
  ("5,000 جم لفتح الحساب (العائد من 50,000 جم)", "EGP 5,000 to open (return from EGP 50,000)"), NXL, SA,
  [NOTE_NXT, ("تغطية تأمينية مجانية حتى 1,000,000 جم (تطبق الشروط والأحكام)", "Free insurance coverage up to EGP 1,000,000 (terms and conditions apply)")],
  [ZERO50, tp("من 50,000 إلى 500,000 جم", "EGP 50,000 to 500,000", 11.0), tp("من 500,000 إلى 5,000,000 جم", "EGP 500,000 to 5,000,000", 12.25),
   tp("أكثر من 5,000,000 جم", "Over EGP 5,000,000", 15.25)], reviewedDate=REV3)
P(E, "nxt-saving-plus-annual", NX, ACC, ("حساب توفير بلس السنوي (جنيه)", "Savings Plus annual account (EGP)"), "fixed", FIX, 8.0,
  ("8.00% سنوياً (صرف سنوي)", "8.00% per year (annual payout)"), OPEN, Y_, ("5,000 جم", "EGP 5,000"), NXL, SA, [NOTE_NXT], reviewedDate=REV3)
P(E, "nxt-td-egp", NX, DEP, ("الودائع لأجل بالجنيه المصري", "Time deposits in EGP"), "fixed", FIX, 8.0,
  ("من 6.50% حتى 8.00% سنوياً حسب المدة", "From 6.50% up to 8.00% per year by tenor"), ("من شهر إلى سنة", "From one month to one year"), ("عند التجديد أو تُضاف للحساب", "On renewal or credited to the account"),
  NAS, NXL, TD, [NOTE_NXT, ("تتجدد تلقائياً بنفس المدة بسعر الفائدة المعلن عند التجديد؛ تسهيلات حتى 90% من قيمة الوديعة", "Auto-renews for the same tenor at the rate announced at renewal; facilities up to 90% of the deposit value")],
  [tp("شهر", "One month", 6.5), tp("شهرين", "Two months", 6.5), tp("ثلاثة أشهر", "Three months", 7.0), tp("ستة أشهر", "Six months", 7.5), tp("اثنا عشر شهراً", "Twelve months", 8.0)], reviewedDate=REV3)
P(E, "nxt-td-upfront-egp", NX, DEP, ("ودائع العائد المدفوع مقدماً (جنيه)", "Upfront-return deposits (EGP)"), "fixed", FIX, 14.75,
  ("شهر 14.75% / ثلاثة أشهر 14.50% / ستة أشهر 13.00% سنوياً (العائد مدفوع مقدماً)", "14.75% for one month / 14.50% for three months / 13.00% for six months per year (return paid upfront)"), ("شهر أو ثلاثة أو ستة أشهر", "One, three or six months"),
  ("مقدماً", "Upfront"), ("500,000 جم ومضاعفات 1,000", "EGP 500,000 and multiples of 1,000"), NXL, TD,
  [NOTE_NXT, ("عنوان الصفحة معروض كصورة؛ المطابقة تمت من بنية الجدول وقواعد الاسترداد", "The page heading is image-rendered; matching was done from the table structure and redemption rules")],
  [tp("شهر", "One month", 14.75), tp("ثلاثة أشهر", "Three months", 14.5), tp("ستة أشهر", "Six months", 13.0)], reviewedDate=REV3)
P(E, "isl-nxt-mudaraba-3y", NX, CERT, ("شهادة الادخار الإسلامية بالمضاربة (3 سنوات)", "Islamic mudaraba saving certificate (three years)"), "variable", VCOR, 17.25,
  ("معدل ربح استرشادي يصل إلى 17.25% سنوياً (متوقع ومتغير)", "Indicative expected profit rate up to 17.25% per year (expected and variable)"), s3,
  ("شهري أو ربع سنوي أو نصف سنوي أو سنوي", "Monthly, quarterly, semi-annual or annual"), ("فئة الشهادة 1,000 جم ومضاعفاتها", "Certificate denomination EGP 1,000 and multiples"),
  NXL, IC, [NOTE_NXT, NXT_EXP, RED_NXT, ("معتمدة من هيئة الفتوى والرقابة الشرعية بالبنك", "Approved by the bank's Fatwa and Sharia Supervisory Board")], reviewedDate=REV3, islamic=True)
P(E, "isl-nxt-invest-daily", NX, ACC, ("حساب الاستثمار اليومي الإسلامي (مضاربة)", "Islamic daily investment account (mudaraba)"), "variable", TIER, 15.0,
  ("الأرباح المتوقعة: من 0.00% حتى 15.00% سنوياً حسب الشريحة", "Expected profits: from 0.00% up to 15.00% per year by tier"), OPEN, ("يومي تحت حساب التسوية", "Daily under settlement"),
  ("الحد الأدنى لاحتساب العائد 10,000 جم", "Minimum balance to earn a return: EGP 10,000"), NXL, IA, [NOTE_NXT, NXT_EXP],
  [(("أقل من 10,000 جم", "Under EGP 10,000"), ("0.00% سنوياً", "0.00% per year")), tp("من 10,000 إلى 1,000,000 جم", "EGP 10,000 to 1,000,000", 15.0),
   (("أكثر من 1,000,000 جم (على الزيادة فقط)", "Over EGP 1,000,000 (on the excess only)"), ("12.00% سنوياً", "12.00% per year"))], reviewedDate=REV3, islamic=True)
P(E, "isl-nxt-plus-monthly", NX, ACC, ("حساب توفير بلس الشهري الإسلامي (مضاربة)", "Islamic Savings Plus monthly account (mudaraba)"), "variable", TIER, 17.75,
  ("الربح المتوقع سنوياً يصل إلى 17.75% حسب الشريحة", "Expected annual profit up to 17.75% by tier"), OPEN, ("شهري تحت حساب التسوية", "Monthly under settlement"),
  ("10,000 جم لفتح الحساب (العائد من 50,000 جم)", "EGP 10,000 to open (return from EGP 50,000)"), NXL, IA, [NOTE_NXT, NXT_EXP],
  [ZERO50, tp("من 50,000 إلى 500,000 جم", "EGP 50,000 to 500,000", 12.75), tp("من 500,000 إلى 5,000,000 جم", "EGP 500,000 to 5,000,000", 16.25),
   tp("من 5,000,000 إلى 20,000,000 جم", "EGP 5,000,000 to 20,000,000", 16.75), tp("أكثر من 20,000,000 جم", "Over EGP 20,000,000", 17.75)], reviewedDate=REV3, islamic=True)
P(E, "isl-nxt-daily-plus", NX, ACC, ("حساب توفير يومي بلس الإسلامي (مضاربة)", "Islamic Daily Savings Plus account (mudaraba)"), "variable", TIER, 15.0,
  ("الربح المتوقع سنوياً يصل إلى 15.00% حسب الشريحة", "Expected annual profit up to 15.00% by tier"), OPEN, ("يومي تحت حساب التسوية", "Daily under settlement"),
  ("10,000 جم لفتح الحساب (العائد من 50,000 جم)", "EGP 10,000 to open (return from EGP 50,000)"), NXL, IA, [NOTE_NXT, NXT_EXP],
  [ZERO50, tp("من 50,000 إلى 500,000 جم", "EGP 50,000 to 500,000", 10.75), tp("من 500,000 إلى 5,000,000 جم", "EGP 500,000 to 5,000,000", 12.0),
   tp("أكثر من 5,000,000 جم", "Over EGP 5,000,000", 15.0)], reviewedDate=REV3, islamic=True)
P(E, "isl-nxt-wakala-td", NX, DEP, ("الودائع الإسلامية بالوكالة (جنيه)", "Islamic wakala deposits (EGP)"), "variable", ("متغير", "Variable"), None, NAS,
  ("من شهر إلى سنة", "From one month to one year"), ("شهري أو ربع سنوي أو نصف سنوي أو نهاية المدة", "Monthly, quarterly, semi-annual or at maturity"),
  ("1,000 جم ومضاعفاتها", "EGP 1,000 and multiples"), NXL, IT,
  [NOTE_NXT, NXT_EXP, ("الصفحة الرسمية لا تطبع نسبة العائد؛ مرابحات إسلامية بضمان الوديعة حتى 85%", "The official page does not print a return rate; Islamic murabaha against the deposit up to 85%")], reviewedDate=REV3, islamic=True)
P(E, "isl-nxt-wakala-upfront", NX, DEP, ("ودائع الوكالة الإسلامية ذات العائد المدفوع مقدماً (جنيه)", "Islamic wakala upfront-return deposits (EGP)"), "variable", ("متغير", "Variable"), 13.75,
  ("ربح متوقع: شهر 13.75% / ثلاثة أشهر 13.50% / ستة أشهر 12.00%", "Expected profit: 13.75% for one month / 13.50% for three months / 12.00% for six months"), ("شهر أو ثلاثة أو ستة أشهر", "One, three or six months"),
  ("مقدماً تحت حساب التسوية", "Upfront under settlement"), ("500,000 جم ومضاعفات 1,000", "EGP 500,000 and multiples of 1,000"), NXL, IT,
  [NOTE_NXT, NXT_EXP],
  [tp("شهر", "One month", 13.75), tp("ثلاثة أشهر", "Three months", 13.5), tp("ستة أشهر", "Six months", 12.0)], reviewedDate=REV3, islamic=True)
P(U, "usd-nxt-fixed-3y", NX, CERT, ("الشهادة الدولارية الثلاثية ذات العائد الثابت (دولار)", "Three-year fixed-rate USD certificate"), "fixed", FIX, 4.3,
  ("من 4.15% حتى 4.30% سنوياً حسب دورية الصرف", "From 4.15% up to 4.30% per year by payout frequency"), s3, ("شهري أو ربع سنوي أو نصف سنوي أو سنوي", "Monthly, quarterly, semi-annual or annual"),
  NAS, NXL, CU, [NOTE_NXT, RED_NXT], [tp(*M_, 4.15), tp(*Q_, 4.2), tp(*SA_, 4.25), tp(*Y_, 4.3)], reviewedDate=REV3)
P(U, "usd-nxt-fixed-5y", NX, CERT, ("الشهادة الدولارية الخماسية ذات العائد الثابت (دولار)", "Five-year fixed-rate USD certificate"), "fixed", FIX, 2.25,
  ("2.25% سنوياً ثابت لكل دوريات الصرف", "2.25% per year fixed for all payout frequencies"), s5, ("شهري أو ربع سنوي أو نصف سنوي أو سنوي", "Monthly, quarterly, semi-annual or annual"),
  NAS, NXL, CU, [NOTE_NXT, ("الاسترداد بعد 6 أشهر بعائد الودائع المقرر لنفس المدة", "Redemption after 6 months at the deposit rate set for the same tenor")], reviewedDate=REV3)
P(U, "usd-nxt-td", NX, DEP, ("الودائع الدولارية لأجل (دولار)", "USD time deposits"), "fixed", FIX, 1.0,
  ("من 0.25% حتى 1.00% سنوياً حسب المدة", "From 0.25% up to 1.00% per year by tenor"), ("من شهر إلى سنة", "From one month to one year"), ("عند التجديد أو تُضاف للحساب", "On renewal or credited to the account"),
  NAS, NXL, TD, [NOTE_NXT],
  [tp("شهر", "One month", 0.25), tp("شهرين", "Two months", 0.25), tp("ثلاثة أشهر", "Three months", 0.5), tp("ستة أشهر", "Six months", 0.75), tp("اثنا عشر شهراً", "Twelve months", 1.0)], reviewedDate=REV3)
P(U, "usd-nxt-td-upfront", NX, DEP, ("الودائع الدولارية ذات العائد المدفوع مقدماً", "USD upfront-return deposits"), "variable", ("متغير", "Variable"), None, NAS,
  ("من شهر إلى سنة", "From one month to one year"), ("مقدماً", "Upfront"), ("500 دولار ومضاعفات 500", "USD 500 and multiples of 500"), NXL, TD,
  [NOTE_NXT, ("الصفحة الرسمية لا تطبع نسبة العائد؛ يُحدد وفقاً لسعر الفائدة المعلن عند الربط", "The official page does not print a return rate; it is set per the announced rate at placement")], reviewedDate=REV3)
P(U, "isl-usd-nxt-wakala-upfront", NX, DEP, ("ودائع الوكالة الإسلامية الدولارية ذات العائد المدفوع مقدماً", "Islamic wakala USD upfront-return deposits"), "variable", ("متغير", "Variable"), None, NAS,
  ("من شهر إلى سنة", "From one month to one year"), ("مقدماً تحت حساب التسوية", "Upfront under settlement"), ("5,000 دولار ومضاعفات 1,000", "USD 5,000 and multiples of 1,000"), NXL, IT,
  [NOTE_NXT, NXT_EXP], reviewedDate=REV3, islamic=True)

# ======================= ABC (Bank ABC Egypt) =======================
AB = "ABC"; ABL = lab("بنك ABC مصر", "Bank ABC Egypt"); ABU = "https://www.bank-abc.com/ar/CountrySites/Egypt/"
NOTE_ABC = ("الموقع الرسمي لا ينشر أسعار العائد على صفحات المنتجات؛ عُرضت خصائص المنتجات كما وردت مع تسجيل العائد غير متاح لحين التأكد من مصدر رسمي للأسعار",
            "The official website does not publish return rates on its product pages; product features are shown as published with the return recorded as not available until an official rate source is confirmed")
RED_ABC = ("لا يجوز الاسترداد إلا بعد مرور 6 أشهر على تاريخ الشراء", "Redemption only after 6 months from the purchase date")
BORR_ABC = ("إمكانية الحصول على تسهيلات ائتمانية بضمان الوعاء الادخاري", "Credit facilities available against the savings product")
ABCU = ABU + "ProductsServices/Retail-Banking/certificates-of-deposit/"; ABSA = ABU + "ProductsServices/Retail-Banking/saving-accounts/"
ABTD = ABU + "ProductsServices/Retail-Banking/time-deposits/"; ABFU = ABU + "AboutABC/abc-mutual-funds"
P(E, "abc-cert-3y-fixed", AB, CERT, ("شهادة ادخار الثلاث سنوات ذات العائد الثابت (جنيه)", "Three-year fixed-return savings certificate (EGP)"), "fixed", FIX, None, NAS,
  s3, M_, ("1,000 جنيه", "EGP 1,000"), ABL, ABCU, [NOTE_ABC, RED_ABC, BORR_ABC], reviewedDate=REV3)
P(E, "abc-cert-3y-premium", AB, CERT, ("شهادة ادخار الثلاث سنوات المميزة ذات العائد الثابت (جنيه)", "Premium three-year fixed-return savings certificate (EGP)"), "fixed", FIX, None, NAS,
  s3, ("شهري أو ربع سنوي", "Monthly or quarterly"), ("10,000 جنيه", "EGP 10,000"), ABL, ABCU, [NOTE_ABC, RED_ABC, BORR_ABC], reviewedDate=REV3)
P(E, "abc-cert-3y-variable", AB, CERT, ("شهادة ادخار الثلاث سنوات ذات العائد المتغير (جنيه)", "Three-year variable-return savings certificate (EGP)"), "variable", VCOR, None, NAS,
  s3, ("شهري أو ربع سنوي", "Monthly or quarterly"), ("1,000 جنيه", "EGP 1,000"), ABL, ABCU,
  [NOTE_ABC, ("عائد متغير يتحرك تلقائياً مع تغير معدل العائد لدى البنك المركزي المصري", "Variable return that adjusts automatically with Central Bank of Egypt rate changes"), RED_ABC, BORR_ABC], reviewedDate=REV3)
P(E, "abc-cert-5y-fixed", AB, CERT, ("شهادة ادخار الخمس سنوات ذات العائد الثابت (جنيه)", "Five-year fixed-return savings certificate (EGP)"), "fixed", FIX, None, NAS,
  s5, ("شهري أو ربع سنوي", "Monthly or quarterly"), ("1,000 جنيه", "EGP 1,000"), ABL, ABCU, [NOTE_ABC, RED_ABC, BORR_ABC], reviewedDate=REV3)
P(E, "abc-cert-7y-fixed", AB, CERT, ("شهادة ادخار السبع سنوات ذات العائد الثابت (جنيه)", "Seven-year fixed-return savings certificate (EGP)"), "fixed", FIX, None, NAS,
  ("7 سنوات", "7 years"), ("نصف سنوي أو سنوي", "Semi-annual or annual"), ("1,000 جنيه", "EGP 1,000"), ABL, ABCU, [NOTE_ABC, RED_ABC, BORR_ABC], reviewedDate=REV3)
P(E, "abc-cert-10y-fixed", AB, CERT, ("شهادة ادخار العشر سنوات ذات العائد الثابت (جنيه)", "Ten-year fixed-return savings certificate (EGP)"), "fixed", FIX, None, NAS,
  ("10 سنوات", "10 years"), ("نصف سنوي أو سنوي", "Semi-annual or annual"), ("1,000 جنيه", "EGP 1,000"), ABL, ABCU, [NOTE_ABC, RED_ABC, BORR_ABC], reviewedDate=REV3)
P(E, "abc-saving", AB, ACC, ("حساب التوفير (جنيه)", "Saving account (EGP)"), "variable", TIER, None, NAS, OPEN,
  ("دوريات صرف متعددة حسب اختيار العميل", "Multiple payout periods at the customer's choice"),
  ("5,000 جنيه لفتح الحساب (احتساب الفائدة من 2,000 جنيه)", "EGP 5,000 to open (interest from EGP 2,000)"), ABL, ABSA,
  [NOTE_ABC, ("تُحتسب الفائدة على أدنى رصيد متوفر خلال الشهر؛ الحساب متوفر بعملات متعددة", "Interest is calculated on the lowest available monthly balance; the account is available in multiple currencies")], reviewedDate=REV3)
P(E, "abc-saving-yom-beyom", AB, ACC, ("حساب التوفير يوم بيوم (جنيه)", "Yom Beyom daily saving account (EGP)"), "variable", TIER, None, NAS, OPEN,
  ("يومي (تُضاف للحساب شهرياً)", "Daily (credited monthly)"),
  ("5,000 جنيه لفتح الحساب (احتساب الفائدة من 100,000 جنيه)", "EGP 5,000 to open (interest from EGP 100,000)"), ABL, ABSA,
  [NOTE_ABC, ("عائد تصاعدي بشرائح حسب رصيد الإقفال اليومي؛ تُحتسب الفائدة يومياً وتُضاف للحساب شهرياً", "Stepped return in tiers by daily closing balance; interest accrues daily and is credited monthly")], reviewedDate=REV3)
P(E, "abc-saving-shield", AB, ACC, ("حساب التوفير شيلد (جنيه)", "Shield saving account (EGP)"), "variable", TIER, None, NAS, OPEN,
  ("دوريات صرف متنوعة", "Various payout frequencies"), NAS, ABL, ABSA,
  [NOTE_ABC, ("مزايا تأمينية مجانية مرتبطة بالحساب", "Free insurance benefits linked to the account")], reviewedDate=REV3)
P(E, "abc-td-regular", AB, DEP, ("الودائع العادية لأجل", "Regular time deposits"), "fixed", FIX, None, NAS,
  ("من أسبوع إلى سنة", "From one week to one year"), NAS, NAS, ABL, ABTD,
  [NOTE_ABC, ("متوفرة بالجنيه المصري وعملات أجنبية متعددة؛ للأفراد والشركات", "Available in EGP and multiple foreign currencies; for individuals and companies"), BORR_ABC], reviewedDate=REV3)
P(E, "abc-td-golden", AB, DEP, ("الودائع الذهبية ذات العائد الثابت", "Golden fixed-return deposits"), "fixed", FIX, None, NAS,
  ("شهر أو 3 أو 6 أشهر أو سنة", "One, 3 or 6 months or one year"), NAS, NAS, ABL, ABTD,
  [NOTE_ABC, ("تقدم للأفراد فقط", "Offered to individuals only"), BORR_ABC], reviewedDate=REV3)
P(E, "abc-td-smart", AB, DEP, ("ودائع سمارت ذات العائد الثابت", "Smart fixed-return deposits"), "fixed", FIX, None, NAS,
  ("سنة أو سنتان أو 3 سنوات", "One, two or 3 years"), ("شهري أو ربع سنوي أو نصف سنوي", "Monthly, quarterly or semi-annual"), NAS, ABL, ABTD,
  [NOTE_ABC, ("للأفراد والشركات", "For individuals and companies"), BORR_ABC], reviewedDate=REV3)
P(E, "abc-td-waves", AB, DEP, ("ودائع ويفز المتغيرة", "Waves variable deposits"), "variable", VCOR, None, NAS,
  ("3 أشهر أو 6 أشهر أو سنة", "3 months, 6 months or one year"), NAS, NAS, ABL, ABTD,
  [NOTE_ABC, ("عائد متغير يتحرك تلقائياً مع تغير معدل الفائدة لدى البنك المركزي المصري؛ للأفراد والشركات", "Variable return that adjusts automatically with Central Bank of Egypt rate changes; for individuals and companies"), BORR_ABC], reviewedDate=REV3)
P(E, "abc-td-upfront", AB, DEP, ("الوديعة ذات العائد المقدم (جنيه)", "Upfront-return deposit (EGP)"), "fixed", FIX, None, NAS,
  ("30 أو 90 أو 180 أو 270 يوماً", "30, 90, 180 or 270 days"), ("مقدماً في نفس يوم ربط الوديعة", "Upfront on the placement day"), NAS, ABL, ABTD,
  [NOTE_ABC, ("للأفراد والشركات", "For individuals and companies"), BORR_ABC], reviewedDate=REV3)
P(U, "usd-abc-cert-3y", AB, CERT, ("شهادة الادخار الدولارية الثلاثية ذات العائد الثابت (دولار)", "Three-year fixed-return USD savings certificate"), "fixed", FIX, None, NAS,
  s3, M_, ("500 دولار", "USD 500"), ABL, ABCU, [NOTE_ABC, RED_ABC, BORR_ABC], reviewedDate=REV3)
P(U, "usd-abc-cert-5y", AB, CERT, ("شهادة الادخار الدولارية الخماسية ذات العائد الثابت (دولار)", "Five-year fixed-return USD savings certificate"), "fixed", FIX, None, NAS,
  s5, Q_, ("500 دولار", "USD 500"), ABL, ABCU, [NOTE_ABC, RED_ABC, BORR_ABC], reviewedDate=REV3)
P(U, "usd-abc-td", AB, DEP, ("الودائع لأجل بالعملات الأجنبية", "Foreign-currency time deposits"), "fixed", FIX, None, NAS,
  ("من أسبوع إلى سنة", "From one week to one year"), NAS, NAS, ABL, ABTD,
  [NOTE_ABC, ("متوفرة بعملات أجنبية متعددة؛ للأفراد والشركات", "Available in multiple foreign currencies; for individuals and companies")], reviewedDate=REV3)
FUNDS_ABC = [
 dict(id="abc-growth-fund", bankId=AB, officialName="صندوق استثمار بنك المؤسسة العربية المصرفية ذو النمو الرأسمالي بالجنيه المصري",
      manager="غير متاح في الصفحة الرسمية", type="نمو رأسمالي بالجنيه", isDailySubscription=False,
      publishedPerformance="غير متاح (الصفحة الرسمية لا تنشر أداءً للصندوق)", performancePeriod="غير متاح", navPrice="غير متاح",
      sourceLabel="الموقع الرسمي لبنك ABC مصر - صناديق الاستثمار", sourceUrl=ABFU, reviewedDate=REV3),
 dict(id="abc-mazaya-fund", bankId=AB, officialName="صندوق استثمار بنك المؤسسة العربية المصرفية النقدي للسيولة ذو العائد اليومي التراكمي (مزايا)",
      manager="غير متاح في الصفحة الرسمية", type="نقدي / سيولة يومية بعائد تراكمي", isDailySubscription=True,
      publishedPerformance="غير متاح (الصفحة الرسمية لا تنشر أداءً للصندوق)", performancePeriod="غير متاح", navPrice="غير متاح",
      sourceLabel="الموقع الرسمي لبنك ABC مصر - صناديق الاستثمار", sourceUrl=ABFU, reviewedDate=REV3)]
PAIRS.setdefault("صندوق استثمار بنك المؤسسة العربية المصرفية ذو النمو الرأسمالي بالجنيه المصري", "Bank ABC (Arab Banking Corporation) capital growth fund in EGP")
PAIRS.setdefault("صندوق استثمار بنك المؤسسة العربية المصرفية النقدي للسيولة ذو العائد اليومي التراكمي (مزايا)", "Bank ABC money market liquidity fund with daily cumulative return (Mazaya)")
PAIRS.setdefault("غير متاح في الصفحة الرسمية", "Not available on the official page")
PAIRS.setdefault("نمو رأسمالي بالجنيه", "EGP capital growth")
PAIRS.setdefault("نقدي / سيولة يومية بعائد تراكمي", "Money market / daily liquidity with cumulative return")
PAIRS.setdefault("غير متاح (الصفحة الرسمية لا تنشر أداءً للصندوق)", "Not available (the official page does not publish fund performance)")
PAIRS.setdefault("الموقع الرسمي لبنك ABC مصر - صناديق الاستثمار", "Bank ABC Egypt official site, investment funds")
PAIRS.setdefault("بنك ABC مصر", "Bank ABC Egypt (ABC)")
ABC_FUNDS_STAGED = FUNDS_ABC  # staged in preview/egp_extra.json["funds"] (data/knowledge_base.json untouched)


# ======================= NSB (Nasser Social Bank) + Egypt Post (EGPOST) =======================
NS = "NSB"; NSL = lab("بنك ناصر الاجتماعي", "Nasser Social Bank"); NSBU = "https://nsb.gov.eg/ar/" + "%D8%AE%D8%AF%D9%85%D8%A7%D8%AA-%D8%A5%D8%B3%D8%AA%D8%AB%D9%85%D8%A7%D8%B1%D9%8A%D8%A9/"
def nsu(slug): return NSBU + slug + "/"
NOTE_NSB = ("الموقع الرسمي لا يؤرخ المعدلات المنشورة ولم يتسنَّ التأكد من تاريخ سريانها؛ الأرقام المعروضة هي المطبوعة على الصفحة الرسمية وقت المراجعة ويُعاد فحص الموقع دورياً",
            "The official website does not date the published rates and their effective date could not be confirmed; the figures shown are those printed on the official page at the time of review and the site is rechecked periodically")
NOTE_NSB_IND = ("الودائع والشهادات للأشخاص الطبيعيين؛ أسعار المؤسسات والجهات منشورة في صفحة منفصلة ولم تُدرج", "Deposits and certificates are for natural persons; institutional rates are published on a separate page and are not included")
NOTE_NSB_RED = ("الصفحة الرسمية لا تذكر مبلغ الحد الأدنى للشهادة", "The official page does not state the minimum amount for the certificate")
M1 = ("سنة واحدة", "1 year")
P(E, "nsb-cert-3y", NS, CERT, ("شهادة 3 سنوات (جنيه)", "3-year certificate (EGP)"), "fixed", FIX, 18.0,
  ("شهري 16.5% / ربع سنوي 17% / سنوي 18%", "Monthly 16.5% / quarterly 17% / annual 18%"), s3, ("شهري أو ربع سنوي أو سنوي", "Monthly, quarterly or annual"), NAS, NSL, nsu("%D8%B4%D9%87%D8%A7%D8%AF%D8%A9-3-%D8%B3%D9%86%D9%88%D8%A7%D8%AA"),
  [NOTE_NSB, NOTE_NSB_IND, NOTE_NSB_RED], [tp(*M_, 16.5), tp(*Q_, 17.0), tp(*Y_, 18.0)], reviewedDate=REV3)
P(E, "nsb-cert-1y", NS, CERT, ("شهادة سنة واحدة (جنيه)", "1-year certificate (EGP)"), "fixed", FIX, 18.0,
  ("شهري 17% / سنوي 18%", "Monthly 17% / annual 18%"), M1, ("شهري أو سنوي", "Monthly or annual"), NAS, NSL, nsu("%D8%B3%D9%86%D8%A9-%D9%88%D8%A7%D8%AD%D8%AF%D8%A9"),
  [NOTE_NSB, NOTE_NSB_IND, NOTE_NSB_RED], [tp(*M_, 17.0), tp(*Y_, 18.0)], reviewedDate=REV3)
P(E, "nsb-cert-cumulative-18m", NS, CERT, ("شهادة تراكمية 18 شهراً (جنيه)", "18-month cumulative certificate (EGP)"), "fixed", FIX, 18.5,
  ("18.5% (يُصرف العائد عند الاستحقاق)", "18.5% (paid at maturity)"), ("18 شهراً", "18 months"), ("عند الاستحقاق", "At maturity"), NAS, NSL, nsu("%D8%A7%D9%84%D8%B9%D8%A7%D8%A6%D8%AF-%D8%A7%D9%84%D8%AA%D8%B1%D8%A7%D9%83%D9%85%D9%8A"),
  [NOTE_NSB, NOTE_NSB_IND, NOTE_NSB_RED], reviewedDate=REV3)
P(E, "nsb-cert-cumulative-3y", NS, CERT, ("شهادة تراكمية 3 سنوات (جنيه)", "3-year cumulative certificate (EGP)"), "fixed", FIX, 20.5,
  ("20.5% (يُصرف العائد عند الاستحقاق)", "20.5% (paid at maturity)"), s3, ("عند الاستحقاق", "At maturity"), NAS, NSL, nsu("%D8%A7%D9%84%D8%B9%D8%A7%D8%A6%D8%AF-%D8%A7%D9%84%D8%AA%D8%B1%D8%A7%D9%83%D9%85%D9%8A"),
  [NOTE_NSB, NOTE_NSB_IND, NOTE_NSB_RED], reviewedDate=REV3)
RAD_MIN = ("1,000 جم ومضاعفاتها حتى 2,000,000 جم", "EGP 1,000 and multiples up to EGP 2,000,000")
RAD_N = ("وديعة رد الجميل للعملاء بسن 60 سنة فأكثر؛ المدة تبدأ من تاريخ الإيداع", "Rad El Gamil deposit for customers aged 60 and over; the term starts from the deposit date")
P(E, "nsb-rad-elgamil-1y", NS, DEP, ("وديعة رد الجميل لمدة عام (60 سنة فأكثر)", "Rad El Gamil 1-year deposit (age 60+)"), "fixed", FIX, 17.5,
  ("شهري 16.50% / سنوي 17.50%", "Monthly 16.50% / annual 17.50%"), M1, ("شهري أو سنوي", "Monthly or annual"), RAD_MIN, NSL, nsu("%D9%88%D8%AF%D9%8A%D8%B9%D8%A9-%D8%B1%D8%AF-%D8%A7%D9%84%D8%AC%D9%85%D9%8A%D9%84"),
  [NOTE_NSB, RAD_N], [tp(*M_, 16.50), tp(*Y_, 17.50)], reviewedDate=REV3)
P(E, "nsb-rad-elgamil-3y", NS, DEP, ("وديعة رد الجميل لمدة 3 سنوات (60 سنة فأكثر)", "Rad El Gamil 3-year deposit (age 60+)"), "fixed", FIX, 18.25,
  ("شهري 16.75% / سنوي 18.25%", "Monthly 16.75% / annual 18.25%"), s3, ("شهري أو سنوي", "Monthly or annual"), RAD_MIN, NSL, nsu("%D9%88%D8%AF%D9%8A%D8%B9%D8%A9-%D8%B1%D8%AF-%D8%A7%D9%84%D8%AC%D9%85%D9%8A%D9%84"),
  [NOTE_NSB, RAD_N], [tp(*M_, 16.75), tp(*Y_, 18.25)], reviewedDate=REV3)
P(E, "nsb-zad-elkhair", NS, CERT, ("شهادة زاد الخير (جنيه)", "Zad El Khair certificate (EGP)"), "fixed", FIX, 13.0,
  ("13% سنوياً", "13% per year"), NAS, NAS, NAS, NSL, nsu("%D8%B2%D8%A7%D8%AF-%D8%A7%D9%84%D8%AE%D9%8A%D8%B1"),
  [NOTE_NSB, ("صفحة المنتج تطبع العائد فقط؛ المدة والحد الأدنى ودورية الصرف غير منشورة. وصفه الرسمي: أول الشهادات الاستثمارية الاجتماعية في مصر", "The product page prints the return only; the term, minimum and payout frequency are not published. Official description: the first social investment certificates in Egypt")], reviewedDate=REV3)
P(E, "nsb-daily-account", NS, ACC, ("الحساب اليومي (يوم بيوم)", "Daily account (Yom Beyom)"), "fixed", FIX, 11.75,
  ("11.75%", "11.75%"), OPEN, ("يومي", "Daily"), NAS, NSL, nsu("%D8%AD%D8%B3%D8%A7%D8%A8-%D8%A7%D9%84%D9%8A%D9%88%D9%85-%D8%A8%D9%8A%D9%88%D9%85"),
  [NOTE_NSB, ("صفحة المنتج تطبع العائد فقط (حساب يومي بعائد 11.75%)؛ باقي الشروط غير منشورة", "The product page prints the return only (daily account with a 11.75% return); other terms are not published")], reviewedDate=REV3)
# Egypt Post
EP = "EGPOST"; EPL = lab("هيئة البريد المصري", "Egypt Post"); EPU = "https://egyptpost.gov.eg/ar-eg/home/information-services/"
NOTE_EP = ("الموقع الرسمي لا يؤرخ المعدلات المنشورة ولم يتسنَّ التأكد من تاريخ سريانها؛ الأرقام المعروضة هي المطبوعة على الصفحة الرسمية وقت المراجعة ويُعاد فحص الموقع دورياً",
           "The official website does not date the published rates and their effective date could not be confirmed; the figures shown are those printed on the official page at the time of review and the site is rechecked periodically")
P(E, "ep-savings", EP, ACC, ("حساب التوفير (جنيه)", "Savings account (EGP)"), "fixed", FIX, 7.0,
  ("شهري 6% / ربع سنوي 6.25% / سنوي 7%", "Monthly 6% / quarterly 6.25% / annual 7%"), OPEN, ("شهري أو ربع سنوي أو سنوي", "Monthly, quarterly or annual"), NAS, EPL,
  EPU + "%D9%81%D8%AA%D8%AD-%D8%AD%D8%B3%D8%A7%D8%A8-%D8%AA%D9%88%D9%81%D9%8A%D8%B1/",
  [NOTE_EP, ("الصفحة الرسمية لا تذكر الحد الأدنى لفتح الحساب؛ تذكر ضماناً حكومياً للمبالغ المودعة والعوائد", "The official page does not state the minimum to open the account; it states a government guarantee on deposits and returns")], [tp(*M_, 6.0), tp(*Q_, 6.25), tp(*Y_, 7.0)], reviewedDate=REV3)
P(E, "ep-yom-ala-yom", EP, ACC, ("حساب يوم على يوم (جنيه)", "Yom Ala Yom account (EGP)"), "fixed", FIX, 12.5,
  ("12.5% سنوياً", "12.5% per year"), OPEN, ("يومي (يمكن سحبه يومياً أو تركه ينمو في الحساب)", "Daily (can be withdrawn daily or left to grow in the account)"), NAS, EPL,
  EPU + "%D8%AD%D8%B3%D8%A7%D8%A8-%D9%8A%D9%88%D9%85-%D8%B9%D9%84%D9%8A-%D9%8A%D9%88%D9%85/",
  [NOTE_EP, ("تصفه الصفحة الرسمية بأنه من أعلى معدلات العائد للحسابات الجارية", "The official page describes it as one of the highest returns available on current accounts")], reviewedDate=REV3)
FUNDS_NSB = [dict(id="nsb-azimut-fund", bankId=NS, officialName="صندوق بنك ناصر الاجتماعي وازيموت مصر النقدي الاسلامي",
      manager="أزيموت مصر (حسب اسم الصندوق على الصفحة الرسمية)", type="نقدي إسلامي / سيولة يومية بعائد تراكمي", isDailySubscription=True,
      publishedPerformance="غير متاح (الصفحة الرسمية لا تنشر أداءً للصندوق)", performancePeriod="غير متاح", navPrice="غير متاح",
      sourceLabel="الموقع الرسمي لبنك ناصر الاجتماعي - صندوق بنك ناصر الاجتماعي وازيموت", sourceUrl=nsu("%D8%B5%D9%86%D8%AF%D9%88%D9%82-%D8%A8%D9%86%D9%83-%D9%86%D8%A7%D8%B5%D8%B1-%D8%A7%D9%84%D8%A7%D8%AC%D8%AA%D9%85%D8%A7%D8%B9%D9%8A-%D9%88%D8%A7%D8%B2%D9%8A%D9%85%D9%88%D8%AA"), reviewedDate=REV3)]
for _a, _b in (("صندوق بنك ناصر الاجتماعي وازيموت مصر النقدي الاسلامي", "Nasser Social Bank and Azimut Egypt Islamic money market fund"),
               ("أزيموت مصر (حسب اسم الصندوق على الصفحة الرسمية)", "Azimut Egypt (per the fund name on the official page)"),
               ("نقدي إسلامي / سيولة يومية بعائد تراكمي", "Islamic money market / daily liquidity with cumulative return"),
               ("الموقع الرسمي لبنك ناصر الاجتماعي - صندوق بنك ناصر الاجتماعي وازيموت", "Nasser Social Bank official site, Nasser Social Bank and Azimut fund")):
    PAIRS.setdefault(_a, _b)

# ---- QNB: base products whose figures came from a page outside the approved source -> غير متاح (override by id in preview)
_kb = json.load(open("data/knowledge_base.json", encoding="utf-8"))["products"]
_Q = "https://www.qnb.com.eg/sites/qnb/qnbegypt/page/ar/"
for _p in _kb:
    if _p["id"] in ("qnb-3y-variable", "qnb-first-plus"):
        _q = dict(_p); _q.update(headlineRate=None, rateDisplay="غير متاح", calcNA=True, reviewedDate=D,
            sourceUrl=_Q + ("arfloatingcds.html" if _p["id"] == "qnb-3y-variable" else "araccountsanddeposits.html"))
        E.append(_q)
def merge(path, new, ids):
    d = json.load(open(path, encoding="utf-8"))
    d["products"] = [p for p in d["products"] if p.get("id") not in ids] + new
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
merge("preview/egp_extra.json", E, {p["id"] for p in E}); merge("preview/usd.json", U, {p["id"] for p in U})
BANKS = {"ARAB": ("البنك العربي", "Arab Bank"), "ADIB": ("مصرف أبوظبي الإسلامي", "Abu Dhabi Islamic Bank"), "KFH": ("بيت التمويل الكويتي", "Kuwait Finance House"),
         "MASHREQ": ("مشرق", "Mashreq"), "UB": ("المصرف المتحد", "United Bank"), "AWB": ("التجاري وفا بنك", "Attijariwafa Bank Egypt"), "AIB": ("المصرف العربي الدولي", "Arab International Bank"),
         "ADCB": ("بنك أبوظبي التجاري", "Abu Dhabi Commercial Bank"), "FAB": ("بنك أبوظبي الأول مصر", "FAB Misr"), "NBK": ("بنك الكويت الوطني - مصر", "National Bank of Kuwait - Egypt"),
         "FAISAL": ("بنك فيصل الإسلامي", "Faisal Islamic Bank"), "EGBANK": ("البنك المصري الخليجي", "Egyptian Gulf Bank"), "EBANK": ("البنك المصري لتنمية الصادرات", "Export Development Bank of Egypt"), "IDB": ("بنك التنمية الصناعية", "Industrial Development Bank"), "ABK": ("البنك الأهلي الكويتي - مصر", "Al Ahli Bank of Kuwait - Egypt"), "ALBARAKA": ("بنك البركة مصر", "Al Baraka Bank Egypt"), "AREB": ("البنك العقاري المصري العربي", "Egyptian Arab Land Bank"), "ABE": ("البنك الزراعي المصري", "Agricultural Bank of Egypt"), "NXT": ("بنك نكست", "Bank NXT"), "ABC": ("بنك ABC مصر", "Bank ABC Egypt"), "NSB": ("بنك ناصر الاجتماعي", "Nasser Social Bank"), "EGPOST": ("هيئة البريد المصري", "Egypt Post")}
for a, (ar, en) in BANKS.items(): PAIRS.setdefault(ar, en + f" ({a})")
for a, (ar, en) in BANKS.items(): PAIRS.setdefault(f"{ar} ({a})", f"{en} ({a})")
COL = {"ARAB": "#1B4F8A", "ADIB": "#8B6B2E", "KFH": "#00753A", "MASHREQ": "#E4572E", "UB": "#7A1F3D", "AWB": "#C8102E", "AIB": "#1F3A68", "ADCB": "#B0121B", "FAB": "#0A4B8F", "NBK": "#005EB8", "FAISAL": "#2E7D32", "EGBANK": "#0B5D3B", "EBANK": "#6A1B9A", "IDB": "#B8860B", "ABK": "#006C35", "ALBARAKA": "#8B1A1A", "AREB": "#1D6FA5", "ABE": "#004A4B", "NXT": "#003865", "ABC": "#1B4C5F", "NSB": "#B71C24", "EGPOST": "#0B4F9C"}
LOGO = {"ARAB": "arabbank_sw.svg", "ADIB": "adib_sw.png", "KFH": "kfh_sw.png", "MASHREQ": "mashreq_sw.svg", "UB": "ub_sw.png", "AWB": "awb_sw.png", "AIB": "aib_sw.png", "ADCB": "adcb_sw.png", "FAB": "fabmisr_sw.svg", "NBK": "nbk_sw.svg", "FAISAL": "fib_sw.svg", "EGBANK": "egbank_sw.png", "EBANK": "ebank_sw.png", "IDB": "idb_sw.webp", "ABK": "abk_sw.png", "ALBARAKA": "albaraka_sw.png", "AREB": "ealb_sw.png", "ABE": "abe_sw.png", "NXT": "nxt_sw.png", "ABC": "abc_sw.png", "NSB": "nsb_sw.png", "EGPOST": "egyptpost_sw.png"}
_d = json.load(open("preview/egp_extra.json", encoding="utf-8")); _d.setdefault("banks", {}); _d["funds"] = [f for f in _d.get("funds", []) if f.get("bankId") not in ("ABC", "NSB")] + ABC_FUNDS_STAGED + FUNDS_NSB
for a, (ar, en) in BANKS.items(): _d["banks"][a] = {"id": a, "nameAr": ar, "nameEn": en, "logoUrl": "assets/logos/" + LOGO[a], "fallbackInitials": a, "color": COL[a], **({"logoDark": True} if a in ("AIB", "FAB", "EBANK", "AREB") else {})}
for _a, _f in (("AAIB", "aaib_sw.svg"), ("HDB", "hdb_sw.png")):
    _d["banks"].setdefault(_a, {"id": _a})["logoUrl"] = "assets/logos/" + _f
# 1 Dec: Banque Misr EGP time-deposit amount bands (official bulletin, 1 Dec 2026): the four rates in each row map to these four amount bands; above 10 million the bulletin refers to the bank
_d.setdefault("overrides", {}).setdefault("bm-td-egp", {})["tenorBands"] = [{"lo": 500, "hi": 1000000, "loIn": True}, {"lo": 1000000, "hi": 2000000}, {"lo": 2000000, "hi": 5000000}, {"lo": 5000000, "hi": 10000000}]
_d.setdefault("overrides", {}).setdefault("bm-td-egp-short", {})["tenorBands"] = [{"lo": 1000, "hi": 1000000, "loIn": True}, {"lo": 1000000, "hi": 2000000}, {"lo": 2000000, "hi": 5000000}, {"lo": 5000000, "hi": 10000000}]
_d["swiftExtra"] = [{"nameAr": "بنك ناصر الاجتماعي", "nameEn": "Nasser Social Bank", "swift": "غير متاح", "url": "https://nsb.gov.eg/", "abbr": "NSB", "bankId": "NSB"}]
json.dump(_d, open("preview/egp_extra.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"banks": {k: v[0] for k, v in BANKS.items()}, "pairs": PAIRS}, open("scripts/en_round4.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("round4", len(E), len(U), len(PAIRS))
