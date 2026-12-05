# -*- coding: utf-8 -*-
"""Coverage sweep group 2a (preview only, 5 Dec 2026): NSB social savings products + ABE Islamic products.

Pages read today:
  https://www.nsb.gov.eg/ar/<المسئولية الاجتماعية>/<المنتجات الادخاريه>/   (بنت الملك، أولادنا مستقبلنا، الهبة المشروطة، حماية، زاد الخير)
  https://abe.com.eg/listing.html?id=6                                      (شهادة المرابح الثلاثية، شهادة المشارك الخماسية)
  https://abe.com.eg/islamic_savings.html                                   (التوفير الإسلامي: يصرف العائد كل ثلاثة أشهر دون نسبة منشورة)
"""
import json, io, sys
sys.path.insert(0, "scripts")
from cov_lib import save

REV = "5 ديسمبر 2026"
NSB_URL = "https://www.nsb.gov.eg/ar/%D8%A7%D9%84%D9%85%D8%B3%D8%A6%D9%88%D9%84%D9%8A%D8%A9-%D8%A7%D9%84%D8%A5%D8%AC%D8%AA%D9%85%D8%A7%D8%B9%D9%8A%D8%A9/%D8%A7%D9%84%D9%85%D9%86%D8%AA%D8%AC%D8%A7%D8%AA-%D8%A7%D9%84%D8%A7%D8%AF%D8%AE%D8%A7%D8%B1%D9%8A%D9%87/"
NSB_SRC = "الموقع الرسمي لبنك ناصر الاجتماعي — صفحة المنتجات الادخارية"
NA_NSB = "غير متاح (الصفحة الرسمية تعرض المنتج ومزاياه دون نسبة عائد)"
EGP = []

for pid, nm, note in (
    ("nsb-bint-elmalek", "دفتر بنت الملك", "دفاتر استثمارية للفتيات قبل سن الزواج بالتعاون مع الكنيسة الأرثوذكسية، مع إعفاء كامل من الرسوم"),
    ("nsb-awladna", "حساب أولادنا مستقبلنا", "حساب استثماري للأيتام وكريمي النسب والأولى بالرعاية، معفى من الرسوم والمصروفات البنكية"),
    ("nsb-hiba-account", "حساب الهبة المشروطة", "حساب هبة مشروطة يتيح الإيداع والاستثمار والهبة لمن يشاء العميل"),
    ("nsb-hemaya-account", "حساب حماية", "حساب لإدارة أموال القصر وناقصي الأهلية بقرارات النيابة العامة والمجلس الحسبي"),
):
    EGP.append(dict(id=pid, bankId="NSB", category="accounts", name=nm, rateType="variable", rateTypeLabel="غير متاح",
        headlineRate=None, rateDisplay=NA_NSB, duration="مفتوح (مرن)", payout="غير متاح في المصدر",
        minAmount="غير متاح في المصدر", periodicFees="غير متاح في المصدر", sourceLabel=NSB_SRC,
        sourceType="نشرة رسمية", sourceUrl=NSB_URL, reviewedDate=REV, notes=[note], islamic=False, calcNA=True,
        subtitle="منتج ادخاري اجتماعي"))

ABE_SRC = "الموقع الرسمي للبنك الزراعي المصري — صفحة الشهادات الإسلامية"
ABE_URL = "https://abe.com.eg/listing.html?id=6"
for pid, nm, dur, payout in (
    ("abe-morabeh-3y", "شهادة المرابح الثلاثية", "3 سنوات", "غير متاح في المصدر"),
    ("abe-mosharek-5y", "شهادة المشارك الخماسية", "5 سنوات", "غير متاح في المصدر"),
):
    EGP.append(dict(id=pid, bankId="ABE", category="certificates", name=nm, rateType="variable",
        rateTypeLabel="غير متاح", headlineRate=None,
        rateDisplay="غير متاح (الصفحة الرسمية تعرض الشهادة ضمن قائمة الشهادات الإسلامية دون نسبة)",
        duration=dur, payout=payout, minAmount="غير متاح في المصدر", periodicFees="غير متاح في المصدر",
        sourceLabel=ABE_SRC, sourceType="نشرة رسمية", sourceUrl=ABE_URL, reviewedDate=REV,
        notes=["شهادة إسلامية معروضة في قسم الشهادات بالموقع الرسمي دون جدول عائد"], islamic=True, calcNA=True,
        subtitle=dur))
EGP.append(dict(id="abe-islamic-saving", bankId="ABE", category="accounts", name="حساب التوفير الإسلامي",
    rateType="variable", rateTypeLabel="غير متاح", headlineRate=None,
    rateDisplay="غير متاح (الصفحة الرسمية تنشر دورية الصرف دون نسبة)",
    duration="مفتوح (مرن)", payout="كل ثلاثة أشهر", minAmount="غير متاح في المصدر",
    periodicFees="غير متاح في المصدر", sourceLabel="الموقع الرسمي للبنك الزراعي المصري — صفحة التوفير الإسلامي",
    sourceType="نشرة رسمية", sourceUrl="https://abe.com.eg/islamic_savings.html", reviewedDate=REV,
    notes=["الصفحة تنص على صرف العائد كل ثلاثة أشهر دون نشر النسبة", "الحساب للأشخاص الطبيعيين والقصر وليس للأشخاص الاعتبارية"],
    islamic=True, calcNA=True, subtitle="حساب توفير"))

save(EGP)
