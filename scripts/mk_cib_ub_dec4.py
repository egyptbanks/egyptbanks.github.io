# -*- coding: utf-8 -*-
import json, io, sys
sys.path.insert(0,"scripts")
from cov_lib import P, save
src="https://www.cibeg.com/en/personal/accounts-and-deposits/deposits/highest-cd"
p=P("CIB","cib-3y-upfront","certificates","شهادة العائد المدفوع مقدماً الثلاثية","صفحة شهادات CIB الرسمية",src,None,
  "40% من قيمة الشهادة تُدفع مقدماً عن كامل المدة (سارية من 4 ديسمبر 2026)","3 سنوات","مقدماً","1,000 جم (مضاعفات 1,000)",
  ["المصرف يذكر معدلاً فعلياً 18.56% سنوياً","خصم الاسترداد: 35% ثم 34% ثم 32.90%"],
  rateTypeLabel="ثابت",upfrontPct=[{"label":None,"pct":40}],
  rankNote="أساس الترتيب: غير متاح لأن العائد نسبة من قيمة الشهادة تُدفع مرة واحدة مقدماً وليس معدلاً سنوياً")
p.pop("calcNA",None)
save(egp=[p])
path="preview/egp_extra.json"
d=json.load(io.open(path,encoding="utf-8"))
for q in d["products"]:
    if q["id"]=="ub-upfront": q["minAmount"]="1,000 جم ومضاعفاتها"; q["reviewedDate"]="4 ديسمبر 2026"; print("ub fixed")
io.open(path,"w",encoding="utf-8").write(json.dumps(d,ensure_ascii=False,indent=1))
