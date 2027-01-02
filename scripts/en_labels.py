"""One English label set for every word the site authors itself.

29 Dec 2026 (Mohamed, via main): the English pages were building mixed sentences - our own Arabic
labels («النسبة المعلنة», «مدة الوديعة», «حسب الشريحة») were being dropped into an English line by a
word glossary, so a page could read «17.75% per year معادل (إجمالي على المدة: 66.56% عن 3 years)».
The rule now: our own wording comes from THIS file only, as whole labels and whole templates, never
by injecting words into a foreign sentence. Bank wording stays quoted (see QUOTE / the srcq marker in
mk_pages.esc) and is never translated here.

Two things live here:
  LABELS    our label phrase -> English, applied longest first on any string that still has Arabic.
  TEMPLATES composed strings whose English word order differs from the Arabic, as regex -> function.
  QUOTE     how to tell the bank's own wording from ours, so the build can mark it instead of
            translating it.
"""
import re

AR = re.compile(r"[\u0600-\u06FF]")

# ---- our own labels -------------------------------------------------------------------------
LABELS = {
    # 2 Jan 2027: the NBE Baladi certificates carry this redemption note in the data with no English key, and
    # the English gate stopped the preview build on it.
    "لا يجوز استرداد الشهادة طوال فترة سريانها": "The certificate cannot be redeemed during its term",
    # 2 Jan 2027: cards whose printed figure came off because the bank's page does not print it - the cell
    # now carries the formula the page states, or says the page prints no rate. Whole strings, exact keys.
    "سعر الكوريدور المعلن من البنك المركزي (متغير) — الصفحة الرسمية لا تنشر نسبة": "CBE corridor rate (variable) — the official page publishes no rate",
    "العائد متغير ويتبع سعر الكوريدور — الصفحة الرسمية لا تنشر نسبة": "The return is variable and follows the corridor rate — the official page publishes no rate",
    "سعر إيداع الليلة الواحدة لدى البنك المركزي − 0.50% (متغير)": "CBE overnight deposit rate − 0.50% (variable)",
    "سعر الكوريدور المعلن من البنك المركزي (متغير) — صرف شهري أو ربع سنوي": "CBE corridor rate (variable) — monthly or quarterly payout",
    "يومي/شهري/ربع سنوي: سعر الإيداع المعلن من البنك المركزي + هامش (متغير) — الصفحة لا تطبع النسب كنص": "Daily / monthly / quarterly: CBE deposit rate plus a margin (variable) — the page does not print the rates as text",
    "شهري: سعر الإيداع المعلن من البنك المركزي + 0.50% · ربع سنوي: + 1.00% (متغير) — الصفحة لا تطبع النسب كنص": "Monthly: CBE deposit rate + 0.50% · quarterly: + 1.00% (variable) — the page does not print the rates as text",
    "سعر إيداع البنك المركزي (bid corridor) + 0.50% (متغير) — يُطبق من يوم العمل التالي لتغيير السعر": "CBE deposit rate (bid corridor) + 0.50% (variable) — applied from the next business day after a rate change",
    "أساس الترتيب: غير متاح — الرقم غير مثبت بقراءة من صفحة البنك في الدورة الحالية": "Ranking basis: not available — the figure is not confirmed by a reading of the bank's page in this cycle",
    "صفحة الشهادة مقروءة 2 يناير 2027: لا تطبع نسبة ولا هامشاً؛ الرقم الذي كان على الكارت (20.50%) اتشال لأنه غير مثبت على الصفحة": "Certificate page read 2 January 2027: it prints no rate and no margin; the 20.50% that was on the card is removed because the page does not print it",
    "صفحة الحساب مقروءة 2 يناير 2027: لا تطبع نسبة؛ الرقم الذي كان على الكارت (14.25%) اتشال لأنه غير مثبت على الصفحة": "Account page read 2 January 2027: it prints no rate; the 14.25% that was on the card is removed because the page does not print it",
    "نشرة ADIB (1 ديسمبر 2026) تطبع 19.50% تحت «Floating Suk (FSM)» فقط؛ الرقم اتشال من الكارت لأنه غير مربوط بهذا المنتج في المستند": "ADIB's sheet (1 December 2026) prints 19.50% only under «Floating Suk (FSM)»; the figure is removed from this card because the document does not attach it to this product",
    "صفحة QNB مقروءة 2 يناير 2027: تربط الشهادة بالكوريدور ولا تطبع 21.00% (جداولها 15.00–16.50%)؛ الرقم اتشال": "QNB's page read 2 January 2027: it links the certificate to the corridor and does not print 21.00% (its tables print 15.00–16.50%); the figure is removed",
    "صفحة NXT مقروءة 2 يناير 2027: النسب مش ظاهرة كنص؛ الأرقام التي كانت على الكارت (18.75/18.85/19.00) اتشالت": "NXT's page read 2 January 2027: the rates are not text on the page; the figures that were on the card (18.75/18.85/19.00) are removed",
    "صفحة NXT مقروءة 2 يناير 2027: الحد الأدنى 17.75% مش مثبت كنص على الصفحة؛ الرقم اتشال من الخانة والملاحظات": "NXT's page read 2 January 2027: the 17.75% floor is not text on the page; the figure is removed from the cell and the notes",
    "صفحة NBE من نوع SPA ولا تفتح من المتصفح (آخر محاولة 2 يناير 2027)؛ الرقم 20.50% اتشال لأنه غير مثبت بقراءة": "NBE's page is an SPA that does not open in the browser (last attempt 2 January 2027); the 20.50% is removed because no reading confirms it",
    '5,000 جم لفتح الحساب · 50,000 جم لاحتساب العائد (أفراد)': 'EGP 5,000 to open the account · EGP 50,000 before interest is calculated (individuals)',
    'الحد الأدنى لاحتساب العائد 100,001 دولار (كما تنشر الصفحة)': 'profit is calculated from USD 100,001 (as the page prints it)',
    'حتى 3.00% سنوياً حسب شريحة الرصيد: أقل من 10,000 دولار 0% · 10,001–20,000 0.25% · 20,001–50,000 0.50% · 50,001–100,000 1.50% · 100,001–200,000 2.25% · 200,001–500,000 3.00% (تُصرف شهرياً)': 'up to 3.00% per year by balance tier: under USD 10,000 0% · 10,001–20,000 0.25% · 20,001–50,000 0.50% · 50,001–100,000 1.50% · 100,001–200,000 2.25% · 200,001–500,000 3.00% (paid monthly)',
    '19.50% شهرياً — عائد متغير يُحسب على آخر سعر كوريدور إيداع لليلة واحدة −0.75% (المطبَّق اعتباراً من 1 ديسمبر 2026)': '19.50% monthly — variable, calculated on the latest overnight deposit corridor rate −0.75% (applied from 1 December 2026)',
    "بيانات داخلية قديمة": "Earlier internal data",
    "المدة": "term",
    "توفير سمارت (بالشرائح)": "Smart savings (by tier)",
    "غير متاح في المصدر (النشرة الرسمية لا تنشر سعرًا لهذه المدة)": "Not available in the source (the official bulletin publishes no rate for this term)",
    # the display rule's own labels
    "النسبة المعلنة": "Published rate",
    "أقل من": "below",
    "أكثر من": "more than",
    "إجمالي": "total",
    "حسب الشريحة": "by tier",
    "تختلف حسب المدة": "varies by term",
    "حسب الجدول": "per the table",
    "إجمالي على المدة": "total over the term",
    "معادل": "equivalent",
    "غير متاح": "Not available",
    "عائد مركب": "compound return",
    "بعائد مركب": "with compound interest",
    "عائد متغير": "variable return",
    "متغير": "variable",
    "المعدل المتوقع": "expected rate",
    "البنك لا ينشر النسبة": "the bank does not publish the rate",
    "بسعر البنك المركزي": "at the CBE rate",
    "نفس السعر": "same rate",
    "هامش ثابت": "fixed margin",
    "ميزة سعر تفضيلي": "preferential rate",
    "فوق الأسعار المنشورة": "above the published rates",
    "دون رقم عائد": "no rate figure",
    "مدفوع مقدماً": "paid upfront",
    "إجمالي مدفوع مقدماً": "total paid upfront",
    "تُصرف عند الاستحقاق": "paid at maturity",
    "من قيمة الشهادة مقدماً": "of the certificate value upfront",
    "عن كامل مدة الوديعة": "over the full deposit term",
    "من رصيد": "from a balance of",
    "بدون شرائح": "no tiers",
    "بدون حد أقصى": "no maximum",
    "بحد أدنى": "minimum",
    # product fields
    "مدة الوديعة": "Deposit term",
    "الحد الأدنى للإيداع": "Minimum deposit",
    "توزيع الأرباح الشهرية": "Monthly profit distribution",
    "توزيع الأرباح ربع السنوية": "Quarterly profit distribution",
    "توزيع الأرباح النصف سنوية": "Semi-annual profit distribution",
    "توزيع الأرباح السنوية": "Annual profit distribution",
    "سنوى ثابت خلال مدة الوثيقة": "fixed per year for the term of the document",
    "فأكثر": "and above",
    "يورو": "EUR",
    "إسترليني": "GBP",
    "إسترلينى": "GBP",
    "القيمة الاسمية": "Nominal value",
    "ومضاعفاتها": "and its multiples",
    "ومضاعفاته": "and its multiples",
    "وتُصدر بقيمة مخصومة حسب مدتها": "issued at a discount for its term",
    "سعر الفائدة": "Interest rate",
    "ثابت خلال مدة الوثيقة": "fixed for the term of the document",
    "توزيع الأرباح": "Profit distribution",
    # units and periods
    "أسبوع": "week",
    "شهور": "months",
    "شهراً": "months",
    "شهر": "month",
    "سنوات": "years",
    "سنة": "year",
    "يومياً": "daily",
    "شهرياً": "monthly",
    "سنوياً": "per year",
    "ربع سنوياً": "quarterly",
    "نصف سنوياً": "semi-annual",
    "ربع سنوي": "quarterly",
    "نصف سنوي": "semi-annual",
    "شهري": "monthly",
    "سنوي": "annual",
    "يومي": "daily",
    "ألف": "thousand",
    "مليون": "million",
    "دولار": "USD",
    "جنيه": "EGP",
    "جم": "EGP",
    "للوثيقة": "per certificate",
    "منذ بداية العام": "year to date",
    "أصل المبلغ": "principal",
    "باقي الدوريات غير متاحة في الصفحة": "the other payout frequencies are not on the page",
    "تعاملاتك المالية في خطوة واحدة": "your banking in one step",
    # connectives (whole words only, applied last)
    " ثم ": " then ",
    " عن ": " over ",
    "من": "from",
    "لأسبوع": "for a week",
    "لشهر": "for a month",
    "لـ": "for ",
    "السنة الأولى": "first year",
    "السنة الثانية": "second year",
    "السنة الثالثة": "third year",
    # 30 Dec 2026 (main, from the en gate): the source label of the ABE bulletin and the SCB rate
    # bulletin, and two tier lines the new data brought in. The month is already English by the time
    # the label set runs, so the key stops before the date.
    "نشرة البنك الزراعي الرسمية لأسعار العائد": "Agricultural Bank of Egypt official rate bulletin",
    "نشرة أسعار العائد الرسمية لبنك قناة السويس": "Suez Canal Bank official rate bulletin",
    "500 دولار بفئة 100 دولار ومضاعفاتها": "USD 500 in 100-dollar notes and multiples",
    "عن كامل المدة": "over the full term",
    "صرف سنوي (سعر الكوريدور + 0.50%)": "annual payout (corridor rate + 0.50%)",
    "سعر إيداع البنك المركزي": "CBE deposit rate",
    "يُطبق من يوم العمل التالي لتغيير السعر": "applied from the next business day after a rate change",
    "الرقم المطبق": "the applied figure",
    "فئة 500 دولار ومضاعفات الـ100": "USD 500 and multiples of 100",
    "قابلة للتجديد": "renewable",
    "تُصرف": "paid",
    "تراست دولاري": "US-dollar trust",
    "الرقم المطبق حاليًا": "the figure applied now",
    "دولار": "USD",
    "الاسترداد بعد ستة أشهر من الإصدار وفق جدول الاسترداد المعلن من البنك": "redeemable six months after issue, per the bank's published redemption schedule",
    "صرف quarterly (سعر الكوريدور + 0.25%)": "quarterly payout (corridor rate + 0.25%)",
    "متغير حسب نتائج الاستثمار": "variable, by investment results",
    "صرف شهري (سعر الكوريدور + 0.25%)": "monthly payout (corridor rate + 0.25%)",
    "صرف ربع سنوي (سعر الكوريدور + 0.25%)": "quarterly payout (corridor rate + 0.25%)",
    "سعر الكوريدور": "corridor rate",
    "معتمدة من هيئة الرقابة الشرعية بالبنك, ويحصل البنك على أجرة الوكالة حسب الاتفاق بالإضافة إلى حافز الأداء": "approved by the bank's Sharia supervisory board; the bank takes the wakala fee as agreed plus a performance incentive",
    "صرف شهري (سعر الكوريدور)": "monthly payout (corridor rate)",
    "الموقع الرسمي لا يؤرخ المعدلات المنشورة.": "The official site does not date the published rates.",
    "معدل ربح متوقع ومتغير حسب نتائج الاستثمار، يُوزع دورياً تحت حساب التسوية حتى يُحتسب الربح المتحقق فعلياً": "An expected profit rate, variable with investment results, distributed periodically into a settlement account until the realised profit is calculated",
    "الاسترداد بعد ستة أشهر من الإصدار وفق جدول الاسترداد المعلن من البنك": "Redeemable six months after issue, per the bank's published redemption schedule",
    "معتمدة من هيئة الرقابة الشرعية بالبنك، ويحصل البنك على أجرة الوكالة حسب الاتفاق بالإضافة إلى حافز الأداء": "Approved by the bank's Sharia supervisory board; the bank takes the wakala fee as agreed plus a performance incentive",
    "لا يمكن استرداد الشهادة قبل مرور 6 أشهر من اليوم التالي للشراء": "The certificate cannot be redeemed before 6 months from the day after purchase",
    "شهادة اسمية فئة 1,000 جم ومضاعفاتها": "Nominal certificate in EGP 1,000 and multiples",
    "معدل ربح متوقع ومتغير حسب نتائج الاستثمار, يُوزع دورياً تحت حساب التسوية حتى يُحتسب الربح المتحقق فعلياً": "An expected profit rate, variable with investment results, distributed periodically into a settlement account until the realised profit is calculated",
    "غير معروض — النشرة الرسمية الحالية لا تذكره": "Not offered — the current official bulletin does not list it",
}

# Words that must never be replaced inside a longer word, so they are applied as whole tokens only.
TOKEN_ONLY = {"من", "جم", "ثم", "عن"}


def _templates():
    """Composed strings whose English word order is not the Arabic word order."""
    T = []

    # «Minimum للإيداع 1,000 جم / دولار / يورو / جنيه» -> «Minimum deposit 1,000 EGP / USD / EUR / EGP»
    T.append((re.compile(r"^\s*Minimum\s+للإيداع\s+(.*)$"),
              lambda m: "Minimum deposit " + _rest(m.group(1))))

    # «توزيع الأرباح الشهرية: المعدل المتوقع» -> «Monthly profit distribution: expected rate»
    T.append((re.compile(r"^\s*توزيع الأرباح\s+(الشهرية|ربع السنوية|النصف سنوية|السنوية)\s*:\s*(.*)$"),
              lambda m: {"الشهرية": "Monthly", "ربع السنوية": "Quarterly",
                         "النصف سنوية": "Semi-annual", "السنوية": "Annual"}[m.group(1)]
              + " profit distribution: " + _rest(m.group(2)).lower()))

    # «سعر الفائدة سنوى ثابت خلال مدة الوثيقة» -> «Fixed annual interest rate for the term of the document»
    T.append((re.compile(r"^\s*سعر الفائدة\s+سنوى\s+ثابت\s+خلال مدة الوثيقة\s*$"),
              lambda m: "Fixed annual interest rate for the term of the document"))
    return T


TEMPLATES = _templates()

# 30 Dec 2026 (main, from the en gate): the redemption schedule of the NXT wakala certificates - one
# sentence, four numbers, and the years differ per certificate.
TEMPLATES.insert(0, (re.compile(r"^يمكن استرداد قيمة الشهادة بعد مرور ستة أشهر من الإصدار[،,] وفق جدول الاسترداد المعلن:\s*من 7 أشهر إلى 12 شهر\s*([\d.]+)%[،,] خلال السنة الثانية\s*([\d.]+)%[،,] خلال السنة الثالثة\s*([\d.]+)%(?:[،,] خلال السنة الرابعة\s*([\d.]+)%)?$"),
                     lambda m: ("The certificate can be redeemed six months after issue, per the published redemption schedule: 7 to 12 months %s%%, the second year %s%%, the third year %s%%" % (m.group(1), m.group(2), m.group(3))) + (", the fourth year %s%%" % m.group(4) if m.group(4) else "")))

# 2 Jan 2027: a fund unit price we author as «205.3100 جم (2 يناير 2027)». The English map held an exact
# key for the 1 January date only, so the day the date rolled the key missed and the English page printed
# «205.3100 جم (2 January 2027)» - the month converted, the unit left in Arabic. One template for the whole
# string keeps the unit and turns the month, whatever the date is. Unit first, like the rest of the table.
TEMPLATES.insert(0, (re.compile(r"^([\d.,]+)\s*جم\s*\((.+)\)$"),
                     lambda m: "EGP %s (%s)" % (m.group(1), _mon_en(m.group(2)))))

# 2 Jan 2027: a floating product whose bank now prints the current equivalent figure carries both - the
# printed number and the formula it moves with. Composed string, so it needs a template of its own.
TEMPLATES.insert(0, (re.compile(r"^([\d.]+)% حالياً \(سعر الكوريدور ([+−\-]) ([\d.]+)%\)، صرف شهري$"),
                     lambda m: "%s%% currently (corridor rate %s %s%%), monthly payout" % (m.group(1), m.group(2), m.group(3))))

# 30 Dec 2026 (main, from the en gate): a source label carries its date inside the string, and the
# month template used to fire first, leaving the Arabic label around an English month. These two
# source labels are rebuilt whole, month included.
_MONTH_EN = {"يناير": "January", "فبراير": "February", "مارس": "March", "أبريل": "April", "مايو": "May",
             "يونيو": "June", "يوليو": "July", "أغسطس": "August", "سبتمبر": "September",
             "أكتوبر": "October", "نوفمبر": "November", "ديسمبر": "December"}


def _mon_en(s):
    return re.sub("|".join(_MONTH_EN), lambda m: _MONTH_EN[m.group(0)], s or "")


TEMPLATES.insert(0, (re.compile(r"^نشرة البنك الزراعي الرسمية لأسعار العائد\s*(\(.*\))?$"),
                     lambda m: "Agricultural Bank of Egypt official rate bulletin" + (" " + _mon_en(m.group(1)) if m.group(1) else "")))
TEMPLATES.insert(0, (re.compile(r"^نشرة أسعار العائد الرسمية ل(?:بنك قناة السويس|Suez Canal Bank)\s*(\(.*\))?$"),
                     lambda m: "Suez Canal Bank official rate bulletin" + (" " + _mon_en(m.group(1)) if m.group(1) else "")))

# A quoted run of the bank's own wording inside a string we wrote («…»).
QUOTED = re.compile(r"«[^»]*»")
# Strings that are the bank's own wording end to end: our line only introduces them.
QUOTE_PREFIXES = (
    "الصيغة الأصلية من المصدر",
    "الصيغة الأصلية",
    "نص المصدر",
    "عنوان النشرة",
    "عنوان الصفحة",
    "قسم البنك",
    "مسار التنقل",
    "مسار التصفح",
)


def is_quote(s):
    """True when the string is the bank's own wording, which is quoted in English, never translated."""
    if not s or not AR.search(s):
        return False
    t = s.strip()
    if t.startswith(QUOTE_PREFIXES):
        return True
    if QUOTED.search(t) and len(AR.findall(t)) > 12:
        return True
    return False


def _rest(s):
    """English for the tail of a composed label: labels, then units, then numbers left alone."""
    return _labels_only(s).strip()


def quote_english(s):
    """The bank's own wording in an English page: our English line introduces it, the Arabic stays inside
    a marked span (esc() in mk_pages turns \x01…\x02 into <span class="srcq" lang="ar" dir="rtl">)."""
    t = s.strip()
    m = re.match(r"^(?:الصيغة الأصلية(?:\s+من(?:\s+Source)?)?|نص المصدر|الصيغة الأصلية من Source)\s*:\s*(.+)$", t, re.S)
    body = m.group(1).strip() if m else t
    if body.startswith("«") and body.endswith("»"):
        body = body[1:-1].strip()
    return "Original wording from the bank's source: \x01" + body + "\x02"


def name_marked(s):
    """An Arabic-only product or bank name: kept as the source prints it, marked so the gate reads it as a
    name rather than as prose we failed to translate."""
    return "\x03" + str(s).strip() + "\x04"


def _labels_only(t):
    for k in sorted(LABELS, key=len, reverse=True):
        if k in TOKEN_ONLY:
            t = re.sub(r"(?<![\u0600-\u06FF])" + re.escape(k) + r"(?![\u0600-\u06FF])", LABELS[k], t)
        else:
            t = t.replace(k, LABELS[k])
    return t


def apply_template(s):
    """English for a composed string whose word order differs from the Arabic, or the string unchanged."""
    if not s or not AR.search(s):
        return s
    core = s.strip()
    for rx, fn in TEMPLATES:
        m = rx.match(core)
        if m:
            return fn(m)
    return s


def apply(s):
    """English for a string we authored. Returns the string unchanged (still Arabic) when it is the
    bank's own wording: the caller marks those with quote_english() instead of translating them."""
    if not s or not AR.search(s):
        return s
    core = s.strip()
    _t = apply_template(core)
    if _t != core:
        return _t
    t = core
    # a mixed unit the data carries («quarterlyاً») reads as a broken word in English
    t = re.sub(r"([A-Za-z])[\u0627]?\u064b", r"\1", t)
    # «و1.65%» is "and 1.65%" in English
    t = re.sub(r"(?<![\u0600-\u06FF])\u0648(?=\d)", "and ", t)
    t = t.replace("\u060c", ",")
    t = _labels_only(t)
    # tidy the punctuation the substitutions leave behind
    t = re.sub(r"\s{2,}", " ", t)
    t = re.sub(r"\s+([,.:;)])", r"\1", t)
    t = re.sub(r"\(\s+", "(", t)
    return t
