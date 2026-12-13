# -*- coding: utf-8 -*-
"""14 Dec 2026 — funds half of the inventory-diff batch.
Adds the funds that the banks' own pages list and our funds table did not have.
Sources read live 14 Dec 2026:
  NBE  https://www.nbe.com.eg/NBE/E/#/AR/MultiArticle?inParams={"ArticleData":"InvestmentPrices$multiarMFP"}
       (official list: 01..12 with the closing price of 10/12/2026; 11 closed 6/12/2026)
  BDC  https://www.bdc.com.eg/bdcwebsite/ar/personal/funds/bdc-funds-pricing.html  (prices updated 09-December-2026)
       https://www.bdc.com.eg/bdcwebsite/ar/personal/funds/al-wefak.html
The performance column is left «غير متاح» wherever the official page prints only the unit price.
"""
import json
import io

D = "14 ديسمبر 2026"
NBE_SRC = "https://www.nbe.com.eg/NBE/E/#/AR/MultiArticle?inParams=%7B%22ArticleData%22%3A%22InvestmentPrices%24multiarMFP%22%7D"
NBE_LBL = "الموقع الرسمي للبنك الأهلي المصري — أسعار وثائق صناديق الاستثمار"
NO_PERF = "غير متاح (الصفحة الرسمية تنشر سعر الوثيقة فقط)"


def f(fid, bank, name, typ, price, per, src, lbl, mgr="غير متاح في الصفحة الرسمية", daily=False):
    return {
        "id": fid,
        "bankId": bank,
        "officialName": name,
        "manager": mgr,
        "type": typ,
        "isDailySubscription": daily,
        "publishedPerformance": NO_PERF,
        "performancePeriod": per,
        "navPrice": price,
        "sourceLabel": lbl,
        "sourceUrl": src,
        "reviewedDate": D,
    }


rows = [
    f("nbe-fund-07-alahly-qima", "NBE", "صندوق 07 متعدد الاستثمارات «الأهلى قيمة» ذو عائد شهرى",
      "متعدد الاستثمارات — عائد شهري", "335.72244 جم (إقفال 10 ديسمبر 2026)", "إقفال 10 ديسمبر 2026", NBE_SRC, NBE_LBL),
    f("nbe-fund-09-alwaed", "NBE", "صندوق 09 (الواعد) للاستثمار في أدوات الدخل الثابت ذو عائد ربع سنوي",
      "دخل ثابت — عائد ربع سنوي", "2556.243 جم (إقفال 10 ديسمبر 2026)", "إقفال 10 ديسمبر 2026", NBE_SRC, NBE_LBL),
    f("nbe-fund-10-misr-insurance-cash", "NBE", "صندوق 10 مصر للتأمين النقدي",
      "نقدي", "49.79282 جم (إقفال 10 ديسمبر 2026)", "إقفال 10 ديسمبر 2026", NBE_SRC, NBE_LBL),
    f("nbe-fund-11-ataa", "NBE", "صندوق 11 (عطاء) الاستثمار الخيرى لدعم ذوى الإعاقة",
      "استثمار خيري", "15.94452 جم (إقفال 6 ديسمبر 2026)", "إقفال 6 ديسمبر 2026", NBE_SRC, NBE_LBL),
    f("nbe-fund-12-alahly-hayat", "NBE", "صندوق 12 (الأهلي حياة) أسهم متوازن مع التأمين على الحياة",
      "أسهم متوازن مع التأمين على الحياة", "345.22 جم (إقفال 10 ديسمبر 2026)", "إقفال 10 ديسمبر 2026", NBE_SRC, NBE_LBL),
    f("bdc-al-wefak-fund", "BDC", "صندوق الوفاق ذو العائد التراكمي (المتوافق مع أحكام الشريعة الإسلامية)",
      "عائد تراكمي متوافق مع الشريعة", "44.4751 جم (09 ديسمبر 2026)", "09 ديسمبر 2026",
      "https://www.bdc.com.eg/bdcwebsite/ar/personal/funds/bdc-funds-pricing.html",
      "صفحة أسعار صناديق الاستثمار الرسمية — بنك القاهرة", mgr="CI Asset Management"),
]

obj = json.load(io.open("preview/egp_extra.json", encoding="utf-8"))
have = {x["id"] for x in obj.get("funds", [])}
obj["funds"] = [x for x in obj.get("funds", []) if x["id"] not in {r["id"] for r in rows}] + [r for r in rows if r["id"] not in have]
json.dump(obj, io.open("preview/egp_extra.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("preview/egp_extra.json funds:", len(obj["funds"]))
