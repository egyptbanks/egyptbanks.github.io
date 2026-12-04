# -*- coding: utf-8 -*-
# HDB (بنك التعمير والإسكان) per-year redemption schedule + payout tiers + Golden USD rate,
# read from the official certificate pages (curl, 5 Dec 2026). Preview only.
import json, io, re

RD_USD = ("يمكن استرداد الشهادة بعد مرور 6 أشهر من تاريخ الشراء مع خصم نسبة من سعر العائد: "
          "2.00% من بعد 6 أشهر حتى نهاية السنة الأولى، و1.50% في السنة الثانية، و1.25% في السنة الثالثة "
          "(جدول الاسترداد المنشور في صفحة البنك).")
RD_876 = ("يمكن استرداد الشهادة بعد مرور 6 أشهر من تاريخ الشراء مع خصم نسبة من سعر العائد: "
          "8.00% من بعد 6 أشهر حتى نهاية السنة الأولى، و7.00% في السنة الثانية، و6.00% في السنة الثالثة "
          "(جدول الاسترداد المنشور في صفحة البنك).")
RD_987 = ("يمكن استرداد الشهادة بعد مرور 6 أشهر من تاريخ الشراء مع خصم نسبة من سعر العائد: "
          "9.00% من بعد 6 أشهر حتى نهاية السنة الأولى، و8.00% في السنة الثانية، و7.00% في السنة الثالثة "
          "(جدول الاسترداد المنشور في صفحة البنك).")
RATE_USD = "شهري 3.85% — ربع سنوي 4.05% (عائد ثابت طوال مدة الشهادة)"

EN = {
 RD_USD: ("The certificate can be redeemed after # months from the purchase date with a deduction from the "
          "interest rate: #% from after # months to the end of the first year, #% in the second year and #% in "
          "the third year (redemption table published on the bank's page)."),
 RD_876: ("The certificate can be redeemed after # months from the purchase date with a deduction from the "
          "interest rate: #% from after # months to the end of the first year, #% in the second year and #% in "
          "the third year (redemption table published on the bank's page)."),
 RD_987: ("The certificate can be redeemed after # months from the purchase date with a deduction from the "
          "interest rate: #% from after # months to the end of the first year, #% in the second year and #% in "
          "the third year (redemption table published on the bank's page)."),
 RATE_USD: "Monthly #% — Quarterly #% (fixed for the certificate's term)",
}
TIER_EN = {
 "صرف شهري": "Monthly payout", "صرف ربع سنوي": "Quarterly payout", "صرف نصف سنوي": "Semi-annual payout",
 "صرف سنوي": "Annual payout", "يومي": "Daily", "شهري": "Monthly", "ربع سنوي": "Quarterly",
 "نصف سنوي": "Semi-annual", "سنوي": "Annual",
}
DATE = "5 ديسمبر 2026"
mask = lambda s: re.sub(r"\d+(?:\.\d+)?", "#", s)

USD_TIERS = [{"label": "صرف شهري", "rate": "3.85%"}, {"label": "صرف ربع سنوي", "rate": "4.05%"}]
DIAMOND_TIERS = [{"label": "صرف شهري", "rate": "18.50%"}, {"label": "صرف ربع سنوي", "rate": "18.75%"},
                 {"label": "صرف نصف سنوي", "rate": "18.80%"}, {"label": "صرف سنوي", "rate": "18.85%"}]
VAR_TIERS = [{"label": "يومي", "rate": "20.00%"}, {"label": "شهري", "rate": "20.25%"},
             {"label": "ربع سنوي", "rate": "20.30%"}, {"label": "نصف سنوي", "rate": "20.35%"}]

def patch(p):
    pid = p["id"]
    if pid == "usd-hdb-cd-3y":
        # user rule (23:26, relayed 5 Dec): the Golden USD certificate stays "غير متاح" - revert to the previous record
        p["headlineRate"] = None
        p["rateDisplay"] = "غير متاح (الصفحة الرسمية لا تنشر المعدل)"
        p["tiers"] = None
        p.pop("redemption", None)
        p["notes"] = ["تُجدد تلقائياً ما لم يفد العميل برغبته في عدم التجديد",
                      "الاسترداد بعد 6 أشهر من الشراء",
                      "الصفحة الرسمية لا تنشر المعدل"]
        p["reviewedDate"] = "4 ديسمبر 2026"
        return True
    if pid == "hdb-diamond-cd":
        p["tiers"] = DIAMOND_TIERS
        p["payout"] = "شهري أو ربع سنوي أو نصف سنوي أو سنوي"
        p["rateDisplay"] = "18.85% سنوياً مع الصرف السنوي — 18.50% شهرياً و18.75% ربع سنوي و18.80% نصف سنوي (جدول أسعار العائد في الصفحة الرسمية)"
        p["redemption"] = RD_876
        p["reviewedDate"] = DATE
        return True
    if pid == "hdb-diamond-plus-cd":
        p["redemption"] = RD_987
        p["reviewedDate"] = DATE
        return True
    if pid == "hdb-variable-3y":
        p["tiers"] = VAR_TIERS
        p["redemption"] = RD_876
        p["reviewedDate"] = DATE
        return True
    return False

n = 0
for path in ("preview/egp_extra.json", "preview/usd.json"):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d.get("products", []):
        if patch(p):
            n += 1
    for pid, v in (d.get("overrides") or {}).items():
        if v.get("id") in ("usd-hdb-cd-3y", "hdb-diamond-cd", "hdb-diamond-plus-cd", "hdb-variable-3y"):
            print("WARN override present", pid)
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
    print(path, "patched so far", n)
print("products patched", n)

# hdb-variable-3y lives in data/knowledge_base.json -> patch it through preview/egp_extra.json overrides
ex = json.load(io.open("preview/egp_extra.json", encoding="utf-8"))
ov = ex.setdefault("overrides", {}).setdefault("hdb-variable-3y", {})
ov["tiers"] = VAR_TIERS
ov["redemption"] = RD_876
ov["reviewedDate"] = DATE
io.open("preview/egp_extra.json", "w", encoding="utf-8").write(json.dumps(ex, ensure_ascii=False, indent=1))
print("override set hdb-variable-3y")

m = json.load(io.open("scripts/en_data_map.json", encoding="utf-8"))
added = 0
for ar, en in list(EN.items()) + list(TIER_EN.items()):
    k = mask(ar)
    if m.get(k) == en:
        continue
    assert k.count("#") == en.count("#"), (ar[:40], k.count("#"), en.count("#"))
    m[k] = en
    added += 1
io.open("scripts/en_data_map.json", "w", encoding="utf-8").write(json.dumps(m, ensure_ascii=False, indent=1))
print("en strings added", added)
