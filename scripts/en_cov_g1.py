# -*- coding: utf-8 -*-
"""EN strings for coverage sweep group 1 (EGPOST, AREB, FAISAL, AIB)."""
import json, io, re
M = lambda t: re.sub(r'\d[\d,\.]*', '#', t)
PAIRS = [
("14.50% شهرياً — 14.75% ربع سنوياً", "14.50% monthly — 14.75% quarterly"),
("العائد يُعدَّل في يوم العمل التالي لتعديل سعر الكوريدور من البنك المركزي", "The rate is adjusted on the working day after the Central Bank adjusts the corridor rate"),
("الصفحة الرسمية اليوم (5 ديسمبر 2026) تنشر 14.50% شهرياً و14.75% ربع سنوياً، وكان عندنا 17.50% و18.00%", "The official page today (5 December 2026) publishes 14.50% monthly and 14.75% quarterly; our previous figures were 17.50% and 18.00%"),
("الموقع الرسمي للبريد المصري — صفحة الحسابات الجارية", "Egypt Post official site — current accounts page"),
("حساب جاري فضي", "Silver Current Account"),
("غير متاح (الصفحة الرسمية لا تنشر معدل العائد لهذا الحساب)", "Not available (the official page does not publish a rate for this account)"),
("عائد يومي يُضاف على رصيد الإغلاق اليومي (الصفحة لا تنشر النسبة)", "A daily return added on the closing balance (the page does not publish the rate)"),
("حساب جاري ذهبي", "Gold Current Account"),
("الحد الأدنى لفتح الحساب 10,000 جم", "The minimum to open the account is 10,000 EGP"),
("حساب العائد التصاعدي (502002)", "Ascending-Return Account (502002)"),
("الموقع الرسمي للبنك العقاري المصري العربي — صفحة حسابات العائد", "Egyptian Arab Land Bank official site — return-bearing accounts page"),
("شرائح الصفحة الرسمية: 3 آلاف–100 ألف 4.75%، 100–250 ألف 5.75%، 250–400 ألف 6.00%، أكثر من 400 ألف 6.50%", "Official page bands: 3 thousand-100 thousand 4.75%, 100-250 thousand 5.75%, 250-400 thousand 6.00%, above 400 thousand 6.50%"),
("الأسعار منشورة في صفحة البنك سارية من 1 ديسمبر 2026", "Rates as published on the bank's page, effective 1 December 2026"),
("من 3 آلاف جم حتى 100 ألف جم", "From 3 thousand EGP to 100 thousand EGP"),
("أكثر من 100 ألف حتى 250 ألف جم", "Above 100 thousand up to 250 thousand EGP"),
("أكثر من 250 ألف حتى 400 ألف جم", "Above 250 thousand up to 400 thousand EGP"),
("أكثر من 400 ألف جم", "Above 400 thousand EGP"),
("حساب جاري بعائد (502000)", "Return-Bearing Current Account (502000)"),
("يُحتسب العائد شهرياً على شريحة الرصيد", "The return is calculated monthly on the balance band"),
("شرائح الصفحة الرسمية: 100 ألف–مليون 2.25%، 1–3 مليون 3.25%، 3–5 مليون 4.25%، أكثر من 5 مليون 5.25%", "Official page bands: 100 thousand-1 million 2.25%, 1-3 million 3.25%, 3-5 million 4.25%, above 5 million 5.25%"),
("من 100 ألف حتى مليون جم", "From 100 thousand up to 1 million EGP"),
("أكثر من مليون حتى 3 مليون جم", "Above 1 million up to 3 million EGP"),
("أكثر من 3 مليون حتى 5 مليون جم", "Above 3 million up to 5 million EGP"),
("أكثر من 5 مليون جم", "Above 5 million EGP"),
("حساب التوفير المميز", "Premium Savings Account"),
("الصفحة تعرض الحساب دون جدول عائد", "The page lists the account without a rate table"),
("حساب التوفير الإلكتروني", "Electronic Savings Account"),
("من 4.50% حتى 5.00% حسب المدة ودورية الصرف (كما هي منشورة)", "From 4.50% to 5.00% by term and payout frequency (as published)"),
("الجدول الرسمي: شهر واحد 4.50% شهري و5.25% سنوي، 3 أشهر 4.75% ربع سنوي، 6 أشهر 5.00% نصف سنوي", "Official table: one month 4.50% monthly and 5.25% annually, 3 months 4.75% quarterly, 6 months 5.00% semi-annually"),
("شهر واحد", "One month"),
("5.00% نصف سنوي", "5.00% semi-annually"),
("حساب باب رزق أفراد", "Bab Rezq Individuals Account"),
("الموقع الرسمي لبنك فيصل الإسلامي — صفحة الحسابات الجارية والاستثمارية", "Faisal Islamic Bank official site — current and investment accounts page"),
("صفحة معدلات العائد الرسمية تنشر الشهادات وحساب الاستثمار الحر فقط، دون عائد لهذا الحساب", "The official rates page publishes the certificates and the free-investment account only, with no rate for this account"),
("حساب شباب فيصل", "Faisal Youth Account"),
("حساب جاري بالاطلاع", "Current Account (on statement)"),
("حساب التوفير الشهري للشباب", "Youth Monthly Savings Account"),
("متغير (أعلى من الحساب الشهري)", "Variable (above the monthly account)"),
("13.00% سنوياً (معدل التوفير الشهري 12% + 1% كما تنص الصفحة الرسمية)", "13.00% annually (the 12% monthly savings rate plus 1%, as the official page states)"),
("الموقع الرسمي للمصرف العربي الدولي — صفحة الحسابات", "Arab International Bank official site — accounts page"),
("الصفحة الرسمية تنص أن العائد أعلى بنسبة 1% من عائد حساب التوفير الشهري العادي (12%)", "The official page states the return is 1% above the regular monthly savings account rate (12%)"),
("ودائع لأجل بالجنيه والعملات", "Time Deposits in EGP and Foreign Currency"),
("غير متاح (الصفحة الرسمية تنشر المدد دون معدلات)", "Not available (the official page publishes the terms without rates)"),
("من أسبوع و1 و2 و3 و6 و9 أشهر وسنة", "From one week and 1, 2, 3, 6, 9 months and one year"),
("عند الاستحقاق أو شهري حسب الاتفاق", "At maturity or monthly by agreement"),
("الموقع الرسمي للمصرف العربي الدولي — صفحة الودائع", "Arab International Bank official site — deposits page"),
("الصفحة تنشر المدد والعملات (جنيه، دولار، يورو، إسترليني) دون جدول معدلات", "The page publishes the terms and currencies (EGP, USD, EUR, GBP) without a rate table"),
("حساب توفير بالدولار الأمريكي", "US Dollar Savings Account"),
("2.60% سنوياً (يُضاف شهرياً)", "2.60% annually (added monthly)"),
("العائد منشور في صفحة الحسابات الرسمية ساري من 1 ديسمبر 2026", "The return is published on the official accounts page, effective 1 December 2026"),
("شهادة الكنز الدولارية ذات عائد متغير", "USD Al-Kanz Variable-Return Certificate"),
("غير متاح (الصفحة الرسمية تعرض الشهادة دون جدول عائد)", "Not available (the official page lists the certificate without a rate table)"),
("الموقع الرسمي للبنك العقاري المصري العربي — صفحة الشهادات ذات العائد المتغير", "Egyptian Arab Land Bank official site — variable-return certificates page"),
("الصفحة تعرض عنوان الشهادة وجدولًا بلا نسب", "The page lists the certificate title with an empty rate table"),
]
d = json.load(io.open("scripts/en_data_map.json", encoding="utf-8"))
n = 0
for a, b in PAIRS:
    for k, v in ((a, b), (M(a), M(b))):
        if k not in d:
            d[k] = v; n += 1
io.open("scripts/en_data_map.json", "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("added", n, len(d))
