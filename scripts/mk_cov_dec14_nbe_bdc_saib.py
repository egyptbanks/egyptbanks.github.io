# -*- coding: utf-8 -*-
"""14 Dec 2026 — inventory diff batch (parent's list, 4 banks).
Adds products whose official names exist on the bank's own page but were missing from the site.
Sources read live on 14 Dec 2026:
  BDC  waffar-business  https://www.bdc.com.eg/bdcwebsite/ar/personal/financial-inclusion/waffar-business-account.html
  BDC  aman             https://www.bdc.com.eg/bdcwebsite/ar/personal/certificates-and-deposits/certificates-of-deposits.html
  SAIB dahab/extra      https://www.saib.com.eg/ar/personal/everyday-banking/accounts/current-accounts/
                        https://www.saib.com.eg/ar/personal/everyday-banking/accounts/
  SAIB diamond/aalan/konooz  https://www.saib.com.eg/ar/personal/everyday-banking/deposits/time-deposits/
  NBE  baladi 3y/5y     #/AR/ProductCategory?inParams={"CategoryID":"beladythreeyears"|"beladyfiveyears"}
                        (per-currency ProductDetails: rates 0.75/0.75/1.35 for 3y, 0.85/0.85/1.45 for 5y, semi-annual, min 100)
Nothing is invented: where the official page prints no rate the card says «غير متاح في المصدر».
Idempotent: rows are replaced by id.
"""
import json
import io

D = "14 ديسمبر 2026"


def upsert(path, rows):
    obj = json.load(io.open(path, encoding="utf-8"))
    ids = {r["id"] for r in rows}
    obj["products"] = [p for p in obj["products"] if p.get("id") not in ids] + rows
    json.dump(obj, io.open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(path, "+", len(rows))


egp = []

egp.append({
    "id": "bdc-waffar-business",
    "bankId": "BDC",
    "category": "accounts",
    "name": "حساب وفر بيزنس",
    "rateType": "fixed",
    "rateTypeLabel": "ثابت",
    "headlineRate": 3.0,
    "rateDisplay": "3.00% سنوياً من أول جنيه حتى 2,000,000 جم (يُصرف شهرياً)",
    "duration": "مفتوح (مرن)",
    "payout": "شهري",
    "minAmount": "بدون حد أدنى لفتح الحساب (من سن 21)",
    "periodicFees": "غير متاح في المصدر",
    "sourceLabel": "صفحة حساب وفر بيزنس الرسمية — بنك القاهرة",
    "sourceType": "صفحة منتج رسمية",
    "sourceUrl": "https://www.bdc.com.eg/bdcwebsite/ar/personal/financial-inclusion/waffar-business-account.html",
    "reviewedDate": D,
    "notes": [
        "حساب جارٍ للشركات الصغيرة ومتناهية الصغر والشركات الناشئة بأقل مستندات، ضمن منتجات الشمول المالي",
        "العائد 3% يُحسب على رصيد الإغلاق اليومي ويُصرف شهرياً، من أول جنيه وحتى 2,000,000 جم",
        "الحد الأقصى لإجمالي رصيد الشركة 2,000,000 جم شامل الشهادات والودائع",
        "حد الخصم اليومي 120,000 جم والشهري 600,000 جم، وتجاوزه يوقف الحساب",
        "للشركات المصرية فقط، عميل جديد أو قائم",
    ],
})

egp.append({
    "id": "bdc-aman",
    "bankId": "BDC",
    "category": "certificates",
    "name": "شهادة أمان",
    "rateType": "fixed",
    "rateTypeLabel": "ثابت",
    "headlineRate": 13.0,
    "rateDisplay": "13.00% سنوياً تُضاف بنهاية المدة (3 سنوات)",
    "duration": "3 سنوات",
    "payout": "عند الاستحقاق (نهاية المدة)",
    "minAmount": "500 جم ومضاعفاتها، بحد أقصى 2,500 جم",
    "periodicFees": "غير متاح في المصدر",
    "sourceLabel": "صفحة شهادات الادخار الرسمية — بنك القاهرة",
    "sourceType": "صفحة منتج رسمية",
    "sourceUrl": "https://www.bdc.com.eg/bdcwebsite/ar/personal/certificates-and-deposits/certificates-of-deposits.html",
    "reviewedDate": D,
    "notes": [
        "شهادة ادخار وتأمين على الحياة معاً، تصدرها بنوك الأهلي ومصر والقاهرة والبنك الزراعي بمشاركة شركة مصر لتأمينات الحياة",
        "العائد ثابت طوال المدة ويُصرف في نهاية المدة، ويجوز تغيير السعر للشهادات الجديدة بعد عام من الشراء وفق مستجدات السوق",
        "الشهادة اسمية ولا يجوز تداولها أو تظهيرها أو رهنها، والشراء للعميل بشخصه فقط دون توكيل أو هبة",
        "الاسترداد: القيمة الاسمية تُرد في أي وقت بطلب العميل، والعائد يُستحق في نهاية المدة",
        "تُخصم أقساط التأمين الشهرية من عائد الشهادة: 4 جم لكل 500 جم من قيمة الشهادة",
        "متاحة للمصريين الأفراد من 18 حتى 59 سنة",
    ],
})

egp.append({
    "id": "saib-dahab-account",
    "bankId": "SAIB",
    "category": "accounts",
    "name": "حساب الدهب",
    "rateType": "variable",
    "rateTypeLabel": "غير متاح في المصدر",
    "rateDisplay": "غير متاح (الصفحة الرسمية لا تعلن نسبة العائد)",
    "duration": "مفتوح (مرن)",
    "payout": "غير متاح في المصدر",
    "minAmount": "3,000 جم لفتح الحساب",
    "periodicFees": "غير متاح في المصدر",
    "sourceLabel": "صفحة الحسابات الجارية الرسمية — saib",
    "sourceType": "نشرة رسمية",
    "sourceUrl": "https://www.saib.com.eg/ar/personal/everyday-banking/accounts/current-accounts/",
    "reviewedDate": D,
    "notes": [
        "متاح للعملاء الأفراد فقط، وبالعملة المحلية فقط",
        "الحد الأدنى لفتح الحساب 3,000 جم",
        "إمكانية إصدار دفاتر شيكات والإيداع والسحب من الفروع وماكينات الصراف الآلي",
        "الصفحة الرسمية لا تنشر شرائح عائد للحساب",
    ],
})

egp.append({
    "id": "saib-extra-account",
    "bankId": "SAIB",
    "category": "accounts",
    "name": "حساب saib إكسترا",
    "rateType": "variable",
    "rateTypeLabel": "غير متاح في المصدر",
    "rateDisplay": "غير متاح في المصدر (لا توجد صفحة تفاصيل للحساب)",
    "duration": "مفتوح (مرن)",
    "payout": "غير متاح في المصدر",
    "minAmount": "غير متاح في المصدر",
    "periodicFees": "غير متاح في المصدر",
    "sourceLabel": "صفحة الحسابات الرسمية — saib",
    "sourceType": "نشرة رسمية",
    "sourceUrl": "https://www.saib.com.eg/ar/personal/everyday-banking/accounts/",
    "reviewedDate": D,
    "notes": [
        "البنك يذكر الحساب في قائمة الحسابات الجارية على صفحة الحسابات الرسمية دون صفحة تفاصيل",
        "لم تُنشر حدود أو عائد أو حد أدنى للحساب على الموقع الرسمي وقت المراجعة",
    ],
})

egp.append({
    "id": "saib-diamond-td",
    "bankId": "SAIB",
    "category": "deposits",
    "name": "الوديعة الماسية بالجنيه المصري",
    "rateType": "fixed",
    "rateTypeLabel": "ثابت",
    "rateDisplay": "غير متاح في المصدر (الصفحة لا تنشر سعر العائد)",
    "duration": "3 سنوات",
    "payout": "شهري أو ربع سنوي (حسب اختيار العميل)",
    "minAmount": "500 جم",
    "periodicFees": "غير متاح في المصدر",
    "sourceLabel": "صفحة الودائع لأجل الرسمية — saib",
    "sourceType": "صفحة منتج رسمية",
    "sourceUrl": "https://www.saib.com.eg/ar/personal/everyday-banking/deposits/time-deposits/",
    "reviewedDate": D,
    "notes": [
        "وديعة طويلة الأجل لمدة 3 سنوات ذات عائد ثابت",
        "العائد سنوي ويُصرف شهرياً أو ربع سنوياً حسب اختيار العميل وقت ربط الوديعة",
        "متاحة للأفراد والأشخاص الاعتبارية",
        "إمكانية الاقتراض بضمان الوديعة بنفس عملة الوديعة",
        "الصفحة الرسمية لا تنشر سعر العائد ولا شرائح لهذه الوديعة",
    ],
})

upsert("preview/egp_extra.json", egp)

usd = []

usd.append({
    "id": "usd-saib-aalan-prepaid",
    "bankId": "SAIB",
    "category": "deposits",
    "currency": "USD",
    "name": "ودائع حالًا المدفوعة مقدمًا الدولارية",
    "rateType": "fixed",
    "rateTypeLabel": "ثابت (مدفوع مقدماً)",
    "rateDisplay": "غير متاح في المصدر (الصفحة لا تنشر سعر العائد)",
    "duration": "1 أو 3 أو 6 أو 12 شهر",
    "payout": "عائد مدفوع مقدماً عند ربط الوديعة",
    "minAmount": "10,000 دولار أمريكي",
    "periodicFees": "غير متاح في المصدر",
    "sourceLabel": "صفحة الودائع لأجل الرسمية — saib",
    "sourceType": "صفحة منتج رسمية",
    "sourceUrl": "https://www.saib.com.eg/ar/personal/everyday-banking/deposits/time-deposits/",
    "reviewedDate": D,
    "notes": [
        "العائد يُضاف مقدماً عند ربط الوديعة",
        "في حالة الاسترداد قبل موعد الاستحقاق لا يستحق عائد",
        "متاحة للأفراد الطبيعيين والأشخاص الاعتبارية",
        "إمكانية الاقتراض بضمان الوديعة بنفس عملة الوديعة",
        "الصفحة الرسمية لا تنشر أسعار العائد للمدد الأربع",
    ],
})

usd.append({
    "id": "usd-saib-konooz",
    "bankId": "SAIB",
    "category": "deposits",
    "currency": "USD",
    "name": "ودائع كنوز الدولارية",
    "rateType": "fixed",
    "rateTypeLabel": "ثابت",
    "rateDisplay": "غير متاح في المصدر (الصفحة لا تنشر سعر العائد)",
    "duration": "1 أو 3 أو 6 أو 12 شهر",
    "payout": "غير متاح في المصدر",
    "minAmount": "10,000 دولار أمريكي",
    "periodicFees": "غير متاح في المصدر",
    "sourceLabel": "صفحة الودائع لأجل الرسمية — saib",
    "sourceType": "صفحة منتج رسمية",
    "sourceUrl": "https://www.saib.com.eg/ar/personal/everyday-banking/deposits/time-deposits/",
    "reviewedDate": D,
    "notes": [
        "متاحة لأصحاب الحسابات الجديدة فقط (حسب الصفحة الرسمية)",
        "لا يستحق عائد عند كسر الوديعة",
        "إمكانية الاقتراض بضمان الوديعة بنفس عملة الوديعة",
        "الصفحة الرسمية لا تنشر أسعار العائد للمدد الأربع",
    ],
})

upsert("preview/usd.json", usd)

fx = []
BAL = {
    "EUR": ("يورو", "100 يورو ومضاعفاتها", 0.75, 0.85),
    "GBP": ("جنيه إسترليني", "100 جنيه إسترليني ومضاعفاتها", 0.75, 0.85),
    "AUD": ("دولار أسترالي", "100 دولار أسترالي ومضاعفاتها", 1.35, 1.45),
}
for cur, (ar_cur, min_s, r3, r5) in BAL.items():
    for years, rate, cat, red in (
        (3, r3, "beladythreeyears", "لا يجوز استرداد الشهادة قبل مضي 6 شهور من يوم العمل التالي للشراء"),
        (5, r5, "beladyfiveyears", "لا يجوز استرداد الشهادة قبل مضي عام من يوم العمل التالي للشراء"),
    ):
        fx.append({
            "id": "%s-nbe-baladi-%dy" % (cur.lower(), years),
            "bankId": "NBE",
            "category": "certificates",
            "currency": cur,
            "name": "شهادة بلادي %d سنوات — %s" % (years, ar_cur),
            "rateType": "fixed",
            "rateTypeLabel": "ثابت",
            "headlineRate": rate,
            "rateDisplay": "%.2f%% سنوياً (يُصرف نصف سنوي)" % rate,
            "duration": "%d سنوات" % years,
            "payout": "نصف سنوي",
            "minAmount": min_s,
            "periodicFees": "غير متاح في المصدر",
            "sourceLabel": "صفحة شهادات بلادي — البنك الأهلي المصري",
            "sourceType": "صفحة منتج رسمية",
            "sourceUrl": "https://www.nbe.com.eg/NBE/E/#/AR/ProductCategory?inParams=%7B%22CategoryID%22%3A%22" + cat + "%22%7D",
            "reviewedDate": D,
            "notes": [
                "الحد الأدنى 100 %s ومضاعفاتها، والعائد يُصرف نصف سنوي" % ar_cur,
                "تصدر للمصريين المقيمين بالخارج بأسمائهم ولأبنائهم القصر",
                red,
            ],
        })
upsert("preview/fx.json", fx)
print("done")
