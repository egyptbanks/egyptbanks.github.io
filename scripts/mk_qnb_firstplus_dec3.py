# -*- coding: utf-8 -*-
# QNB First Plus confirmed on official fixed-CDs page, 3 Dec 2026.
# User-approved rule update (3 Dec 10:43): QNB numbers may come from any official QNB page.
import json, io
p = "preview/egp_extra.json"
ex = json.load(io.open(p, encoding="utf-8"))
for prod in ex["products"]:
    if prod["id"] == "qnb-first-plus":
        prod["headlineRate"] = 19.0
        prod["rateDisplay"] = "19.00% سنوياً (يُصرف شهرياً)"
        prod["minAmount"] = "500,000 جم لأول إصدار ومضاعفات 1,000 جم"
        prod["sourceUrl"] = "https://www.qnb.com.eg/sites/qnb/qnbegypt/page/ar/arretailfixedcds.html"
        prod["reviewedDate"] = "3 ديسمبر 2026"
        prod["notes"] = ["السعر معلن على صفحة البنك اعتبارًا من 2 ديسمبر 2026"]
        prod.pop("calcNA", None)
json.dump(ex, io.open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("qnb-first-plus -> 19.00% monthly")
