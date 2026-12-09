"""EN round 6 (7 Dec 2026): strings the homepage draws outside the product cards.

Found by walking every Arabic text node of the homepage in EN mode and testing it against en.json,
then opening each panel (browse-by-bank sheet, fund history lines, the site assistant, the plan
section) so nothing hides behind a click. The Arabic-only twin of the news ticker (.fx-ar/.fd-ar) is
hidden by CSS whenever html.lang-en is set, so it is deliberately not here.

Keys with numbers are written in the digit-masked form (#), the same form the EN layer looks up, so
they keep matching when a price or a date changes.
"""
R6 = {
    # explainer block that owns the products slot while the calculator is untouched (8 Dec 2026)
    "لمسات بسيطة تمكنك الاختيار والمقارنة بين أكثر من # منتج في # بنك في مصر":
        "A few simple taps let you choose and compare more than # products across # banks in Egypt",
    # footer contact link (live now)
    "تواصل معنا": "Contact",

    # browse-by-bank sheet
    "تصفح حسب البنك": "Browse by bank",
    "# منتج": "# products",

    # fund history lines under each fund
    "بتاريخ # December # (الجدول الرسمي)": "on # December # (official table)",
    "سعر تاريخي: # جم للوثيقة (غير محدّث)": "Historical price: # EGP per unit (not updated)",
    "سعر تاريخي: # جم (غير محدّث)": "Historical price: # EGP (not updated)",

    # calculator note shown behind "more" on a card: the two Arabic halves of a string the page
    # assembles from "طريقة الحساب: ..." + " — the return varies by tier — " + "الحساب تقريبي: ..."
    "طريقة الحساب: المبلغ × #% سنويًا": "How it is calculated: amount × #% per year",
    "الحساب تقريبي: يُطبَّق معدل الشريحة التي يقع فيها المبلغ على الرصيد كله": "Approximate calculation: the tier rate the amount falls in is applied to the whole balance",

    # plan section labels
    "2. مبلغ الادخار / الاستثمار": "2. Savings / investment amount",
    "#. مبلغ الادخار / الاستثمار": "#. Savings / investment amount",
    "3. مدة الادخار / الاستثمار": "3. Savings / investment term",
    "#. مدة الادخار / الاستثمار": "#. Savings / investment term",

    # site assistant (preview only, translated so it is not Arabic if it ever ships)
    "اسأل الموقع": "Ask the site",
    "مساعد الموقع — من بيانات الموقع بس": "Site assistant — from the site's data only",
    "أهلاً. اسألني عن أي شهادة أو حساب أو وديعة في الموقع, أو «أعلى عائد شهادة 3 سنين».": 'Hi. Ask me about any certificate, account or deposit on the site, or "highest 3-year certificate rate".',
    "إرسال": "Send",
    "الأرقام من بيانات الموقع الرسمية فقط. أي حاجة مش عندنا نقول «غير متاح».": 'Figures come only from the site\'s official data. Anything we do not have is marked "not available".',

    # attributes: placeholders, tooltips and aria labels (hover text and screen readers)
    "مثال: أعلى عائد شهادة 3 سنين": "e.g. highest 3-year certificate rate",
    "السعر السابق المسجل: # بتاريخ # December #": "Previous recorded price: # on # December #",
    "لا يوجد سعر سابق مسجل للمقارنة": "No previous recorded price to compare",
    "الأعلى عائداً ضمن المنتجات اللي حدها الأدنى مناسب لمبلغك": "Highest return among the products whose minimum fits your amount",
    "أساس الترتيب": "Ranking basis",
    "تصفح حسب النوع والبنك": "Browse by type and bank",
    "مسح البنك": "Clear bank",
    "مساعد الموقع": "Site assistant",
    "إغلاق": "Close",
    # news outlets, transliterated from the domain each item links to
    "مصراوي": "Masrawy",
    "انفستور": "Investor",
    "إيجي إن": "Egyin",
    "الرسالة الاقتصادية": "Al Resala",
    "المصرف": "Al Masraf",
}


# The fund tooltip is written with the date still in Arabic ("3 ديسمبر 2026") and the EN layer translates
# the month only after the map lookup, so the key has to carry each Arabic month.
_MONTHS = {"يناير": "January", "فبراير": "February", "مارس": "March", "أبريل": "April", "مايو": "May",
           "يونيو": "June", "يوليو": "July", "أغسطس": "August", "سبتمبر": "September", "أكتوبر": "October",
           "نوفمبر": "November", "ديسمبر": "December"}
for _ar, _en in _MONTHS.items():
    R6["السعر السابق المسجل: # بتاريخ # %s #" % _ar] = "Previous recorded price: # on # %s #" % _en


# 8 Dec 2026: site assistant (test) - beta chip + welcome line next to the mascot avatar
R6["تجريبي"] = "Beta"
R6["أهلاً بيك! اسألني عن أي وعاء من بيانات الموقع."] = "Hi! Ask me about any product on the site."


# 9 Dec 2026 (Mohamed approved): compare modal + compare button strings that were left in Arabic on the EN page.
R6["المنتج"] = "Product"
R6["المصدر"] = "Source"
R6["مقارنة # منتجات"] = "Comparing # products"
R6["كل الأرقام من نفس بيانات الكروت — المصدر وتاريخ المراجعة تحت كل عمود."] = "All figures come from the same data as the cards. The source and review date are under each column."
R6["مسح المقارنة"] = "Clear comparison"
R6["✓ في المقارنة"] = "✓ In comparison"
R6["اختار منتجين على الأقل"] = "Pick at least two products"
R6["الحد الأقصى # منتجات في المقارنة"] = "Maximum # products in the comparison"
R6["في المقارنة: # من #"] = "In comparison: # of #"
R6["اعرض المقارنة"] = "Show comparison"
