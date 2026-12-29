#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني chunks الـ RAG من بيانات الموقع نفسها.

كل منتج = chunk واحد فيه كل اللي الزائر بيسأل عنه (البنك، النوع، العائد، المدة،
دورية الصرف، الحد الأدنى، الشريحة، المصدر، تاريخ المراجعة)، وكل صفحة/موضوع = chunk.

التشغيل: python3 scripts/rag/build_chunks.py
الناتج: worker/data/chunks.jsonl  (سطر JSON لكل chunk) + worker/data/meta.json
"""
import json
import os
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_DIR = os.path.join(ROOT, "worker", "data")
SITE_DIR = os.path.join(ROOT, "rag")

CAT_AR = {"certificates": "شهادة", "deposits": "وديعة", "accounts": "حساب", "funds": "صندوق"}
CUR_AR = {"EGP": "الجنيه المصري", "USD": "الدولار الأمريكي", "EUR": "اليورو", "GBP": "الجنيه الإسترليني",
          "SAR": "الريال السعودي", "AED": "الدرهم الإماراتي", "AUD": "الدولار الأسترالي", "QAR": "الريال القطري"}


def load(name):
    p = os.path.join(ROOT, "data", name)
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def norm_prod(p, bank_ar, cur, bank_en=""):
    """يحوّل منتج من أي ملف لشكل واحد."""
    name = p.get("name") or p.get("nameAr") or ""
    rate = p.get("rateDisplay") or (f"{p['headlineRate']:.2f}%" if isinstance(p.get("headlineRate"), (int, float)) else None)
    if not rate and p.get("headlineRate") is not None:
        rate = str(p.get("headlineRate")) + "%"
    return {
        "id": p.get("id"),
        "bank": bank_ar,
        "bankEn": bank_en,
        "bankId": p.get("bankId"),
        "cat": p.get("category") or "certificates",
        "name": name,
        "rate": rate,
        "rateType": p.get("rateType"),
        "duration": p.get("duration"),
        "payout": p.get("payout"),
        "min": p.get("minAmount"),
        "segment": p.get("segment"),
        "islamic": bool(p.get("islamic")),
        "cur": cur,
        "source": p.get("sourceLabel"),
        "sourceUrl": p.get("sourceUrl"),
        "reviewed": p.get("reviewedDate"),
        "page": "/banks/%s/%s/" % (str(p.get("bankId", "")).lower(), p.get("id")),
        "notes": p.get("notes") or [],
        "tiers": p.get("tiers"),
        "redemption": p.get("redemption") or p.get("breakPenalty"),
    }


def sentence(c):
    bits = []
    bits.append(f"{c['name']} — {c['bank']}")
    bits.append(CAT_AR.get(c["cat"], c["cat"]))
    if c.get("rate"):
        bits.append("العائد: " + str(c["rate"]))
    if c.get("duration"):
        bits.append("المدة: " + str(c["duration"]))
    if c.get("payout"):
        bits.append("دورية الصرف: " + str(c["payout"]))
    if c.get("min"):
        bits.append("الحد الأدنى: " + str(c["min"]))
    if c.get("segment"):
        bits.append("الشريحة: " + str(c["segment"]))
    if c.get("cur") and c["cur"] != "EGP":
        bits.append("العملة: " + CUR_AR.get(c["cur"], c["cur"]))
    if c.get("islamic"):
        bits.append("إسلامي")
    if c.get("redemption"):
        bits.append("الاسترداد قبل الميعاد: " + str(c["redemption"]))
    if c.get("source"):
        bits.append("المصدر: " + str(c["source"]))
    if c.get("reviewed"):
        bits.append("تاريخ المراجعة: " + str(c["reviewed"]))
    return "، ".join(bits) + "."


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    # المصدر الأساسي لكل منتج: products.json — نفس الملف اللي الموقع بيبني منه الصفحات.
    # أي نص عائد/مدة/حد أدنى/دورية صرف في الكوربس لازم يطلع منه حرفيًا.
    pj = load("products.json")
    kb = load("knowledge_base.json")
    ex = load("egp_extra.json")
    usd = load("usd.json")
    fx = load("fx.json")

    banks = {k: v.get("nameAr") or k for k, v in (kb.get("banks") or {}).items()}
    banks_en = {k: (v.get("nameEn") or "") for k, v in (kb.get("banks") or {}).items()}
    for k, v in (ex.get("banks") or {}).items():
        banks[k] = v.get("nameAr") or banks.get(k, k)
    for k, v in (usd.get("banks") or {}).items():
        banks[k] = v.get("nameAr") or banks.get(k, k)
        banks_en[k] = banks_en.get(k) or (v.get("nameEn") or "")
    # أسماء البنوك من products.json (نفس اللي الموقع بيستخدمه في الصفحات)
    for b in (pj.get("banks") or []):
        if b.get("id"):
            banks[b["id"]] = b.get("nameAr") or banks.get(b["id"], b["id"])
            banks_en[b["id"]] = b.get("nameEn") or banks_en.get(b["id"], "")

    prods = {}
    for p in kb.get("products", []):
        prods[p["id"]] = dict(p)
    for p in ex.get("products", []):
        prods[p["id"]] = dict(p)
    for pid, ov in (ex.get("overrides") or {}).items():
        if pid in prods:
            prods[pid].update(ov)

    # كل التفاصيل الإضافية (الشريحة، الاسترداد، الملاحظات) بتتجمّع من الملفات التانية بمفتاح المنتج
    for p in usd.get("products", []):
        prods.setdefault(p["id"], dict(p))
    for p in fx.get("products", []):
        prods.setdefault(p["id"], dict(p))

    rows = []
    seen = set()
    # 1) products.json هو المصدر الأساسي — نفس الأرقام والنصوص اللي على الصفحات
    for p in (pj.get("products") or []):
        pid = p.get("id")
        if not pid:
            continue
        seen.add(pid)
        cur = str(p.get("currency") or "EGP").upper()
        row = norm_prod(p, banks.get(p.get("bankId"), p.get("bankId")), cur, banks_en.get(p.get("bankId"), ""))
        sec = prods.get(pid) or {}
        if not row.get("segment") and sec.get("segment"):
            row["segment"] = sec.get("segment")
        if not row.get("redemption") and (sec.get("redemption") or sec.get("breakPenalty")):
            row["redemption"] = sec.get("redemption") or sec.get("breakPenalty")
        if not row.get("notes") and sec.get("notes"):
            row["notes"] = sec.get("notes")
        if not row.get("tiers") and sec.get("tiers"):
            row["tiers"] = sec.get("tiers")
        rows.append(row)
    # 2) احتياطي: أي منتج في الملفات التانية ومش في products.json
    for pid, p in prods.items():
        if pid in seen:
            continue
        rows.append(norm_prod(p, banks.get(p.get("bankId"), p.get("bankId")), "EGP", banks_en.get(p.get("bankId"), "")))

    chunks = []
    for c in rows:
        if not c["name"]:
            continue
        chunks.append({
            "id": "p:" + str(c["id"]),
            "kind": "product",
            "text": sentence(c),
            "meta": {k: c[k] for k in ("id", "bank", "bankEn", "bankId", "cat", "name", "rate", "duration", "payout",
                                        "min", "segment", "cur", "source", "sourceUrl", "reviewed", "page", "tiers")},
        })

    # الصناديق
    for f in list(kb.get("funds", [])) + list(ex.get("funds", [])) + list(usd.get("funds", [])):
        nm = f.get("officialName") or f.get("name") or f.get("nameAr") or ""
        if not nm:
            continue
        bank = banks.get(f.get("bankId") or "", f.get("bankId") or "")
        txt = "صندوق استثمار: " + nm + " — " + str(bank)
        if f.get("type"):
            txt += "، النوع: " + str(f["type"])
        if f.get("manager"):
            txt += "، المدير: " + str(f["manager"])
        if f.get("publishedPerformance"):
            txt += "، الأداء المنشور: " + str(f["publishedPerformance"])
        if f.get("isDailySubscription"):
            txt += "، اكتتاب يومي"
        if f.get("sourceLabel"):
            txt += "، المصدر: " + str(f["sourceLabel"])
        # 29 Dec 2026 (main): the published corpus has to print the document price too, or the bot guard
        # flags the published file as not matching the site data.
        if f.get("navPrice"):
            txt += "، سعر الوثيقة: " + str(f["navPrice"])
        chunks.append({"id": "f:" + str(f.get("id") or nm), "kind": "fund", "text": txt + ".",
                       "meta": {"name": nm, "bank": bank, "source": f.get("sourceLabel"),
                                "sourceUrl": f.get("sourceUrl"), "reviewed": f.get("reviewedDate"),
                                "navPrice": f.get("navPrice")}})

    # البنك المركزي
    cbe = kb.get("cbeNote") or {}
    if cbe:
        t = "أسعار البنك المركزي المصري: " + str(cbe.get("changeSummary") or "")
        for label, key in (("عائد الإيداع", "depositRate"), ("عائد الإقراض", "lendingRate"),
                           ("العملية الرئيسية", "mainOperation"), ("معدل الخصم", "discountRate")):
            if cbe.get(key):
                t += f"، {label}: {cbe[key]}"
        if cbe.get("decisionDate"):
            t += "، تاريخ القرار: " + str(cbe["decisionDate"])
        chunks.append({"id": "cbe:rates", "kind": "cbe", "text": t + ".",
                       "meta": {"source": "بيان البنك المركزي المصري", "sourceUrl": cbe.get("sourceUrl")}})

    # أسعار العملات — شانك لكل عملة من أسعار البنك المركزي المصري المنشورة (data/cbe_fx.json).
    # 21 Dec 2026 (main, via the bot agent): the published corpus already carried these 18 chunks, but
    # their meta had no buy/sell, so anything that rebuilt the corpus from rag/chunks.json answered
    # «شراء undefined» to currency questions (it happened twice today). Each chunk now carries buy,
    # sell, rateDate and fetchedAt, and is built from the CBE file the site's own FX pages use.
    cbe_fx = load("cbe_fx.json") if os.path.exists(os.path.join(ROOT, "data", "cbe_fx.json")) else {}
    fx_date = cbe_fx.get("rateDate") or ""
    fx_fetch = cbe_fx.get("fetchedAt") or ""
    fx_src = cbe_fx.get("sourceUrl") or ""
    fx_srcname = cbe_fx.get("source") or "البنك المركزي المصري"
    for c in (cbe_fx.get("currencies") or []):
        code = str(c.get("code") or "").upper()
        if not code:
            continue
        buy = c.get("buy")
        sell = c.get("sell")
        t = ("سعر " + str(c.get("name") or code) + " (" + code + ") مقابل الجنيه المصري عند البنك المركزي المصري: "
             "شراء " + str(buy) + " وبيع " + str(sell))
        if fx_date:
            t += "، سعر " + fx_date
        if fx_fetch:
            t += "، آخر قراءة " + fx_fetch
        chunks.append({"id": "fx:" + code, "kind": "fx", "text": t + ".",
                       "meta": {"code": code, "name": c.get("name"), "buy": buy, "sell": sell,
                                "rateDate": fx_date, "fetchedAt": fx_fetch,
                                "source": fx_srcname, "sourceUrl": fx_src}})

    # موضوعات ثابتة عن الموقع نفسه (حقائق من بنية البيانات، مش آراء)
    n_banks = len({c["meta"].get("bankId") for c in chunks if c["kind"] == "product"})
    n_prod = len([c for c in chunks if c["kind"] == "product"])
    topics = [
        ("site:coverage", f"الموقع يغطي {n_banks} بنكًا و{n_prod} منتج ادخار (شهادات وودائع وحسابات وصناديق) في مصر، والأرقام منشورة من صفحات البنوك الرسمية، ولكل منتج مصدره وتاريخ مراجعته."),
        ("site:how", "البوت بيجاوب من بيانات الموقع فقط: بيرشّح المنتجات على البنك والنوع والمدة ودورية الصرف والمبلغ، ويرتّبها بالعائد. لو المعلومة مش موجودة في البيانات بيقول «غير متاح في المصدر» ولا يخمّن رقم."),
        ("site:currencies", "الموقع فيه منتجات بالجنيه المصري وبالدولار الأمريكي، وصفحة العملات بتعرض اليورو والجنيه الإسترليني والريال السعودي والدرهم والريال القطري والدولار الأسترالي بأسعار البنوك."),
        ("site:ranking", "الترتيب في الموقع بحسب العائد السنوي المنشور؛ ولما يكون في متوسط عائد على المدة بيستخدم المتوسط، وبيوضّح أساس الترتيب مع كل رقم."),
        ("site:redemption", "شروط الاسترداد قبل الميعاد مكتوبة في صفحة كل منتج لو البنك ناشرها؛ ولو مش منشورة بيقول «غير متاح في المصدر»."),
        ("site:segment", "المصادر المنشورة في الموقع أسعار أفراد؛ الشريحة مكتوبة على المنتج لو البنك حددها، ومفيش أسعار شركات منفصلة في البيانات."),
    ]
    for cid, txt in topics:
        chunks.append({"id": cid, "kind": "topic", "text": txt, "meta": {"source": "بيانات الموقع"}})

    with open(os.path.join(OUT_DIR, "chunks.jsonl"), "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    # نسخة JSON تخدمها الصفحة نفسها: /rag/chunks.json (الـ Worker بيقرأها ويحفظها في الكاش)
    os.makedirs(SITE_DIR, exist_ok=True)
    with open(os.path.join(SITE_DIR, "chunks.json"), "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, separators=(",", ":"))
    meta = {"built": datetime.now().strftime("%Y-%m-%d"), "chunks": len(chunks),
            "products": n_prod, "banks": n_banks,
            "kinds": {k: sum(1 for c in chunks if c["kind"] == k) for k in ("product", "fund", "cbe", "fx", "topic")}}
    with open(os.path.join(OUT_DIR, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
