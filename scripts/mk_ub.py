# United Bank (UB) products from the official liabilities-rates PDF (preview only). Idempotent: replaces its own ids (prefix ub-pdf- / usd-ub-pdf-).
# Run order: mk_ub.py -> fix_calc.py -> mk_en.py -> build_preview.py. Writes EN pairs into scripts/en_round4.json.
import json
D = "2 ديسمبر 2026"
URL = "https://www.theubeg.com/media/oelhmc0y/liabilities-rates.pdf"
PAIRS = {}
def S(ar, en):
    PAIRS.setdefault(ar, en); return ar
LAB = S("نشرة أسعار العوائد الرسمية للمصرف المتحد (ملف PDF)", "United Bank official liabilities rates bulletin (PDF)")
NOTE_DATE = (S("النشرة نفسها لا تحمل تاريخاً مطبوعاً؛ تاريخ آخر تعديل للملف على موقع البنك 16 نوفمبر 2026", "The bulletin itself carries no printed date; the file's last-modified date on the bank's site is 16 November 2026"))
NAS = S("غير متاح في المصدر", "Not available in the source")
TERMS = "https://www.theubeg.com/media/fxljw123/%D8%B4%D8%B1%D9%88%D8%B7-%D9%88-%D8%A3%D8%AD%D9%83%D8%A7%D9%85-%D8%A7%D9%84%D8%B4%D9%87%D8%A7%D8%AF%D8%A7%D8%AA-%D8%A7%D9%84%D8%AA%D9%82%D9%84%D9%8A%D8%AF%D9%8A%D8%A9-sep-2026.pdf"
RED6 = S("الاسترداد بعد 6 أشهر من الإصدار (وفق وثيقة الشروط والأحكام، سبتمبر 2026)", "Redemption after 6 months from issue (per the terms and conditions document, September 2026)")
M1000 = ("1,000 جم ومضاعفاتها", "EGP 1,000 and multiples")
U1000 = ("1,000 دولار ومضاعفاتها", "USD 1,000 and multiples")
E = []; U = []
def P(lst, i, cat, name, rt, rtl, hr, rd, dur, pay, mn, notes=(), tiers=(), **kw):
    d = dict(id=i, bankId="UB", category=cat, name=S(*name), rateType=rt, rateTypeLabel=S(*rtl), headlineRate=hr, rateDisplay=S(*rd), duration=S(*dur), payout=S(*pay),
             minAmount=S(*mn) if isinstance(mn, tuple) else mn, periodicFees=NAS, sourceLabel=LAB, sourceType=S("نشرة رسمية", "Official publication"), sourceUrl=URL, reviewedDate=D,
             notes=[S(*n) if isinstance(n, tuple) else n for n in notes] + [NOTE_DATE])
    if tiers: d["tiers"] = [{"label": S(*a), "rate": S(*b)} for a, b in tiers]
    d.update(kw); lst.append(d)
FIX = ("ثابت", "Fixed"); GRAD = ("ثابت متدرج (ينخفض سنوياً)", "Fixed graduated (decreases each year)"); TIER = ("متغير حسب الشريحة", "Variable by tier"); OPEN = ("مفتوح (مرن)", "Open (flexible)")
Y3 = ("3 سنوات", "3 years"); M_ = ("شهري", "Monthly"); Q_ = ("ربع سنوي", "Quarterly"); Yr = ("سنوي", "Annual"); D_ = ("يومي", "Daily"); UPF = ("مقدماً", "Upfront")
MINNA = (NAS, "Not available in the source")
INDIV = ("للأفراد بالجنيه المصري", "Individuals, Egyptian pounds")
def pct(v): return f"{v:.2f}%"
def yr(v): return (f"{v:.2f}% سنوياً", f"{v:.2f}% per year")
# amount bands (million/thousand wording as in the bulletin)
def A(n):
    return f"{int(n):,}"
def band(lo, hi, ar_last="فأكثر"):
    if hi is None: return (f"{A(lo)} جم فأكثر", f"EGP {A(lo)} or more")
    return (f"من {A(lo)} إلى أقل من {A(hi)} جم", f"From EGP {A(lo)} to less than EGP {A(hi)}")
# ---------------- certificates (EGP)
P(E, "ub-pdf-elite-3y", "certificates", ("شهادة النخبة (3 سنوات)", "Al Nokhba certificate (3 years)"), "fixed", FIX, 16.5, ("16.50% سنوياً", "16.50% per year"), Y3, M_, M1000,
  [INDIV, RED6], [(("صرف شهري", "Monthly payout"), yr(16.5))])
P(E, "ub-pdf-saving-3y-monthly", "certificates", ("شهادة الادخار لمدة ثلاث سنوات (صرف شهري)", "Three-year saving certificate (monthly payout)"), "fixed", GRAD, 19.5,
  ("19.50% السنة الأولى، ثم 15.50% الثانية، ثم 11.50% الثالثة", "19.50% in year one, then 15.50% in year two, then 11.50% in year three"), Y3, M_, M1000, [INDIV, RED6],
  [(("السنة الأولى", "Year one"), yr(19.5)), (("السنة الثانية", "Year two"), yr(15.5)), (("السنة الثالثة", "Year three"), yr(11.5))])
P(E, "ub-pdf-saving-3y-annual", "certificates", ("شهادة الادخار لمدة ثلاث سنوات (صرف سنوي)", "Three-year saving certificate (annual payout)"), "fixed", GRAD, 22.0,
  ("22.00% السنة الأولى، ثم 17.00% الثانية، ثم 12.00% الثالثة", "22.00% in year one, then 17.00% in year two, then 12.00% in year three"), Y3, Yr, M1000, [INDIV, RED6],
  [(("السنة الأولى", "Year one"), yr(22.0)), (("السنة الثانية", "Year two"), yr(17.0)), (("السنة الثالثة", "Year three"), yr(12.0))])
P(E, "ub-pdf-5y", "certificates", ("الشهادة الخماسية (5 سنوات)", "Five-year certificate (5 years)"), "fixed", FIX, 7.5, ("7.50% سنوياً", "7.50% per year"), ("5 سنوات", "5 years"), M_, MINNA, [INDIV],
  [(("صرف شهري", "Monthly payout"), yr(7.5))])
P(E, "ub-variable-3y", "certificates", ("الشهادة الثلاثية التقليدية ذات العائد المتغير (3 سنوات)", "Conventional three-year variable-return certificate (3 years)"), "variable",
  ("متغير (مرتبط بسعر الإيداع لليلة واحدة)", "Variable (linked to the overnight deposit rate)"), 20.5,
  ("حالياً من 20.00% (يومي) حتى 20.50% (شهري) سنوياً: سعر الإيداع لليلة واحدة المعلن من البنك المركزي، مضافاً إليه 0.5% للصرف الشهري", "Currently from 20.00% (daily) up to 20.50% (monthly) per year: the Central Bank's announced overnight deposit rate, plus 0.5% for monthly payout"),
  Y3, ("يومي أو شهري", "Daily or monthly"), ("5,000 جم (مضاعفات 1,000)", "EGP 5,000 (multiples of 1,000)"),
  [INDIV, RED6, ("المعادلة من وثيقة الشروط والأحكام (سبتمبر 2026): الصرف اليومي = سعر الإيداع لليلة واحدة بحد أدنى 17% سنوياً؛ الصرف الشهري = سعر الإيداع لليلة واحدة + 0.5% بحد أدنى 17.5% سنوياً", "Formula from the terms and conditions document (September 2026): daily payout = the overnight deposit rate with a 17% per year floor; monthly payout = the overnight deposit rate + 0.5% with a 17.5% per year floor"),
   ("ملحق شروط الشهادات (سبتمبر 2026) يعرض مثالاً توضيحياً فقط بافتراض سعر مرجعي 19% وهامش تسعير (+/-) 1.75%، وهو افتراض للتوضيح وليس هامشاً معلناً، ولا يغيّر المعادلة المنشورة أعلاه", "The certificates terms addendum (September 2026) shows an illustrative example only, assuming a 19% reference rate and a (+/-) 1.75% pricing margin. It is an assumption for illustration, not a published margin, and does not change the formula above"),
   ("الأرقام الحالية محسوبة على سعر الإيداع لليلة واحدة المعلن حالياً 20.00% (قرار البنك المركزي 29 أكتوبر 2026) وتتغير مع قرار البنك المركزي القادم", "The current figures use the overnight deposit rate announced now, 20.00% (Central Bank decision of 29 October 2026), and change with the next Central Bank decision")],
  [(("صرف يومي", "Daily payout"), ("20.00% سنوياً حالياً (سعر الإيداع لليلة واحدة، بحد أدنى 17%)", "20.00% per year currently (overnight deposit rate, 17% floor)")),
   (("صرف شهري", "Monthly payout"), ("20.50% سنوياً حالياً (سعر الإيداع لليلة واحدة + 0.5%، بحد أدنى 17.5%)", "20.50% per year currently (overnight deposit rate + 0.5%, 17.5% floor)"))],
  pickPayout=True, sourceLabel=S("وثيقة شروط وأحكام الشهادات التقليدية (سبتمبر 2026) للمصرف المتحد", "United Bank conventional certificates terms and conditions (September 2026)"), sourceUrl=TERMS,
  rankNote=S("أساس الترتيب: العائد الحالي (متغير) حسب المعادلة المنشورة. متوسط العائد على المدة: غير متاح", "Ranking basis: the current return (variable) per the published formula. Average return over the term: not available"))
# ---------------- deposits (EGP)
bands3 = [(5000, 124999), (125000, 2999999), (3000000, None)]
def r3(a, b, c): return (f"{a:.2f}% / {b:.2f}% / {c:.2f}% سنوياً (حسب شريحة المبلغ)", f"{a:.2f}% / {b:.2f}% / {c:.2f}% per year (by amount band)")
P(E, "ub-pdf-td-endterm", "deposits", ("الودائع التقليدية للأفراد بالجنيه المصري، عائد نهاية المدة", "Conventional individual EGP deposits, return at end of term"), "fixed",
  ("ثابت (حسب المدة وشريحة المبلغ)", "Fixed (by term and amount band)"), 11.0, ("من 9.00% حتى 11.00% سنوياً (حسب المدة والمبلغ)", "From 9.00% up to 11.00% per year (by term and amount)"),
  ("من أسبوع إلى سنة", "From one week to one year"), ("عند الاستحقاق", "At maturity"), ("5,000 جم (بداية أول شريحة في النشرة)", "EGP 5,000 (start of the first band in the bulletin)"),
  [("الشرائح: من 5,000 إلى 124,999 جم، ومن 125,000 إلى 2,999,999 جم، و3,000,000 جم فأكثر", "Bands: EGP 5,000 to 124,999, EGP 125,000 to 2,999,999, and EGP 3,000,000 or more")],
  [(("أسبوع", "One week"), r3(10, 10.5, 11)), (("شهر", "One month"), r3(10, 10.5, 11)), (("شهرين", "Two months"), r3(10, 10.5, 11)),
   (("3 شهور", "3 months"), r3(9, 9.5, 10)), (("6 شهور", "6 months"), r3(9, 9.5, 10)), (("سنة", "One year"), r3(9, 9.5, 10))])
BANDS10 = [(100000, 500000), (500000, 1000000), (1000000, 3000000), (3000000, 5000000), (5000000, 10000000), (10000000, 20000000), (20000000, 40000000), (40000000, 75000000), (75000000, 150000000), (150000000, None)]
def bt10(rates): return [(band(*b), yr(r)) for b, r in zip(BANDS10, rates)]
R_END = [13, 14.75, 15, 15.5, 16, 16, 16.25, 16.5, 16.75, 17]
P(E, "ub-pdf-td-monthly-endterm", "deposits", ("الوديعة الشهرية، عائد نهاية المدة", "Monthly deposit, return at end of term"), "fixed", ("ثابت (حسب شريحة المبلغ)", "Fixed (by amount band)"), 17.0,
  ("من 13.00% حتى 17.00% سنوياً حسب شريحة المبلغ", "From 13.00% up to 17.00% per year by amount band"), MINNA, ("عند الاستحقاق", "At maturity"), ("100,000 جم (بداية أول شريحة في النشرة)", "EGP 100,000 (start of the first band in the bulletin)"),
  [], bt10(R_END))
P(E, "ub-pdf-td-term-endterm", "deposits", ("الودائع لأجل بعائد نهاية المدة (حسب مدة الوديعة)", "Time deposits with return at end of term (by deposit term)"), "fixed", ("ثابت (حسب المدة)", "Fixed (by term)"), 14.0,
  ("13.25% سنوياً لأسبوع، و14.00% سنوياً لشهر، و15.00% لـ12 شهراً، و21.50% لـ18 شهراً (عن كامل المدة)", "13.25% per year for one week, 14.00% per year for one month, 15.00% for 12 months, and 21.50% for 18 months (for the whole term)"),
  ("من أسبوع إلى 18 شهراً", "From one week to 18 months"), ("عند الاستحقاق", "At maturity"), MINNA,
  [("معدل 12، 18 شهراً هو العائد عن كامل مدة الوديعة وليس معدلاً سنوياً", "The 12- and 18-month figures are the return for the whole deposit term, not annual rates")],
  [(("أسبوع", "One week"), yr(13.25)), (("شهر", "One month"), yr(14.0)),
   (("12 شهراً", "12 months"), ("15.00% عن كامل مدة الوديعة", "15.00% for the whole deposit term")), (("18 شهراً", "18 months"), ("21.50% عن كامل مدة الوديعة", "21.50% for the whole deposit term"))])
P(E, "ub-pdf-td-upfront", "deposits", ("الودائع لأجل بعائد مدفوع مقدماً", "Time deposits with the return paid upfront"), "fixed", ("ثابت (عائد مقدم)", "Fixed (return paid upfront)"), None,
  ("12.00% (12 شهراً)، 18.50% (18 شهراً) عن كامل مدة الوديعة، مقدماً", "12.00% (12 months) and 18.50% (18 months) for the whole deposit term, paid upfront"),
  ("12 أو 18 شهراً", "12 or 18 months"), UPF, MINNA, [("العائد عن كامل مدة الوديعة وليس معدلاً سنوياً", "The figure is the return for the whole deposit term, not an annual rate")],
  [(("12 شهراً", "12 months"), ("12.00% عن كامل مدة الوديعة مقدماً", "12.00% for the whole deposit term, paid upfront")), (("18 شهراً", "18 months"), ("18.50% عن كامل مدة الوديعة مقدماً", "18.50% for the whole deposit term, paid upfront"))])
R_UP = [11.5, 13.25, 13.5, 14, 14.5, 14.5, 14.75, 15, 15.25, 15.5]
P(E, "ub-pdf-td-monthly-upfront", "deposits", ("الوديعة الشهرية ذات العائد المدفوع مقدماً", "Monthly deposit with the return paid upfront"), "fixed", ("ثابت (حسب شريحة المبلغ)", "Fixed (by amount band)"), 15.5,
  ("من 11.50% حتى 15.50% سنوياً حسب شريحة المبلغ", "From 11.50% up to 15.50% per year by amount band"), MINNA, UPF, ("100,000 جم (بداية أول شريحة في النشرة)", "EGP 100,000 (start of the first band in the bulletin)"), [], bt10(R_UP))
# ---------------- accounts (EGP)
SB = [("أقل من 100,000 جم", "Less than EGP 100,000"), band(100000, 500000), band(500000, 1000000), band(1000000, 3000000), ("أكثر من 3,000,000 جم", "More than EGP 3,000,000")]
SB = [("من 1 إلى أقل من 100,000 جم", "From EGP 1 to less than EGP 100,000")] + SB[1:3] + [("من 1,000,000 إلى 3,000,000 جم", "From EGP 1,000,000 to EGP 3,000,000"), ("أكثر من 3,000,000 جم", "More than EGP 3,000,000")]
SB[0] = ("أقل من 100,000 جم", "Less than EGP 100,000")
P(E, "ub-pdf-savings", "accounts", ("حساب التوفير التقليدي (يصرف ربع سنوي)", "Conventional savings account (quarterly payout)"), "variable", TIER, 11.75, ("من 9.50% حتى 11.75% سنوياً حسب الشريحة", "From 9.50% up to 11.75% per year by tier"), OPEN, Q_, MINNA, [],
  [(b, yr(r)) for b, r in zip(SB, [9.5, 10, 10.5, 10.75, 11.75])])
P(E, "ub-pdf-savings-diamond", "accounts", ("حساب التوفير التقليدي، باقة دايموند (يصرف ربع سنوي)", "Conventional savings account, Diamond package (quarterly payout)"), "variable", TIER, 12.0, ("من 9.75% حتى 12.00% سنوياً حسب الشريحة", "From 9.75% up to 12.00% per year by tier"), OPEN, Q_, MINNA, [],
  [(b, yr(r)) for b, r in zip(SB, [9.75, 10.25, 10.75, 11, 12])])
P(E, "ub-pdf-savings-ajyal", "accounts", ("حساب التوفير التقليدي، باقة أجيال (يصرف شهري)", "Conventional savings account, Ajyal package (monthly payout)"), "variable", ("متغير", "Variable"), 13.25, ("13.25% سنوياً", "13.25% per year"), OPEN, M_, MINNA,
  [("النشرة تذكر معدلاً واحداً دون شرائح", "The bulletin gives a single rate with no tiers")])
SAFWA = [(500000, 1000000), (1000000, 3000000), (3000000, 5000000), (5000000, 10000000), (10000000, 20000000), (20000000, 40000000), (40000000, 75000000), (75000000, None)]
SR = [(14.5, 14.75, 15, 15.25), (14.5, 15.5, 15.75, 16), (14.75, 15.75, 16, 16.25), (14.75, 16, 16.25, 16.5), (14.75, 16.25, 16.5, 17), (15.25, 16.75, 17, 17.25), (15.25, 17, 17.25, 17.75), (15.75, 17.25, 17.5, 18)]
def safwa(r): return (f"شهري {r[0]:.2f}% / ربع سنوي {r[1]:.2f}% / نصف سنوي {r[2]:.2f}% / سنوي {r[3]:.2f}%", f"Monthly {r[0]:.2f}% / Quarterly {r[1]:.2f}% / Semi-annual {r[2]:.2f}% / Annual {r[3]:.2f}%")
SR = [(r[0], r[1], r[3], r[2]) for r in SR]  # the bulletin columns run annual, semi-annual, quarterly, monthly (right to left on the page): fix order below
SRF = [(14.5, 14.75, 15.0, 15.25), (14.5, 15.5, 15.75, 16.0), (14.75, 15.75, 16.0, 16.25), (14.75, 16.0, 16.25, 16.5), (14.75, 16.25, 16.5, 17.0), (15.25, 16.75, 17.0, 17.25), (15.25, 17.0, 17.25, 17.75), (15.75, 17.25, 17.5, 18.0)]
P(E, "ub-pdf-safwa", "accounts", ("حساب التوفير التقليدي، صفوة", "Conventional savings account, Safwa"), "variable", TIER, 18.0, ("من 14.50% حتى 18.00% سنوياً حسب الشريحة ودورية الصرف", "From 14.50% up to 18.00% per year by tier and payout frequency"), OPEN,
  ("شهري أو ربع سنوي أو نصف سنوي أو سنوي", "Monthly, quarterly, semi-annual or annual"), ("500,000 جم (بداية أول شريحة في النشرة)", "EGP 500,000 (start of the first band in the bulletin)"), [],
  [(band(*b), safwa(r)) for b, r in zip(SAFWA, SRF)])
STAR = [(100000, 500000), (500000, 750000), (750000, 1000000), (1000000, 3000000), (3000000, None)]
def bt(bs, rs): return [(band(*b), yr(r)) for b, r in zip(bs, rs)]
P(E, "ub-pdf-star-current", "accounts", ("حساب ستار، جاري ذو عائد (يصرف شهرياً)", "Star account, interest-bearing current account (monthly payout)"), "variable", TIER, 13.25, ("من 10.00% حتى 13.25% سنوياً حسب الشريحة", "From 10.00% up to 13.25% per year by tier"), OPEN, M_,
  ("100,000 جم (بداية أول شريحة في النشرة)", "EGP 100,000 (start of the first band in the bulletin)"), [], bt(STAR, [10, 10.5, 10.75, 11.5, 13.25]))
DAILY = [(25000, 500000), (500000, 1000000), (1000000, 10000000), (10000000, 20000000), (20000000, 40000000), (40000000, 75000000), (75000000, 100000000), (100000000, 200000000), (200000000, None)]
P(E, "ub-pdf-daily-current", "accounts", ("الحساب الجاري التقليدي ذو العائد اليومي", "Conventional current account with daily return"), "variable", TIER, 17.0, ("من 10.50% حتى 17.00% سنوياً حسب الشريحة", "From 10.50% up to 17.00% per year by tier"), OPEN, D_,
  ("25,000 جم (بداية أول شريحة في النشرة)", "EGP 25,000 (start of the first band in the bulletin)"), [], bt(DAILY, [10.5, 12.5, 13.75, 15, 15.25, 15.5, 15.75, 16, 17]))
INV = [(None, 25000), (25000, 100000), (100000, 500000), (500000, 1000000), (1000000, 3000000), (3000000, 5000000), (5000000, 10000000), (10000000, 20000000), (20000000, 40000000), (40000000, None)]
def bandi(lo, hi):
    if lo is None: return (f"أقل من {A(hi)} جم", f"Less than EGP {A(hi)}")
    return band(lo, hi)
P(E, "ub-pdf-investment", "accounts", ("الحساب الاستثماري التقليدي (يصرف ربع سنوي)", "Conventional investment account (quarterly payout)"), "variable", TIER, 13.0, ("من 10.50% حتى 13.00% سنوياً حسب الشريحة", "From 10.50% up to 13.00% per year by tier"), OPEN, Q_, MINNA, [],
  [(bandi(*b), yr(r)) for b, r in zip(INV, [10.5, 10.5, 11.5, 11.5, 12, 12, 12, 12, 13, 13])])
P(E, "ub-pdf-investment-inclusion", "accounts", ("الحساب الاستثماري، عملاء الشمول المالي (يصرف ربع سنوي)", "Investment account, financial-inclusion customers (quarterly payout)"), "variable", ("متغير (سعر الإيداع في الكوريدور ناقص 5%)", "Variable (corridor deposit rate minus 5%)"), 15.0,
  ("15.00% سنوياً حالياً: سعر الإيداع لليلة واحدة في الكوريدور (20.00%) ناقص 5%", "15.00% per year currently: the corridor overnight deposit rate (20.00%) minus 5%"),
  OPEN, Q_, MINNA, [("المعادلة في النشرة: سعر الإيداع في الكوريدور ناقص 5%", "The bulletin's formula: corridor deposit rate minus 5%"),
   ("النشرة تطبع الرقم 14% حالياً، وده يطابق سعر الإيداع السابق 19% قبل قرار 29 أكتوبر 2026، فيبدو قديماً. الرقم المعروض يتبع المعادلة المنشورة على سعر الإيداع الحالي 20.00% (قرار البنك المركزي 29 أكتوبر 2026) ويتغير مع قرار البنك المركزي القادم", "The bulletin prints 14% as current, which matches the previous 19% deposit rate before the 29 October 2026 decision, so it looks outdated. The figure shown follows the published formula on today's 20.00% deposit rate (Central Bank decision of 29 October 2026) and changes with the next Central Bank decision")])
# ---------------- USD
USDN = ("للأفراد بالدولار الأمريكي", "Individuals, US dollars")
def yu(v): return (f"{v:.2f}% سنوياً", f"{v:.2f}% per year")
P(U, "usd-ub-pdf-raghad", "certificates", ("شهادة رغد (دولار، 3 سنوات)", "Raghad certificate (USD, 3 years)"), "fixed", FIX, 4.8, ("من 4.75% حتى 4.80% سنوياً حسب دورية الصرف", "From 4.75% up to 4.80% per year by payout frequency"), Y3,
  ("شهري أو ربع سنوي", "Monthly or quarterly"), U1000, [USDN, RED6], [(("صرف شهري", "Monthly payout"), yu(4.75)), (("صرف ربع سنوي", "Quarterly payout"), yu(4.8))])
P(U, "usd-ub-pdf-saving-cert", "certificates", ("شهادة الادخار بالدولار الأمريكي (3 سنوات)", "US dollar saving certificate (3 years)"), "fixed", FIX, 4.3, ("4.30% سنوياً", "4.30% per year"), Y3, M_, U1000, [USDN, RED6], [(("صرف شهري", "Monthly payout"), yu(4.3))])
P(U, "usd-ub-pdf-trio-usd", "certificates", ("الشهادة الثلاثية الدولارية (3 سنوات)", "Three-year USD certificate (3 years)"), "fixed", FIX, 1.75, ("1.75% سنوياً", "1.75% per year"), Y3, Q_, MINNA, [USDN], [(("صرف ربع سنوي", "Quarterly payout"), yu(1.75))])
P(U, "usd-ub-pdf-investment", "accounts", ("الحساب الاستثماري وحسابات التوفير بالدولار", "USD investment and saving accounts"), "variable", ("متغير", "Variable"), 0.5, ("0.50% سنوياً", "0.50% per year"), OPEN, Q_, MINNA, [USDN])
def merge(path, new):
    d = json.load(open(path, encoding="utf-8")); ids = {p["id"] for p in new}
    d["products"] = [p for p in d["products"] if p.get("id") not in ids] + new
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
merge("preview/egp_extra.json", E); merge("preview/usd.json", U)
# override: tenor bands for the amount-banded end-of-term deposit
d = json.load(open("preview/egp_extra.json", encoding="utf-8"))
d.setdefault("overrides", {})["ub-pdf-td-endterm"] = {"tenorBands": [{"lo": 5000, "hi": 124999, "loIn": True}, {"lo": 124999, "hi": 2999999}, {"lo": 2999999, "hi": 1e15}]}
json.dump(d, open("preview/egp_extra.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
q = json.load(open("scripts/en_round4.json", encoding="utf-8")); q["pairs"].update(PAIRS)
json.dump(q, open("scripts/en_round4.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("mk_ub", len(E), len(U), len(PAIRS))
