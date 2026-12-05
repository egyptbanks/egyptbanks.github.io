# -*- coding: utf-8 -*-
# 5 Dec 2026: QNB's official pages state the interest basis but not how the tier rate is applied to the balance.
# Everyday Cash: daily closing balance, per tier, on savings above the 350,000 minimum.
# Tawfeer Plus: lowest balance during the month, per tier, interest starts at 20,000.
# The calculator applied the tier rate to the whole entered amount, which is not what the pages say,
# so the EGP estimate is blocked and only the published rate and tier table are shown.
import json, io

BLOCK = {
 "qnb-everyday-cash": (
   "الحاسبة مقفولة لهذا الحساب: البنك يحسب العائد يوميًا وفق الشريحة ورصيد الإقفال اليومي، وعلى المدخرات التي تتعدى الحد الأدنى 350,000 جم. طريقة تطبيق معدل الشريحة على الرصيد غير منشورة، فمنعنا تقدير الجنيه بدل التخمين — النسب المنشورة معروضة فوق.",
   "البنك ينص: «يحتسب العائد يوميًا وفقًا للشريحة ورصيد الأقفال اليومي للحساب» و«عائد على مدخراتك التي تتعدى الحد الأدنى لفتح الحساب 350,000 جم» — طريقة تطبيق الشريحة على الرصيد غير منشورة."),
 "qnb-tawfeer-plus": (
   "الحاسبة مقفولة لهذا الحساب: البنك يحسب العائد على أقل رصيد خلال الشهر، وعلى المدخرات التي تتعدى الحد الأدنى 20,000 جم. طريقة تطبيق معدل الشريحة على الرصيد غير منشورة، فمنعنا تقدير الجنيه بدل التخمين — النسب المنشورة معروضة فوق.",
   "البنك ينص: «يتم احتساب العائد على أقل رصيد للحساب خلال الشهر» و«الحد الأدنى للاستمتاع بالعائد 20,000 جم» — طريقة تطبيق الشريحة على الرصيد غير منشورة."),
}

p = "preview/egp_extra.json"
d = json.load(io.open(p, encoding="utf-8"))
n = 0
for pr in d["products"]:
    if pr["id"] in BLOCK:
        note, extra = BLOCK[pr["id"]]
        pr["calcNA"] = True
        pr["calcNote"] = note
        notes = [x for x in (pr.get("notes") or []) if not x.startswith("البنك ينص")]
        notes.append(extra)
        pr["notes"] = notes
        pr["reviewedDate"] = "5 ديسمبر 2026"
        n += 1
io.open(p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("patched", n)
