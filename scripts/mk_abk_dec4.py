# -*- coding: utf-8 -*-
# ABK: official Arabic pages, products missing from the site (4 Dec 2026)
from cov_lib import *
S = "صفحة المنتج الرسمية — البنك الأهلي الكويتي - مصر"
B = "https://www.abkegypt.com/Personal/Products/Accounts-and-Deposits/"
def A(id, cat, name, sub, rate, disp, dur, payout, minamt, notes, path, **k):
    return P("ABK", id, cat, name, S, B + path, rate, disp, dur, payout, minamt, notes, subtitle=sub, **k)
def T(rows): return [{"label": l, "rate": r} for l, r in rows]
egp = [
 A("abk-current-yield", "accounts", "حساب جارى ذو عائد", "بالجنيه المصري، عائد يومي", 17.5, "من 0.00% حتى 17.50% سنوياً حسب الشريحة", "مفتوح (مرن)", "غير متاح في المصدر", "1,000,000 جم لبدء العائد",
   ["للأفراد، العائد يومي"], "Current-Accounts/Interest-Bearing-Current-Account", rateType="variable", rateTypeLabel="متغير حسب الشريحة",
   tiers=T([("من 0 إلى 999,999 جم", "0.00% سنوياً"), ("من 1,000,000 إلى 1,999,999 جم", "12.50% سنوياً"), ("من 2,000,000 إلى 4,999,999 جم", "14.00% سنوياً"), ("من 5,000,000 إلى 9,999,999 جم", "15.25% سنوياً"), ("من 10,000,000 إلى 29,999,999 جم", "16.00% سنوياً"), ("من 30,000,000 إلى 49,999,999 جم", "17.00% سنوياً"), ("من 50,000,000 جم فأكثر", "17.50% سنوياً")])),
 A("abk-long-term-deposit", "deposits", "الوديعة طويلة الأجل", "بالجنيه المصري", 4.5, "يصل إلى 4.50% سنوياً", "غير متاح في المصدر", "غير متاح في المصدر", "5,000 جم",
   ["الصفحة الرسمية تذكر سقف العائد فقط ولا تفصّل المدد"], "Term-Deposits/Long-Term-Deposits", rateType="variable", rateTypeLabel="حتى"),
 A("abk-escalator-deposit", "deposits", "الوديعة التصاعدية", "بالجنيه المصري", 10.0, "عائد تصاعدي يصل إلى 10.00% سنوياً", "سنة", "ربع سنوي", "غير متاح في المصدر",
   ["يمكن سحب مبلغ الوديعة بالكامل في نهاية كل ربع دون رسوم أو غرامات", "التجديد التلقائي اختياري بناء على طلب العميل"], "Term-Deposits/The-Escalator", rateType="variable", rateTypeLabel="حتى"),
]
usd = [
 A("usd-abk-floating-deposit", "deposits", "الودائع الدولارية ذات العائد المتغير", "بالدولار الأمريكي", None, "غير متاح (عائد متغير مرتبط بسعر SOFR لثلاثة أشهر ولا تعرض الصفحة رقماً)", "سنة", "شهري", "500 دولار ومضاعفاتها",
   ["الاسترداد متاح بعد 3 أشهر من تاريخ الإصدار"], "Term-Deposits/USD-Floating-Time-Deposit", rateType="variable", rateTypeLabel="متغير"),
]
save(egp, usd)
