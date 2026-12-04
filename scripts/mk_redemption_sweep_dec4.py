# -*- coding: utf-8 -*-
# All-banks early-redemption sweep: adds officially published redemption terms
# to products currently showing "غير متاح". Sources: each product's own official
# page, fetched 4 Dec 2026. Preview only until the user says "انشر".
import json, io, re

T = {
"ABC": "لا يجوز استرداد الشهادة إلا بعد مرور 6 أشهر من تاريخ الشراء؛ ولا تنشر الصفحة جدول غرامات.",
"ABE": "يمكن استرداد الشهادة في أي وقت بعد مرور 6 أشهر من تاريخ الإصدار، طبقاً للقيم الاستردادية التي يحددها البنك.",
"ABK": "الصفحة لا تنشر جدول استرداد؛ وتحيل إلى رابط منفصل لتفاصيل احتساب الفائدة والكسر.",
"AIB": "يمكن استرداد الشهادة بالجنيه المصري في أي وقت بعد 6 أشهر من تاريخ الشراء.",
"ARAB": "يمكن استرداد الوثائق بالجنيه المصري بعد 6 أشهر، وبالدولار الأمريكي بعد شهر من تاريخ الإصدار، وفقاً لجدول الاسترداد المعلن.",
"EAL_EGP": "يمكن كسر الشهادة بعد مرور 6 أشهر من تاريخ الشراء.",
"EAL_USD": "يمكن كسر الشهادة بعد مرور 12 شهراً من تاريخ الشراء.",
"AWB_FLEXI": "لا توجد غرامة على استرداد الوديعة قبل الاستحقاق.",
"AWB_GOLDEN": "لا يمكن كسر الشهادة خلال أول 6 أشهر من إنشائها.",
"AWB_GOLDEN_VAR": "لا يمكن كسر الشهادة خلال أول 6 أشهر؛ وبعدها تُخصم غرامة كسر منشورة في جدول الصفحة من العوائد المحصلة.",
"AWB_MAXI": "رسوم الاسترداد المبكر: 3% من المبلغ المسحوب عن أي سحب قبل الاستحقاق.",
"AWB_VARPLUS": "لا يمكن كسر الشهادة خلال أول 6 أشهر؛ وبعدها تُطبق غرامة كسر منشورة في الصفحة.",
"AWB_USD": "رسوم الاسترداد المبكر: 2% في السنة الأولى، و1.5% في السنة الثانية، و1% في السنة الثالثة.",
"BARAKA": "الاسترداد قبل مرور شهر من ربط الوديعة: يُخصم 100% من العائد. بعد مرور شهر: يُخصم 80% من العائد.",
"BDC_BOKRA": "يمكن الاسترداد بعد مرور 6 أشهر من فتح الحساب وفقاً لجداول الاسترداد المطبقة بالبنك.",
"BDC_CERT": "يمكن استرداد الشهادة كلياً أو جزئياً في أي وقت بعد مرور 6 أشهر من تاريخ إنشائها، طبقاً للقيم الاستردادية التي يحددها البنك.",
"BDC_TD_USD": "في حالة الاسترداد المبكر للوديعة بالعملة الأجنبية لا يُحتسب أي عائد.",
"BDC_TD": "يمكن إصدار أو استرداد الوديعة في أي وقت من فروع البنك.",
"BM": "يمكن استرداد قيمة الشهادة أو جزء منها بعد مرور 6 أشهر من تاريخ الإصدار وفقاً لقواعد الاسترداد الخاصة بالشهادة.",
"EGBANK_CERT": "لا يجوز استرداد الشهادة قبل مرور 6 أشهر من تاريخ ربطها؛ وتُطبق عمولات الاسترداد المنشورة في الصفحة بعد 6 أشهر.",
"EGBANK_USD_CD": "يمكن استرداد الشهادة فقط بعد مرور 6 أشهر أو أكثر من تاريخ الإصدار.",
"FAISAL7": "يجوز استرداد قيمة الشهادة وأرباحها بعد مرور عامين من تاريخ الإصدار وفقاً لجداول الاسترداد الخاصة بالوعاء.",
"HDB_CERT": "يمكن استرداد الشهادة بعد مرور 6 أشهر من تاريخ الشراء؛ ويُخصم من سعر العائد نسبة وفق جدول الاسترداد المنشور في الصفحة.",
"HDB_USD_TD": "يُحتسب العائد على الأشهر الفعلية قبل الاسترداد بسعر الفائدة المعلن للوديعة.",
"IDB_TD": "يمكن استرداد الوديعة قبل نهاية مدتها في أي وقت وفقاً لقواعد الاسترداد المطبقة بالبنك.",
"NBK_CERT": "يمكن استرداد الشهادة كلياً أو جزئياً بعد 6 أشهر من تاريخ الإصدار.",
"NBK_TD_ISL": "يمكن كسر الوديعة بعد شهر واحد دون فقدان كامل الأرباح.",
"NBK_PREPAID": "في حالة الاسترداد قبل تاريخ الاستحقاق يُخصم كامل العائد الذي أُضيف إلى حساب العميل يوم فتح الوديعة.",
"NXT_CD_ISL": "يمكن استرداد الشهادة كلياً بعد مرور ستة أشهر من تاريخ توقيع طلب الإصدار؛ وتُطبق غرامة السحب المبكر وفق جدول الاسترداد المعلن.",
"NXT_TD_ISL": "يمكن استرداد الوديعة بعد شهر واحد وفقاً لجدول نسب الاسترداد؛ وتُحسب غرامة الكسر للودائع ذات العائد المدفوع مقدماً وفق الجدول.",
"NXT_CD": "يمكن استرداد الشهادة بعد مرور 6 أشهر من تاريخ الإصدار وفقاً لقواعد الاسترداد المعلنة، وتُطبق شروط وأحكام الاسترداد المعمول بها لدى البنك.",
"SAIB_ISL": "يمكن استرداد الوديعة وفقاً لجدول الاسترداد المعلن؛ ولا يستحق عائد في حالة الاسترداد قبل تاريخ الاستحقاق.",
"SAIB_CD": "يُسمح باسترداد الشهادة بعد مرور 6 أشهر من تاريخ الإصدار وفقاً لجدول الاسترداد بالبنك؛ وتُحتسب غرامة الكسر وفق معادلة الصفحة: (مبلغ الشهادة × الأيام المنقضية ÷ أيام السنة) × غرامة الكسر.",
"MASHREQ_MIL": "لا توجد رسوم إلغاء عند استرداد شهادات المليونير بعد 90 يوماً من الشراء؛ وقبل ذلك تُفرض رسوم رمزية على الكمية المستردة.",
"MASHREQ_NEO": "يُسمح بسحب الشهادة بعد 6 أشهر من تاريخ الإصدار؛ وتُطبق غرامة الاسترداد وفقاً لجدول الغرامات.",
"MASHREQ_UNFIXED": "يمكن استرداد الوحدات جزئياً في حالات الطوارئ مع استمرار احتساب الفائدة على الرصيد المتبقي.",
"QNB_CD": "يمكن استرداد الشهادة بعد مرور أول 6 شهور من تاريخ الإصدار في أي وقت، بناءً على جدول استرداد الشهادات المعلن.",
"QNB_TD_EQ": "يمكن كسر الوديعة في أي وقت من تاريخ الإصدار بناءً على معادلة كسر الودائع المعلنة.",
"QNB_TD_6M": "يمكن كسر الوديعة بعد 6 أشهر من تاريخ الإصدار وفقاً لجدول الكسر المعلن.",
"UB_CERT": "يمكن استرداد الشهادة بعد 6 أشهر من تاريخ الإصدار وفقاً لجدول الاسترداد.",
"SCB": "الشهادة قابلة للاسترداد بعد أول سنة، وفقاً لجدول الاسترداد.",
}

EN = {
"ABC": "The certificate cannot be redeemed before 6 months from the purchase date; the page publishes no penalty table.",
"ABE": "The certificate can be redeemed at any time after 6 months from the issue date, at the redemption values set by the bank.",
"ABK": "The page publishes no redemption table; it links to a separate page for interest and breakage calculation details.",
"AIB": "The EGP certificate can be redeemed at any time after 6 months from the purchase date.",
"ARAB": "Certificates can be redeemed in EGP after 6 months, and in USD after 1 month from the issue date, according to the published redemption schedule.",
"EAL_EGP": "The certificate can be broken after 6 months from the purchase date.",
"EAL_USD": "The certificate can be broken after 12 months from the purchase date.",
"AWB_FLEXI": "No penalty applies when the deposit is redeemed before maturity.",
"AWB_GOLDEN": "The certificate cannot be broken during the first 6 months.",
"AWB_GOLDEN_VAR": "The certificate cannot be broken during the first 6 months; after that a breakage penalty published in the page table is deducted from the interest collected.",
"AWB_MAXI": "Early redemption fee: 3% of the amount withdrawn on any withdrawal before maturity.",
"AWB_VARPLUS": "The certificate cannot be broken during the first 6 months; after that a breakage penalty published on the page applies.",
"AWB_USD": "Early redemption fee: 2% in year one, 1.5% in year two, and 1% in year three.",
"BARAKA": "Redemption before 1 month from opening the deposit: 100% of the interest is deducted. After 1 month: 80% of the interest is deducted.",
"BDC_BOKRA": "Redemption is possible after 6 months from opening the account, under the bank's redemption schedules.",
"BDC_CERT": "The certificate can be redeemed in full or in part at any time after 6 months from its creation, at the redemption values set by the bank.",
"BDC_TD_USD": "No interest is paid if a foreign-currency deposit is redeemed early.",
"BDC_TD": "The deposit can be opened or redeemed at any time from the bank's branches.",
"BM": "The certificate, or part of it, can be redeemed after 6 months from the issue date under the certificate's redemption rules.",
"EGBANK_CERT": "The certificate cannot be redeemed before 6 months from its booking date; the redemption commissions published on the page apply after 6 months.",
"EGBANK_USD_CD": "The certificate can be redeemed only after 6 months or more from the issue date.",
"FAISAL7": "The holder may redeem the certificate and its profits after 2 years from the issue date under the redemption schedules for this product.",
"HDB_CERT": "The certificate can be redeemed after 6 months from the purchase date; a percentage is deducted from the interest rate under the redemption table published on the page.",
"HDB_USD_TD": "Interest is calculated on the actual months before redemption at the deposit's published rate.",
"IDB_TD": "The deposit can be redeemed before maturity at any time under the redemption rules applied by the bank.",
"NBK_CERT": "Full or partial redemption of the certificate is possible after 6 months from the issue date.",
"NBK_TD_ISL": "The deposit can be broken after 1 month without losing the full profits.",
"NBK_PREPAID": "If the deposit is redeemed before maturity, the full interest added to the customer's account on the opening day is deducted.",
"NXT_CD_ISL": "The certificate can be fully redeemed after 6 months from signing the issue request; an early-withdrawal penalty applies under the announced redemption schedule.",
"NXT_TD_ISL": "The deposit can be redeemed after 1 month under the redemption ratios table; the breakage penalty for deposits with interest paid in advance is calculated under the table.",
"NXT_CD": "The certificate can be redeemed after 6 months from the issue date under the announced redemption rules, and the bank's redemption terms and conditions apply.",
"SAIB_ISL": "The deposit can be redeemed under the announced redemption schedule; no profit is due if it is redeemed before maturity.",
"SAIB_CD": "The certificate may be redeemed after 6 months from the issue date under the bank's redemption schedule; the breakage penalty is calculated by the page formula: (certificate amount x elapsed days / days in the year) x breakage penalty.",
"MASHREQ_MIL": "There are no cancellation charges when Millionaire certificates are redeemed after 90 days from purchase; earlier redemption carries a nominal fee on the redeemed quantity.",
"MASHREQ_NEO": "The certificate may be withdrawn after 6 months from the issue date; the redemption penalty applies under the penalties table.",
"MASHREQ_UNFIXED": "Units can be partially redeemed in emergencies while the remaining balance keeps earning interest.",
"QNB_CD": "The certificate can be redeemed at any time after the first 6 months from the issue date, under the announced certificate redemption schedule.",
"QNB_TD_EQ": "The deposit can be broken at any time from the issue date under the announced deposit-breaking equation.",
"QNB_TD_6M": "The deposit can be broken after 6 months from the issue date under the announced breaking schedule.",
"UB_CERT": "The certificate can be redeemed after 6 months from the issue date under the redemption schedule.",
"SCB": "The certificate can be redeemed after the first year, under the redemption schedule.",
}

MAP = {
 "abc-cert-10y-fixed":"ABC","abc-cert-3y-fixed":"ABC","abc-cert-3y-premium":"ABC","abc-cert-3y-variable":"ABC",
 "abc-cert-5y-fixed":"ABC","abc-cert-7y-fixed":"ABC","usd-abc-cert-3y":"ABC","usd-abc-cert-5y":"ABC",
 "abe-amman-3y":"ABE","abe-hassad-3y":"ABE","abe-namaa-5y":"ABE",
 "abk-monthly-deposit":"ABK","abk-short-term-deposit":"ABK","usd-abk-short-term-deposit":"ABK","usd-abk-floating-deposit":"ABK",
 "aib-variable-3y":"AIB","usd-aib-3y":"AIB",
 "arab-cd-3y-fixed":"ARAB","arab-cd-3y-floating":"ARAB","arab-cd-3y-maturity":"ARAB","arab-cd-3y-premium":"ARAB",
 "arab-cd-5y-fixed":"ARAB","arab-cd-5y-floating":"ARAB","usd-arab-cd-3y":"ARAB",
 "areb-shomol-3y":"EAL_EGP","usd-areb-kanz-fixed":"EAL_USD",
 "awb-flexi-3in1":"AWB_FLEXI","awb-golden-3y":"AWB_GOLDEN","awb-golden-variable-3y":"AWB_GOLDEN_VAR",
 "awb-maxi-td":"AWB_MAXI","awb-variable-plus-3y":"AWB_VARPLUS","usd-awb-golden-3y":"AWB_USD",
 "baraka-edge-td":"BARAKA","baraka-td-6m-1y":"BARAKA","baraka-td-variable":"BARAKA",
 "bdc-bokra":"BDC_BOKRA","bdc-bokra-insurance":"BDC_BOKRA",
 "bdc-primo-5y":"BDC_CERT","bdc-primo-fixed":"BDC_CERT","bdc-primo-graduated":"BDC_CERT","bdc-primo-variable":"BDC_CERT","usd-bdc-belady":"BDC_CERT",
 "bdc-td-maturity-10k":"BDC_TD","bdc-td-maturity-18m":"BDC_TD","bdc-td-maturity-500k":"BDC_TD","bdc-td-maturity-6m-1m":"BDC_TD","bdc-td-maturity-short":"BDC_TD",
 "usd-bdc-td-maturity":"BDC_TD_USD","usd-bdc-td-maturity-3m":"BDC_TD_USD",
 "bdc-td-periodic-10k":"BDC_TD","bdc-td-periodic-500k":"BDC_TD","bdc-td-periodic-legacy":"BDC_TD","usd-bdc-td-periodic":"BDC_TD",
 "bm-qemma-monthly":"BM","bm-qemma-quarterly":"BM",
 "egbank-cd-5y":"EGBANK_CERT","egbank-cd-now-3y":"EGBANK_CERT","egbank-mega-saving-3y":"EGBANK_CERT","egbank-premium-3y":"EGBANK_CERT","egbank-tharwa-plus-3y":"EGBANK_CERT",
 "usd-egbank-cd-3y":"EGBANK_USD_CD",
 "faisal-nama-7y":"FAISAL7",
 "hdb-diamond-cd":"HDB_CERT","hdb-diamond-plus-cd":"HDB_CERT","usd-hdb-dollarplus":"HDB_USD_TD",
 "idb-allegiance-18m":"IDB_TD","idb-prime-12m":"IDB_TD","idb-step-up-6m":"IDB_TD","idb-value-plus":"IDB_TD",
 "isl-nbk-certificates":"NBK_CERT","isl-nbk-variable-cd":"NBK_CERT","nbk-evolve-cd":"NBK_CERT","nbk-variable":"NBK_CERT",
 "isl-nbk-investment-td":"NBK_TD_ISL","nbk-prepaid-td":"NBK_PREPAID","usd-nbk-prepaid-td":"NBK_PREPAID",
 "isl-nxt-mudaraba-3y":"NXT_CD_ISL","isl-nxt-wakala-td":"NXT_TD_ISL","isl-nxt-wakala-upfront":"NXT_TD_ISL","isl-usd-nxt-wakala-upfront":"NXT_TD_ISL",
 "nxt-edge-3y":"NXT_CD","nxt-fixed-3y":"NXT_CD","nxt-fixed-4y":"NXT_CD","nxt-fixed-5y":"NXT_CD","nxt-variable-3y":"NXT_CD","usd-nxt-fixed-3y":"NXT_CD","usd-nxt-fixed-5y":"NXT_CD",
 "isl-saib-islamic-deposit":"SAIB_ISL","isl-saib-smart-islamic":"SAIB_ISL","isl-usd-saib-islamic-deposit":"SAIB_ISL",
 "saib-excellence-variable":"SAIB_CD","saib-prime-fixed":"SAIB_CD","saib-prime-variable":"SAIB_CD","usd-saib-elforsa":"SAIB_CD",
 "mashreq-millionaire":"MASHREQ_MIL","mashreq-neo-cd":"MASHREQ_NEO","mashreq-unfixed-deposit":"MASHREQ_UNFIXED",
 "qnb-3y-variable":"QNB_CD","qnb-first-plus":"QNB_CD","qnb-short-td":"QNB_TD_EQ","usd-qnb-medium-td":"QNB_TD_EQ","usd-qnb-mytd":"QNB_TD_6M",
 "ub-tamayoz":"UB_CERT","ub-upfront":"UB_CERT","ub-variable-3y":"UB_CERT",
 "usd-scb-5y":"SCB",
}

def na(p):
    return (p.get("redemption") or "").strip() in ("", "غير متاح")

changed = []
for path in ("preview/egp_extra.json", "preview/usd.json", "preview/egp.json", "preview/usd_extra.json", "preview/products.json"):
    try:
        d = json.load(io.open(path, encoding="utf-8"))
    except Exception:
        continue
    prods = d.get("products") or []
    hit = 0
    for p in prods:
        k = MAP.get(p.get("id"))
        if k and na(p):
            p["redemption"] = T[k]; hit += 1; changed.append((path, p["id"], k))
    if hit:
        io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
        print(path, "patched", hit)

mask = lambda s: re.sub(r"\d+(?:\.\d+)?", "#", s)
m = json.load(io.open("scripts/en_data_map.json", encoding="utf-8"))
added = 0
for k, ar in T.items():
    key = mask(ar)
    if key not in m:
        m[key] = EN[k]; added += 1
io.open("scripts/en_data_map.json", "w", encoding="utf-8").write(json.dumps(m, ensure_ascii=False, indent=1))
print("products changed", len(changed), "en keys added", added)
missing = [pid for pid in MAP if pid not in [c[1] for c in changed]]
print("mapped but not changed:", len(missing), missing[:10])
