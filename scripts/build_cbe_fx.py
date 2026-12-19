#!/usr/bin/env python3
"""data/cbe_fx.json — أسعار الصرف الرسمية من البنك المركزي المصري فقط.

المصدر الوحيد هو كتلة fxRates.CBE في data/knowledge_base.json، وهي نفسها تُقرأ من صفحة
المركزي الرسمية في نفس دورة التحديث (scripts/update_and_build.py). لا رقم من أي مصدر آخر.

قاعدة الفشل: لو القراءة فشلت أو الكتلة فاضية، الملف القديم يفضل زي ما هو بآخر قراءة ناجحة
وتوقيتها — مفيش أصفار ومفيش تخمين.

التشغيل: python3 scripts/build_cbe_fx.py
"""
import json
import os
import sys
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = os.path.join(ROOT, "data", "knowledge_base.json")
OUT = os.path.join(ROOT, "data", "cbe_fx.json")
SOURCE_URL = "https://www.cbe.org.eg/ar/economic-research/statistics/cbe-exchange-rates"
CAIRO = timezone(timedelta(hours=2))
WANTED = ("USD", "EUR", "GBP", "SAR", "AED")
AR_MONTHS = {1: "يناير", 2: "فبراير", 3: "مارس", 4: "أبريل", 5: "مايو", 6: "يونيو",
             7: "يوليو", 8: "أغسطس", 9: "سبتمبر", 10: "أكتوبر", 11: "نوفمبر", 12: "ديسمبر"}


def _rate_date(stamp) -> str:
    """تاريخ السعر كما هو منشور، مستخرج من طابع المصدر (بلا أي حساب من عندنا)."""
    parts = str(stamp or "").replace("(", " ").replace(")", " ").split()
    for i, part in enumerate(parts):
        if part.isdigit() and len(part) == 4 and i >= 2:
            return "%s %s %s" % (parts[i - 2], parts[i - 1], part)
    return str(stamp or "")


def main() -> int:
    try:
        kb = json.load(open(KB, encoding="utf-8"))
        cbe = (kb.get("fxRates") or {}).get("CBE") or {}
        rows = cbe.get("currencies") or []
    except Exception as exc:                                    # noqa: BLE001
        print("cbe_fx: cannot read knowledge_base (%s) - file left as it is" % exc)
        return 0
    if not rows:
        print("cbe_fx: CBE block is empty - file left as it is")
        return 0

    now = datetime.now(CAIRO)
    currencies = []
    for c in rows:
        code = str(c.get("code") or "").upper()
        buy, sell = str(c.get("buy") or ""), str(c.get("sell") or "")
        if not code or not buy or not sell:
            continue
        currencies.append({"code": code, "name": c.get("name"), "buy": buy, "sell": sell,
                           "requested": code in WANTED})
    if not currencies:
        print("cbe_fx: no usable rows - file left as it is")
        return 0

    payload = {
        "source": "البنك المركزي المصري — أسعار الصرف الرسمية",
        "sourceUrl": SOURCE_URL,
        "sourceTimestamp": cbe.get("timestamp"),
        "rateDate": _rate_date(cbe.get("timestamp")),
        "fetchedAt": now.isoformat(timespec="seconds"),
        "fetchedAtArabic": "%d %s %d - %s" % (now.day, AR_MONTHS[now.month], now.year, now.strftime("%H:%M")),
        "note": "أسعار شراء وبيع منشورة على صفحة البنك المركزي المصري. كل رقم هنا من نفس الصفحة، ووقت آخر قراءة ناجحة مكتوب في fetchedAt.",
        "currencies": currencies,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print("cbe_fx: %d currencies, source stamp %s" % (len(currencies), payload["sourceTimestamp"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
