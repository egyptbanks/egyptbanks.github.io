# -*- coding: utf-8 -*-
from cov_lib import *
B = "https://www.nbk.com/egypt/"
S = "صفحة المنتج الرسمية — بنك الكويت الوطني مصر (NBK)"
NA = "غير متاح (الصفحة الرسمية لا تنشر المعدل)"
CD = "personal/deposits/certificate-of-deposit/"
def upd(d): return f"تاريخ آخر تحديث للصفحة: {d}"
def na(id, cat, name, path, dur, payout, minamt, notes, **k):
    return P("NBK", id, cat, name, S, B + path, None, NA, dur, payout, minamt, ["المعدل غير منشور على صفحة المنتج الرسمية"] + notes, **k)
ISL = dict(islamic=True, rateType="variable", rateTypeLabel="إسلامي • متغير")
egp = [
 P("NBK", "nbk-cd-3y", "certificates", "شهادة ادخار ثابتة (3 سنوات)", S, B + CD + "certificates-of-deposit-3-years.html", 19.25, "19.00% شهرياً، 19.25% ربع سنوي", "3 سنوات", "شهري أو ربع سنوي أو نصف سنوي", "5,000 جم ومضاعفات 1,000 جم",
   [upd("19/11/2026"), "الصفحة تذكر الصرف نصف السنوي بدون نسبة"], tiers=tiers([("شهري", 19.0), ("ربع سنوي", 19.25)])),
 P("NBK", "nbk-cd-5y", "certificates", "شهادات NBK ثابتة (5 سنوات)", S, B + CD + "fixed-certificates-of-deposit.html", 15.0, "15.00% سنوياً (يُصرف شهرياً)", "5 سنوات", "شهري", "5,000 جم ومضاعفات 1,000 جم", [upd("25/10/2026")]),
 na("nbk-fixed-rate-cd", "certificates", "شهادة ادخار ثابتة (3 و4 و5 سنوات)", CD + "fixed-rate-certificate-of-deposit.html", "3 أو 4 أو 5 سنوات", "3 سنوات شهري أو ربع سنوي، 4 و5 سنوات شهري", "5,000 جم", [upd("14/05/2026"), "التمويل أو البطاقة حتى 90% من قيمة الشهادة"], rateTypeLabel="ثابت"),
 na("nbk-evolve-cd", "certificates", "شهادة Evolve ذات العائد المتغير (3 سنوات)", CD + "evolve-3-years-variable-certificate-of-deposit.html", "3 سنوات", "شهري", "100,000 جم ومضاعفات 1,000 جم",
   [upd("05/11/2026"), "العائد الشهري: سعر الكوريدور زائد 0.5% بحد أدنى 17.50% سنوياً", "الاسترداد الكلي أو الجزئي بعد 6 أشهر"], rateType="variable", rateTypeLabel="متغير (مرتبط بسعر الكوريدور)"),
 P("NBK", "isl-nbk-variable-cd", "certificates", "شهادة الفرع الإسلامي ذات العائد المتغير (3 سنوات)", S, "https://nbk.com/egypt/islamic/depository-products/islamic-variable-certificate-of-deposit.html", 21.0, "عائد متوقع: 20.50% شهرياً، 21.00% ربع سنوي", "3 سنوات", "شهري أو ربع سنوي", "5,000 جم ومضاعفات 1,000 جم",
   [upd("24/11/2026"), "منتج إسلامي: العائد المعلن «متوقع» وليس مضموناً", "للأفراد بالجنيه فقط، والاسترداد بعد 6 أشهر"], tiers=tiers([("شهري", 20.5), ("ربع سنوي", 21.0)]), **ISL),
 na("isl-nbk-certificates", "certificates", "الشهادات الإسلامية — فروع NBK الإسلامية (3 سنوات)", "islamic/depository-products/personal-accounts.html", "3 سنوات", "ربع سنوي", "1,000 جم (فئات حتى 100,000 جم)",
   ["الأرباح تُوزع بين البنك والعميل", "الاسترداد بعد 6 أشهر من الإصدار"], **ISL),
 na("isl-nbk-investment-td", "deposits", "الودائع الاستثمارية لأجل — الفروع الإسلامية", "islamic/depository-products/personal-accounts.html", "من شهر إلى 12 شهراً", "عند الاستحقاق", "5,000 جم (1,000 بالعملات الأجنبية)",
   ["إمكانية الكسر بعد شهر بدون فقدان كامل الأرباح"], **ISL),
 na("isl-nbk-ethmar", "accounts", "حساب إثمار الإسلامي الاستثماري", "islamic/depository-products/ethmar-islamic-investment-account.html", "مفتوح (مرن)", "شهري", "10,000 جم", [upd("31/10/2026"), "الأرباح تُحتسب على أقل رصيد خلال الشهر"], **ISL),
 na("isl-nbk-saving", "accounts", "حساب التوفير الإسلامي — NBK", "islamic/depository-products/personal-accounts.html", "مفتوح (مرن)", "ربع سنوي", "غير متاح", ["الدخل ربع سنوي على الأرصدة المتاحة خلال الربع"], **ISL),
 P("NBK", "nbk-term-deposit", "deposits", "الوديعة لأجل بالجنيه (من أسبوع إلى سنة)", S, B + "personal/deposits/term-deposits/term-deposit.html", 6.5, "من 5.50% حتى 6.50% سنوياً (حسب المدة)", "من أسبوع إلى سنة", "عند الاستحقاق", "200,000 جم للأسابيع و5,000 جم للأشهر",
   [upd("27/11/2026"), "المعدلات للجنيه فقط، وللعملات الأجنبية يُتصل بالبنك", "التمويل المضمون حتى 90% من قيمة الوديعة"], rateType="variable", rateTypeLabel="حسب المدة",
   tiers=tiers([("أسبوع (200,000 جم)", 5.5), ("أسبوعان (200,000 جم)", 5.5), ("3 أسابيع (200,000 جم)", 5.5), ("شهر", 6.0), ("شهران", 6.0), ("3 أشهر", 6.5), ("6 أشهر", 5.5), ("9 أشهر", 5.5), ("سنة", 6.5)])),
 P("NBK", "nbk-prepaid-td", "deposits", "وديعة بعائد مقدم بالجنيه", S, B + "personal/deposits/term-deposits/prepaid-term-deposit.html", 14.0, "من 12.00% حتى 14.00% سنوياً (حسب المدة)", "3 و6 و12 شهراً", "مقدماً", "100,000 جم",
   [upd("31/10/2026"), "عند الكسر قبل الاستحقاق يُخصم كامل العائد المصروف مقدماً", "التمويل المضمون حتى 75% من قيمة الوديعة"], tiers=tiers([("3 أشهر", 12.0), ("6 أشهر", 13.0), ("12 شهراً", 14.0)])),
 P("NBK", "nbk-saving", "accounts", "حساب التوفير — NBK", S, B + "personal/accounts/saving-accounts/saving-account.html", 4.25, "4.25% سنوياً (يُضاف ربع سنوياً)", "مفتوح (مرن)", "ربع سنوي", "غير متاح",
   [upd("01/12/2026"), "العائد على أقل رصيد شهري ابتداء من 5,000 جم", "متاح بالجنيه أو بالعملات الأجنبية"], rateType="variable", rateTypeLabel="متغير"),
 P("NBK", "nbk-el-kenz", "accounts", "حساب الكنز للتوفير", S, B + "personal/accounts/saving-accounts/el-kenz-savings-account.html", 15.75, "حتى 15.75% سنوياً (يُضاف شهرياً)", "مفتوح (مرن)", "شهري", "5,000 جم لفتح الحساب",
   [upd("01/12/2026"), "العائد على أقل رصيد خلال الشهر ابتداء من 250,000 جم", "الصفحة تعرض «حتى» نسبة واحدة دون تفصيل الشرائح"], rateType="variable", rateTypeLabel="متغير"),
 P("NBK", "nbk-el-kenz-plus", "accounts", "حساب الكنز بلس للتوفير", S, B + "personal/accounts/saving-accounts/el-kenz-plus-savings-account.html", 17.0, "حتى 17.00% سنوياً (يُضاف شهرياً)", "مفتوح (مرن)", "شهري", "5,000 جم لفتح الحساب",
   [upd("12/09/2026"), "العائد على أقل رصيد خلال الشهر ابتداء من 500,000 جم", "الصفحة تعرض «حتى» نسبة واحدة دون تفصيل الشرائح"], rateType="variable", rateTypeLabel="متغير"),
 P("NBK", "nbk-shabab", "accounts", "حساب شباب للتوفير (15 إلى 21 سنة)", S, B + "personal/packages/shabab-savings-account.html", 5.0, "5.00% سنوياً (يُضاف ربع سنوياً)", "مفتوح (مرن)", "ربع سنوي", "بدون حد أدنى",
   [upd("26/11/2026"), "للمصريين فقط وبالجنيه فقط", "العائد على أقل رصيد خلال الشهر"], rateType="variable", rateTypeLabel="متغير"),
 P("NBK", "nbk-super-yawmi", "accounts", "الحساب الجاري سوبر يومي", S, B + "personal/accounts/everyday-banking/super-yawmi-current-account.html", 15.0, "حتى 15.00% سنوياً (يُضاف يومياً)", "مفتوح (مرن)", "يومي", "10,000 جم",
   [upd("31/10/2026"), "الفائدة تُحسب على الرصيد الختامي اليومي وتُضاف يومياً", "الصفحة تعرض «حتى» نسبة واحدة دون تفصيل الشرائح"], rateType="variable", rateTypeLabel="متغير"),
 na("nbk-laki", "accounts", "حساب توفير للمرأة «لكِ» — NBK", "personal/packages/financial-inclusion/laki-women-savings-account.html", "مفتوح (مرن)", "غير متاح", "بدون حد أدنى لفتح الحساب", ["للمصريات من 21 سنة فأكثر", "الصفحة تذكر «معدلات فائدة تنافسية» بدون نسبة"], rateType="variable", rateTypeLabel="متغير"),
 na("nbk-interest-current", "accounts", "الحساب الجاري ذو العائد — NBK", "personal/accounts/everyday-banking/interest-bearing-current-account.html", "مفتوح (مرن)", "شهري", "10,000 جم",
   [upd("04/12/2026"), "الفائدة تُحسب على الرصيد الختامي اليومي وتُصرف شهرياً بحسب الشرائح", "الصفحة لا تنشر الشرائح"], rateType="variable", rateTypeLabel="متغير (حسب الشريحة)"),
]
usd = [
 P("NBK", "usd-nbk-cd-3y", "certificates", "شهادة ادخار ثابتة بالدولار (3 سنوات)", S, B + CD + "usd-fixed-rate-certificate-of-deposit.html", 4.5, "4.00% شهرياً، 4.50% ربع سنوي", "3 سنوات", "شهري أو ربع سنوي", "1,000 دولار",
   [upd("14/10/2026")], tiers=tiers([("شهري", 4.0), ("ربع سنوي", 4.5)]), redemption="غير متاح في المصدر"),
 P("NBK", "usd-nbk-prepaid-td", "deposits", "وديعة بالدولار بعائد مقدم (سنة)", S, B + "personal/deposits/term-deposits/prepaid-term-deposit-in-usd.html", None, NA, "سنة", "مقدماً", "50,000 دولار",
   [upd("31/10/2026"), "المعدل غير منشور على صفحة المنتج الرسمية", "عند الكسر قبل الاستحقاق يُخصم كامل العائد المصروف مقدماً", "التمويل المضمون حتى 75% من قيمة الوديعة"], calcNA=True),
]
save(egp, usd)
