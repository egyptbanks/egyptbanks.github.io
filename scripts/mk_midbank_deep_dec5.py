# -*- coding: utf-8 -*-
"""MIDBANK deep pass (preview only, 5 Dec 2026): verified every product against the bank's own pages
today and filled the details the listing pages don't carry (minimums, borrowing limits, interest basis).
Sources (read 5 Dec 2026 through the cloud browser; the site blocks plain HTTP clients):
  deposits listing  https://www.midbank.com.eg/ar/personal/deposits/
  cash-now          .../deposits/شهادة-ميد-كاش-ناو-ذات-عائد-تراكمي-يدفع-مقدما/
  smart             .../deposits/شهادة-ميد-سمارت-ذات-عائد-سنوي-متدرج-يصرف-شهريا/
  master            .../deposits/شهادة-ميد-ماستر-الثلاثية-ذات-عائد-سنوي-ثابت-يصرف-شهريا/
  elite             .../deposits/شهادة-ميد-إيليت-الثلاثية-ذات-العائد-الثابت-بالجنية-المصري/
  plus              .../deposits/شهادة-ميد-بلس-الثلاثية-ذات-العائد-المتغير-بالجنية-المصري/
  saving            .../accounts/saving-account/
  prime             .../accounts/mid-prime-حساب-توفير/
  current 365       .../accounts/current-account-day-by-day/
  time deposit      .../deposits/time-deposit/
"""
import json, io
REV = "5 ديسمبر 2026"
D = {
 "midb-cashnow-3y": ("5,000 جم ومضاعفاتها", ["يمكن الاقتراض حتى 60% من قيمة الشهادة بسعر عائد تنافسي"]),
 "midb-smart-3y": ("50,000 جم ومضاعفاتها", ["يمكن الاقتراض حتى 95% من قيمة الشهادة", "يبدأ احتساب العائد من يوم العمل التالي للشراء ويُصرف شهرياً"]),
 "midb-master-3y": ("10,000 جم ومضاعفاتها", ["يمكن الاقتراض حتى 95% من قيمة الشهادة", "يبدأ احتساب العائد من يوم العمل التالي للشراء ويُصرف شهرياً"]),
 "midb-elite-3y": ("100,000 جم ومضاعفاتها", ["يمكن الاقتراض حتى 95% من قيمة الشهادة"]),
 "midb-plus-3y": ("100,000 جم ومضاعفاتها", ["يمكن الاقتراض حتى 95% من قيمة الشهادة", "الأسعار المعلنة على صفحة البنك بتاريخ 6 ديسمبر 2026"]),
 "midb-current-365": ("5,000 جم لفتح الحساب", ["الحد الأدنى لاحتساب العائد 50,000 جم للأفراد ومليون جم للشركات", "العائد يُحتسب يومياً على الرصيد"]),
 "midb-saving": ("5,000 جم لفتح الحساب", ["العائد يُحتسب على أقل رصيد خلال الشهر (ولكل شهر منفصل في الدوريَّين الربع سنوي والسنوي)"]),
 "midb-prime-saving": ("5,000 جم لفتح الحساب", ["العائد يُحتسب على أساس أقل رصيد شهري ويُضاف شهرياً"]),
 "midb-td-egp": (None, ["يمكن الاقتراض بنسبة تصل إلى 90% من قيمة الوديعة", "الجدول الرسمي: أسبوع وأسبوعان و3 أسابيع 2.00%، شهر 2.25%، شهران 4.00%، 3 شهور 5.00%، 6 شهور 6.00%، سنة 7.00%"]),
 "midb-youth-saving": (None, ["الصفحة الرسمية تنص على «عائد تنافسي يُصرف ربع سنوياً على أدنى رصيد» دون نشر رقم، لذلك النسبة «غير متاح»"]),
}
for path in ("preview/egp_extra.json",):
    d = json.load(io.open(path, encoding="utf-8"))
    seen = set()
    for p in d["products"]:
        if p["bankId"] != "MIDBANK" or p["id"] not in D: continue
        mn, extra = D[p["id"]]
        if mn: p["minAmount"] = mn
        notes = [n for n in (p.get("notes") or [])]
        for e in extra:
            if e not in notes: notes.append(e)
        p["notes"] = notes
        p["reviewedDate"] = "6 ديسمبر 2026" if p["id"] in ("midb-elite-3y","midb-plus-3y") else REV
        seen.add(p["id"])
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
    print("patched", len(seen), "of", len(D), "->", sorted(seen))
