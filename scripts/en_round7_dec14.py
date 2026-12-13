# -*- coding: utf-8 -*-
"""14 Dec 2026 — English pairs for the inventory-diff batch (NBE baladi 3y/5y, BDC waffar-business + aman,
SAIB dahab/extra/diamond/aalan/konooz). Adds exact keys plus digit-masked keys so the page builder finds them."""
import json
import io
import re

M = lambda t: re.sub(r'\d+(?:[.,]\d+)*', '#', t)

PAIRS = {
    "1 أو 3 أو 6 أو 12 شهر": "1, 3, 6 or 12 months",
    "13.00% سنوياً تُضاف بنهاية المدة (3 سنوات)": "13.00% annually, added at the end of the term (3 years)",
    "3.00% سنوياً من أول جنيه حتى 2,000,000 جم (يُصرف شهرياً)": "3.00% annually from the first pound up to 2,000,000 EGP (paid monthly)",
    "500 جم ومضاعفاتها، بحد أقصى 2,500 جم": "EGP 500 and multiples, up to a maximum of EGP 2,500",
    "إمكانية إصدار دفاتر شيكات والإيداع والسحب من الفروع وماكينات الصراف الآلي": "Cheque books can be issued; deposits and withdrawals at branches and ATMs",
    "إمكانية الاقتراض بضمان الوديعة بنفس عملة الوديعة": "Borrowing against the deposit in the same currency",
    "الاسترداد: القيمة الاسمية تُرد في أي وقت بطلب العميل، والعائد يُستحق في نهاية المدة": "Redemption: the nominal value is returned at any time on the customer's request; interest is due at maturity",
    "البنك يذكر الحساب في قائمة الحسابات الجارية على صفحة الحسابات الرسمية دون صفحة تفاصيل": "The bank lists the account among current accounts on its official accounts page, with no detail page",
    "الحد الأدنى 100 جنيه إسترليني ومضاعفاتها، والعائد يُصرف نصف سنوي": "Minimum 100 GBP and multiples; interest is paid semi-annually",
    "الحد الأدنى 100 دولار أسترالي ومضاعفاتها، والعائد يُصرف نصف سنوي": "Minimum 100 AUD and multiples; interest is paid semi-annually",
    "الحد الأدنى 100 يورو ومضاعفاتها، والعائد يُصرف نصف سنوي": "Minimum 100 EUR and multiples; interest is paid semi-annually",
    "الحد الأقصى لإجمالي رصيد الشركة 2,000,000 جم شامل الشهادات والودائع": "Maximum total company balance EGP 2,000,000, including certificates and deposits",
    "الشهادة اسمية ولا يجوز تداولها أو تظهيرها أو رهنها، والشراء للعميل بشخصه فقط دون توكيل أو هبة": "The certificate is nominal and may not be traded, endorsed or pledged; it is bought by the customer in person only, with no power of attorney or gift",
    "الصفحة الرسمية لا تنشر أسعار العائد للمدد الأربع": "The official page does not publish interest rates for the four tenors",
    "الصفحة الرسمية لا تنشر سعر العائد ولا شرائح لهذه الوديعة": "The official page publishes neither the interest rate nor tiers for this deposit",
    "الصفحة الرسمية لا تنشر شرائح عائد للحساب": "The official page publishes no interest tiers for the account",
    "العائد 3% يُحسب على رصيد الإغلاق اليومي ويُصرف شهرياً، من أول جنيه وحتى 2,000,000 جم": "Interest of 3% is calculated on the daily closing balance and paid monthly, from the first pound up to EGP 2,000,000",
    "العائد ثابت طوال المدة ويُصرف في نهاية المدة، ويجوز تغيير السعر للشهادات الجديدة بعد عام من الشراء وفق مستجدات السوق": "Interest is fixed for the whole term and paid at maturity; the rate may change for new certificates after one year from purchase, per market developments",
    "العائد سنوي ويُصرف شهرياً أو ربع سنوياً حسب اختيار العميل وقت ربط الوديعة": "Annual interest, paid monthly or quarterly at the customer's choice when the deposit is opened",
    "العائد يُضاف مقدماً عند ربط الوديعة": "Interest is added in advance when the deposit is opened",
    "الوديعة الماسية بالجنيه المصري": "Diamond Time Deposit in EGP",
    "بدون حد أدنى لفتح الحساب (من سن 21)": "No minimum to open the account (from age 21)",
    "تصدر للمصريين المقيمين بالخارج بأسمائهم ولأبنائهم القصر": "Issued to Egyptians living abroad in their own names and for their minor children",
    "تُخصم أقساط التأمين الشهرية من عائد الشهادة: 4 جم لكل 500 جم من قيمة الشهادة": "Monthly insurance premiums are deducted from the certificate's interest: EGP 4 per EGP 500 of certificate value",
    "ثابت (مدفوع مقدماً)": "Fixed (paid in advance)",
    "حد الخصم اليومي 120,000 جم والشهري 600,000 جم، وتجاوزه يوقف الحساب": "Daily debit limit EGP 120,000 and monthly EGP 600,000; exceeding them suspends the account",
    "حساب saib إكسترا": "saib Extra Account",
    "حساب الدهب": "El-Dahab Account",
    "حساب جارٍ للشركات الصغيرة ومتناهية الصغر والشركات الناشئة بأقل مستندات، ضمن منتجات الشمول المالي": "A current account for micro, small and startup companies with minimal documents, among the financial-inclusion products",
    "حساب وفر بيزنس": "Waffar Business Account",
    "شهادة أمان": "Aman Certificate",
    "شهادة ادخار وتأمين على الحياة معاً، تصدرها بنوك الأهلي ومصر والقاهرة والبنك الزراعي بمشاركة شركة مصر لتأمينات الحياة": "A savings certificate combined with life insurance, issued by NBE, Banque Misr, Banque du Caire and the Agricultural Bank with Misr Life Insurance",
    "شهادة بلادي 3 سنوات — جنيه إسترليني": "Baladi three-year certificate - GBP",
    "شهادة بلادي 3 سنوات — دولار أسترالي": "Baladi three-year certificate - AUD",
    "شهادة بلادي 3 سنوات — يورو": "Baladi three-year certificate - EUR",
    "شهادة بلادي 5 سنوات — جنيه إسترليني": "Baladi five-year certificate - GBP",
    "شهادة بلادي 5 سنوات — دولار أسترالي": "Baladi five-year certificate - AUD",
    "شهادة بلادي 5 سنوات — يورو": "Baladi five-year certificate - EUR",
    "شهري أو ربع سنوي (حسب اختيار العميل)": "Monthly or quarterly (at the customer's choice)",
    "صفحة الحسابات الرسمية — saib": "Official accounts page — saib",
    "صفحة الودائع لأجل الرسمية — saib": "Official time-deposits page — saib",
    "صفحة حساب وفر بيزنس الرسمية — بنك القاهرة": "Official Waffar Business Account page — Banque du Caire",
    "صفحة شهادات بلادي — البنك الأهلي المصري": "Baladi certificates page — National Bank of Egypt",
    "عائد مدفوع مقدماً عند ربط الوديعة": "Interest paid in advance when the deposit is opened",
    "عند الاستحقاق (نهاية المدة)": "At maturity (end of term)",
    "غير متاح (الصفحة الرسمية لا تعلن نسبة العائد)": "Not available (the official page does not announce a rate)",
    "غير متاح في المصدر (الصفحة لا تنشر سعر العائد)": "Not available in the source (the page does not publish the interest rate)",
    "غير متاح في المصدر (لا توجد صفحة تفاصيل للحساب)": "Not available in the source (no account detail page)",
    "في حالة الاسترداد قبل موعد الاستحقاق لا يستحق عائد": "No interest is due if the deposit is redeemed before maturity",
    "لا يجوز استرداد الشهادة قبل مضي 6 شهور من يوم العمل التالي للشراء": "The certificate may not be redeemed before 6 months from the next working day after purchase",
    "لا يجوز استرداد الشهادة قبل مضي عام من يوم العمل التالي للشراء": "The certificate may not be redeemed before one year from the next working day after purchase",
    "لا يستحق عائد عند كسر الوديعة": "No interest is due if the deposit is broken",
    "للشركات المصرية فقط، عميل جديد أو قائم": "Egyptian companies only, new or existing customer",
    "لم تُنشر حدود أو عائد أو حد أدنى للحساب على الموقع الرسمي وقت المراجعة": "No limits, rate or minimum were published for the account on the official site at review time",
    "متاح للعملاء الأفراد فقط، وبالعملة المحلية فقط": "Available to individual customers only, and in local currency only",
    "متاحة لأصحاب الحسابات الجديدة فقط (حسب الصفحة الرسمية)": "Available to new-account holders only (per the official page)",
    "متاحة للأفراد الطبيعيين والأشخاص الاعتبارية": "Available to natural persons and legal entities",
    "متاحة للأفراد والأشخاص الاعتبارية": "Available to individual and corporate customers",
    "متاحة للمصريين الأفراد من 18 حتى 59 سنة": "Available to Egyptian individuals aged 18 to 59",
    "ودائع حالًا المدفوعة مقدمًا الدولارية": "Aalan Prepaid USD Deposits",
    "ودائع كنوز الدولارية": "Konooz USD Deposits",
    "وديعة طويلة الأجل لمدة 3 سنوات ذات عائد ثابت": "A long-term 3-year deposit with a fixed interest rate",
}

m = json.load(io.open("scripts/en_data_map.json", encoding="utf-8"))
added = 0
for k, v in PAIRS.items():
    for kk, vv in ((k, v), (M(k), M(v))):
        if kk not in m:
            m[kk] = vv
            added += 1
json.dump(m, io.open("scripts/en_data_map.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("en_data_map: +%d keys (now %d)" % (added, len(m)))
