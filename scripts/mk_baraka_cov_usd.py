# -*- coding: utf-8 -*-
"""Al Baraka: the four USD certificates the bank publishes (no rate on the official page) — added 5 Dec 2026."""
import json, io, sys
sys.path.insert(0, "scripts")
from cov_lib import save

REV = "5 ديسمبر 2026"
NA = "غير متاح (الصفحة الرسمية تنشر المدة ودورية الصرف والحد الأدنى دون معدل العائد)"
SRC = "الموقع الرسمي لبنك البركة مصر — صفحة الشهادات والصكوك"
URL = "https://www.albaraka.com.eg/ar/personal/cds/"
NOTE = "الصفحة الرسمية تنشر المدة ودورية الصرف والحد الأدنى فقط دون معدل العائد"
SHARIA = "منتج متوافق مع أحكام الشريعة الإسلامية (حسب الصفحة الرسمية)"

def c(id, name, dur, payout, mn, subtitle=None):
    return dict(id=id, bankId="ALBARAKA", category="certificates", name=name, rateType="variable", rateTypeLabel="متغير",
                headlineRate=None, rateDisplay=NA, duration=dur, payout=payout, minAmount=mn,
                periodicFees="غير متاح في المصدر", sourceLabel=SRC, sourceType="نشرة رسمية", sourceUrl=URL,
                reviewedDate=REV, notes=[NOTE, SHARIA], islamic=True, calcNA=True, subtitle=subtitle or dur)

USD = [
 c("usd-baraka-tulathiya-cd", "شهادة الثلاثية الدولارية", "3 سنوات", "صرف ربع سنوي", "100 دولار ومضاعفاتها"),
 c("usd-baraka-rubaiya-cd", "شهادة الرباعية الدولارية", "4 سنوات", "سنوي أو كل سنتين أو تراكمي", "1,000 دولار ومضاعفاتها"),
 c("usd-baraka-khumasiya-cd", "شهادة الخماسية الدولارية", "5 سنوات", "نصف سنوي أو سنوي أو تراكمي", "1,000 دولار ومضاعفاتها"),
 c("usd-baraka-sakk-5y", "صك البركة الخماسي", "5 سنوات", "ربع سنوي أو تراكمي", "1,000 دولار ومضاعفاتها"),
]
save(usd=USD)
