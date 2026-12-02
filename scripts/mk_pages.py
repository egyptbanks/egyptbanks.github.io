#!/usr/bin/env python3
"""Static per-bank / per-product pages (SEO), generated ONLY from the site's own data JSON (no new numbers).
URLs (AR default, EN under /en/):
  /banks/<bank>/                 /en/banks/<bank>/
  /banks/<bank>/<product-id>/    /en/banks/<bank>/<product-id>/
Preview build writes under preview/ (noindex). Usage: python3 scripts/mk_pages.py [--only BM[:product-id]] [--all]
"""
import json, re, sys, os, html
ROOT = "https://egyptbanks.github.io"
PREVIEW = True            # preview: pages live under /preview/, noindex
BASE = "/preview" if PREVIEW else ""
OUT = "preview" if PREVIEW else "."
NA_AR = "غير متاح"

kb = json.load(open("data/knowledge_base.json", encoding="utf-8"))
ex = json.load(open("data/egp_extra.json", encoding="utf-8"))
usd = json.load(open("data/usd.json", encoding="utf-8"))
EN = json.load(open("preview/en.json", encoding="utf-8"))

# ---- same merge as the live page ----
products = list(kb["products"])
xids = {p["id"] for p in ex["products"]}
products = [p for p in products if p["id"] not in xids] + ex["products"]
for p in products:
    o = ex.get("overrides", {}).get(p["id"])
    if o: p.update(o)
for p in products: p["_cur"] = "EGP"
banks = dict(kb["banks"])
for b, v in ex.get("banks", {}).items():
    banks.setdefault(b, {}).update(v)
for p in usd["products"]:
    p = dict(p); p["_cur"] = "USD"; products.append(p)
SEEN = set(); uniq = []
for p in products:
    k = (p["id"])
    if k in SEEN: continue
    SEEN.add(k); uniq.append(p)
products = uniq

# ---- Arabic -> English (Python port of the site's EN layer) ----
AR_RE = re.compile(r"[\u0600-\u06FF]"); NUM_RE = re.compile(r"\d[\d,\.]*")
MONTHS = {"يناير":"January","فبراير":"February","مارس":"March","أبريل":"April","مايو":"May","يونيو":"June","يوليو":"July","أغسطس":"August","سبتمبر":"September","أكتوبر":"October","نوفمبر":"November","ديسمبر":"December"}
def fill(tpl, nums):
    it = iter(nums); return re.sub(r"#", lambda m: next(it, "#"), tpl)
def tr(s):
    if not s or not AR_RE.search(s): return s
    core = s.strip()
    if core in EN: return EN[core]
    nums = NUM_RE.findall(core); masked = NUM_RE.sub("#", core)
    if masked in EN: return fill(EN[masked], nums)
    m = re.match(r"^([^:]{2,40}):\s*(.*?)(\s*↗)?$", core)
    if m and m.group(1) in EN.get("__prefix", {}) and m.group(2):
        return EN["__prefix"][m.group(1)] + ": " + tr(m.group(2)) + (" ↗" if m.group(3) else "")
    parts = re.split(r"(\s[—•|]\s|\s/\s|،\s?)", core)
    if len(parts) > 1:
        return "".join((", " if p.strip() == "،" else p) if re.fullmatch(r"\s[—•|]\s|\s/\s|،\s?", p) else tr(p) for p in parts)
    t = core
    for k, v in MONTHS.items(): t = t.replace(k, v)
    for k in sorted(EN.get("__glossary", {}), key=len, reverse=True):
        if k in t: t = t.replace(k, EN["__glossary"][k])
    return t

CAT = {"certificates": ("شهادات الادخار", "Savings certificates"), "deposits": ("الودائع", "Deposits"), "accounts": ("حسابات الادخار والتوفير", "Savings accounts")}
CATS1 = {"certificates": ("شهادة ادخار", "Savings certificate"), "deposits": ("وديعة", "Deposit"), "accounts": ("حساب ادخار", "Savings account")}
UI = {
 "ar": {"home": "الرئيسية", "banks": "البنوك", "facts": "بيانات المنتج", "rate": "العائد", "dur": "المدة", "payout": "دورية الصرف", "min": "الحد الأدنى", "red": "الاسترداد", "fees": "الرسوم الدورية",
        "tiers": "العائد حسب الشريحة / المدة", "notes": "ملاحظات", "src": "المصدر", "rev": "تاريخ المراجعة", "stype": "نوع المصدر", "disc": "هذه الصفحة أداة معلوماتية فقط وليست استشارة مالية أو توصية استثمارية. يُرجى مراجعة البنك قبل اتخاذ قرار الربط أو الاكتتاب.",
        "calc": "احسب العائد المتوقع على مبلغك في الموقع", "allp": "كل منتجات", "usd": "بالدولار الأمريكي", "other": "منتجات أخرى من نفس البنك", "name": "المنتج", "count": "عدد المنتجات المعروضة", "lang": "English", "official": "المصدر الرسمي", "site": "موقع البنوك المصرية"},
 "en": {"home": "Home", "banks": "Banks", "facts": "Product details", "rate": "Rate", "dur": "Term", "payout": "Payout frequency", "min": "Minimum", "red": "Redemption", "fees": "Periodic fees",
        "tiers": "Return by tier / term", "notes": "Notes", "src": "Source", "rev": "Reviewed", "stype": "Source type", "disc": "This page is an informational guide only. It is not financial advice or an investment recommendation. Please check with the bank before deciding to lock in or subscribe.",
        "calc": "Calculate the expected return on your amount on the site", "allp": "All products of", "usd": "In US dollars", "other": "More products from this bank", "name": "Product", "count": "Products listed", "lang": "العربية", "official": "Official source", "site": "Egyptian banks site"},
}
def esc(x): return html.escape(str(x), quote=True)
def L(p, lang, v):  # translate when EN
    return tr(v) if lang == "en" else v
def purl(lang, bank, pid=None):
    return f"{BASE}{'/en' if lang=='en' else ''}/banks/{bank.lower()}/" + (f"{pid}/" if pid else "")
def curl(lang, bank, pid=None):  # canonical = final production URL
    return f"{ROOT}{'/en' if lang=='en' else ''}/banks/{bank.lower()}/" + (f"{pid}/" if pid else "")
def bname(b, lang): return banks[b]["nameEn"] if lang == "en" else banks[b]["nameAr"]

CSS = ("body{margin:0;background:#f7f4f0;color:#2b2326;font-family:'Cairo',system-ui,sans-serif;line-height:1.75}"
 "header.top{background:#6B1530;color:#F6E3A1;padding:14px 18px;display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}"
 "header.top a{color:#F6E3A1;text-decoration:none;font-weight:700}main{max-width:820px;margin:0 auto;padding:18px 14px 40px}"
 "nav.bc{font-size:.85rem;color:#6b5f63;margin-bottom:10px}nav.bc a{color:#6B1530;text-decoration:none}"
 "h1{font-size:1.5rem;color:#6B1530;margin:.2em 0 .4em}h2{font-size:1.1rem;color:#6B1530;margin:1.4em 0 .5em}"
 ".card{background:#fff;border:1px solid #e6dcd3;border-radius:16px;padding:14px 16px;margin:12px 0}"
 ".chip{display:inline-block;background:#fbf3d8;border:1px solid #e3cf8a;color:#6B1530;border-radius:999px;padding:2px 12px;font-size:.82rem;font-weight:700;margin:2px 0 2px 6px}"
 "[dir=rtl] .chip{margin:2px 6px 2px 0}.rate{font-size:1.6rem;font-weight:800;color:#6B1530}"
 "table{width:100%;border-collapse:collapse}td,th{padding:8px 6px;border-bottom:1px solid #eee5dc;text-align:start;vertical-align:top}th{color:#6b5f63;font-weight:600;width:38%}"
 "table.list th{width:auto;background:#faf6f1}a{color:#6B1530}.disc{font-size:.85rem;color:#6b5f63}.logo{height:44px;vertical-align:middle;margin-inline-end:10px;background:#fff;border-radius:8px;border:1px solid #eee}"
 ".btn{display:inline-block;background:#6B1530;color:#F6E3A1;border-radius:12px;padding:8px 16px;text-decoration:none;font-weight:700}")

def shell(lang, title, desc, path_ar, path_en, canon, body, jsonld, preview=PREVIEW):
    d = "rtl" if lang == "ar" else "ltr"
    ui = UI[lang]
    other = "en" if lang == "ar" else "ar"
    alt = {"ar": path_ar, "en": path_en}
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{d}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{'<meta name="robots" content="noindex,nofollow">' if preview else '<meta name="robots" content="index,follow,max-image-preview:large">'}
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="ar" href="{ROOT}{path_ar}">
<link rel="alternate" hreflang="en" href="{ROOT}{path_en}">
<link rel="alternate" hreflang="x-default" href="{ROOT}{path_ar}">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{ROOT}/assets/og-image.png"><meta property="og:locale" content="{'ar_EG' if lang=='ar' else 'en_US'}">
<link href="/assets/fonts/cairo.css" rel="stylesheet">
<style>{CSS}</style>
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
</head>
<body>
<header class="top"><a href="{BASE}{'/en' if lang=='en' else ''}/">{esc(ui['site'])}</a><a href="{BASE}{alt[other]}" hreflang="{other}">{esc(ui['lang'])}</a></header>
<main>
{body}
<p class="disc">{esc(ui['disc'])}</p>
</main>
</body>
</html>
"""

def ld(lang, crumbs, title, desc, url):
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": title, "description": desc, "url": url, "inLanguage": lang},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]}]}

def crumbs_html(items):
    return '<nav class="bc">' + " › ".join(f'<a href="{u}">{esc(n)}</a>' if u else esc(n) for n, u in items) + "</nav>"

def product_page(p, lang):
    ui = UI[lang]; b = p["bankId"]; bn = bname(b, lang)
    name = L(p, lang, p["name"]); cat = CAT[p["category"]][1 if lang == "en" else 0]
    cat1 = CATS1[p["category"]][1 if lang == "en" else 0]
    rate = L(p, lang, p["rateDisplay"]); dur = L(p, lang, p["duration"]); pay = L(p, lang, p["payout"]); mn = L(p, lang, p["minAmount"])
    rev = L(p, lang, p["reviewedDate"]); srcl = L(p, lang, p["sourceLabel"]); stype = L(p, lang, p["sourceType"])
    red = L(p, lang, p.get("redemption") or NA_AR); fees = L(p, lang, p.get("periodicFees") or NA_AR)
    if lang == "en":
        title = f"{name} - {bn} | Egyptian banks savings rates"
        desc = f"{name} at {bn}: {rate}. Term: {dur}. Minimum: {mn}. Reviewed {rev} from the official source."
    else:
        title = f"{name} - {bn} | أسعار الادخار في البنوك المصرية"
        desc = f"{name} من {bn}: {rate}. المدة: {dur}. الحد الأدنى: {mn}. مراجعة {rev} من المصدر الرسمي."
    desc = re.sub(r"\s+", " ", desc)[:300]
    rows = [(ui["rate"], f'<span class="rate">{esc(rate)}</span>'), (ui["dur"], esc(dur)), (ui["payout"], esc(pay)), (ui["min"], esc(mn)), (ui["red"], esc(red))]
    if p.get("periodicFees") and p["periodicFees"] != "غير متاح في المصدر": rows.append((ui["fees"], esc(fees)))
    facts = "".join(f"<tr><th>{esc(k)}</th><td>{v}</td></tr>" for k, v in rows)
    tiers = ""
    if p.get("tiers"):
        tiers = f'<h2>{esc(ui["tiers"])}</h2><div class="card"><table class="list">' + "".join(
            f"<tr><td>{esc(L(p, lang, t.get('label','')))}</td><td>{esc(L(p, lang, t.get('rate','')))}</td></tr>" for t in p["tiers"]) + "</table></div>"
    notes = ""
    if p.get("notes"):
        notes = f'<h2>{esc(ui["notes"])}</h2><div class="card"><ul>' + "".join(f"<li>{esc(L(p, lang, n))}</li>" for n in p["notes"]) + "</ul></div>"
    src = f'<a href="{esc(p["sourceUrl"])}" target="_blank" rel="noopener noreferrer">{esc(srcl)} ↗</a>'
    chips = f'<span class="chip">{esc(cat1)}</span><span class="chip">{esc(L(p, lang, p["rateTypeLabel"]))}</span>' + (f'<span class="chip">{esc(ui["usd"])}</span>' if p["_cur"] == "USD" else "")
    sib = [q for q in products if q["bankId"] == b and q["category"] == p["category"] and q["id"] != p["id"]][:6]
    more = ""
    if sib:
        more = f'<h2>{esc(ui["other"])}</h2><div class="card"><ul>' + "".join(
            f'<li><a href="{purl(lang, b, q["id"])}">{esc(L(q, lang, q["name"]))}</a></li>' for q in sib) + f'</ul><p><a href="{purl(lang, b)}">{esc(ui["allp"])} {esc(bn)}</a></p></div>'
    logo = f'<img class="logo" src="/{esc(banks[b]["logoUrl"])}" alt="{esc(bn)}" width="44" height="44">' if banks[b].get("logoUrl") else ""
    bc = [(ui["home"], f"{BASE}{'/en' if lang=='en' else ''}/"), (bn, purl(lang, b)), (name, None)]
    body = (crumbs_html(bc) + f"<h1>{logo}{esc(name)}</h1><p>{chips}</p>"
            f'<div class="card"><table>{facts}</table></div>{tiers}{notes}'
            f'<h2>{esc(ui["src"])}</h2><div class="card"><p>{src}</p><p>{esc(ui["stype"])}: {esc(stype)}<br>{esc(ui["rev"])}: {esc(rev)}</p></div>'
            f'{more}<p><a class="btn" href="{BASE}{"/en" if lang=="en" else ""}/">{esc(ui["calc"])}</a></p>')
    canon = curl(lang, b, p["id"])
    jl = ld(lang, [(n, ROOT + (u or "")[len(BASE):] if u else canon) for n, u in bc], title, desc, canon)
    return shell(lang, title, desc, f"/banks/{b.lower()}/{p['id']}/", f"/en/banks/{b.lower()}/{p['id']}/", canon, body, jl)

def bank_page(b, lang):
    ui = UI[lang]; bn = bname(b, lang)
    ps = [p for p in products if p["bankId"] == b]
    title = f"{bn}: " + ("savings certificates, deposits and savings accounts - rates | Egyptian banks" if lang == "en" else "شهادات الادخار والودائع وحسابات التوفير - الأسعار | البنوك المصرية")
    n = len(ps)
    desc = (f"Rates of {n} savings products at {bn} (certificates, deposits, savings accounts), each checked against the bank's official source." if lang == "en"
            else f"أسعار {n} منتجاً ادخارياً في {bn} (شهادات وودائع وحسابات توفير)، كل منها مراجع من المصدر الرسمي للبنك.")
    secs = ""
    for c in ("certificates", "deposits", "accounts"):
        cp = [p for p in ps if p["category"] == c]
        if not cp: continue
        secs += f'<h2>{esc(CAT[c][1 if lang=="en" else 0])}</h2><div class="card"><table class="list"><tr><th>{esc(ui["name"])}</th><th>{esc(ui["rate"])}</th><th>{esc(ui["dur"])}</th><th>{esc(ui["min"])}</th></tr>'
        for p in cp:
            cur = f' ({esc(ui["usd"])})' if p["_cur"] == "USD" else ""
            secs += (f'<tr><td><a href="{purl(lang, b, p["id"])}">{esc(L(p, lang, p["name"]))}</a>{cur}</td><td>{esc(L(p, lang, p["rateDisplay"]))}</td>'
                     f'<td>{esc(L(p, lang, p["duration"]))}</td><td>{esc(L(p, lang, p["minAmount"]))}</td></tr>')
        secs += "</table></div>"
    logo = f'<img class="logo" src="/{esc(banks[b]["logoUrl"])}" alt="{esc(bn)}" width="44" height="44">' if banks[b].get("logoUrl") else ""
    bc = [(ui["home"], f"{BASE}{'/en' if lang=='en' else ''}/"), (bn, None)]
    revs = sorted({p["reviewedDate"] for p in ps})
    body = crumbs_html(bc) + f"<h1>{logo}{esc(bn)}</h1><p>{esc(ui['count'])}: {n}</p>" + secs
    canon = curl(lang, b)
    jl = ld(lang, [(ui["home"], ROOT + ("/en/" if lang == "en" else "/")), (bn, canon)], title, desc, canon)
    return shell(lang, title, desc, f"/banks/{b.lower()}/", f"/en/banks/{b.lower()}/", canon, body, jl)

def write(path, content):
    path = os.path.join(OUT, path.lstrip("/"), "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(content)

def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    todo_b = set(); todo_p = []
    if "--all" in sys.argv:
        todo_b = {p["bankId"] for p in products}; todo_p = products
    elif only:
        for it in only.split(","):
            b, _, pid = it.partition(":")
            todo_b.add(b)
            if pid: todo_p += [p for p in products if p["id"] == pid and p["bankId"] == b]
    for b in sorted(todo_b):
        for lang in ("ar", "en"): write(purl(lang, b)[len(BASE):] if PREVIEW else purl(lang, b), bank_page(b, lang))
    for p in todo_p:
        for lang in ("ar", "en"): write(purl(lang, p["bankId"], p["id"])[len(BASE):] if PREVIEW else purl(lang, p["bankId"], p["id"]), product_page(p, lang))
    print("banks", sorted(todo_b), "products", len(todo_p))

if __name__ == "__main__":
    main()
