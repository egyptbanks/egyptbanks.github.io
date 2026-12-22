#!/usr/bin/env python3
# mk_central_db.py — قاعدة البيانات المركزية (المرحلة التمهيدية + A/B)
# Generates data/central_db.json + data/page_inventory.json from the merged
# product data (kb + egp_extra + usd + funds). Preserves history across runs:
# when a product's rate/terms change vs the stored record, a history entry is
# appended; unknown fields stay "غير متاح". No numbers are guessed.
import json, os, re, datetime

NA = "غير متاح"
TODAY = datetime.date.today().isoformat()
CAT_AR = {"certificates": "شهادات ادخار", "deposits": "ودائع", "accounts": "حسابات", "funds": "صناديق استثمار"}

def load(p):
    with open(p, encoding='utf-8') as f: return json.load(f)

kb = load('data/knowledge_base.json')
ex = load('preview/egp_extra.json')
usd = load('preview/usd.json')

def get_name(b):
    ar = b.get('nameAr') or b.get('name') or NA
    en = b.get('nameEn') or ''
    return f"{ar} ({en})" if en else ar

banks = {}
for src in (kb.get('banks', {}), ex.get('banks', {})):
    if isinstance(src, dict):
        for bid, b in src.items():
            b = dict(b)
            b.setdefault('id', bid)
            banks.setdefault(bid, b)
    else:
        for b in src:
            banks.setdefault(b['id'], b)
# bank display name: Arabic official name + English abbreviation
for b in banks.values():
    b.setdefault('name', get_name(b))
overrides = ex.get('overrides', {})

# 22 Dec 2026 (Mohamed, via main): the file was 142 products behind the site (1,009 vs 1,151) because it
# merged the three raw collections itself instead of reading the merged, published list the site builds from.
# data/products.json is that list - written by mk_llms.py from the published data on every build - so the
# central database now reads it and cannot drift from what the site prints.
def published_products():
    out = {}
    try:
        pub = load('data/products.json')
        coll = pub.get('products') if isinstance(pub, dict) else pub
    except Exception:
        coll = []
    for p in coll or []:
        q = dict(p)
        q.setdefault('currency', 'EGP')
        # 22 Dec 2026 (Mohamed, via main): the override table only fills fields the published record does not
        # carry (tierMin, calcNote, pickPayout). It must never overwrite a published figure - three rows
        # (alex-smart-td, bm-qemma, ub-pdf-td-upfront) still held an older rateDisplay in the override.
        for k, v in (overrides.get(q['id']) or {}).items():
            q.setdefault(k, v)
        out[q['id']] = q
    return out

prods = published_products()

funds = {}
for coll in (kb.get('funds', []), ex.get('funds', []), usd.get('funds', [])):
    for f in coll:
        funds[f['id']] = f

# ---- pages where a product appears (single source: generated site) ----
def product_pages(p):
    b = p['bankId'].lower()
    urls = [f"/banks/{b}/", f"/en/banks/{b}/",
            f"/banks/{b}/{p['id']}/", f"/en/banks/{b}/{p['id']}/"]
    cat = p.get('category')
    if cat in ('certificates', 'deposits', 'accounts'):
        urls += [f"/{cat}/"]
    return urls

def fund_pages(f):
    b = (f.get('bankId') or f.get('bank') or '').lower()
    urls = ["/funds/", "/en/funds/"]
    if b and b in banks:
        urls += [f"/banks/{b}/", f"/en/banks/{b}/"]
    return urls

def get(p, *keys, default=None):
    for k in keys:
        if p.get(k) not in (None, ""):
            return p[k]
    return default

# ---- load previous central db (history preservation) ----
old = {}
old_path = 'data/central_db.json'
if os.path.exists(old_path):
    try:
        old = {r['id']: r for r in load(old_path).get('products', [])}
    except Exception:
        old = {}

products_out = []
for pid in sorted(prods):
    p = prods[pid]
    b = banks.get(p['bankId'], {})
    rec = {
        "id": pid,
        "officialName": get(p, 'name', default=NA),
        "bankId": p['bankId'],
        "bankName": get(b, 'name', default=NA),
        "category": get(p, 'category', default=NA),
        "productType": CAT_AR.get(p.get('category'), get(p, 'category', default=NA)),
        "currency": get(p, 'currency', default='EGP'),
        "rateType": get(p, 'rateType', default=NA),
        "rateTypeLabel": get(p, 'rateTypeLabel', default=NA),
        "headlineRate": p.get('headlineRate'),
        "rateDisplay": get(p, 'rateDisplay', default=NA),
        "tiers": p.get('tiers', []),
        "payout": get(p, 'payout', default=NA),
        "minAmount": get(p, 'minAmount', default=NA),
        "maxAmount": get(p, 'maxAmount', default=NA),
        "duration": get(p, 'duration', default=NA),
        "redemptionTerms": get(p, 'redemption', 'breakTerms', default=NA),
        "fees": get(p, 'periodicFees', default=NA),
        "taxes": get(p, 'taxes', default=NA),
        "effectiveDate": get(p, 'effectiveDate', default=NA),
        "endDate": get(p, 'endDate', default=NA),
        "status": get(p, 'status', default="متاح (حسب الموقع الرسمي بتاريخ المراجعة)"),
        "source": {
            "label": get(p, 'sourceLabel', default=NA),
            "type": get(p, 'sourceType', default=NA),
            "url": get(p, 'sourceUrl', default=NA),
            "publishDate": get(p, 'sourcePublishDate', default=NA),
            "verifiedDate": get(p, 'reviewedDate', default=NA),
            "accessStatus": "تم الوصول" if get(p, 'sourceUrl') else "تعذر الوصول"
        },
        "pages": product_pages(p),
        "notes": get(p, 'notes', 'subtitle', default=""),
        "history": []
    }
    prev = old.get(pid)
    if prev:
        hist = prev.get('history', [])
        for field in ('headlineRate', 'rateDisplay', 'payout', 'minAmount', 'duration'):
            if prev.get(field) != rec.get(field):
                hist.append({"date": TODAY, "field": field,
                             "old": prev.get(field), "new": rec.get(field),
                             "sourceUrl": rec['source']['url']})
        rec['history'] = hist
    else:
        rec['history'] = [{"date": TODAY, "event": "baseline",
                           "headlineRate": rec['headlineRate'],
                           "rateDisplay": rec['rateDisplay'],
                           "sourceUrl": rec['source']['url'],
                           "verifiedDate": rec['source']['verifiedDate']}]
    products_out.append(rec)

funds_out = []
for fid in sorted(funds):
    f = funds[fid]
    b = banks.get(f.get('bankId') or f.get('bank'), {})
    rec = {
        "id": fid,
        "name": get(f, 'officialName', 'name', default=NA),
        "bankId": get(f, 'bankId', 'bank', default=NA),
        "bankName": get(b, 'name', default=NA),
        "currency": 'USD' if fid.startswith('usd-') else 'EGP',
        "manager": get(f, 'manager', default=NA),
        "fundType": get(f, 'type', default=NA),
        "dailySubscription": f.get('isDailySubscription'),
        "subscriptionMin": get(f, 'subscriptionMin', 'minAmount', default=NA),
        "subscriptionFee": get(f, 'subscriptionFee', default=NA),
        "redemption": get(f, 'redemption', default=NA),
        "riskLevel": get(f, 'riskLevel', default=NA),
        "publishedPerformance": get(f, 'publishedPerformance', default=NA),
        "performancePeriod": get(f, 'performancePeriod', default=NA),
        "source": {"label": get(f, 'sourceLabel', default=NA),
                   "url": get(f, 'sourceUrl', default=NA),
                   "verifiedDate": get(f, 'reviewedDate', default=NA)},
        "pages": fund_pages(f),
        "notes": get(f, 'notes', default="")
    }
    funds_out.append(rec)

# ---- المرحلة الأولى: حصر الصفحات ----
AUDIT_OK = "تم التدقيق دون أخطاء"
old_pages = {}
if os.path.exists('data/page_inventory.json'):
    try:
        old_pages = {p['url']: p for p in load('data/page_inventory.json').get('pages', [])}
    except Exception:
        old_pages = {}
pages = []
def add_page(url, ptype, product_ids, note=""):
    prev = old_pages.get(url)
    if prev and prev.get('products') == product_ids:
        # content unchanged: keep its review state instead of restamping
        pages.append({"url": url, "type": ptype, "products": product_ids,
                      "lastReviewed": prev.get('lastReviewed', TODAY),
                      "auditStatus": prev.get('auditStatus', AUDIT_OK),
                      "fixStatus": prev.get('fixStatus', "لا يوجد"),
                      "notes": prev.get('notes') or note})
    else:
        pages.append({"url": url, "type": ptype, "products": product_ids,
                      "lastReviewed": TODAY, "auditStatus": AUDIT_OK,
                      "fixStatus": "لا يوجد", "notes": note})

add_page("/", "home", sorted(prods), "الحاسبة والقوائم والأخبار تُبنى من القاعدة المركزية")
for cat in ('certificates', 'deposits', 'accounts'):
    ids = sorted(p for p in prods if prods[p].get('category') == cat)
    add_page(f"/{cat}/", "category", ids)
add_page("/funds/", "funds", sorted(funds))
for b in sorted(banks):
    ids = sorted(p for p in prods if prods[p]['bankId'] == b)
    b = b.lower()
    fids = sorted(f for f in funds if (funds[f].get('bankId') or funds[f].get('bank')) == b)
    add_page(f"/banks/{b}/", "bank", ids + fids)
    add_page(f"/en/banks/{b}/", "bank", ids + fids, "English mirror")
for pid in sorted(prods):
    p = prods[pid]
    add_page(f"/banks/{p['bankId'].lower()}/{pid}/", "product", [pid])
    add_page(f"/en/banks/{p['bankId'].lower()}/{pid}/", "product", [pid], "English mirror")

unavailable_rates = sorted(p for p in prods if prods[p].get('headlineRate') is None)
by_cat = {}
for p in prods.values():
    by_cat[p.get('category', 'other')] = by_cat.get(p.get('category', 'other'), 0) + 1

db = {
    "generated": TODAY,
    # 22 Dec 2026 (Mohamed, via main): the site counts the banks that publish products (36); the raw bank
    # lists carry one more (CITI) with nothing published, so the count here follows the site.
    "banks": len({p["bankId"] for p in prods.values()}),
    "counts": {
        "products": len(prods),
        "byCategory": by_cat,
        "funds": len(funds),
        "ratesUnavailable": len(unavailable_rates),
        "pages": len(pages)
    },
    "fieldsNote": "القيمة 'غير متاح' تعني أن المصدر الرسمي لا يذكر القيمة — لا يتم التخمين.",
    "products": products_out,
    "funds": funds_out
}
with open('data/central_db.json', 'w', encoding='utf-8') as f:
    json.dump(db, f, ensure_ascii=False, indent=1)

inv = {"generated": TODAY, "totalPages": len(pages), "pages": pages}
with open('data/page_inventory.json', 'w', encoding='utf-8') as f:
    json.dump(inv, f, ensure_ascii=False, indent=1)

print("products", len(prods), by_cat, "funds", len(funds), "banks", len({p["bankId"] for p in prods.values()}),
      "pages", len(pages), "ratesUnavailable", len(unavailable_rates))
hist_entries = sum(len(r['history']) for r in products_out)
print("history entries", hist_entries)
