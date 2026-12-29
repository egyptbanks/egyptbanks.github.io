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
