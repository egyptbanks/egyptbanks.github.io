# -*- coding: utf-8 -*-
"""Coverage sweep (preview only, 5 Dec 2026): Bank of Alexandria (ALEX) — accounts missing from our list.

Pages read today (official):
  https://www.alexbank.com/retail/accounts.html                              (full accounts list)
  https://www.alexbank.com/retail/accounts/alexgo.html                       (اليكس جو)
  https://www.alexbank.com/retail/accounts/ebda-account.html                 (حساب التوفير ابدأ)
  https://www.alexbank.com/retail/accounts/pension-saving-account            (حساب استثمار المعاش)
  https://www.alexbank.com/retail/accounts/pension-current-account.html      (حساب جاري لتحويل المعاش)
  https://www.alexbank.com/retail/accounts/micro-individual-current-account.html (حساب جاري مايكرو أفراد)
Corporate-only «حساب جاري مايكرو شركات» excluded (not retail).
"""
import sys
sys.path.insert(0, "scripts")
from cov_lib import save

REV = "5 ديسمبر 2026"
SRC = "صفحة المنتج الرسمية — بنك الإسكندرية"
EGP = []

EGP.append(dict(id="alex-go", bankId="ALEX", category="accounts", name="حساب جاري اليكس جو",
    rateType="variable", rateTypeLabel="غير متاح", headlineRate=None,
    rateDisplay="غير متاح (حساب جاري بجوائز نقدية بدل العائد؛ الصفحة الرسمية لا تنشر نسبة)",
    duration="مفتوح (مرن)", payout="غير متاح في المصدر",
    minAmount="2,500 جم أو ما يعادلها بالعملات الأجنبية لفتح الحساب",
    periodicFees="غير متاح في المصدر", sourceLabel=SRC, sourceType="نشرة رسمية",
    sourceUrl="https://www.alexbank.com/retail/accounts/alexgo.html", reviewedDate=REV,
    notes=["جوائز نقدية سنوية 10 ملايين جنيه: 50 ضعف رصيد الحساب بحد أقصى 500,000 جم، 20 فائزاً على مدار العام (5 كل ثلاثة أشهر)",
           "شرط التأهل: نمو رصيد الحساب 5,000 جم على الأقل خلال 3 أشهر، وكل 5,000 جم نمو تحتسب فرصة إضافية",
           "متاح بالجنيه وبالعملات الأجنبية، وإصدار دفاتر شيكات بأسعار خاصة حسب الشريحة",
           "للأفراد الطبيعيين فوق 21 عاماً"],
    calcNA=True, subtitle="حساب جاري"))

EGP.append(dict(id="alex-ebdaa-saving", bankId="ALEX", category="accounts", name="حساب التوفير ابدأ",
    rateType="variable", rateTypeLabel="شرائح تصاعدية (أقل رصيد شهري)", headlineRate=None,
    rateDisplay="غير متاح (الصفحة الرسمية تعلن «عائد تنافسي» وتاريخ تعديل الشرائح دون نشر النسب)",
    duration="مفتوح (مرن)", payout="شهري",
    minAmount="فتح الحساب مجاناً، ويبدأ احتساب العائد من 250 جم أو 100 دولار",
    periodicFees="مجاناً (فتح وتشغيل الحساب)", sourceLabel=SRC, sourceType="نشرة رسمية",
    sourceUrl="https://www.alexbank.com/retail/accounts/ebda-account.html", reviewedDate=REV,
    notes=["حساب توفير لعملاء المايكرو والشمول المالي، متاح بالجنيه وبالدولار الأمريكي",
           "الحد الأقصى لرصيد الحساب 750,000 جم أو ما يعادلها بالدولار",
           "الصفحة تذكر تعديل العائد على كل الشرائح اعتباراً من 2026/3/1 دون نشر النسب",
           "يستقبل حوالات دولارية من خارج مصر"],
    calcNA=True, subtitle="حساب توفير"))

EGP.append(dict(id="alex-pension-investment", bankId="ALEX", category="accounts", name="حساب استثمار المعاش",
    rateType="variable", rateTypeLabel="شرائح تصاعدية (أقل رصيد شهري)", headlineRate=None,
    rateDisplay="غير متاح (الصفحة الرسمية تنشر دورية الصرف وبداية الاحتساب دون نسب)",
    duration="مفتوح (مرن)", payout="نصف سنوي",
    minAmount="500 جم لفتح الحساب، ويبدأ احتساب العائد من 3,000 جم",
    periodicFees="غير متاح في المصدر", sourceLabel=SRC, sourceType="نشرة رسمية",
    sourceUrl="https://www.alexbank.com/retail/accounts/pension-saving-account", reviewedDate=REV,
    notes=["حساب توفير مخصص لعملاء المعاشات بعائد شرائح تصاعدي يصرف نصف سنوي على أقل رصيد خلال الشهر",
           "لا يقبل الإيداع أو التحويل إلا بموجب شيكات، ويمكن السحب في أي وقت"],
    calcNA=True, subtitle="حساب توفير"))

EGP.append(dict(id="alex-pension-current", bankId="ALEX", category="accounts", name="حساب جاري لتحويل المعاش",
    rateType="fixed", rateTypeLabel="بدون عائد", headlineRate=None,
    rateDisplay="بدون عائد (حساب جاري مخصص لتحويل واستلام المعاش)",
    duration="مفتوح (مرن)", payout="لا يوجد",
    minAmount="2,500 جم لفتح الحساب", periodicFees="مجاناً (فتح وتشغيل الحساب)",
    sourceLabel=SRC, sourceType="نشرة رسمية",
    sourceUrl="https://www.alexbank.com/retail/accounts/pension-current-account.html", reviewedDate=REV,
    notes=["الصفحة تنص صراحة: «حساب جاري بدون عائد لعملاء المعاشات»",
           "يشترط خطاب تحويل معاش لفتح الحساب"],
    calcNA=True, subtitle="حساب جاري"))

EGP.append(dict(id="alex-micro-current", bankId="ALEX", category="accounts", name="حساب جاري مايكرو أفراد",
    rateType="variable", rateTypeLabel="غير متاح", headlineRate=None,
    rateDisplay="غير متاح (حساب جاري لعملاء المايكرو دون نسبة معلنة على الصفحة الرسمية)",
    duration="مفتوح (مرن)", payout="غير متاح في المصدر",
    minAmount="500 جم أو ما يعادلها بالدولار الأمريكي لفتح الحساب",
    periodicFees="غير متاح في المصدر", sourceLabel=SRC, sourceType="نشرة رسمية",
    sourceUrl="https://www.alexbank.com/retail/accounts/micro-individual-current-account.html", reviewedDate=REV,
    notes=["حساب جاري لعملاء المايكرو (أفراد) ضمن قائمة الحسابات الرسمية، مع إمكانية إصدار دفاتر شيكات بأسعار خاصة",
           "النسخة المخصصة للشركات «حساب جاري مايكرو شركات» غير مدرجة لأنها ليست منتجاً للأفراد"],
    calcNA=True, subtitle="حساب جاري"))

save(EGP)
