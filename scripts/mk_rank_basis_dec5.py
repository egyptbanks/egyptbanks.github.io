import json, io

DECL = [
    ("ub-pdf-saving-3y-monthly", 15.5, "19.50% ثم 15.50% ثم 11.50%"),
    ("ub-pdf-saving-3y-annual", 17.0, "22.00% ثم 17.00% ثم 12.00%"),
    ("kfh-aman-3y", 17.67, "20.00% ثم 17.00% ثم 16.00%"),
    ("nbk-trio-3y", 16.83, "21.00% ثم 16.75% ثم 12.75%"),
    ("egbank-mega-saving-3y", 17.0, "19.00% ثم 17.00% ثم 15.00%"),
    ("idb-star-3y", 16.58, "21.00% ثم 16.25% ثم 12.50%"),
    ("adcb-diamond-3y", 7.5, "8.50% ثم 7.50% ثم 6.50%"),
    ("abk-decreasing-3y", 16.5, "21.00% ثم 16.50% ثم 12.00% (خيار الصرف السنوي)"),
    ("midb-smart-3y", 16.5, "20.50% ثم 16.50% ثم 12.50%"),
]

PREPAID = [
    ("kfh-mostakbal", 11.33,
     "أساس الترتيب: العائد السنوي التقريبي = 34% ÷ 3 سنوات = 11.33% (العائد الرسمي 34% من قيمة الشهادة مقدماً عن كامل المدة؛ خيار 4 سنوات: 39% ÷ 4 = 9.75% تقريباً)"),
    ("ub-upfront", 13.33,
     "أساس الترتيب: العائد السنوي التقريبي = 40% ÷ 3 سنوات = 13.33% (العائد الرسمي 40% من قيمة الشهادة مقدماً عن كامل المدة)"),
    ("midb-cashnow-3y", 14.87,
     "أساس الترتيب: المعدل الفعلي المعلن من البنك = 14.87% سنوياً (العائد الرسمي 34.02% من قيمة الشهادة مقدماً عن كامل المدة)"),
    ("cib-3y-upfront", 18.56,
     "أساس الترتيب: المعدل الفعلي المذكور من المصرف = 18.56% سنوياً (العائد الرسمي 40% من قيمة الشهادة مقدماً عن كامل المدة)"),
]

p = "preview/egp_extra.json"
d = json.load(io.open(p, encoding="utf-8"))
ov = d.setdefault("overrides", {})
for pid, avg, series in DECL:
    o = ov.setdefault(pid, {})
    o["termAvgRate"] = avg
    o["rankNote"] = "أساس الترتيب: متوسط العائد على مدة الشهادة = %.2f%% (معدلات السنوات: %s)" % (avg, series)
for pid, avg, basis in PREPAID:
    o = ov.setdefault(pid, {})
    o["termAvgRate"] = avg
    o["rankNote"] = basis
io.open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("overrides total", len(ov), "| termAvgRate set", len(DECL) + len(PREPAID))
