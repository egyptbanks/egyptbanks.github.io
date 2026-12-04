# -*- coding: utf-8 -*-
# MIDBANK full coverage from official Arabic pages (read 4 Dec 2026 via cloud browser). Preview only.
import json, io, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from cov_lib import P, tiers, save

B = "https://www.midbank.com.eg"
SL = "صفحة المنتج الرسمية — ميدبنك"

egp = [
 P("MIDBANK","midb-cashnow-3y","certificates","شهادة ميد كاش ناو",SL,B+"/ar/personal/deposits/شهادة-ميد-كاش-ناو-ذات-عائد-تراكمي-يدفع-مقدما/",
   None,"34.02% من قيمة الشهادة عائد تراكمي يُدفع مقدماً عن كامل المدة (عائد فعلي 14.87% سنوياً)","3 سنوات","مقدماً","5,000 جم (فئة 1,000 جم ومضاعفاتها)",
   notes=["بدء احتساب العائد من يوم العمل التالي للشراء ويُدفع مرة واحدة مقدماً","الاقتراض حتى 60% من قيمة الشهادة","الاسترداد بعد 6 أشهر وفق جدول الاسترداد المعلن من البنك"]),
 P("MIDBANK","midb-smart-3y","certificates","شهادة ميد سمارت",SL,B+"/ar/personal/deposits/شهادة-ميد-سمارت-ذات-عائد-سنوي-متدرج-يصرف-شهريا/",
   20.5,"متدرج: 20.50% للسنة الأولى، 16.50% للثانية، 12.50% للثالثة (صرف شهري)","3 سنوات","شهري","50,000 جم (فئة 1,000 جم ومضاعفاتها)",
   notes=["الاقتراض حتى 95% من قيمة الشهادة","الاسترداد بعد 6 أشهر وفق جدول الاسترداد المعلن من البنك"],
   tiers=[{"label":"السنة الأولى","rate":"20.50% سنوياً"},{"label":"السنة الثانية","rate":"16.50% سنوياً"},{"label":"السنة الثالثة","rate":"12.50% سنوياً"}]),
 P("MIDBANK","midb-master-3y","certificates","شهادة ميد ماستر الثلاثية",SL,B+"/ar/personal/deposits/شهادة-ميد-ماستر-الثلاثية-ذات-عائد-سنوي-ثابت-يصرف-شهريا/",
   17.25,"17.25% سنوياً (صرف شهري)","3 سنوات","شهري","10,000 جم (فئة 1,000 جم ومضاعفاتها)",
   notes=["الاقتراض حتى 95% من قيمة الشهادة","الاسترداد بعد 6 أشهر وفق جدول الاسترداد المعلن من البنك"],calcNA=None,fcEnabled=True),
 P("MIDBANK","midb-elite-3y","certificates","شهادة ميد إيليت الثلاثية",SL,B+"/ar/personal/deposits/شهادة-ميد-إيليت-الثلاثية-ذات-العائد-الثابت-بالجنيه-المصري/",
   20.0,"من 18.00% حتى 20.00% سنوياً حسب دورية الصرف (تسري من 6 ديسمبر 2026)","3 سنوات","يومي أو شهري أو ربع سنوي أو سنوي","100,000 جم (فئة 1,000 جم ومضاعفاتها)",
   notes=["تسري الأسعار اعتباراً من 6 ديسمبر 2026","الاسترداد بعد 6 أشهر وفق جدول الاسترداد المعلن من البنك"],
   tiers=[{"label":"صرف يومي","rate":"18.00% سنوياً"},{"label":"صرف شهري","rate":"19.00% سنوياً"},{"label":"صرف ربع سنوي","rate":"19.25% سنوياً"},{"label":"صرف سنوي","rate":"20.00% سنوياً"}],calcNA=None,fcEnabled=True,pickPayout=True),
 P("MIDBANK","midb-plus-3y","certificates","شهادة ميد بلس الثلاثية",SL,B+"/ar/personal/deposits/شهادة-ميد-بلس-الثلاثية-ذات-العائد-المتغير-بالجنيه-المصري/",
   21.0,"متغير مرتبط بسعر الإيداع لليلة واحدة لدى البنك المركزي: 20.50% يومي، 21.00% شهري (تسري من 6 ديسمبر 2026)","3 سنوات","يومي أو شهري","100,000 جم (فئة 1,000 جم ومضاعفاتها)",
   rateType="variable",rateTypeLabel="متغير",
   notes=["تسري الأسعار اعتباراً من 6 ديسمبر 2026","الاسترداد بعد 6 أشهر وفق جدول الاسترداد المعلن من البنك"],
   tiers=[{"label":"صرف يومي","rate":"20.50% سنوياً"},{"label":"صرف شهري","rate":"21.00% سنوياً"}],calcNA=None,fcEnabled=True,pickPayout=True),
 P("MIDBANK","midb-saving","accounts","حساب التوفير",SL,B+"/ar/personal/accounts/saving-account/",
   8.75,"حتى 8.75% سنوياً حسب الشريحة ودورية الصرف","مفتوح (مرن)","شهري أو ربع سنوي أو سنوي","5,000 جم (الحد الأدنى لاحتساب العائد)",
   rateType="variable",rateTypeLabel="متغير حسب الشريحة",
   notes=["يُحتسب العائد على أقل رصيد خلال الشهر","صرف ربع سنوي: من 3.25% حتى 6.75% حسب الشريحة","صرف سنوي: من 3.75% حتى 8.75% حسب الشريحة"],
   tiers=[{"label":"من 5,000 إلى 100,000 جم (شهري)","rate":"2.75% سنوياً"},{"label":"من 100,001 إلى 250,000 جم (شهري)","rate":"4.25% سنوياً"},{"label":"من 250,001 إلى 500,000 جم (شهري)","rate":"4.75% سنوياً"},{"label":"من 500,001 إلى 1,000,000 جم (شهري)","rate":"5.00% سنوياً"},{"label":"أكثر من 1,000,000 جم (شهري)","rate":"5.75% سنوياً"}]),
 P("MIDBANK","midb-prime-saving","accounts","MID PRIME حساب توفير",SL,B+"/ar/personal/accounts/mid-prime-حساب-توفير/",
   18.25,"حتى 18.25% سنوياً (شهري) حسب الشريحة (اعتباراً من 1 ديسمبر 2026)","مفتوح (مرن)","شهري","5,000 جم (الحد الأدنى لاحتساب العائد)",
   rateType="variable",rateTypeLabel="متغير حسب الشريحة",
   notes=["تسري الأسعار اعتباراً من 1 ديسمبر 2026","يُحتسب العائد على أقل رصيد شهري ويُضاف شهرياً","للأفراد فقط وبالجنيه المصري"],
   tiers=[{"label":"من 5,000 إلى أقل من 100,000 جم","rate":"11.00% سنوياً"},{"label":"من 100,000 إلى أقل من 500,000 جم","rate":"16.00% سنوياً"},{"label":"من 500,000 إلى أقل من 1,000,000 جم","rate":"17.00% سنوياً"},{"label":"من 1,000,000 إلى أقل من 5,000,000 جم","rate":"17.25% سنوياً"},{"label":"من 5,000,000 إلى أقل من 20,000,000 جم","rate":"17.75% سنوياً"},{"label":"20,000,000 جم فأكثر","rate":"18.25% سنوياً"}]),
 P("MIDBANK","midb-current-365","accounts","الحساب الجاري 365 يوم",SL,B+"/ar/personal/accounts/current-account-day-by-day/",
   17.25,"حتى 17.25% سنوياً (عائد يومي) حسب الشريحة (اعتباراً من 1 ديسمبر 2026)","مفتوح (مرن)","يومي","5,000 جم (احتساب العائد للأفراد من 50,000 جم)",
   rateType="variable",rateTypeLabel="متغير حسب الشريحة",
   notes=["تسري الأسعار اعتباراً من 1 ديسمبر 2026","يُحتسب العائد يومياً ويُضاف يومياً","الحد الأدنى لاحتساب العائد للشركات 1,000,000 جم"],
   tiers=[{"label":"أقل من 50,000 جم","rate":"0.00% سنوياً"},{"label":"من 50,000 إلى أقل من 500,000 جم","rate":"10.50% سنوياً"},{"label":"من 500,000 إلى أقل من 1,000,000 جم","rate":"13.50% سنوياً"},{"label":"من 1,000,000 إلى أقل من 5,000,000 جم","rate":"15.00% سنوياً"},{"label":"من 5,000,000 إلى أقل من 10,000,000 جم","rate":"16.00% سنوياً"},{"label":"من 10,000,000 إلى أقل من 25,000,000 جم","rate":"16.75% سنوياً"},{"label":"من 25,000,000 إلى أقل من 50,000,000 جم","rate":"17.25% سنوياً"},{"label":"50,000,000 جم فأكثر","rate":"17.00% سنوياً"}]),
 P("MIDBANK","midb-youth-saving","accounts","حساب التوفير للشباب",SL,B+"/ar/personal/accounts/حساب-التوفير-للشباب-1/",
   None,"غير متاح في المصدر","مفتوح (مرن)","ربع سنوي","بدون حد أدنى لفتح الحساب",
   rateType="variable",rateTypeLabel="متغير",
   notes=["للشباب من 15 إلى 21 عاماً","بدون مصاريف فتح حساب","العائد يُصرف ربع سنوياً على أدنى رصيد بالحساب (الصفحة لا تذكر السعر)"]),
 P("MIDBANK","midb-td-egp","deposits","الودائع لأجل بالجنيه المصري",SL,B+"/ar/personal/deposits/time-deposit/",
   7.0,"حسب المدة: من 2.00% (أسبوع) حتى 7.00% (سنة)، يُصرف العائد عند الاستحقاق","من أسبوع إلى سنة","عند الاستحقاق","غير متاح في المصدر",
   notes=["الاقتراض حتى 90% من قيمة الوديعة","إمكانية سحب جزء من الوديعة دون المساس بالباقي"],
   tiers=[{"label":"أسبوع","rate":"2.00% سنوياً"},{"label":"أسبوعان","rate":"2.00% سنوياً"},{"label":"3 أسابيع","rate":"2.00% سنوياً"},{"label":"شهر","rate":"2.25% سنوياً"},{"label":"شهران","rate":"4.00% سنوياً"},{"label":"3 أشهر","rate":"5.00% سنوياً"},{"label":"6 أشهر","rate":"6.00% سنوياً"},{"label":"سنة","rate":"7.00% سنوياً"}]),
]
usd = [
 P("MIDBANK","usd-midb-cd-3y","certificates","الشهادة الثلاثية ذات العائد الدوري الثابت",SL,B+"/ar/personal/deposits/deposits/fixed-interest-certificates-of-deposit-in-usd/",
   2.25,"2.25% سنوياً (صرف شهري)","3 سنوات","شهري","1,000 دولار ومضاعفاتها",
   notes=["الاقتراض حتى 80% من قيمة الشهادة","الاسترداد بعد 6 أشهر وفق جدول الاسترداد المعلن من البنك"],calcNA=None,fcEnabled=True),
 P("MIDBANK","usd-midb-cd-5y","certificates","الشهادة الخماسية ذات العائد الدوري الثابت",SL,B+"/ar/personal/deposits/deposits/fixed-interest-certificates-of-deposit-in-usd/",
   2.25,"2.25% سنوياً (صرف شهري)","5 سنوات","شهري","1,000 دولار ومضاعفاتها",
   notes=["الاقتراض حتى 80% من قيمة الشهادة","الاسترداد بعد 6 أشهر وفق جدول الاسترداد المعلن من البنك"],calcNA=None,fcEnabled=True),
 P("MIDBANK","usd-midb-td","deposits","الودائع لأجل بالدولار الأمريكي",SL,B+"/ar/personal/deposits/time-deposit/",
   2.75,"حسب المدة: من 0.50% (أسبوع) حتى 2.75% (سنة)، يُصرف العائد عند الاستحقاق","من أسبوع إلى سنة","عند الاستحقاق","غير متاح في المصدر",
   tiers=[{"label":"أسبوع","rate":"0.50% سنوياً"},{"label":"أسبوعان","rate":"0.50% سنوياً"},{"label":"3 أسابيع","rate":"0.50% سنوياً"},{"label":"شهر","rate":"1.50% سنوياً"},{"label":"شهران","rate":"1.25% سنوياً"},{"label":"3 أشهر","rate":"1.75% سنوياً"},{"label":"6 أشهر","rate":"2.25% سنوياً"},{"label":"سنة","rate":"2.75% سنوياً"}]),
]
save(egp, usd)

# bank entry
d=json.load(io.open("preview/egp_extra.json",encoding="utf-8"))
d["banks"]["MIDBANK"]={"id":"MIDBANK","nameAr":"ميد بنك","nameEn":"MIDBANK","logoUrl":"assets/logos/midbank_sw.png","fallbackInitials":"MID","color":"#5B2A86"}
d["funds"].extend([
 {"id":"midb-fund-1","bankId":"MIDBANK","officialName":"صندوق استثمار ميدبنك الأول ذو العائد التراكمي والتوزيع الدوري","manager":"غير متاح في الصفحة الرسمية","type":"عائد تراكمي وتوزيع دوري","isDailySubscription":False,"publishedPerformance":"غير متاح","performancePeriod":"غير متاح","navPrice":"207.1100 جم (4 ديسمبر 2026)","sourceLabel":"صفحة أسعار صناديق الاستثمار الرسمية — ميدبنك","sourceType":"صفحة رسمية","sourceUrl":B+"/ar/services/mutual-fund-prices/","reviewedDate":"4 ديسمبر 2026"},
 {"id":"midb-fund-2","bankId":"MIDBANK","officialName":"صندوق استثمار ميدبنك الثاني (النقدي) ذو العائد اليومي والتوزيع الدوري","manager":"غير متاح في الصفحة الرسمية","type":"نقدي ذو عائد يومي","isDailySubscription":True,"publishedPerformance":"غير متاح","performancePeriod":"غير متاح","navPrice":"1079.8651 جم (4 ديسمبر 2026)","sourceLabel":"صفحة أسعار صناديق الاستثمار الرسمية — ميدبنك","sourceType":"صفحة رسمية","sourceUrl":B+"/ar/services/mutual-fund-prices/","reviewedDate":"4 ديسمبر 2026"},
 {"id":"midb-fund-masr-mostaql","bankId":"MIDBANK","officialName":"صندوق استثمار مصر المستقبل","manager":"غير متاح في الصفحة الرسمية","type":"غير متاح في الصفحة الرسمية","isDailySubscription":False,"publishedPerformance":"غير متاح","performancePeriod":"غير متاح","navPrice":"80.4200 جم (4 ديسمبر 2026)","sourceLabel":"صفحة أسعار صناديق الاستثمار الرسمية — ميدبنك","sourceType":"صفحة رسمية","sourceUrl":B+"/ar/services/mutual-fund-prices/","reviewedDate":"4 ديسمبر 2026"},
])
io.open("preview/egp_extra.json","w",encoding="utf-8").write(json.dumps(d,ensure_ascii=False,indent=1))

# naming map
M=json.load(io.open("scripts/naming_map.json",encoding="utf-8"))
def A(i,n,s,en,es): M[i]={"name":n,"sub":s,"en":en,"en_sub":es}
EG,EGe="بالجنيه المصري","In EGP"
A("midb-cashnow-3y","شهادة ميد كاش ناو","3 سنوات، بالجنيه المصري، عائد تراكمي يُدفع مقدماً","Mid Cash Now Certificate","3 years, in EGP, cumulative return paid upfront")
A("midb-smart-3y","شهادة ميد سمارت","3 سنوات، بالجنيه المصري، صرف شهري","Mid Smart Certificate","3 years, in EGP, monthly payout")
A("midb-master-3y","شهادة ميد ماستر الثلاثية",EG+"، صرف شهري","Mid Master Three-Year Certificate","In EGP, monthly payout")
A("midb-elite-3y","شهادة ميد إيليت الثلاثية","3 سنوات، "+EG,"Mid Elite Three-Year Certificate","3 years, in EGP")
A("midb-plus-3y","شهادة ميد بلس الثلاثية","3 سنوات، "+EG+"، عائد متغير","Mid Plus Three-Year Variable Certificate","3 years, in EGP, variable rate")
A("midb-saving","حساب التوفير",EG,"Savings Account","In EGP")
A("midb-prime-saving","MID PRIME حساب توفير",EG,"MID PRIME Savings Account","In EGP")
A("midb-current-365","الحساب الجاري 365 يوم","عائد يومي، "+EG,"365-Day Current Account","Daily return, in EGP")
A("midb-youth-saving","حساب التوفير للشباب","من 15 إلى 21 عاماً","Youth Savings Account","Ages 15 to 21")
A("midb-td-egp","الودائع لأجل",EG+"، من أسبوع إلى سنة","Time Deposits","In EGP, one week to one year")
A("usd-midb-cd-3y","الشهادة الثلاثية ذات العائد الدوري الثابت","بالدولار الأمريكي، صرف شهري","Three-Year Fixed-Rate Certificate","In US dollars, monthly payout")
A("usd-midb-cd-5y","الشهادة الخماسية ذات العائد الدوري الثابت","بالدولار الأمريكي، صرف شهري","Five-Year Fixed-Rate Certificate","In US dollars, monthly payout")
A("usd-midb-td","الودائع لأجل","بالدولار الأمريكي، من أسبوع إلى سنة","Time Deposits","In US dollars, one week to one year")
json.dump(M,io.open("scripts/naming_map.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("midbank done", len(egp), len(usd))
