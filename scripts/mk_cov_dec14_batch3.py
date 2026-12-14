# -*- coding: utf-8 -*-
"""14 Dec 2026 — inventory batches 2-3, remainder (verified). Sources read live 14 Dec 2026:
  UB Laky package   https://www.theubeg.com/ar/retail-banking/packages/laky-package
  UB Islamic tariff https://www.theubeg.com/media/l4whs02i/...-2026.pdf  (الوديعة الأسبوعية %13.50)
  UB traditional    https://www.theubeg.com/media/e0pd4zhc/...-فبراير-2026.pdf (name «شهادة الادخار لمدة ثلاث سنوات» = what we already publish)
  ADIB rates        https://www.adib.eg/media/185044/Liabilities%20Products%20Rates-Ar.pdf (1 November 2026)
  ADCB current      https://www.adcb.com.eg/ar/personal/accounts/current-accounts/current-accounts/
  ADCB inclusion    https://www.adcb.com.eg/ar/personal/الشمول-المالي/
"""
import json
import io

D = "14 ديسمبر 2026"
NA = "غير متاح في المصدر"


def upsert(path, rows):
    obj = json.load(io.open(path, encoding="utf-8"))
    ids = {r["id"] for r in rows}
    obj["products"] = [p for p in obj["products"] if p.get("id") not in ids] + rows
    json.dump(obj, io.open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(path, "+", len(rows))


UB_T = "https://www.theubeg.com/media/e0pd4zhc/%D8%A7%D8%B3%D8%B9%D8%A7%D8%B1-%D8%A7%D9%84%D8%A7%D9%88%D8%B9%D9%8A%D8%A9-%D8%A7%D9%84%D8%A7%D8%AF%D8%AE%D8%A7%D8%B1%D9%8A%D8%A9-%D8%A7%D9%84%D8%AA%D9%82%D9%84%D9%8A%D8%AF%D9%8A%D8%A9-%D9%81%D8%A8%D8%B1%D8%A7%D9%8A%D8%B1-2026.pdf"
UB_I = "https://www.theubeg.com/media/l4whs02i/%D8%A7%D8%B3%D8%B9%D8%A7%D8%B1-%D8%A7%D9%84%D8%A7%D9%88%D8%B9%D9%8A%D8%A9-%D8%A7%D9%84%D8%A7%D8%AF%D8%AE%D8%A7%D8%B1%D9%8A%D8%A9-%D8%A7%D9%84%D8%A7%D8%B3%D9%84%D8%A7%D9%85%D9%8A%D8%A9-2026.pdf"
ADIB_R = "https://www.adib.eg/media/185044/Liabilities%20Products%20Rates-Ar.pdf"

egp = []

egp.append({
    "id": "ub-laky-package", "bankId": "UB", "category": "accounts",
    "name": "باقة لكِ",
    "rateType": "variable", "rateTypeLabel": "أعلى من المعلن بـ0.25%",
    "rateDisplay": "عائد أعلى بـ0.25% من العائد المعلن لحسابات التوفير (لا يُنشر رقم مستقل للباقة)",
    "duration": "مفتوح (مرن)", "payout": NA, "minAmount": NA, "periodicFees": NA,
    "sourceLabel": "صفحة باقة لكِ الرسمية — المصرف المتحد",
    "sourceType": "صفحة منتج رسمية",
    "sourceUrl": "https://www.theubeg.com/ar/retail-banking/packages/laky-package",
    "reviewedDate": D,
    "notes": ["باقة للسيدات تشمل حساب توفير بدون مصاريف فتح بالجنيه المصري (تقليدي أو متوافق مع الشريعة)",
              "عائد أعلى بـ0.25% عن العائد المعلن لحسابات التوفير",
              "تمويل سيارات بعائد أقل بـ1% وخصم 0.25% على المصاريف الإدارية للتمويلات الشخصية",
              "شهادة مليونير مجاناً بقيمة 100 جم مع أول بطاقة ائتمانية بحد ائتماني 10 آلاف جم على الأقل"],
})

egp.append({
    "id": "isl-ub-weekly-deposit", "bankId": "UB", "category": "deposits",
    "name": "الوديعة الأسبوعية الإسلامية",
    "rateType": "fixed", "rateTypeLabel": "ثابت (تحت الحساب)",
    "headlineRate": 13.5,
    "rateDisplay": "13.50% سنوياً (تحت الحساب حتى التسويات)",
    "duration": "أسبوع",
    "payout": "تحت الحساب حتى التسويات",
    "minAmount": NA, "periodicFees": NA,
    "sourceLabel": "أسعار العوائد المطبقة على الأوعية الادخارية الإسلامية — المصرف المتحد (2026)",
    "sourceType": "نشرة رسمية", "sourceUrl": UB_I, "reviewedDate": D,
    "notes": ["العائد متوقع ويُصرف تحت الحساب لحين إجراء التسويات، متوافق مع أحكام الشريعة",
              "من جدول الودائع الأجلة في نشرة 2026 (النسخة الأقدم من النشرة كانت تذكر 11%)"],
})

ADIB_ROWS = [
    ("adib-savings-sah", "حساب التوفير ذو العائد النصف سنوي (SAH)", "نصف سنوي", 0.25, "5,000 جم"),
    ("adib-savings-say", "حساب التوفير ذو العائد السنوي (SAY)", "سنوي", 0.25, "5,000 جم"),
    ("adib-savings-saq", "حساب التوفير ذو عائد ربع سنوي (SAQ)", "ربع سنوي", 0.25, "5,000 جم"),
    ("adib-savings-wsa", "حساب التوفير الأسبوعي ذو العائد المميز (WSA)", "أسبوعي", 4.0, "10,000,000 جم"),
]
for fid, name, payout, rate, minv in ADIB_ROWS:
    egp.append({
        "id": fid, "bankId": "ADIB", "category": "accounts", "name": name,
        "rateType": "variable", "rateTypeLabel": "متوقع (تحت الحساب حتى التسوية)",
        "headlineRate": rate,
        "rateDisplay": "%.2f%% سنوياً (متوقع)" % rate,
        "duration": "مفتوح (مرن)", "payout": payout,
        "minAmount": minv, "periodicFees": NA,
        "sourceLabel": "جدول أسعار المطلوبات الرسمي — مصرف أبوظبي الإسلامي مصر (1 نوفمبر 2026)",
        "sourceType": "نشرة رسمية", "sourceUrl": ADIB_R, "reviewedDate": D,
        "notes": ["النسب متوقعة وتخضع للتسوية في تاريخ حساب الأرباح (حسب نص الجدول)",
                  "الحد الأدنى لفتح الحساب كما في الجدول"],
    })

egp.append({
    "id": "adcb-current-account", "bankId": "ADCB", "category": "accounts",
    "name": "الحساب الجارى",
    "rateType": "variable", "rateTypeLabel": NA,
    "rateDisplay": "لا يوجد عائد مطبق على هذا الحساب (حسب الصفحة الرسمية)",
    "duration": "مفتوح (مرن)", "payout": NA,
    "minAmount": "10,000 جم أو 1,000 دولار/يورو للأفراد، و10,000 جم أو 2,500 دولار/يورو للشركات",
    "periodicFees": NA,
    "sourceLabel": "صفحة الحساب الجاري الرسمية — ADCB مصر",
    "sourceType": "صفحة منتج رسمية",
    "sourceUrl": "https://www.adcb.com.eg/ar/personal/accounts/current-accounts/current-accounts/",
    "reviewedDate": D,
    "notes": ["متاح بالجنيه المصري أو الدولار الأمريكي أو اليورو",
              "متاح للأفراد والشركات",
              "إمكانية إصدار بطاقة الخصم المباشر و/أو دفتر الشيكات"],
})

egp.append({
    "id": "adcb-financial-inclusion", "bankId": "ADCB", "category": "accounts",
    "name": "حساب الشمول المالي",
    "rateType": "variable", "rateTypeLabel": NA,
    "rateDisplay": "غير متاح في المصدر (الصفحة لا تنشر نسبة)",
    "duration": "مفتوح (مرن)", "payout": NA, "minAmount": NA, "periodicFees": NA,
    "sourceLabel": "صفحة الشمول المالي الرسمية — ADCB مصر",
    "sourceType": "نشرة رسمية",
    "sourceUrl": "https://www.adcb.com.eg/ar/personal/%d8%a7%d9%84%d8%b4%d9%85%d9%88%d9%84-%d8%a7%d9%84%d9%85%d8%a7%d9%84%d9%8a/",
    "reviewedDate": D,
    "notes": ["البنك يذكر «حساب الشمول المالي» ضمن منتجات الشمول المالي على صفحته الرسمية دون أرقام"],
})

upsert("preview/egp_extra.json", egp)
print("done")
