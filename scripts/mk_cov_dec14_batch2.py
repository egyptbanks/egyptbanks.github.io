# -*- coding: utf-8 -*-
"""14 Dec 2026 — inventory batches 1-3 (verified part). Official name + every row, same rule as before.
Sources read live 14 Dec 2026:
  QNB accounts   https://www.qnb.com.eg/sites/qnb/qnbegypt/page/ar/araccountsanddeposits.html
  QNB CDs table  https://www.qnb.com.eg/sites/qnb/qnbegypt/page/ar/arqnbegyptcds.html
  ARAB accounts  https://arabbank.com.eg/mainmenu/home/personal-banking/accounts
  ABK accounts   https://www.abkegypt.com/ar/Personal/Products/Accounts-and-Deposits/Current-Accounts
  CIB accounts   https://www.cibeg.com/ar/personal/accounts-and-deposits/saving-accounts
  ABE diamond    https://www.abe.com.eg/companies-saving-certificate.html
  ADIB accounts  https://adib.eg/arabic/personal-banking/accounts
  AWB USD CD     https://www.attijariwafabank.com.eg/ar/services/Retail/deposits/usd-3-years-golden-cd
Where the bank prints no rate the card says «غير متاح في المصدر» - nothing is estimated.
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


QNB_SRC = "https://www.qnb.com.eg/sites/qnb/qnbegypt/page/ar/arqnbegyptcds.html"
QNB_ACC = "https://www.qnb.com.eg/sites/qnb/qnbegypt/page/ar/araccountsanddeposits.html"

egp = []

egp.append({
    "id": "qnb-current-account", "bankId": "QNB", "category": "accounts",
    "name": "الحساب الجاري",
    "rateType": "variable", "rateTypeLabel": NA,
    "rateDisplay": "غير متاح (الحساب الجاري لا يُصرف عليه عائد)",
    "duration": "مفتوح (مرن)", "payout": NA, "minAmount": NA, "periodicFees": NA,
    "sourceLabel": "صفحة الحسابات والأوعية الادخارية الرسمية — QNB",
    "sourceType": "نشرة رسمية", "sourceUrl": QNB_ACC, "reviewedDate": D,
    "notes": ["البنك يذكر الحساب في قائمة الحسابات الرسمية دون أرقام أو حد أدنى منشور",
              "الحساب الجاري العادي منفصل عن «الحساب الجاري ذو عائد» الموجود على الموقع"],
})

QNB_CERTS = [
    ("qnb-first-cert", 'شهادة "فرست"', "500,000", 16.0,
     [("صرف شهري", "16.00% سنوياً"), ("صرف ربع سنوي", "16.05% سنوياً"), ("صرف سنوي", "16.15% سنوياً")],
     "شهري أو ربع سنوي أو سنوي"),
    ("qnb-exclusive-cert", 'شهادة "Exclusive"', "1,000,000", 16.1, [("صرف شهري", "16.10% سنوياً")], "شهري"),
    ("qnb-ultra-cert", 'شهادة "ULTRA"', "10,000,000", 16.5, [("صرف شهري", "16.50% سنوياً")], "شهري"),
    ("qnb-private-cert", 'شهادة "Private"', "15,000,000", 17.0, [("صرف شهري", "17.00% سنوياً")], "شهري"),
]
for fid, name, minv, head, tiers, payout in QNB_CERTS:
    rates = " — ".join("%s %s" % (t[0].replace("صرف ", ""), t[1].split("%")[0] + "%") for t in tiers)
    egp.append({
        "id": fid, "bankId": "QNB", "category": "certificates", "name": name,
        "rateType": "fixed", "rateTypeLabel": "ثابت",
        "headlineRate": head,
        "rateDisplay": rates,
        "duration": "3 سنوات", "payout": payout,
        "minAmount": "%s جم ومضاعفات 1,000 جم" % minv,
        "periodicFees": NA,
        "redemption": "الاسترداد بعد مرور أول 6 شهور من تاريخ الإصدار وفق جدول الاسترداد المعلن",
        "sourceLabel": "صفحة شهادات الادخار الرسمية — QNB",
        "sourceType": "نشرة رسمية", "sourceUrl": QNB_SRC, "reviewedDate": D,
        "notes": ["العائد ثابت طوال مدة الشهادة ويحتسب من اليوم التالي لتاريخ الإصدار",
                  "لا يوجد حد أقصى لقيمة الشهادة أو لعدد الشهادات",
                  "إمكانية الحصول على تسهيلات ائتمانية بضمان الشهادة"],
        "tiers": [{"label": l, "rate": r} for l, r in tiers],
    })

egp.append({
    "id": "arab-current-account", "bankId": "ARAB", "category": "accounts",
    "name": "الحساب الجاري",
    "rateType": "variable", "rateTypeLabel": NA,
    "rateDisplay": "غير متاح (الحساب الجاري لا يُصرف عليه عائد)",
    "duration": "مفتوح (مرن)", "payout": NA,
    "minAmount": "10,000 جم أو ما يعادلها بالعملات الأجنبية",
    "periodicFees": NA,
    "sourceLabel": "صفحة الحسابات والودائع الرسمية — البنك العربي",
    "sourceType": "نشرة رسمية",
    "sourceUrl": "https://arabbank.com.eg/mainmenu/home/personal-banking/accounts",
    "reviewedDate": D,
    "notes": ["عدد غير محدود من الإيداعات والسحوبات",
              "إصدار دفتر شيكات وبطاقة Visa Electron",
              "اشتراك هلا عربي"],
})

egp.append({
    "id": "abk-current-account", "bankId": "ABK", "category": "accounts",
    "name": "حساب جاري عادي",
    "rateType": "variable", "rateTypeLabel": NA,
    "rateDisplay": "غير متاح في المصدر (لا توجد أرقام منشورة للحساب)",
    "duration": "مفتوح (مرن)", "payout": NA, "minAmount": NA, "periodicFees": NA,
    "sourceLabel": "صفحة الحسابات الجارية الرسمية — ABK",
    "sourceType": "نشرة رسمية",
    "sourceUrl": "https://www.abkegypt.com/ar/Personal/Products/Accounts-and-Deposits/Current-Accounts",
    "reviewedDate": D,
    "notes": ["البنك يعرض الاسم في قائمة الحسابات الجارية دون نسبة أو حد أدنى منشور",
              "الحساب العادي منفصل عن «حساب جارى ذو عائد» الموجود على الموقع"],
})

egp.append({
    "id": "abe-diamond-cert", "bankId": "ABE", "category": "certificates",
    "name": "شهادات الإدخار (الماسية)",
    "rateType": "fixed", "rateTypeLabel": "ثابت",
    "rateDisplay": "غير متاح في المصدر (الصفحة لا تنشر سعر العائد)",
    "duration": "3 سنوات",
    "payout": "كل 3 شهور يُحسب من تاريخ يوم شراء الشهادة",
    "minAmount": "فئات 50,000 و500,000 و1,000,000 جم",
    "periodicFees": NA,
    "redemption": "الاسترداد بعد مضي 6 أشهر من تاريخ الإصدار طبقاً للقيم الاستردادية المحددة بالبنك",
    "sourceLabel": "صفحة شهادات الإدخار الرسمية — البنك الزراعي المصري",
    "sourceType": "صفحة منتج رسمية",
    "sourceUrl": "https://www.abe.com.eg/companies-saving-certificate.html",
    "reviewedDate": D,
    "notes": ["سعر العائد ثابت طوال مدة الشهادة (حسب الصفحة)",
              "الإقتراض بضمان الشهادة في حدود 85% من القيمة الاسمية",
              "الشخصيات الاعتبارية فقط",
              "الشهادة اسمية ولا تصدر بأسماء مشتركة ولا يجوز التنازل عنها",
              "قيمة الشهادة وعائدها معفاة من الضرائب على الدخل"],
})

egp.append({
    "id": "adib-charity-accounts", "bankId": "ADIB", "category": "accounts",
    "name": "الحسابات الخيرية",
    "rateType": "variable", "rateTypeLabel": NA,
    "rateDisplay": "غير متاح في المصدر (الصفحة لا تنشر نسبة)",
    "duration": "مفتوح (مرن)", "payout": NA, "minAmount": NA, "periodicFees": NA,
    "sourceLabel": "صفحة الحسابات الرسمية — مصرف أبوظبي الإسلامي مصر",
    "sourceType": "نشرة رسمية",
    "sourceUrl": "https://adib.eg/arabic/personal-banking/accounts",
    "reviewedDate": D,
    "notes": ["البنك يذكر «الحسابات الخيرية» ضمن أنواع الحسابات على صفحته الرسمية دون أرقام"],
})

upsert("preview/egp_extra.json", egp)

usd = [{
    "id": "usd-cib-bedaya-current", "bankId": "CIB", "category": "accounts",
    "currency": "USD",
    "name": "حساب جاري Bedaya",
    "rateType": "variable", "rateTypeLabel": NA,
    "rateDisplay": "غير متاح في المصدر (الصفحة لا تنشر نسبة)",
    "duration": "مفتوح (مرن)", "payout": NA, "minAmount": NA, "periodicFees": NA,
    "sourceLabel": "صفحة الحسابات والودائع الرسمية — CIB",
    "sourceType": "نشرة رسمية",
    "sourceUrl": "https://www.cibeg.com/ar/personal/accounts-and-deposits/saving-accounts",
    "reviewedDate": D,
    "notes": ["البنك يعرض الحساب في قائمة الحسابات: «افتح حساب جاري Bedaya بالدولار الأمريكي بالبطاقة الشخصية فقط»",
              "منفصل عن «حساب التوفير Bedaya» الموجود على الموقع"],
}]
upsert("preview/usd.json", usd)

# AWB: same product, official name from the bank's page + the financing line the page prints.
obj = json.load(io.open("preview/usd.json", encoding="utf-8"))
for p in obj["products"]:
    if p["id"] == "usd-awb-golden-3y":
        p["name"] = "شهادة الادخار الثلاثية بالدولار الأمريكي"
        p["reviewedDate"] = D
        note = "تمويل بضمان الشهادة حتى 95% من قيمتها (حسب الصفحة الرسمية)"
        if note not in p["notes"]:
            p["notes"].append(note)
        print("awb renamed:", p["name"])
json.dump(obj, io.open("preview/usd.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("done")
