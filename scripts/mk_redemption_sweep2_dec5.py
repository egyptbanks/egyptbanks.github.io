# -*- coding: utf-8 -*-
# Redemption sweep, browser round: pages that web_fetch could not read, read in the
# cloud browser on 5 Dec 2026 (00:00-00:05 Cairo). Preview only.
import json, io, re

T = {
"ABK_ACC": "استرداد الشهادة بعد 6 أشهر من تاريخ الإصدار للشهادة ذات الثلاث سنوات، وبعد 12 شهراً لشهادات 7 و10 سنوات، وفقاً لجدول الاسترداد المعلن.",
"ABK_6M": "استرداد الشهادة بعد 6 أشهر من تاريخ الإصدار وفقاً لجدول الاسترداد المعلن.",
"ABK_6M_NA": "استرداد الشهادة بعد 6 أشهر من تاريخ الإصدار.",
"NBE_STD": "لا يمكن استرداد الشهادة قبل مضي 6 أشهر من يوم العمل التالي ليوم الشراء؛ ويمكن استردادها قبل نهاية المدة وفقاً للقواعد والشروط المعلنة في البنك، وتُسترد في نهاية مدتها بكامل قيمتها الاسمية.",
"NBE_VAL": "تُسترد الشهادة في نهاية المدة بكامل قيمتها، ويمكن استردادها بعد مضي 6 أشهر من يوم العمل التالي ليوم الشراء وفقاً للقيم الاستردادية المعدة في هذا الشأن.",
"NBE_AMAN": "تُسترد الشهادة في نهاية المدة بكامل قيمتها (القيمة الاسمية + العوائد المتبقية بعد خصم قيمة الأقساط)، ويمكن استردادها في أي وقت من تاريخ الشراء بالقيمة التي تم شراء الشهادة بها؛ وتسقط وثيقة التأمين عند الاسترداد أو بلوغ العميل سن 60.",
"NBE_USD": "يمكن استرداد الوديعة قبل نهاية المدة وفقاً للقواعد والشروط المعلنة في البنك.",
"CIB_UPFRONT": "جدول معدلات الاسترداد المنشور بالبنك: السنة الأولى (بعد 6 أشهر) 35%، السنة الثانية 34%، السنة الثالثة 32.90%.",
"CIB_PREMIUM": "جدول معدلات الاسترداد المنشور بالبنك: السنة الأولى (بعد 6 أشهر) 10.25%، السنة الثانية 9.25%، السنة الثالثة 8.25%.",
"CIB_FLOAT": "جدول معدلات الاسترداد المنشور بالبنك: السنة الأولى (بعد 6 أشهر) 9.50%، السنة الثانية 8.50%، السنة الثالثة 7.50%.",
"CIB_EVERYDAY": "جدول معدلات الاسترداد المنشور بالبنك: السنة الأولى (بعد 6 أشهر) 9.25%، السنة الثانية 8.25%، السنة الثالثة 7.25%.",
}
EN = {
"ABK_ACC": "Redemption after 6 months from the issue date for the 3-year certificate, and after 12 months for the 7- and 10-year certificates, under the announced redemption schedule.",
"ABK_6M": "Redemption after 6 months from the issue date under the announced redemption schedule.",
"ABK_6M_NA": "Redemption after 6 months from the issue date.",
"NBE_STD": "The certificate cannot be redeemed before 6 months from the working day after purchase; it may be redeemed before maturity under the rules and terms announced by the bank, and is repaid in full at its nominal value at maturity.",
"NBE_VAL": "The certificate is repaid in full at maturity, and may be redeemed after 6 months from the working day after purchase at the redemption values set for this purpose.",
"NBE_AMAN": "The certificate is repaid in full at maturity (nominal value plus remaining returns after deducting instalments), and may be redeemed at any time from purchase at the value it was bought for; the insurance document lapses on redemption or when the customer turns 60.",
"NBE_USD": "The deposit may be redeemed before maturity under the rules and terms announced by the bank.",
"CIB_UPFRONT": "The bank's published redemption rates table: first year (after 6 months) 35%, second year 34%, third year 32.90%.",
"CIB_PREMIUM": "The bank's published redemption rates table: first year (after 6 months) 10.25%, second year 9.25%, third year 8.25%.",
"CIB_FLOAT": "The bank's published redemption rates table: first year (after 6 months) 9.50%, second year 8.50%, third year 7.50%.",
"CIB_EVERYDAY": "The bank's published redemption rates table: first year (after 6 months) 9.25%, second year 8.25%, third year 7.25%.",
}
MAP = {
 "abk-accumulated":"ABK_ACC",
 "abk-decreasing-3y":"ABK_6M","abk-fixed-3y-golden":"ABK_6M","abk-fixed-3y-mutamayeza":"ABK_6M","abk-fixed-4y":"ABK_6M","abk-fixed-5y":"ABK_6M",
 "abk-floating-3y":"ABK_6M_NA","usd-abk-fixed-3y":"ABK_6M_NA",
 "nbe-platinum-fixed-monthly":"NBE_STD","nbe-platinum-fixed-quarterly":"NBE_STD","nbe-platinum-graduated-annual":"NBE_STD",
 "nbe-platinum-graduated-monthly":"NBE_STD","nbe-platinum-variable-monthly":"NBE_STD",
 "nbe-inv-a":"NBE_VAL","nbe-inv-b-1y":"NBE_VAL","nbe-aman":"NBE_AMAN",
 "usd-nbe-varied-1y":"NBE_USD","usd-nbe-varied-3y":"NBE_USD",
 "cib-3y-upfront":"CIB_UPFRONT","cib-premium-fixed":"CIB_PREMIUM","cib-3y-floating":"CIB_FLOAT","cib-everyday-floating":"CIB_EVERYDAY",
}
DATE = "5 ديسمبر 2026"
def na(p): return (p.get("redemption") or "").strip() in ("", "غير متاح")
changed=[]
for path in ("preview/egp_extra.json","preview/usd.json"):
    d=json.load(io.open(path,encoding="utf-8")); n=0
    for p in d.get("products",[]):
        k=MAP.get(p.get("id"))
        if not k: continue
        if na(p):
            p["redemption"]=T[k]; n+=1; changed.append(p["id"])
        p["reviewedDate"]=DATE
    if n or any(p.get("id") in MAP for p in d.get("products",[])):
        io.open(path,"w",encoding="utf-8").write(json.dumps(d,ensure_ascii=False,indent=1)); print(path,"redemption added",n)
mask=lambda s: re.sub(r"\d+(?:\.\d+)?","#",s)
m=json.load(io.open("scripts/en_data_map.json",encoding="utf-8")); added=0
for k,ar in T.items():
    key=mask(ar)
    if key not in m: m[key]=EN[k]; added+=1
io.open("scripts/en_data_map.json","w",encoding="utf-8").write(json.dumps(m,ensure_ascii=False,indent=1))
print("changed",len(changed),"en added",added,"dated",DATE)
