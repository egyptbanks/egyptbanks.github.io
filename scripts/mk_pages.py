#!/usr/bin/env python3
"""Static per-bank / per-product pages (SEO), generated ONLY from the site's own data JSON (no new numbers).
URLs (AR default, EN under /en/):
  /banks/<bank>/                 /en/banks/<bank>/
  /banks/<bank>/<product-id>/    /en/banks/<bank>/<product-id>/
Preview build writes under preview/ (noindex). Usage: python3 scripts/mk_pages.py [--only BM[:product-id]] [--all]
"""
import json, re, sys, os, html

# 22 Dec 2026 (Mohamed, via main): the pages read data/products.json, which is merged from knowledge_base +
# egp_extra by mk_llms.py. A correction applied to egp_extra (a source date, a rate) never reached the pages
# until someone remembered to run mk_llms, so the same product showed two different review dates on the site.
# The merge is now part of the page build itself.
if os.environ.get("EB_SKIP_LLMS") != "1":
    import subprocess as _sp
    _r = _sp.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "mk_llms.py"), "--tree", "data"],
                 capture_output=True, text=True)
    if _r.returncode != 0:
        raise SystemExit("mk_llms failed: " + (_r.stderr or _r.stdout)[-400:])

from urllib.parse import quote
# 19 Dec 2026 (Mohamed, via main): the «اسأل الموقع» assistant ships on every page now, from one block
# (scripts/qa_widget.html) so the home page and the generated pages can never drift apart.
import qa_widget
import install_bar

# 22 Dec 2026 (Mohamed, via main): every JS/CSS reference carries ?v=<content hash> so a publish breaks the
# browser cache by itself (scripts/asset_ver.py). Applied to both trees after the pages are written.
import asset_ver as _asset_ver

ROOT = "https://egyptbanks.github.io"
PREVIEW = "--prod" not in sys.argv   # default preview: pages live under /preview/, noindex. --prod builds the production tree (root); 14 Dec 2026 (Mohamed, via main): every product page is indexable, including cards with no published rate.
BASE = "/preview" if PREVIEW else ""
OUT = "preview" if PREVIEW else "."
NA_AR = "غير متاح في المصدر"
# 23 Dec 2026 (Mohamed's rule, via main): every source line has to show its date. 896 of the 1,151 rows cite a
# page that prints no date at all, so those say «غير مؤرخ» instead of leaving the visitor to assume a date.
_SRC_DATE = re.compile(r"\d{4}|\d{1,2}\s+(?:يناير|فبراير|مارس|أبريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر)|(?:January|February|March|April|May|June|July|August|September|October|November|December)")
def src_undated(lang, label):
    label = label or ""
    if label and not _SRC_DATE.search(label):
        return label + (" (غير مؤرخ)" if lang == "ar" else " (undated)")
    return label

_kbpath = "data/knowledge_base.json"
if PREVIEW and os.path.exists("preview/knowledge_base.json"):
    _kbpath = "preview/knowledge_base.json"   # 13 Dec 2026: the preview tree gets its own copy so staged rows never touch the live build
kb = json.load(open(_kbpath, encoding="utf-8"))
_D = "preview" if PREVIEW else "data"   # preview reads the staged copies (publish.py copies them to data/)
ex = json.load(open(f"{_D}/egp_extra.json", encoding="utf-8"))
# 1 Jan 2027 (Mohamed, via main): a manual build skipped scripts/mk_bank_slices.py and shipped corrected rows in
# the list while data/egp_extra/<BANK>.json still printed the old rate. The slices are checked against the
# published list here, before anything is written - a stale slice stops the build.
if not PREVIEW:
    sys.path.insert(0, "scripts")
    import slice_gate as _slice_gate
    if _slice_gate.main(["--quiet"]) != 0:
        raise SystemExit("build stopped: per-bank slices disagree with the published list")
usd = json.load(open(f"{_D}/usd.json", encoding="utf-8"))
EN = json.load(open("preview/en.json", encoding="utf-8"))
# 29 Dec 2026 (Mohamed, via main): every word the site authors itself comes from one English label set
# (scripts/en_labels.py); the bank's own wording is quoted, never translated.
import en_labels as _enl
# Markers tr() puts around text the page must NOT translate: a quoted run of the bank's own wording
# (\x01…\x02) and an Arabic product name that has no official English (\x03…\x04). esc() turns each into
# a marked span, so the English gate can tell the two apart from our own prose.
_MARK_RE = re.compile("\x01(.*?)\x02|\x03(.*?)\x04", re.S)
def plain(x):
    """The text without its markers, for <title>/meta/JSON-LD, where a span cannot go."""
    return _MARK_RE.sub(lambda m: m.group(1) if m.group(1) is not None else m.group(2), str(x or ""))

# ---- same merge as the live page ----
products = list(kb["products"])
xids = {p["id"] for p in ex["products"]}
products = [p for p in products if p["id"] not in xids] + ex["products"]
for p in products:
    o = ex.get("overrides", {}).get(p["id"])
    if o: p.update(o)
# 30 Dec 2026 (main, from the en gate): a row can carry its own English (nameEn / rateDisplayEn) - a
# product the data drop added after the English label set was written. Registering it in the glossary
# here makes every path that renders a product name (list, card, title, JSON-LD) use it, instead of
# each call site having to remember.
for _p in products:
    if _p.get("nameEn") and _p.get("name"): EN.setdefault(_p["name"], _p["nameEn"])
    if _p.get("rateDisplayEn") and _p.get("rateDisplay"): EN.setdefault(_p["rateDisplay"], _p["rateDisplayEn"])
for p in products: p["_cur"] = "EGP"
banks = dict(kb["banks"])
for b, v in ex.get("banks", {}).items():
    banks.setdefault(b, {}).update(v)
for p in usd["products"]:
    p = dict(p); p["_cur"] = "USD"; products.append(p)
# 9 Dec 2026: the other currencies (EUR, GBP, ...) get the same standalone pages the USD products have.
_fxpath = f"{_D}/fx.json"
if os.path.exists(_fxpath):
    for p in json.load(open(_fxpath, encoding="utf-8")).get("products", []):
        p = dict(p); p["_cur"] = str(p.get("currency") or "USD").upper(); products.append(p)
# 12 Dec 2026: one row per id, the newest reviewedDate wins. The old code kept whichever file came first,
# so a stale copy in knowledge_base or products.json could win on one page and the fresh copy on another.
sys.path.insert(0, "scripts")
from merge_rule import merge_newest
_m = merge_newest(products)
_ord = []
for p in products:
    if p["id"] not in _ord: _ord.append(p["id"])
products = [_m[i] for i in _ord]
# 17 Dec 2026 (main, for Mohamed): a product the bank no longer publishes comes down from the listings and
# out of the sitemap, but its URL keeps answering with a short notice so a saved link never hits a 404. The
# list lives in data/withdrawn.json, not in the product files, so a data sync can never quietly bring a
# withdrawn card back onto the site.
# 21 Dec 2026: the preview tree stages its own withdrawn rows, so a preview-only retirement cannot touch the
# live build (a withdrawn id in the live tree made the production sitemap list pages that no longer existed).
_wpath = "preview/withdrawn.json" if (PREVIEW and os.path.exists("preview/withdrawn.json")) else "data/withdrawn.json"
WITHDRAWN = json.load(open(_wpath, encoding="utf-8"))["products"] if os.path.exists(_wpath) else []
_wids = {p["id"] for p in WITHDRAWN}
products = [p for p in products if p["id"] not in _wids]
# 1 Jan 2027 (Mohamed, via main): the per-bank slices are what the home page reads when a bank is picked, and a
# manual build once shipped corrected rows in the list while data/egp_extra/<BANK>.json still printed the old
# rate. A build now stops when a slice disagrees with the list it is serving.
# 1 Jan 2027 (Mohamed, via main): the slices are what the home page reads per bank, and a build once shipped a
# corrected list beside a stale slice. The check runs at the top of the build (see below), before the overrides
# here rewrite the same row objects.

# 21 Dec 2026 (correction 20): two products of the same bank can carry the same display name — a
# currency variant (ABC 3-year fixed in EGP and in USD) or two payout frequencies of one certificate
# (NBE platinum monthly/quarterly, BM Ibn Misr monthly/annual). Their pages shipped with the same
# <title>. Count the collisions once here and let the title builder add the currency, then the payout.
_NAME_DUP = {}
_NAME_DUP_CUR = {}
for _p in products:
    _k = (_p.get("bankId"), (_p.get("name") or "").strip())
    _NAME_DUP[_k] = _NAME_DUP.get(_k, 0) + 1
    _kc = _k + (str(_p.get("currency") or "EGP").upper(),)
    _NAME_DUP_CUR[_kc] = _NAME_DUP_CUR.get(_kc, 0) + 1

# ---- Arabic -> English (Python port of the site's EN layer) ----
AR_RE = re.compile(r"[\u0600-\u06FF]"); NUM_RE = re.compile(r"\d+(?:[.,]\d+)*")
MONTHS = {"يناير":"January","فبراير":"February","مارس":"March","أبريل":"April","مايو":"May","يونيو":"June","يوليو":"July","أغسطس":"August","سبتمبر":"September","أكتوبر":"October","نوفمبر":"November","ديسمبر":"December"}
def fill(tpl, nums):
    it = iter(nums); return re.sub(r"#", lambda m: next(it, "#"), tpl)
_NORM_MAP = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ـ": ""})
def _norm(t): return t.translate(_NORM_MAP)
_EN_NORM = None
def _en_norm():
    global _EN_NORM
    if _EN_NORM is None:
        _EN_NORM = {}
        for k, v in EN.items():
            if isinstance(k, str) and AR_RE.search(k):
                _EN_NORM.setdefault(_norm(k), v)
    return _EN_NORM


def _en_rate(p, lang):
    """27 Dec 2026 (main, from the gate): a data drop can ship rateDisplayEn that still holds Arabic
    (a currency phrase, a half-translated clause). It goes through tr() before it reaches the page."""
    v = p.get("rateDisplayEn") if (lang == "en" and p.get("rateDisplayEn")) else None
    return tr(v) if v else L(p, lang, p.get("rateDisplay") or "")


def tr(s):
    if not s or not AR_RE.search(s): return s
    core = s.strip()
    if core in EN:
        _v = EN[core]
        # 29 Dec 2026: the map itself carries half-translated values from earlier rounds. A value that
        # still holds Arabic is not an answer - it falls through to the label set and templates below.
        if not AR_RE.search(_v): return _v
    nums = NUM_RE.findall(core); masked = NUM_RE.sub("#", core)
    if masked in EN:
        _v = fill(EN[masked], nums)
        if not AR_RE.search(_v): return _v
    # 29 Dec 2026 (Mohamed, via main): the bank's own wording is quoted, not translated.
    # 31 Dec 2026: the bank's own wording keeps its Arabic inside a marked source-quote span, so an English
    # page never shows bare Arabic and the reader can see it is the bank's sentence, not ours.
    if _enl.is_quote(core): return "\x01" + _enl.quote_english(core) + "\x02"
    # 29 Dec 2026 (Mohamed, via main): a composed string whose English word order differs from the Arabic
    # is rebuilt from its template before any word-level lookup can half-translate it.
    _tp = _enl.apply_template(core)
    if _tp != core and not AR_RE.search(_tp): return _tp
    # 29 Dec 2026 (Mohamed, via main): our own labels come from the one label set, as whole labels and
    # whole templates - the glossary below used to drop English words into an Arabic sentence.
    _lb = _enl.apply(core)
    if _lb != core and not AR_RE.search(_lb): return _lb
    m = re.match(r"^([^:]{2,40}):\s*(.*?)(\s*↗)?$", core)
    if m and m.group(1) in EN.get("__prefix", {}) and m.group(2):
        return EN["__prefix"][m.group(1)] + ": " + tr(m.group(2)) + (" ↗" if m.group(3) else "")
    # 27 Dec 2026 (main, from the gate): the source writes the same word with and without the hamza
    # ("الحد الادنى" next to "الحد الأدنى"), so an exact key missed it. Look the normalized form up too.
    _nm = _en_norm()
    _nk = _norm(core)
    if _nk in _nm and not AR_RE.search(_nm[_nk]): return fill(_nm[_nk], nums)
    _nkm = _norm(masked)
    if _nkm in _nm and not AR_RE.search(_nm[_nkm]): return fill(_nm[_nkm], nums)
    # 27 Dec 2026 (main, from the gate): a value the site had already half-written in English ("monthly:
    # 2.00 جنيه مصري") missed every lookup, because the prefix rule only knew the site's own Arabic labels.
    # Translate the part after an English label and keep the label.
    _lm = re.match(r"^([A-Za-z][A-Za-z0-9 /&.\-]{1,40}):\s*(.+)$", core)
    if _lm:
        _rest = tr(_lm.group(2))
        if _rest != _lm.group(2): return _lm.group(1) + ": " + _rest
    parts = re.split(r"(\s[—•|]\s|\s/\s|،\s?)", core)
    if len(parts) > 1:
        return "".join((", " if p.strip() == "،" else p) if re.fullmatch(r"\s[—•|]\s|\s/\s|،\s?", p) else tr(p) for p in parts)
    t = core
    for k, v in MONTHS.items(): t = t.replace(k, v)
    for k in sorted(EN.get("__glossary", {}), key=len, reverse=True):
        if k in t: t = t.replace(k, EN["__glossary"][k])
    # 27 Dec 2026 (main, from the gate): part of the map was built on strings the glossary had already
    # half-translated, so its keys carry a mixed Arabic/Latin form ("... حتى عشر years"). After the glossary
    # pass the text can equal such a key exactly; without this second look the page printed the mixed form.
    if t != core:
        if t in EN and not AR_RE.search(EN[t]): return fill(EN[t], nums)
        _tm = NUM_RE.sub("#", t)
        if _tm in EN and not AR_RE.search(EN[_tm]): return fill(EN[_tm], NUM_RE.findall(t))
    return t

CAT = {"certificates": ("شهادات الادخار", "Savings certificates"), "deposits": ("الودائع", "Deposits"), "accounts": ("حسابات الادخار والتوفير", "Savings accounts")}
CATS1 = {"certificates": ("شهادة ادخار", "Savings certificate"), "deposits": ("وديعة", "Deposit"), "accounts": ("حساب ادخار", "Savings account")}
CLOSE_JS = ("<script>/* 27 Dec 2026 (Mohamed, via main): coming back to a page restored it from the "
           "back-forward cache with the bank drawer still open on top of it. Every page closes both drawers "
           "on pageshow and popstate, so a back never lands with the list hanging over the page. */"
           "(function(){function c(){[\"bk-drawer\",\"ip-dr\"].forEach(function(i){var d=document.getElementById(i);"
           "if(d)d.classList.remove(\"open\")});[\"bk-ov\",\"ip-ov\"].forEach(function(i){var o=document.getElementById(i);"
           "if(o)o.classList.remove(\"open\")})}window.addEventListener(\"pageshow\",c);"
           "window.addEventListener(\"popstate\",c);})();</script>")

UI = {
 "ar": {"home": "الرئيسية", "banks": "البنوك", "facts": "بيانات المنتج", "rate": "العائد", "dur": "المدة", "payout": "دورية الصرف", "min": "الحد الأدنى", "segment": "الشريحة", "red": "الاسترداد", "fees": "الرسوم الدورية", "renew": "التجديد", "tax": "الضريبة", "mult": "المضاعفات", "brk": "غرامة الكسر قبل الاستحقاق",
        "tiers": "العائد حسب الشريحة / المدة", "notes": "ملاحظات", "src": "المصدر", "rev": "تاريخ المراجعة", "stype": "نوع المصدر", "disc": "هذه الصفحة أداة معلوماتية فقط وليست استشارة مالية أو توصية استثمارية. يُرجى مراجعة البنك قبل اتخاذ قرار الربط أو الاكتتاب.",
        "calc": "احسب العائد المتوقع على مبلغك في الموقع", "allp": "كل منتجات", "usd": "بالدولار الأمريكي", "other": "منتجات أخرى من نفس البنك", "name": "المنتج", "count": "عدد المنتجات المعروضة", "lang": "English", "official": "المصدر الرسمي", "site": "البنوك في مصر"},
 "en": {"home": "Home", "banks": "Banks", "facts": "Product details", "rate": "Rate", "dur": "Term", "payout": "Payout frequency", "min": "Minimum", "segment": "Customer segment", "red": "Redemption", "fees": "Periodic fees", "renew": "Renewal", "tax": "Tax", "mult": "Multiples", "brk": "Early break penalty",
        "tiers": "Return by tier / term", "notes": "Notes", "src": "Source", "rev": "Reviewed", "stype": "Source type", "disc": "This page is an informational guide only. It is not financial advice or an investment recommendation. Please check with the bank before deciding to lock in or subscribe.",
        "calc": "Calculate the expected return on your amount on the site", "allp": "All products of", "usd": "In US dollars", "other": "More products from this bank", "name": "Product", "count": "Products listed", "lang": "العربية", "official": "Official source", "site": "Banks in Egypt"},
}
# 9 Dec 2026: currency labels for the products that are not in EGP (USD keeps its existing wording).
CURLBL = {"USD": {"ar": "بالدولار الأمريكي", "en": "In US dollars"},
          "EUR": {"ar": "باليورو", "en": "In euros"},
          "GBP": {"ar": "بالجنيه الإسترليني", "en": "In pounds sterling"},
          "AED": {"ar": "بالدرهم الإماراتي", "en": "In UAE dirhams"},
          "SAR": {"ar": "بالريال السعودي", "en": "In Saudi riyals"},
          "QAR": {"ar": "بالريال القطري", "en": "In Qatari riyals"},
          # 15 Dec 2026 (Mohamed): a product that covers several foreign currencies is not "in US dollars".
          "FX": {"ar": "بالعملات الأجنبية", "en": "In foreign currencies"}}
def _curlab(p):
    return p.get("curLabel") or p.get("_cur") or "EGP"
def esc(x):
    """HTML-escapes text, turning the quote/name markers into their marked spans."""
    s_ = str(x)
    if "\x01" not in s_ and "\x03" not in s_:
        return html.escape(s_, quote=True)
    out = []; last = 0
    for m in _MARK_RE.finditer(s_):
        out.append(html.escape(s_[last:m.start()], quote=True))
        if m.group(1) is not None:
            out.append('<span class="srcq" lang="ar" dir="rtl">' + html.escape(m.group(1), quote=True) + "</span>")
        else:
            out.append('<span class="arname" lang="ar" dir="rtl">' + html.escape(m.group(2), quote=True) + "</span>")
        last = m.end()
    out.append(html.escape(s_[last:], quote=True))
    return "".join(out)

# 21 Dec 2026 (correction 20): every <title> stays within 60 characters and every meta description
# within 160, counted the way search engines count them. The product title used to append a fixed
# «| أسعار الادخار في البنوك المصرية» / «| Egyptian banks savings rates» suffix, which pushed almost
# every one of the 2,387 pages over the limit (EN: 1,169 of 1,195 titles). The suffix is now dropped
# when it does not fit, and anything still too long is cut on a word boundary.
def fit_text(value, limit):
    v = re.sub(r"\s+", " ", plain(value)).strip()
    if len(v) <= limit:
        return v
    cut = v[:limit - 1]
    if " " in cut:
        cut = cut[:cut.rfind(" ")]
    return cut.rstrip(" -|،,.:;·") + "…"

def fit_title(base, suffix, limit=60):
    """Keep the site suffix only when the whole title still fits."""
    base = re.sub(r"\s+", " ", plain(base)).strip()
    with_suffix = base + " | " + suffix
    if len(with_suffix) <= limit:
        return with_suffix
    return fit_text(base, limit)

_URL_RE = re.compile(r"https?://[^\s<>\"']+")
def linkify(x):
    """Escape text and turn bare URLs into wrapping links. A bare URL in an RTL list widened the
    layout viewport past 390px and the whole page rendered blank on mobile (found 12 Dec 2026 on
    four Faisal pages), so any bare link in data text becomes breakable at build time."""
    t = str(x); out = []; last = 0
    for m in _URL_RE.finditer(t):
        out.append(esc(t[last:m.start()]))
        u = m.group(0)
        out.append(f'<a href="{esc(u)}" target="_blank" rel="noopener noreferrer" style="word-break:break-all">{esc(u)}</a>')
        last = m.end()
    out.append(esc(t[last:]))
    return "".join(out)
def uhref(u):
    """href for an official URL: percent-encode the non-ASCII parts. Seven MidBank product URLs carry an
    Arabic slug; encoded they are the same working URL, and English pages stay free of Arabic text."""
    return esc(quote(str(u), safe=":/?#[]@!$&'()*+,;=%~"))
def L(p, lang, v):  # translate when EN
    return tr(v) if lang == "en" else v

# 28 Dec 2026 (main): a sakuk whose tiers end with «صرف في نهاية المدة» was not treated as a payout ladder,
# so the whole thing fell back to one sentence and the end-of-term row lost its annual equivalent.
_PAYOUT_WORDS = {"يومي", "شهري", "ربع سنوي", "نصف سنوي", "سنوي", "في نهاية المدة", "نهاية المدة"}
_YR_NOISE_AR = re.compile(r"\s*\((?:[^()]*?(?:يُصرف|يصرف|صرف|ينخفض|تنخفض)[^()]*)\)\s*$")
_YR_NOISE_EN = re.compile(r"\s*\((?:[^()]*?(?:paid|declining|decreases|decline)[^()]*)\)\s*$", re.I)
_CBE_DEF = {"ar": "(عائد البنك المركزي {base:.2f}% + {sp:.2f}%)",
            "en": "({base:.2f}% CBE deposit rate + {sp:.2f}%)"}
# 10 Dec 2026 (Mohamed): a zero-margin frequency still points at the CBE rate instead of standing alone.
_CBE_DEF0 = {"ar": "(عائد البنك المركزي)", "en": "(CBE deposit rate)"}


def _def_for(p, label, lang):
    """10 Dec 2026 (Mohamed): a rate the bank builds from the CBE deposit rate says so on its own line.
    A frequency with no margin over the CBE rate shows the number plus a short "(CBE rate)" reference."""
    fo = p.get("formula") or {}
    cf = p.get("computedFrom") or {}
    vs = fo.get("variants") or []
    if not vs or not isinstance(cf.get("rate"), (int, float)):
        return ""
    key = re.sub(r"\s+", " ", str(label or "")).strip()
    for v in vs:
        la = re.sub(r"\s+", " ", str(v.get("labelAr") or "")).strip()
        le = str(v.get("labelEn") or "").strip().lower()
        if key == la or key.lower() == le:
            try:
                sp = float(v.get("spread") or 0)
            except (TypeError, ValueError):
                return ""
            if not sp:
                return _CBE_DEF0.get(lang, _CBE_DEF0["ar"])
            return _CBE_DEF.get(lang, _CBE_DEF["ar"]).format(base=float(cf["rate"]), sp=sp)
    return ""


def _iso_all(rt):
    """Every number+% in a line is isolated as an LTR unit, so a definition inside the same line keeps
    reading «20.00%» after the Arabic label."""
    parts = re.split(r"([\d.,]+%)", str(rt or ""))
    return "".join(f'<bdi dir="ltr">{esc(x)}</bdi>' if re.fullmatch(r"[\d.,]+%", x or "") else esc(x) for x in parts)


def _iso(rt):
    """Numbers with a trailing % inside an RTL line render as «%18.75» (bidi). Isolate the number+% as an
    LTR unit so the rate reads «18.75%» after the Arabic label."""
    s_ = str(rt or "")
    m = re.search(r"[\d.,]+%", s_)
    if not m:
        return esc(s_)
    return esc(s_[:m.start()]) + f'<bdi dir="ltr">{esc(m.group(0))}</bdi>' + esc(s_[m.end():])
def payout_lines(p, lang):
    """10 Dec 2026 (Mohamed): when every tier is a payout frequency (no amount bands, no year ladder), the
    rate cell lists one direct line per payout - «شهري: 18.75% سنوياً» - instead of a 'from X to Y' sentence.
    Any parenthetical note in rateDisplay (e.g. a computed-from-corridor note) is kept as a small line under
    the rates, so no information is lost. Returns (lines, note) or None when the rule does not apply."""
    ts = p.get("tiers") or []
    if len(ts) < 2:
        return None
    labs = [re.sub(r"^صرف\s+", "", (t.get("label") or "").strip()) for t in ts]
    # 10 Dec 2026 (Mohamed): a declining certificate is a ladder of years, so it gets the same treatment as a
    # ladder of payout frequencies - one line per year, each with its own published rate.
    years = all(l.startswith("السنة") for l in labs) and all("سنو" in str(t.get("rate") or "") for t in ts)
    if not (all(l in _PAYOUT_WORDS for l in labs) or years):
        return None
    lines = []
    for i, t in enumerate(ts):
        lab = L(p, lang, labs[i])
        rt = L(p, lang, str(t.get("rate") or ""))
        if years:
            # 10 Dec 2026 (Mohamed): a ladder cell carries the year and its published rate only - no "declines",
            # no "paid monthly" - the payout frequency is already stated above and below the cell.
            rt = _YR_NOISE_AR.sub("", rt)
            rt = _YR_NOISE_EN.sub("", rt).strip()
        d = _def_for(p, labs[i], lang)
        lines.append((lab, rt + (" " + d if d else "")))
    note = ""
    if not p.get("formula"):
        _rd = p.get("rateDisplayEn") if (lang == "en" and p.get("rateDisplayEn")) else p.get("rateDisplay")
        m = re.search(r"\(([^()]{6,})\)\s*$", str(_rd or ""))
        if m:
            note = L(p, lang, m.group(1).strip())
    return lines, note
def purl(lang, bank, pid=None):
    return f"{BASE}{'/en' if lang=='en' else ''}/banks/{bank.lower()}/" + (f"{pid}/" if pid else "")
def curl(lang, bank, pid=None):  # canonical = final production URL
    return f"{ROOT}{'/en' if lang=='en' else ''}/banks/{bank.lower()}/" + (f"{pid}/" if pid else "")
def LF(b): return os.path.splitext(os.path.basename(banks[b]['logoUrl']))[0]
def hd(logo, name):
    """Page heading: logo and name side by side; the name wraps balanced, never strands a dash or a single word."""
    t = esc(name).replace(" - ", " -\u00a0")
    w = t.split(" ")
    if len(w) >= 3: t = " ".join(w[:-1]) + "\u00a0" + w[-1]   # last two words stay together: no lone word on the last line
    cls = "hd long" if len(name) > 24 else "hd"
    return f'<h1 class="{cls}">{logo}<span>{t}</span></h1>'

LIST_NA = {"غير متاح", "غير متاح في المصدر", "Not available", "Not available in the source"}
def LIST_META(p, lang):
    """13 Dec 2026 (Mohamed, via Muse): the list card carries what the source prints about the deposit itself -
    payout, multiples, renewal - and the source's own management-referral line, plus any explanation that is ours,
    labelled as ours."""
    bits = []
    for key, lbl in (("payout", "دورية الصرف"), ("multiples", "المضاعفات"), ("renewal", "التجديد")):
        v = p.get(key)
        if not v: continue
        v = L(p, lang, v)
        if v in LIST_NA: continue
        bits.append(f'{L(None, lang, lbl)}: {v}')
    for n in (p.get("notes") or []):
        nn = L(p, lang, n)
        if "يتم الرجوع" in nn or "referred to the bank" in nn.lower() or "management" in nn.lower():
            bits.append(nn)
    for n in (p.get("ourNotes") or []):
        bits.append((L(None, lang, "شرح من عندنا: ") if lang == "ar" else "Our explanation: ") + L(p, lang, n))
    if not bits: return ""
    return '<br><span class="disc">' + " · ".join(esc(x) for x in bits) + '</span>'

def SUB(p, lang):
    return (f'<br><span class="disc">{esc(L(p, lang, p["subtitle"]))}</span>' if p.get("subtitle") else "")

def bname(b, lang): return banks[b]["nameEn"] if lang == "en" else banks[b]["nameAr"]

CSS = (":root{--eb-ink:#262A30;--eb-ink-deep:#1C2026;--eb-ink-dark:#15181B;--eb-ink-900:#111827;--eb-ink-800:#1F2937;--eb-ink-750:#23282E;--eb-ink-700:#303640;--eb-grey-600:#4B5563;--eb-grey-500:#5F656E;--eb-grey-400:#9CA3AF;--eb-grey-450:#9A8F84;--eb-grey-350:#7A6F66;--eb-grey-300:#6B6B6B;--eb-brown:#4A3A30;--eb-bg:#FAFAFA;--eb-bg-2:#F9FAFB;--eb-bg-3:#F8F9FA;--eb-bg-4:#F3F4F6;--eb-cream:#F1EDE7;--eb-cream-2:#EAE4DB;--eb-cream-3:#F0EBE2;--eb-cream-4:#F2EEE6;--eb-cream-5:#F6F2EC;--eb-cream-6:#F4F1EC;--eb-cream-7:#F1EDE5;--eb-cream-8:#E9E4DA;--eb-cream-9:#E8E2D8;--eb-cream-10:#EAE6E0;--eb-cream-11:#ECEEF0;--eb-white:#FFFFFF;--eb-gold:#C59B27;--eb-gold-hi:#E6C25A;--eb-gold-lo:#8A6A1F;--eb-gold-2:#D4A73A;--eb-gold-3:#E7D2A0;--eb-gold-4:#DCC47E;--eb-gold-5:#F6E3A1;--eb-gold-6:#9A7A15;--eb-gold-7:#B8941F;--eb-gold-8:#7A6420;--eb-gold-9:#8A6A12;--eb-gold-10:#F0C36D;--eb-edge:#B8BDC3;--eb-border:#E2E8F0;--eb-border-rgb:226 232 240}/* colour tokens. Values are the live palette; only --eb-border changed to #E2E8F0. */body{margin:0;background-color:var(--eb-bg);color:var(--eb-ink-800);font-family:'Cairo',sans-serif;line-height:1.5;scroll-behavior:smooth--eb-grey-850:#222222;--eb-grey-750:#555555;--eb-grey-650:#777777;--eb-pos:#8DF0B0;--eb-neg:#FFA3A3;--eb-warn-bg:#FFF3CD;--eb-warn-text:#6B4E00;--eb-warn-border:#E0B84C;--eb-edge-rgb:184 189 195;}"
 "html[lang=en] body{font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif}"
 ".gbar{height:.375rem;width:100%;background:linear-gradient(to left,var(--eb-ink),var(--eb-gold),var(--eb-ink))}"
 "header.top{background:linear-gradient(180deg,var(--eb-ink-dark) 0%,var(--eb-ink-750) 100%);padding-top:.75rem!important;border-bottom:1px solid var(--eb-ink-dark);box-shadow:0 1px 2px 0 rgba(0,0,0,.05);padding:1.25rem 1rem;display:flex;justify-content:flex-start;align-items:center}"
 "header.top a.site{color:var(--eb-gold);font-weight:900;font-size:clamp(19px,5.1vw,38px);text-wrap:balance;text-decoration:none;line-height:1.5;border-inline-start:6px solid var(--eb-gold);padding-inline-start:14px}"
 "#lang-bar{display:flex;justify-content:flex-end;gap:6px;padding:6px 12px;background:var(--eb-white);border-bottom:1px solid var(--eb-border)}#lang-bar a.lg{font-weight:800;font-size:12px;padding:4px 12px;border-radius:999px;border:1px solid var(--eb-border);background:var(--eb-white);color:var(--eb-ink);text-decoration:none}#lang-bar a.lg.lang-on{background:var(--eb-ink);color:var(--eb-white);border-color:var(--eb-ink)}"
 "main{max-width:72rem;margin:0 auto;padding:.75rem 1rem 3rem}"
 "nav.bc{font-size:.875rem;color:var(--eb-grey-500);margin-bottom:2px}nav.bc a{color:var(--eb-ink);text-decoration:none;font-weight:600}"
 "h1{font-size:clamp(21px,5.3vw,32px);line-height:1.3;font-weight:900;color:var(--eb-ink);margin:.1em 0 .1em}/* 27 Dec 2026 (Mohamed): the counter stays in one piece; the line may break before it, never inside it. */h1 .h1cnt{white-space:nowrap}h1.hd{display:flex;align-items:center;gap:.75rem}h1.hd .logo{flex:none}h1.hd span{flex:1 1 0;min-width:0;text-wrap:balance}h1.hd.long{font-size:clamp(19px,4.9vw,28px)}@media(max-width:480px){h1.hd{gap:.6rem;font-size:19px}h1.hd.long{font-size:17px}h1.hd .logo{width:88px;height:44px}}h2{font-size:1.125rem;font-weight:800;color:var(--eb-ink-900);margin:.9em 0 .4em}"
 ".card{background:var(--eb-white);border:1px solid var(--eb-border);border-radius:1rem;padding:1.25rem;margin:12px 0;box-shadow:0 1px 2px 0 rgba(0,0,0,.05)}"
 ".chip{display:inline-block;background:var(--eb-cream-6);border:1px solid var(--eb-edge);color:var(--eb-ink);border-radius:6px;padding:2px 10px;font-size:11px;font-weight:800;margin:2px 0}"
 "[dir=rtl] .chip{margin:2px 0 2px 6px}[dir=ltr] .chip{margin:2px 6px 2px 0}.rate{font-size:1.25rem;font-weight:900;color:var(--eb-ink)}"
 "table{width:100%;border-collapse:collapse}td,th{padding:8px 6px;border-bottom:1px solid var(--eb-border);text-align:start;vertical-align:top;font-size:.875rem}th{color:var(--eb-grey-500);font-weight:600;width:38%}td{font-weight:700;color:var(--eb-ink-900)}"
 "table.list th{width:auto;background:var(--eb-bg-2);color:var(--eb-grey-600);font-weight:700}a{color:var(--eb-ink);font-weight:700}.disc{font-size:.75rem;color:var(--eb-grey-500)}.logo{width:112px;height:56px;box-sizing:border-box;object-fit:contain;vertical-align:middle;margin-inline-end:10px;background:var(--eb-white);border:1px solid var(--eb-border);border-radius:.75rem;padding:6px}main>p{margin:.3em 0}p.chips{margin:.15em 0 0}p.chips+.card{margin-top:2px;padding-top:.55rem}"
 ".btn{display:inline-block;background:var(--eb-ink);color:var(--eb-white);border-radius:.75rem;padding:10px 18px;text-decoration:none;font-weight:700;font-size:.875rem}.btn:hover{background:var(--eb-ink-dark)}"
 ".card ul{margin:.2em 0;padding-inline-start:1.15rem}.card li+li{margin-top:.25em}.card>h2:first-child{margin-top:0}ul{padding-inline-start:1.25rem}h2.grp{font-size:1.25rem;color:var(--eb-ink);border-inline-start:6px solid var(--eb-gold);padding-inline-start:10px}h3{font-size:1rem;font-weight:800;color:var(--eb-ink-900);margin:.8em 0 .2em}"
 "@media(max-width:640px){table.rs thead{display:none}table.rs,table.rs tbody,table.rs tr,table.rs td{display:block;width:100%}table.rs tr{padding:10px 0;border-bottom:1px solid var(--eb-border)}table.rs td{border:0;padding:2px 0}table.rs td.nm{font-size:.95rem;margin-bottom:4px}table.rs td[data-l]:before{content:attr(data-l) \": \";color:var(--eb-grey-500);font-weight:600}table.list:not(.rs),table.list:not(.rs) tbody,table.list:not(.rs) tr,table.list:not(.rs) td{display:block;width:auto}table.list:not(.rs) tr{padding:9px 0;border-bottom:1px solid var(--eb-border)}table.list:not(.rs) tr:last-child{border-bottom:0}table.list:not(.rs) td{border:0;padding:1px 0;overflow-wrap:anywhere;word-break:normal}table.list:not(.rs) td:first-child{color:var(--eb-ink-900);font-weight:700}table.list:not(.rs) td+td{color:var(--eb-grey-600);font-weight:700;font-size:.875rem}}")

# 8 Dec 2026 (Mohamed): back must not walk the visit history; no text selection/copy outside form fields.
NOCLIP_CSS = ("html,body{-webkit-user-select:none;-moz-user-select:none;-ms-user-select:none;user-select:none;-webkit-touch-callout:none}"
 "input,textarea,select,[contenteditable=true]{-webkit-user-select:text;-moz-user-select:text;user-select:text;-webkit-touch-callout:default}")
NOCLIP_JS = """<script>(function(){try{
function keep(x){return !!x&&(x.tagName==="INPUT"||x.tagName==="TEXTAREA"||x.tagName==="SELECT"||x.isContentEditable)}
addEventListener("selectstart",function(e){if(!keep(e.target))e.preventDefault()},true);
addEventListener("contextmenu",function(e){if(!keep(e.target))e.preventDefault()},true);
addEventListener("dragstart",function(e){if(!keep(e.target))e.preventDefault()},true);
}catch(e){}})();</script>"""


# 8 Dec 2026 (Mohamed): the menu and language buttons stay pinned on every inner page.
IP_CSS = ("#ip-bar{position:sticky;top:0;z-index:59;background-image:linear-gradient(90deg,var(--eb-gold-lo) 0%,var(--eb-gold-hi) 45%,var(--eb-gold) 100%),linear-gradient(180deg,var(--eb-ink-dark) 0%,var(--eb-ink-750) 100%);background-size:100% 2px,100% 100%;background-position:left top,left top;background-repeat:no-repeat,no-repeat;display:flex;align-items:center;justify-content:flex-start;gap:10px;padding:8px 16px;min-height:90px;box-sizing:border-box;border:0;box-shadow:none}"
 "#ip-bar a.site::after{content:'';position:absolute;top:50%;transform:translateY(-50%);inset-inline-start:0;width:6px;height:1em;background:var(--eb-gold);border-radius:1px}"
 "#ip-bar a.site{color:transparent;background-image:linear-gradient(180deg,#FBEFC6 0%,#F0D78F 32%,#DDB245 66%,#C59B27 100%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;font-weight:900;font-size:clamp(21px,7vw,33px);line-height:1.25;white-space:nowrap;text-decoration:none;border-inline-start:0;padding-inline-start:18px;min-width:0;position:relative}"
 "#ghair{height:2px;width:100%;background:linear-gradient(90deg,var(--eb-gold-lo) 0%,var(--eb-gold-hi) 45%,var(--eb-gold) 100%)}"
 "#ip-row{position:absolute;top:50%;transform:translateY(-50%);inset-inline-end:12px;display:flex;flex-direction:column-reverse;align-items:center;gap:6px;flex:0 0 auto}"
 "#ip-row button,#ip-row a{box-sizing:border-box;width:34px;height:34px;padding:0;display:inline-flex;align-items:center;justify-content:center;border-radius:10px;background:transparent;color:var(--eb-gold);border:1px solid var(--eb-gold);box-shadow:none;font-weight:800;font-size:15px;line-height:1;cursor:pointer;text-decoration:none}"
 "#ip-ov{position:fixed;inset:0;background:rgba(0,0,0,.4);z-index:80;display:none}#ip-ov.open{display:block}"
 "#ip-dr{position:fixed;top:0;bottom:0;inset-inline-end:0;width:84%;max-width:360px;background:var(--eb-white);z-index:90;transition:transform .25s;display:flex;flex-direction:column}"
 "html[dir=rtl] #ip-dr{transform:translateX(-105%);box-shadow:4px 0 24px rgba(0,0,0,.25)}html[dir=ltr] #ip-dr{transform:translateX(105%);box-shadow:-4px 0 24px rgba(0,0,0,.25)}#ip-dr.open{transform:none!important}"
 "#ip-dr .ip-h{display:flex;align-items:center;justify-content:space-between;padding:14px 16px;border-bottom:1px solid var(--eb-border);font-weight:900;color:#000;font-size:15px}"
 "#ip-dr .ip-x{font-size:22px;line-height:1;color:#000;font-weight:800;cursor:pointer;background:none;border:0;padding:0}"
 "#ip-dr .ip-b{overflow:auto;padding:12px;display:flex;flex-direction:column;gap:8px}"
 "#ip-dr .ip-l{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:10px 12px;border:1px solid var(--eb-border);border-radius:12px;background:var(--eb-white);color:var(--eb-ink-800);font-weight:700;font-size:13px;text-decoration:none}"
 "@media(hover:hover){#ip-dr .ip-l:hover{border-color:var(--eb-gold)}}"
 # 27 Dec 2026 (Mohamed, via main): tapping a bank flashed the browser's blue tap highlight and a blue focus
 # ring, and nothing marked the bank you are on. Highlight and default ring are gone, the focus ring is gold,
 # and the current bank keeps a gold border for as long as you are on its page.
 "#ip-dr,#ip-dr .ip-l{-webkit-tap-highlight-color:transparent}"
 "#ip-dr .ip-l:focus{outline:none}"
 "#ip-dr .ip-l:focus-visible{outline:2px solid var(--eb-gold);outline-offset:2px}"
 "#ip-dr .ip-l:active{background:var(--eb-cream-4);color:var(--eb-ink-800);border-color:var(--eb-gold)}"
 "#ip-dr .ip-l.is-cur{border:2px solid var(--eb-gold);background:var(--eb-cream-4);font-weight:900}"
 "#ip-dr .ip-l.is-cur:hover{border-color:var(--eb-gold)}"
 "@media(max-width:639px){#ip-row{gap:6px}#ip-row>a,#ip-row>button{box-sizing:border-box;width:34px;height:34px;padding:0}}")

def menu_html(lang, path_ar, path_en):
    if lang == "en":
        lang_href = BASE + path_ar; lang_label = "&#1593;"; home = "Home"; title = "Browse by bank"
    else:
        lang_href = BASE + (path_en or "/?lang=en"); lang_label = "EN"; home = "\u0627\u0644\u0631\u0626\u064a\u0633\u064a\u0629"; title = "\u062a\u0635\u0641\u062d \u062d\u0633\u0628 \u0627\u0644\u0628\u0646\u0643"
    pre = BASE + ("/en" if lang == "en" else "")
    # 27 Dec 2026 (Mohamed, via main): the bank whose page you are on carries a gold border in the list.
    _cur = (re.match(r"^/banks/([a-z0-9]+)/", path_ar or "") or [None, ""])[1] if path_ar else ""
    links = [f'<a class="ip-l" href="{BASE}/">{esc(home)}</a>']
    for bid, bv in banks.items():
        nm = (bv.get("nameEn") if lang == "en" else bv.get("nameAr")) or bv.get("nameAr") or bid
        _is = ' is-cur" aria-current="page' if bid.lower() == (_cur or "") else ''
        links.append(f'<a class="ip-l{_is}" href="{pre}/banks/{bid.lower()}/">{esc(nm)}</a>')
    burger = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#C59B27" stroke-width="2.6" stroke-linecap="round"><path d="M4 6h16M4 12h16M4 18h16"/></svg>'
    site = UI[lang]["site"]
    return (f'<div id="ip-bar"><a class="site" href="{BASE}/">{esc(site)}</a><div id="ip-row"><button id="ip-burger" type="button" aria-label="menu">{burger}</button>'
            f'<a id="ip-lang" href="{lang_href}" aria-label="language">{lang_label}</a></div></div>'
            f'<div id="ip-ov"></div><aside id="ip-dr"><div class="ip-h"><span>{esc(title)}</span>'
            f'<button id="ip-x" class="ip-x" type="button" aria-label="close">\u00d7</button></div>'
            f'<div class="ip-b">{"".join(links)}</div></aside>'
            '<script>(function(){var d=document.getElementById("ip-dr"),o=document.getElementById("ip-ov");'
            'function t(v){d.classList.toggle("open",v);o.classList.toggle("open",v)}'
            'document.getElementById("ip-burger").onclick=function(){t(true)};'
            'document.getElementById("ip-x").onclick=function(){t(false)};o.onclick=function(){t(false)};'
            # 27 Dec 2026 (Mohamed, via main): after a tap the tapped row kept its focus ring, so the current bank
            # and a stale row showed gold together. A tapped row drops focus before it navigates, and closing the
            # list drops it too, so the only gold row is the bank you are on.
            'function drop(){var a=document.activeElement;if(a&&a.classList&&a.classList.contains("ip-l"))a.blur()}'
            'd.addEventListener("click",function(e){var a=e.target&&e.target.closest?e.target.closest("a.ip-l"):null;if(a)setTimeout(function(){a.blur()},0)});'
            'document.getElementById("ip-x").addEventListener("click",drop);o.addEventListener("click",drop);'
            # 27 Dec 2026 (Mohamed, via main): moving from one bank to another through this list used to add a
            # history entry per bank, so the back button walked through every bank visited. On a bank page the
            # new bank replaces the current entry instead, and back goes home. From a product page the entry is
            # still pushed, so back returns to the product (Mohamed's 8 Dec rule).
            'var onBank=/\\/banks\\/[a-z0-9]+\\/?$/i.test(location.pathname);'
            'd.addEventListener("click",function(e){var a=e.target&&e.target.closest?e.target.closest("a.ip-l"):null;'
            'if(!a||!onBank)return;var h=a.getAttribute("href")||"";'
            'if(!/\\/banks\\//i.test(h))return;e.preventDefault();location.replace(a.href)})})();</script>')

def _en_clean(s):
    """English head text: the whole string first, then segment by segment, because a composed description
    ("<name> at <bank>: <value>. Term: …") hides an untranslated value behind English around it."""
    if not s or not AR_RE.search(s):
        return s
    out = tr(s)
    if not AR_RE.search(out):
        return out
    # take the Arabic span between its English label and the next sentence, and translate that span alone
    for _ in range(6):
        m = AR_RE.search(out)
        if not m:
            break
        i = m.start()
        left = max(out.rfind(': ', 0, i), out.rfind('. ', 0, i))
        start = left + 2 if left != -1 else 0
        tail = re.search(r'\.\s+(?=[A-Z(])', out[i:])
        end = i + tail.start() if tail else len(out)
        cand = out[start:end].strip()
        new = tr(cand)
        if not cand or new == cand:
            # nothing more we can do with this span; leave it and stop to avoid a loop
            break
        out = out[:start] + new + out[end:]
    return out


def shell(lang, title, desc, path_ar, path_en, canon, body, jsonld, preview=PREVIEW, noidx=False, cat_ui=False, bank_ui=False):
    # 28 Dec 2026 (main, from the gate): the meta title/description are composed from values before they are
    # translated, so an English page could carry Arabic in <title>/<meta>. They go through tr() here, after the
    # composition, so every page's head is English on an English page.
    if lang == "en":
        title = _en_clean(title); desc = _en_clean(desc)
    title = fit_text(title, 60)
    desc = fit_text(desc, 160)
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
{'<meta name="robots" content="noindex,nofollow">' if preview else '<meta name="robots" content="noindex,follow">' if noidx else '<meta name="robots" content="index,follow,max-image-preview:large">'}
<link rel="canonical" href="{canon}">
{f'<link rel="alternate" hreflang="ar" href="{ROOT}{path_ar}">' if path_en else ''}
{f'<link rel="alternate" hreflang="en" href="{ROOT}{path_en}">' if path_en else ''}
{'<link rel="alternate" hreflang="x-default" href="'+ROOT+path_ar+'">' if path_en else ''}
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{ROOT}/assets/og-v3.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(title)}"><meta property="og:locale" content="{'ar_EG' if lang=='ar' else 'en_US'}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{ROOT}/assets/og-v3.png"><meta name="twitter:image:alt" content="{esc(title)}">
<link rel="manifest" href="{ROOT}/manifest-v3.webmanifest"><link rel="icon" type="image/png" sizes="16x16" href="{ROOT}/assets/icons/v3/icon-16.png"><link rel="icon" type="image/png" sizes="32x32" href="{ROOT}/assets/icons/v3/icon-32.png"><link rel="icon" type="image/png" sizes="48x48" href="{ROOT}/assets/icons/v3/icon-48.png"><link rel="icon" type="image/png" sizes="96x96" href="{ROOT}/assets/icons/v3/icon-96.png"><link rel="icon" type="image/png" sizes="128x128" href="{ROOT}/assets/icons/v3/icon-128.png"><link rel="apple-touch-icon" sizes="180x180" href="{ROOT}/assets/icons/v3/apple-touch-icon.png"><link rel="icon" type="image/x-icon" href="{ROOT}/assets/icons/v3/favicon.ico">
<link rel="preload" as="font" type="font/woff2" href="/assets/fonts/cairo-arabic.woff2" crossorigin><link rel="preload" as="style" href="/assets/fonts/cairo.css" onload="this.onload=null;this.rel='stylesheet'"><noscript><link rel="stylesheet" href="/assets/fonts/cairo.css"></noscript>
<style>{CSS}{NOCLIP_CSS}{IP_CSS}{TIER_CSS}</style>
{'<link rel="stylesheet" href="/assets/cat-filter.css">' if (cat_ui or bank_ui) else ''}
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
</head>
<body>
{NOCLIP_JS}
{menu_html(lang, path_ar, path_en)}
<div id="ghair"></div>
<main>
{body}
<p class="disc">{esc(ui['disc'])}</p>
</main>
<script>try{{localStorage.setItem("eb_lang","{lang}")}}catch(e){{}}</script>
{'<script data-goatcounter="https://egyptbanks.goatcounter.com/count" async src="/assets/count.js"></script>' if not preview else ''}
{'<script src="/assets/cat-filter.js" defer></script>' if cat_ui else ''}
{'<script src="/assets/bank-filter.js" defer></script>' if bank_ui else ''}
{qa_widget.block(lang, tr)}
{install_bar.block(lang)}
{CLOSE_JS}
</body>
</html>
"""

def ld(lang, crumbs, title, desc, url, extra=None):
    if lang == "en":
        title = _en_clean(title); desc = _en_clean(desc)
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": title, "description": desc, "url": url, "inLanguage": lang},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)]}] + list(extra or [])}

# ---- 6 Dec 2026: structured data for the pages that had none beyond WebPage/BreadcrumbList.
# Rule kept from the site's data rules: only figures the bank publishes. The Offer carries the currency, the
# seller and the page URL but NO price field, because the published figure here is a rate, not a price; putting a
# rate in Offer.price would be a false claim to search engines. Yield, term, minimum and payout go in
# additionalProperty as PropertyValue, exactly as published.
def _pv(name, value):
    return {"@type": "PropertyValue", "name": name, "value": value} if value else None

_MON_EN = {"يناير": "January", "فبراير": "February", "مارس": "March", "أبريل": "April", "مايو": "May", "يونيو": "June",
           "يوليو": "July", "أغسطس": "August", "سبتمبر": "September", "أكتوبر": "October", "نوفمبر": "November", "ديسمبر": "December"}
def _en_date(v):
    """Structured data on English pages must not carry an Arabic date (a reviewer caught «6 ديسمبر 2026» inside the
    Product node). Same date, English month name; digits untouched."""
    out = str(v or "")
    for a, e in _MON_EN.items(): out = out.replace(a, e)
    return out

def product_node(p, lang, canon):
    nm = L(p, lang, p["name"]); bn = bname(p["bankId"], lang)
    cur = p.get("_cur") or "EGP"
    props = [x for x in (
        _pv("العائد المعلن" if lang == "ar" else "Published rate", _en_rate(p, lang) if lang == "en" else L(p, lang, p.get("rateDisplay") or "")),
        _pv("المدة" if lang == "ar" else "Term", L(p, lang, p.get("duration") or "")),
        _pv("الحد الأدنى" if lang == "ar" else "Minimum", L(p, lang, p.get("minAmount") or "")),
        _pv("دورية الصرف" if lang == "ar" else "Payout", L(p, lang, p.get("payout") or "")),
        _pv("تاريخ المراجعة" if lang == "ar" else "Reviewed", p.get("reviewedDate") if lang == "ar" else _en_date(p.get("reviewedDate"))),
    ) if x]
    node = {"@type": "Product", "name": nm, "url": canon,
            "brand": {"@type": "Bank", "name": bn},
            "offers": {"@type": "Offer", "url": canon, "priceCurrency": cur,
                       "availability": "https://schema.org/InStock",
                       "seller": {"@type": "Bank", "name": bn}}}
    if props:
        # 28 Dec 2026 (main, from the gate): a property value can still carry Arabic on an English page when
        # it comes from a field the record keeps in Arabic; clean each one before it is serialised.
        if lang == "en":
            for _x in props:
                if isinstance(_x.get("value"), str):
                    _x["value"] = _en_clean(_x["value"])
        node["additionalProperty"] = props
    return node

def bank_node(b, lang, canon):
    bn = bname(b, lang)
    node = {"@type": "Bank", "name": bn, "url": canon,
            "areaServed": {"@type": "Country", "name": "Egypt" if lang == "en" else "مصر"}}
    if banks[b].get("logoUrl"):
        node["logo"] = f"{ROOT}/assets/logos/t/{LF(b)}.webp"
    return node

def crumbs_html(items):
    return '<nav class="bc">' + " › ".join(f'<a href="{u}">{esc(n)}</a>' if u else esc(n) for n, u in items) + "</nav>"


def alert_box(obj, lang="ar"):
    if not obj or not obj.get("alertAr"): return ""
    lbl = obj.get("alertLabel") or "إشعار رسمي من البنك"
    body = obj["alertAr"]
    link_txt = "الإشعار الرسمي على موقع البنك ↗"
    if lang == "en":   # every Arabic string on the page must exist in English too
        lbl, body, link_txt = tr(lbl), tr(body), "Official notice on the bank's website ↗"
        if obj.get("alertEn"): body = obj["alertEn"]
    # 31 Dec 2026 (Mohamed, via main): the notice links to the bank's own announcement page in the reader's language
    url = (obj.get("alertUrlEn") or obj.get("alertUrl")) if lang == "en" else obj.get("alertUrl")
    link = (f'<p><a href="{uhref(url)}" target="_blank" rel="noopener noreferrer">{html.escape(link_txt)}</a></p>' if url else "")
    return (f'<div class="card" style="border:1px solid var(--eb-gold-10);background:var(--eb-cream-4)">'
            f'<p style="margin:0 0 .4em;font-weight:800">{html.escape(lbl)}</p>'
            f'<p style="margin:0">{html.escape(body)}</p>{link}</div>')


# 18 Dec 2026: the customer segment the bank itself names for the product, printed on the product page
# exactly as the card prints it (same field, same wording, no new layout - one more row in the facts).
SEG_BULLET = {
 "أفراد": ("للأفراد", "For individuals"),
 "أفراد فقط": ("للأفراد فقط", "For individuals only"),
 "شركات": ("للشركات", "For companies"),
 "شركات فقط": ("للشركات فقط", "For companies only"),
 "هيئات": ("للهيئات", "For institutions"),
 "هيئات فقط": ("للهيئات فقط", "For institutions only"),
 "أشخاص اعتبارية": ("للأشخاص الاعتبارية", "For legal entities"),
 "أشخاص اعتبارية فقط": ("للأشخاص الاعتبارية فقط", "For legal entities only"),
 "أفراد وشركات": ("للأفراد والشركات", "For individuals and companies"),
 "أفراد وشركات فقط": ("للأفراد والشركات فقط", "For individuals and companies only"),
 "أفراد طبيعيون وأشخاص اعتبارية": ("للأفراد الطبيعيين والأشخاص الاعتبارية", "For individuals (natural persons) and legal entities"),
 "أفراد طبيعيون وشركات": ("للأفراد الطبيعيين والشركات", "For individuals (natural persons) and companies"),
}


def seg_text(p, lang):
    seg = (p.get("segment") or "").strip()
    if not seg:
        return ""
    hit = SEG_BULLET.get(seg)
    if hit:
        return hit[1] if lang == "en" else hit[0]
    # 27 Dec 2026 (main, from the gate): the segment row copied its value through, so a source that prints
    # «غير متاح» for the segment printed it in Arabic on 211 English pages.
    return tr(seg) if lang == "en" else seg


def bank_notice(b, lang):
    """31 Dec 2026 (Mohamed, via main): a bank that announced a sale of its retail business says so on its
    own cards and its bank page, with the link to the bank's own notice - never a press link."""
    n = (banks.get(b) or {}).get("notice")
    if not n:
        return ""
    txt = n["en"] if lang == "en" else n["ar"]
    url = n["urlEn"] if lang == "en" else n["urlAr"]
    lbl = n["linkEn"] if lang == "en" else n["linkAr"]
    return ('<div class="card" style="border-inline-start:4px solid var(--eb-gold);margin:.6em 0">'
            f'<p style="margin:0;font-weight:700">{esc(txt)}</p>'
            f'<p style="margin:.35em 0 0"><a href="{esc(url)}" rel="noopener" target="_blank">{esc(lbl)}</a></p></div>')


CUR_AR = {
    "EGP": ("جنيه مصري", "Egyptian pound"),
    "USD": ("دولار أمريكي", "US dollar"),
    "EUR": ("يورو", "euro"),
    "GBP": ("جنيه إسترليني", "pound sterling"),
    "SAR": ("ريال سعودي", "Saudi riyal"),
    "AED": ("درهم إماراتي", "UAE dirham"),
    "QAR": ("ريال قطري", "Qatari riyal"),
    "AUD": ("دولار أسترالي", "Australian dollar"),
    "KWD": ("دينار كويتي", "Kuwaiti dinar"),
}
CUR_AR_LABEL = ("العملات", "Currencies")


def product_page(p, lang):
    ui = UI[lang]; b = p["bankId"]; bn = bname(b, lang)
    name = L(p, lang, p["name"]); cat = CAT[p["category"]][1 if lang == "en" else 0]
    cat1 = CATS1[p["category"]][1 if lang == "en" else 0]
    rate = _en_rate(p, lang) if lang == "en" else L(p, lang, p["rateDisplay"])
    if lang == "en":
        rate = _en_clean(rate)
    _pl = payout_lines(p, lang)
    if _pl:
        _lines, _note = _pl
        rate = " — ".join(f"{a}: {b}" for a, b in _lines) + (f" ({_note})" if _note else "")
        rate_html = ('<div class="rate" style="font-size:clamp(.85rem,3.3vw,1.25rem);line-height:1.5">'
                     + "".join(f'<div>{esc(a)}: {_iso_all(b)}</div>' for a, b in _lines) + '</div>'
                     + (f'<div style="font-size:.8rem;font-weight:700;color:var(--eb-grey-600);margin-top:.15rem">{esc(_note)}</div>' if _note else ""))
    else:
        # 27 Dec 2026 (main): an instrument that pays a total over its whole term printed that total inside
        # the rate cell, so the big number read as a yearly rate. The big number is the annual equivalent;
        # the total for the term sits on its own line under it.
        _rt = str(rate)
        _cm = re.match(r"^(.*?)\s*\(((?:إجمالي على المدة|total over the term)\s*:[^()]*)\)\s*$", _rt, re.I)
        if _cm:
            _big = _cm.group(1).strip(); _tot = _cm.group(2).strip()
            # 27 Dec 2026 (main, 390 review): «معادل» on its own line under the number broke the big figure
            # into two lines. It belongs on the small line with the total, so the figure stays one line.
            _big = re.sub(r"\s*معادل\s*$", "", _big)
            # 27 Dec 2026 (main): a qualifier in the parentheses read as if the total were the yearly
            # equivalent. The big figure already says "per year", so the total line carries no qualifier.
            if lang == "en":
                _big = re.sub(r"\s*annual equivalent\s*$", "", _big, flags=re.I)
                if not re.search(r"per year|annually|a year", _big, re.I):
                    _big += " per year"
                _tot = re.sub(r"^(?:إجمالي على المدة|total over the term)\s*:", "Total over the term:", _tot, flags=re.I)
            # the term is already inside the total when the source states it («عن 5 سنوات»); add it only
            # when the string does not carry it, so it never reads "عن 5 سنوات عن 5 سنوات".
            if not re.search(r"\bعن\b|\bfor\b|\bover\b", _tot):
                _dm = re.match(r"^(\d+)\s*(?:سنوات|سنة|أعوام|عام|years?|yrs?)", str(L(p, lang, p.get("duration") or "")).strip())
                if _dm:
                    _tot += (" عن %s سنوات" % _dm.group(1)) if lang == "ar" else (" over %s years" % _dm.group(1))
            rate_html = (f'<span class="rate">{esc(_big)}</span>'
                         '<div style="font-size:.8rem;font-weight:700;color:var(--eb-grey-600);margin-top:.25rem">'
                         + esc(_tot) + '</div>')
        else:
            rate_html = f'<span class="rate">{esc(rate)}</span>'
    # 13 Dec 2026 (preview only): rows whose bank publishes a ladder but no single headline figure get the
    # highest published tier as their comparison number, and the card says so, so the number is never read
    # as the product's headline rate.
    if p.get("topTierOnly"):
        _tt = ("أعلى شريحة معلنة — مش المعدل الأساسي" if lang == "ar"
               else "Highest published tier, not a headline rate")
        rate_html += ('<div style="font-size:.8rem;font-weight:700;color:var(--eb-grey-600);margin-top:.25rem">'
                      + _tt + '</div>')
    dur = L(p, lang, p["duration"]); pay = L(p, lang, p["payout"]); mn = L(p, lang, p["minAmount"])
    # 28 Dec 2026 (main, Mohamed's rule of 19 Dec): a cumulative instrument pays at maturity, so when the
    # source prints no payout frequency the row says «عند الاستحقاق» rather than «غير متاح».
    if pay in ("غير متاح", "غير متاح في المصدر", "Not available", "Not available in the source") \
            and "إجمالي على المدة" in str(p.get("rateDisplay") or ""):
        pay = "عند الاستحقاق" if lang == "ar" else "At maturity"
    rev = L(p, lang, p["reviewedDate"]); srcl = src_undated(lang, L(p, lang, p["sourceLabel"])); stype = L(p, lang, p["sourceType"])
    red = L(p, lang, p.get("redemption") or NA_AR); fees = L(p, lang, p.get("periodicFees") or NA_AR)
    # 13 Dec 2026 (Muse review, Mohamed): a bare «غير متاح» on the redemption row reads as "redemption is
    # forbidden"; say the source does not publish it. Preview-only until Mohamed approves it for prod.
    if True:
        _nas = {"غير متاح", "غير متاح في المصدر", "Not available", "Not available in the source"}
        if red in _nas:
            red = L(None, lang, "غير متاح في المصدر")
        if fees in _nas:
            fees = L(None, lang, "غير متاح في المصدر")
    _nkey = (p.get("bankId"), (p.get("name") or "").strip())
    _cur = str(p.get("currency") or "EGP").upper()
    _tname = name
    # In English two currency variants can translate to the same name even when the Arabic names differ
    # («شهادة ادخار الثلاث سنوات» vs «شهادة الادخار الدولارية الثلاثية»), so the English title always
    # carries the currency of a non-EGP product.
    if _NAME_DUP.get(_nkey, 0) > 1 or (lang == "en" and _cur != "EGP"):
        if _cur != "EGP":
            _tname = f"{name} ({_cur})"
        if _NAME_DUP_CUR.get(_nkey + (_cur,), 0) > 1 and p.get("payout"):
            _tname = f"{_tname} · {L(p, lang, p['payout'])}"
    if lang == "en":
        title = fit_title(f"{_tname} - {bn}", "Egyptian banks savings rates")
        desc = f"{_tname} at {bn}: {rate}. Term: {dur}. Minimum: {mn}. Reviewed {rev} from the official source."
    else:
        title = fit_title(f"{_tname} - {bn}", "أسعار الادخار في البنوك المصرية")
        desc = f"{_tname} من {bn}: {rate}. المدة: {dur}. الحد الأدنى: {mn}. مراجعة {rev} من المصدر الرسمي."
    desc = fit_text(desc, 160)
    # 13 Dec 2026 (Muse review, relayed by Mohamed): a field the source does not print is shown and marked
    # «غير متاح في المصدر» instead of disappearing from the card. The fees row used to be dropped when the
    # product carried the not-available wording, and renewal, tax, multiples and the break penalty had no row
    # at all, so a card could look complete while the source says nothing about them.
    def _na(v):
        v = L(p, lang, v) if v else NA_AR
        return L(None, lang, "غير متاح في المصدر") if v in _NAS_SET else v
    _NAS_SET = {"غير متاح", "غير متاح في المصدر", "Not available", "Not available in the source"}
    _seg = seg_text(p, lang)
    rows = [(ui["rate"], rate_html), (ui["dur"], esc(dur)), (ui["payout"], esc(pay)), (ui["min"], esc(mn))]
    # 31 Dec 2026 (Mohamed, via main): a product the bank publishes in more than one currency says so on
    # its card, in the order the bank's page lists them, and only with currencies the page actually names.
    _curs = [c for c in (p.get("currencies") or []) if str(c).upper() in CUR_AR]
    if len(_curs) > 1:
        _cl = (", " if lang == "en" else "، ").join((CUR_AR[str(c).upper()][1 if lang == "en" else 0]) for c in _curs)
        rows.append((CUR_AR_LABEL[1 if lang == "en" else 0], esc(_cl)))
    if _seg:
        rows.append((ui["segment"], esc(_seg)))
    rows += [
            (ui["red"], esc(red)), (ui["fees"], esc(fees)),
            (ui["renew"], esc(_na(p.get("renewal")))),
            (ui["tax"], esc(_na(p.get("tax")))),
            (ui["mult"], esc(_na(p.get("multiples")))),
            (ui["brk"], esc(_na(p.get("breakPenalty"))))]
    facts = "".join(f"<tr><th>{esc(k)}</th><td>{v}</td></tr>" for k, v in rows)
    tiers = ""
    fcard = ""
    if p.get("formula"):
        fo = p["formula"]; cf = p.get("computedFrom") or {}
        if lang == "en":
            fcard = ('<h2>How the bank sets the rate</h2><div class="card">'
                     f'<p>{esc(fo.get("bankWordingEn") or "")}</p>'
                     f'<p>CBE deposit rate used: <b>{cf.get("rate"):.2f}%</b> ({esc(_en_date(cf.get("asOf")))}) — '
                     f'<a href="{uhref(cf.get("sourceUrl") or "")}" target="_blank" rel="noopener noreferrer">official CBE press release ↗</a></p>'
                     '<p>The figures on this page are computed from that rate, not published by the bank.</p></div>')
        else:
            fcard = ('<h2>معادلة العائد</h2><div class="card">'
                     f'<p>صفحة البنك بتحدد العائد كده: {esc(fo.get("bankWordingAr") or "")}</p>'
                     f'<p>سعر إيداع المركزي المستخدم: <b>{cf.get("rate"):.2f}%</b> ({esc(cf.get("asOf") or "")}) — '
                     f'<a href="{uhref(cf.get("sourceUrl") or "")}" target="_blank" rel="noopener noreferrer">البيان الرسمي للبنك المركزي ↗</a></p>'
                     '<p>الأرقام اللي فوق ناتج محسوب من السعر ده، مش رقم منشور من البنك.</p></div>')
    if p.get("tiers") and not _pl:
        tiers = f'<h2>{esc(ui["tiers"])}</h2><div class="card"><table class="list">' + "".join(
            f"<tr><td>{esc(L(p, lang, t.get('label','')))}</td><td>{esc(L(p, lang, t.get('rate','')))}</td></tr>" for t in p["tiers"]) + "</table></div>"
    notes = ""
    if p.get("notes"):
        notes = f'<h2>{esc(ui["notes"])}</h2><div class="card"><ul>' + "".join(f"<li>{linkify(L(p, lang, n))}</li>" for n in p["notes"]) + "</ul></div>"
    src = (f'<a href="{uhref(p["sourceUrl"])}" target="_blank" rel="noopener noreferrer">{esc(srcl)} ↗</a>'
           if p.get("sourceUrl") else f'<span>{esc(srcl)}</span>')
    if p.get("productUrl"):
        src += (f'<br><a href="{uhref(p["productUrl"])}" target="_blank" rel="noopener noreferrer">'
                f'{esc(L(None, lang, "صفحة المنتج الرسمية على موقع البنك"))} ↗</a>')
    for doc in (p.get("sourceDocs") or []):
        src += (f'<br><a href="{uhref(doc["url"])}" target="_blank" rel="noopener noreferrer">'
                f'{esc(L(p, lang, doc["label"]))} ↗</a>')
    chips = f'<span class="chip">{esc(cat1)}</span><span class="chip">{esc(L(p, lang, p["rateTypeLabel"]))}</span>' + (f'<span class="chip">{esc(CURLBL[_curlab(p)][lang])}</span>' if _curlab(p) in CURLBL else "")
    sib = [q for q in products if q["bankId"] == b and q["category"] == p["category"] and q["id"] != p["id"]][:6]
    more = ""
    if sib:
        more = f'<h2>{esc(ui["other"])}</h2><div class="card"><ul>' + "".join(
            f'<li><a href="{purl(lang, b, q["id"])}">{esc(L(q, lang, q["name"]))}</a></li>' for q in sib) + f'</ul><p><a href="{purl(lang, b)}">{esc(ui["allp"])} {esc(bn)}</a></p></div>'
    logo = f'<img class="logo" src="/assets/logos/t/{LF(b)}.webp" alt="{esc(bn)}" width="112" height="56" decoding="async">' if banks[b].get("logoUrl") else ""
    bc = [(ui["home"], f"{BASE}/"), (bn, purl(lang, b)), (name, None)]
    alrt = alert_box(p if p.get("alertAr") else banks[b], lang)
    body = (crumbs_html(bc) + hd(logo, name) + alrt + (f'<p style="margin:.2em 0;font-weight:700;color:var(--eb-grey-600)">{esc(L(p, lang, p["subtitle"]))}</p>' if p.get("subtitle") else "") + f'<p class="chips">{chips}</p>'
            f'<div class="card"><table>{facts}</table></div>{fcard}{tiers}{notes}'
            f'<h2>{esc(ui["src"])}</h2><div class="card"><p>{src}</p><p>{esc(ui["stype"])}: {esc(stype)}<br>{esc(ui["rev"])}: {esc(rev)}</p></div>'
            f'{more}<p><a class="btn" href="{BASE}/{"?lang=en" if lang == "en" else ""}#plan-section">{esc(ui["calc"])}</a></p>')
    canon = curl(lang, b, p["id"])
    _extra = [product_node(p, lang, canon)] if isinstance(p.get("headlineRate"), (int, float)) else []
    jl = ld(lang, [(n, ROOT + (u or "")[len(BASE):] if u else canon) for n, u in bc], title, desc, canon, _extra)
    # 14 Dec 2026 (Mohamed, via main: «نشيل الـnoindex عن المنتجات اللي مالهاش سعر منشور وتدخل خريطة الموقع»):
    # a card with no published rate is still a real page with bank, type, term, source and link, so it is indexable.
    return shell(lang, title, desc, f"/banks/{b.lower()}/{p['id']}/", f"/en/banks/{b.lower()}/{p['id']}/", canon, body, jl, noidx=False)


def notice_page(p, lang):
    """A withdrawn product: the URL still answers, the page says the bank no longer offers it.
    21 Dec 2026 (Mohamed, via main): a row retired because it duplicated another card carries redirectTo,
    and its old URL answers with a redirect page instead of a "no longer offered" notice - GitHub Pages
    cannot send a 301, so the page forwards with a meta refresh and a visible link."""
    ui = UI[lang]; b = p["bankId"]; bn = bname(b, lang)
    to = p.get("redirectTo")
    if to:
        target = (("/en" + to) if lang == "en" else to)
        name = p["nameEn"] if lang == "en" else p["nameAr"]
        if lang == "en":
            title = f"{name} - {bn} | moved"
            desc = f"{name} at {bn} is listed on another page of this site."
            lead = "This product is listed on another page:"
            btn = "Go to the product page"
        else:
            title = f"{name} - {bn} | المنتج في صفحة تانية"
            desc = f"{name} من {bn} معروض في صفحة تانية على الموقع."
            lead = "المنتج ده معروض في صفحة تانية:"
            btn = "افتح صفحة المنتج"
        body = (crumbs_html([(ui["home"], f"{BASE}/"), (bn, purl(lang, b)), (name, None)])
                + hd("", name)
                + f'<div class="card"><p style="font-weight:700;margin:0 0 .4em">{esc(lead)}</p>'
                + f'<p style="margin:0"><a class="btn" href="{BASE}{target}">{esc(btn)}</a></p></div>'
                + f'<p><a href="{purl(lang, b)}">{"Back to " + esc(bn) if lang == "en" else "رجوع إلى " + esc(bn)}</a></p>')
        canon = curl(lang, b, p["id"])
        page = shell(lang, title, desc, f"/banks/{b.lower()}/{p['id']}/", f"/en/banks/{b.lower()}/{p['id']}/",
                     ROOT + target, body, "", noidx=True)
        page = page.replace("<head>", '<head>\n<meta http-equiv="refresh" content="0;url=%s%s">' % (BASE, target), 1)
        return page
    name = p["nameEn"] if lang == "en" else p["nameAr"]
    gone = p["reasonEn"] if lang == "en" else p["reasonAr"]
    rev = (p.get("removedOnEn") or p.get("removedOn") or "") if lang == "en" else (p.get("removedOn") or "")
    if lang == "en":
        title = f"{name} - {bn} | no longer offered"
        desc = f"{name} at {bn} is no longer offered. Removed from the listings on {rev}."
        back = f"Back to {bn}"
        allc = "All certificates and deposits"
    else:
        title = f"{name} - {bn} | المنتج مش معروض"
        desc = f"{name} من {bn} مش معروض حاليًا. اتشال من القوائم في {rev}."
        back = f"رجوع إلى {bn}"
        allc = "كل الشهادات والودائع"
    logo = f'<img class="logo" src="/assets/logos/t/{LF(b)}.webp" alt="{esc(bn)}" width="112" height="56" decoding="async">' if banks[b].get("logoUrl") else ""
    bc = [(ui["home"], f"{BASE}/"), (bn, purl(lang, b)), (name, None)]
    body = (crumbs_html(bc) + hd(logo, name)
            + f'<div class="card"><p style="font-weight:700;margin:0 0 .4em">{esc(gone)}</p>'
            + (f'<p style="margin:0;opacity:.8">{esc(("Removed on ") if lang == "en" else "اتشال من القوائم في ")}{esc(rev)}</p>' if rev else "")
            + "</div>"
            + f'<p><a class="btn" href="{purl(lang, b)}">{esc(back)}</a></p>'
            + f'<p><a href="{BASE}/{"deposits/" if p.get("category") == "deposits" else "certificates/"}">{esc(allc)}</a></p>')
    canon = curl(lang, b, p["id"])
    jl = ld(lang, [(n, ROOT + (u or "")[len(BASE):] if u else canon) for n, u in bc], title, desc, canon)
    return shell(lang, title, desc, f"/banks/{b.lower()}/{p['id']}/", f"/en/banks/{b.lower()}/{p['id']}/", canon, body, jl, noidx=True)


def LIST_RATE(p, lang, only=None):
    """13 Dec 2026 (preview pilot): in the listing, a product with tiers shows one row per tier
    (amount -> rate) instead of the min-max range.
    27 Dec 2026 (Mohamed, via main): with only=<tier> the cell carries that one option, so a card
    that shows a single rate keeps the same source line and the same markup."""
    tiers = [only] if only is not None else (p.get("tiers") or [])
    out = []
    # 13 Dec 2026 (Mohamed, via main): a row without a tier table returned the rate alone, so the new
    # USD/GBP/EUR rows on the FAB page carried no source line while the EGP rows did. Every row ends with
    # its source line now, tiers or not.
    if not tiers:
        # 21 Dec 2026 (correction 12): a formula product carries its own English rate text
        # (rateDisplayEn); without it the English bank page showed the Arabic sentence.
        out.append(esc(_en_rate(p, lang) if lang == "en" else L(p, lang, p.get("rateDisplay") or "")))
    for t in tiers:
        lab = esc(L(p, lang, str(t.get("label") or "")))
        rate = esc(L(p, lang, str(t.get("rate") or "")))
        out.append(f'<div class="tier-row"><span class="tier-lab">{lab}</span>{tier_val_html(rate)}</div>')
    src = src_undated(lang, L(p, lang, p.get("sourceLabel") or ""))
    # 13 Dec 2026 (Mohamed, via Muse): a row's source line has to say when we last checked it. The CIB
    # deposit bulletin carries no printed date, so its rows named the document and nothing else. The date is
    # appended only when the label does not already carry one.
    rev = p.get("reviewedDate") or ""
    if src and rev and not re.search(r"\d{4}|\d{1,2}\s+(?:يناير|فبراير|مارس|أبريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر)|(?:January|February|March|April|May|June|July|August|September|October|November|December)", src):
        _rev = rev
        if lang == "en":
            for _k, _v in MONTHS.items(): _rev = _rev.replace(_k, _v)
            # 27 Dec 2026 (main, from the gate): a row whose review date is «غير متاح» printed the Arabic
            # inside the English line ("Reviewed غير متاح") because the cell was copied, not translated.
            _rev = tr(_rev)
        src = src + (" — " if src else "") + ("Reviewed " if lang == "en" else "مراجعة ") + _rev
    if src:
        out.append(f'<div style="font-size:11px;opacity:.65;margin-top:2px">{esc(src)}</div>')
    return "".join(out)

def _rate_num(v):
    m = re.search(r"(\d+(?:\.\d+)?)\s*%", str(v or ""))
    return float(m.group(1)) if m else None

_SPLIT_PAYOUT = re.compile(r"صرف|شهري|يومي|ربع\s*سنوي|نصف\s*سنوي|سنوي|monthly|daily|quarterly|semi-?annual|annual", re.I)
_SPLIT_TERM = re.compile(r"\d+\s*(?:سنوات|سنة|أشهر|شهور|شهر)|\b\d+\s*(?:years?|yrs?|months?)\b", re.I)
_SPLIT_YEARBAND = re.compile(r"^\s*(?:ال)?سنة\s+(?:ال)?(?:أولى|اولى|ثانية|ثالثة|رابعة|خامسة|سادسة|سابعة|ثامنة|تاسعة|عاشرة)|^\s*(?:year|yr)\s*\d", re.I)
_SPLIT_AMTBAND = re.compile(r"جم|جنيه|ألف|الف|مليون|دولار|ريال|درهم|\bEGP\b|\bUSD\b|\bEUR\b|\d{1,3}(?:,\d{3})", re.I)

def _is_option(tier):
    """27 Dec 2026 (Mohamed, via main): only a payout periodicity or a term makes a second card.
    A declining certificate's year bands and an amount band stay inside one card with their table."""
    lab = str((tier or {}).get("label") or "")
    if _SPLIT_YEARBAND.search(lab) or _SPLIT_AMTBAND.search(lab):
        return False
    return bool(_SPLIT_PAYOUT.search(lab) or _SPLIT_TERM.search(lab))

def CARD_SPLIT(p, lang):
    """27 Dec 2026 (Mohamed, via main: «دي تمام، اتفضل»): one card carries one rate.
    A product with more than one rate option - payout periodicity, term, or amount band - is listed
    once per option: the option becomes a suffix on the name so the cards cannot be confused, and each
    card ranks by its own rate instead of the product's headline rate. The product page is untouched
    and still shows every option of the product in one place."""
    tiers = p.get("tiers") or []
    opts = [t for t in tiers if _is_option(t)]
    if len(opts) < 2:
        return [{"suffix": "", "rate": LIST_RATE(p, lang), "sort": _rank(p)}]
    out = []
    for t in opts:
        lab = L(p, lang, str(t.get("label") or ""))
        num = _rate_num(t.get("rate"))
        out.append({"suffix": lab, "rate": LIST_RATE(p, lang, only=t),
                    "sort": num if num is not None else _rank(p)})
    return out

def bank_page(b, lang):
    ui = UI[lang]; bn = bname(b, lang)
    ps = [p for p in products if p["bankId"] == b]
    # 21 Dec 2026 (main): one «تصفية» button opens every filter the bank page needs - currency, product type
    # and conventional/islamic - instead of a row of chips per dimension. The badge counts the active filters,
    # the counter under the heading follows every choice, and a section left with nothing in it disappears.
    _curs = []
    for _p in ps:
        _c = _curlab(_p)
        if _c and _c not in _curs:
            _curs.append(_c)
    _cats = []
    for _p in ps:
        if _p["category"] not in _cats:
            _cats.append(_p["category"])
    _CURL = {"EGP": ("جنيه", "EGP"), "USD": ("دولار", "USD"), "EUR": ("يورو", "EUR"),
             "GBP": ("إسترليني", "GBP"), "AED": ("درهم", "AED"), "SAR": ("ريال", "SAR"),
             "QAR": ("ريال قطري", "QAR"), "AUD": ("دولار أسترالي", "AUD"), "FX": ("عملات أجنبية", "FX")}
    _CATL = {"accounts": ("حسابات", "Accounts"), "certificates": ("شهادات", "Certificates"),
             "deposits": ("ودائع", "Deposits"), "funds": ("صناديق", "Funds")}
    _i18 = 1 if lang == "en" else 0
    _groups = []
    if len(_curs) > 1:
        _opts = ['<button type="button" class="fopt is-on" data-g="cur" data-v="all">%s</button>' % ("All" if lang == "en" else "الكل")]
        for _c in ["EGP", "USD", "EUR", "GBP", "AED", "SAR", "QAR", "AUD", "FX"]:
            if _c in _curs:
                _opts.append('<button type="button" class="fopt" data-g="cur" data-v="%s">%s</button>' % (_c, esc(_CURL.get(_c, (_c, _c))[_i18])))
        _groups.append((("Currency" if lang == "en" else "العملة"), "".join(_opts)))
    if len(_cats) > 1:
        _opts = ['<button type="button" class="fopt is-on" data-g="cat" data-v="all">%s</button>' % ("All" if lang == "en" else "الكل")]
        for _c in ("accounts", "certificates", "deposits", "funds"):
            if _c in _cats:
                _opts.append('<button type="button" class="fopt" data-g="cat" data-v="%s">%s</button>' % (_c, esc(_CATL[_c][_i18])))
        _groups.append((("Product type" if lang == "en" else "نوع الوعاء"), "".join(_opts)))
    if any(bool(_p.get("islamic")) for _p in ps) and any(not _p.get("islamic") for _p in ps):
        _opts = ('<button type="button" class="fopt is-on" data-g="mode" data-v="all">%s</button>' % ("All" if lang == "en" else "الكل")
                 + '<button type="button" class="fopt" data-g="mode" data-v="0">%s</button>' % ("Conventional" if lang == "en" else "نمطي")
                 + '<button type="button" class="fopt" data-g="mode" data-v="1">%s</button>' % ("Islamic" if lang == "en" else "إسلامي"))
        _groups.append((("Style" if lang == "en" else "النمط"), _opts))
    # 22 Dec 2026 (Mohamed, via main): the bank pages use the category pages' filter control now
    # (/assets/cat-filter.css + /assets/bank-filter.js): same button, panel, badge and clear-all, dropdown on a
    # desktop and a sheet from the bottom on a phone. The groups are built in the script from the rows the page
    # already writes, so the page still works with JS off.
    _curbar = '<div id="bank-filter-host"></div>' if len(_groups) > 1 else ""
    # 23 Dec 2026 (Mohamed, via main): a bank that publishes no verifiable savings product gets its own
    # title and intro from its bank record instead of the generic «certificates, deposits and accounts» line.
    title = banks[b].get("titleEn" if lang == "en" else "titleAr") or (f"{bn}: " + ("savings certificates, deposits and savings accounts - rates | Egyptian banks" if lang == "en" else "شهادات الادخار والودائع وحسابات التوفير - الأسعار | البنوك المصرية"))
    n = len(ps)
    desc = banks[b].get("descEn" if lang == "en" else "descAr") or (f"Rates of {n} savings products at {bn} (certificates, deposits, savings accounts), each checked against the bank's official source." if lang == "en"
            else f"أسعار {n} منتجاً ادخارياً في {bn} (شهادات وودائع وحسابات توفير)، كل منها مراجع من المصدر الرسمي للبنك.")
    secs = ""
    G = [(False, "الأوعية الادخارية النمطية", "Conventional savings products"), (True, "الأوعية الادخارية الإسلامية", "Islamic savings products")]
    labels = {"accounts": ("حسابات الادخار", "Savings accounts"), "certificates": ("شهادات الادخار", "Savings certificates"), "deposits": ("الودائع", "Deposits")}
    for isl, tar, ten in G:
        gp = [p for p in ps if bool(p.get("islamic")) == isl]
        if not gp: continue
        secs += f'<h2 class="grp">{esc(ten if lang=="en" else tar)}</h2>'
        for c in ("accounts", "certificates", "deposits"):
            cp = [p for p in gp if p["category"] == c]
            if not cp: continue
            secs += f'<h3>{esc(labels[c][1 if lang=="en" else 0])}</h3><div class="card"><table class="list rs"><thead><tr><th>{esc(ui["name"])}</th><th>{esc(ui["rate"])}</th><th>{esc(ui["dur"])}</th><th>{esc(ui["min"])}</th></tr></thead><tbody>'
            for p, _c in [(p, c) for p in cp for c in CARD_SPLIT(p, lang)]:
                # 15 Dec 2026 (Mohamed): a card whose own name already names the currency keeps the name alone.
                cur = "" if p.get("noCurSuffix") else (f' ({esc(CURLBL[_curlab(p)][lang])})' if _curlab(p) in CURLBL else "")
                secs += (f'<tr data-cur="{esc(_curlab(p))}" data-cat="{esc(p["category"])}" data-isl="{1 if p.get("islamic") else 0}"><td class="nm"><a href="{purl(lang, b, p["id"])}">{esc(L(p, lang, p["name"]))}{(" — " + esc(_c["suffix"])) if _c["suffix"] else ""}</a>{cur}{SUB(p, lang)}{LIST_META(p, lang)}</td><td data-l="{esc(ui["rate"])}">{_c["rate"]}</td>'
                         f'<td data-l="{esc(ui["dur"])}">{esc(L(p, lang, p["duration"]))}</td><td data-l="{esc(ui["min"])}">{esc(L(p, lang, p["minAmount"]))}</td></tr>')
            secs += "</tbody></table></div>"
    logo = f'<img class="logo" src="/assets/logos/t/{LF(b)}.webp" alt="{esc(bn)}" width="112" height="56" decoding="async">' if banks[b].get("logoUrl") else ""
    bc = [(ui["home"], f"{BASE}/"), (bn, None)]
    revs = sorted({p["reviewedDate"] for p in ps})
    alrt = alert_box(banks[b], lang)
    _fx = banks[b].get("fxNoteAr") or ""
    if _fx:
        alrt += ('<div class="card" style="border:1px solid var(--eb-gold-10);background:var(--eb-cream-4)">'
                 f'<p style="margin:0">{esc(L(None, lang, _fx))}</p></div>')
    empty = "" if ps else f'<div class="card"><p>{esc(banks[b].get("noProductsNoteEn") if (lang == "en" and banks[b].get("noProductsNoteEn")) else L(None, lang, banks[b].get("noProductsNote") or "لا توجد منتجات منشورة لهذا البنك."))}</p></div>'
    # 14 Dec 2026 (Mohamed, via main): a bank record may carry its customer segments with the joining
    # condition exactly as the bank prints it. Rendered as its own section on the bank page.
    seg_block = ""
    _segs = banks[b].get("segments") or []
    if _segs:
        _t = banks[b].get("segmentsTitleEn" if lang == "en" else "segmentsTitle") or ("Customer segments" if lang == "en" else "شرائح العملاء")
        _c1 = "Segment" if lang == "en" else "الشريحة"
        _c2 = "Joining condition as the bank prints it" if lang == "en" else "شرط الانضمام كما يطبعه البنك"
        _rows = "".join(
            f'<tr><td class="nm">{esc(s.get("nameEn") if lang == "en" else s.get("name"))}</td>'
            f'<td>{esc(s.get("textEn") if lang == "en" else s.get("text"))}</td></tr>' for s in _segs)
        _note = banks[b].get("segmentsNoteEn" if lang == "en" else "segmentsNote") or ""
        seg_block = (f'<h2 id="segments">{esc(_t)}</h2><div class="card"><table class="list rs">'
                     f'<thead><tr><th>{esc(_c1)}</th><th>{esc(_c2)}</th></tr></thead><tbody>{_rows}</tbody></table>'
                     + (f'<p class="disc">{esc(_note)}</p>' if _note else "") + "</div>")
    # 21 Dec 2026 (Mohamed, via main - بند 18): the segment definition sits at the bottom of the page,
    # after every price, so the first time a segment name appears in the tables above it now links to it.
    if _segs and secs:
        _short = []
        for _s in _segs:
            _nm = ((_s.get("nameEn") if lang == "en" else _s.get("name")) or "").replace("CIB ", "").strip()
            if _nm and _nm not in _short:
                _short.append(_nm)
        _best = None
        for _nm in _short:
            _i = secs.find(">" + _nm + " ")
            if _i >= 0 and (_best is None or _i < _best[0]):
                _best = (_i, _nm)
        if _best:
            _i, _nm = _best
            secs = (secs[:_i] + '><a href="#segments" style="color:inherit;text-decoration:underline dotted;text-underline-offset:3px">' + esc(_nm) + "</a> "
                    + secs[_i + len(_nm) + 2:])
    body = crumbs_html(bc) + hd(logo, bn) + alrt + f"<p id=\"bank-count\" data-tpl=\"{esc(ui['count'])}: {{n}}\">{esc(ui['count'])}: {n}</p>" + _curbar + empty + secs + seg_block
    canon = curl(lang, b)
    jl = ld(lang, [(ui["home"], ROOT + "/"), (bn, canon)], title, desc, canon, [bank_node(b, lang, canon)])
    return shell(lang, title, desc, f"/banks/{b.lower()}/", f"/en/banks/{b.lower()}/", canon, body, jl, bank_ui=True)

# ---- category landing pages (AR only): /certificates/ /deposits/ /accounts/ /funds/ ----
LAND = {
 "certificates": ("شهادات البنوك المصرية", "شهادات الادخار في البنوك المصرية: مقارنة الأسعار والعوائد", "certificates"),
 "deposits": ("ودائع البنوك المصرية", "الودائع في البنوك المصرية: مقارنة الأسعار والعوائد", "deposits"),
 "accounts": ("حسابات البنوك المصرية", "حسابات الادخار والتوفير في البنوك المصرية: مقارنة الأسعار", "accounts"),
}
LAND_NAV = [("/certificates/", "شهادات البنوك المصرية"), ("/deposits/", "ودائع البنوك المصرية"), ("/accounts/", "حسابات البنوك المصرية"), ("/funds/", "صناديق الاستثمار في البنوك المصرية")]
# 21 Dec 2026 (Mohamed, via main - بند 9 of the Muse report): until now /en/ was a noindex redirect to
# /?lang=en, so the 1,146 English product pages had no indexed page above them. The English landing pages
# below are real English HTML, built from the same data and the same layout as the Arabic ones, and each
# pair declares the other with hreflang.
LAND_EN = {
 "certificates": ("Savings certificates in Egyptian banks", "savings certificates", "certificates"),
 "deposits": ("Deposits in Egyptian banks", "deposits", "deposits"),
 "accounts": ("Savings accounts in Egyptian banks", "savings accounts", "accounts"),
}
LAND_NAV_EN = [("/en/certificates/", "Savings certificates"), ("/en/deposits/", "Deposits"),
               ("/en/accounts/", "Savings accounts"), ("/en/funds/", "Investment funds")]
def land_nav(cur, lang="ar"):
    nav = LAND_NAV_EN if lang == "en" else LAND_NAV
    return '<p>' + " &nbsp;|&nbsp; ".join(esc(n) if u == cur else f'<a href="{BASE}{u}">{esc(n)}</a>' for u, n in nav) + '</p>'
def _hr(p):
    v = p.get("headlineRate")
    return v if isinstance(v, (int, float)) else -1
def _rank(p):
    """Ranking basis for the list pages. 21 Dec 2026 (Mohamed's decision on بند 1): a tiered product ranks
    by its term-average rate, because the average is what a visitor actually compares; everything else ranks
    by its headline rate. A product with no published figure sorts last, exactly as before."""
    for k in ("termAvgRate", "headlineRate"):
        v = p.get(k)
        if isinstance(v, (int, float)):
            return v
    return -1
def cat_page(cat, lang="ar"):
    en = lang == "en"
    h1, ttl, _ = (LAND_EN if en else LAND)[cat]
    # The English list ranks by annual rate: a tiered product enters at its term-average rate, so a certificate
    # averaging 17.6% no longer sits above flat 21% ones (Mohamed's decision on بند 1, 21 Dec 2026). The Arabic
    # list keeps its current basis here; the same fix on the Arabic pages is a separate, approved change.
    # 21 Dec 2026 (Mohamed, via main: «كل العملات وانشر على طول»): the category lists carry every currency,
    # not EGP only. Egyptian pounds stay on top and each currency is ranked within itself, so a 5% dollar
    # certificate never sits between two 22% pound ones. Every row prints its own currency.
    def _cur_of(p): return str(p.get("_cur") or "EGP").upper()
    _ckey = (lambda p: (0 if _cur_of(p) == "EGP" else 1))
    # 22 Dec 2026 (Mohamed, via main, on Mezo's third pass): the Arabic category list was still ranked by the
    # first-year rate while the English list and the home page rank a tiered product by its term-average rate -
    # so Ibn Misr and United (22/17/12) sat above a flat 21% on /certificates. One basis for both languages now.
    _key = (lambda p: (_ckey(p), -_rank(p)))
    # 21 Dec 2026: an English list is EGP only in fact as well as in name. 21 products sit in egp_extra.json
    # carrying their own currency (USD or EUR), so the EGP page used to count them as Egyptian-pound products
    # (Muse's بند 2, accepted as our mistake). The English lists exclude them; the Arabic lists keep their
    # current count until that data fix is published.
    ps = sorted([p for p in products if p["category"] == cat], key=_key)
    # 27 Dec 2026 (Mohamed, via main): one card, one rate - the list is flattened to cards and ranked by
    # each card's own rate, so a monthly payout option and a daily one sit where their own figure puts them.
    _cards = [(p, c) for p in ps for c in CARD_SPLIT(p, lang)]
    _cards.sort(key=lambda pc: (_ckey(pc[0]), -pc[1]["sort"]))
    nb = len({p["bankId"] for p in ps})
    if en:
        # 27 Dec 2026 (Mohamed, via main): the counter leads the title so a 60-character cut can never
        # swallow it, the description carries the same two numbers, and the heading shows them too.
        _cnt = f"{len(ps)} products · {len(_cards)} offers" if len(ps) != len(_cards) else f"{len(ps)} products"
        _cntd = f"{len(ps)} products · {len(_cards)} offers" if len(ps) != len(_cards) else f"{len(ps)} products"
        title = f"{_cnt} — {h1}"
        desc = f"{_cntd} in {nb} banks — official data, every figure sourced."
        # 27 Dec 2026 (Mohamed, via main 23:14): the explanatory paragraph under the title is gone from every
        # category page - he does not want that block there. The title, the counter, the links row and the filter stay.
        intro = ""
        head = ("<tr><th>Product</th><th>Bank</th><th>Rate</th><th>Term</th><th>Minimum</th>"
                '<th class="cf-cmpth"><span class="cf-sr">Compare</span></th></tr>')
        cols = ("Bank", "Rate", "Term", "Minimum")
        home_lbl, home_url, calc, btn = "Home", f"{BASE}/en/", f"{BASE}/?lang=en#plan-section", "Calculate the expected return on your amount"
    else:
        _cnt = f"{len(ps)} منتجاً · {len(_cards)} عرض" if len(ps) != len(_cards) else f"{len(ps)} منتجاً"
        title = f"{_cnt} — {h1}"
        desc = f"{len(ps)} منتجاً في {len(_cards)} عرض في {nb} بنكاً — بيانات رسمية موثقة." if len(ps) != len(_cards) else f"{len(ps)} منتجاً في {nb} بنكاً — بيانات رسمية موثقة."
        # 27 Dec 2026 (Mohamed, via main 23:14): the explanatory paragraph under the title is gone from every
        # category page - he does not want that block there. The title, the counter, the links row and the filter stay.
        intro = ""
        head = ("<tr><th>المنتج</th><th>البنك</th><th>العائد</th><th>المدة</th><th>الحد الأدنى</th>"
                '<th class="cf-cmpth"><span class="cf-sr">مقارنة</span></th></tr>')
        cols = ("البنك", "العائد", "المدة", "الحد الأدنى")
        home_lbl, home_url, calc, btn = "الرئيسية", f"{BASE}/", f"{BASE}/#plan-section", "احسب العائد المتوقع على مبلغك"
    rows = ""
    # 21 Dec 2026 (review team): the segment link belongs to the CIB row that prints the segment name. Searching
    # the whole table linked another bank's "Prime" (Alexandria, SAIB) to the CIB segment definitions.
    _seg_href = ("/en" if en else "") + "/banks/cib/#segments"
    _seg_names = []
    for _s in (banks.get("CIB", {}).get("segments") or []):
        _n = ((_s.get("nameEn") if en else _s.get("name")) or "").replace("CIB ", "").strip()
        if _n and _n not in _seg_names:
            _seg_names.append(_n)
    _CUR_AR = {"USD": "دولار", "EUR": "يورو", "GBP": "إسترليني", "SAR": "ريال سعودي", "AED": "درهم",
               "AUD": "دولار أسترالي", "QAR": "ريال قطري"}
    def _curtag(pp):
        c = _cur_of(pp)
        if c == "EGP":
            return ""
        return '<span class="cur-tag">' + esc(c if en else _CUR_AR.get(c, c)) + "</span>"
    for p, _c in _cards:
        b = p["bankId"]
        _deal = "islamic" if p.get("islamic") else "conventional"
        # 21 Dec 2026 (design ج): the bank cell carries its logo and every row carries a compare button;
        # both are pure presentation, so the row's text and the gate-visible content stay exactly as built.
        _logo = (f'<img class="cf-logo" src="/assets/logos/t/{LF(b)}.webp" alt="" width="30" height="15" '
                 f'loading="lazy" decoding="async">') if banks[b].get("logoUrl") else ""
        _row = (f'<tr data-cf-deal="{_deal}" data-cf-cur="{_cur_of(p)}"><td class="nm"><a href="{purl(lang, b, p["id"])}">{esc(L(p, lang, p["name"]))}{(" — " + esc(_c["suffix"])) if _c["suffix"] else ""}</a>{_curtag(p)}{SUB(p, lang)}</td>'
                 f'<td data-l="{cols[0]}">{_logo}<a href="{purl(lang, b)}">{esc(bname(b, lang))}</a></td>'
                 f'<td data-l="{cols[1]}">{_c["rate"]}</td><td data-l="{cols[2]}">{esc(L(p, lang, p["duration"]))}</td>'
                 f'<td data-l="{cols[3]}">{esc(L(p, lang, p["minAmount"]))}</td>'
                 f'<td class="cf-cmpcell"><button type="button" class="cf-cmp" aria-pressed="false">'
                 f'{"Compare" if en else "قارن"}</button></td></tr>')
        if b == "CIB":
            _linked = False
            for _nm in _seg_names:
                _m = re.search(r'>(' + re.escape(_nm) + r')(?=[\s<&])', _row)
                if _m:
                    _row = (_row[:_m.start()] + '><a href="' + _seg_href + '" style="color:inherit;'
                            'text-decoration:underline dotted;text-underline-offset:3px">' + _nm + "</a>"
                            + _row[_m.end():])
                    _linked = True
                    break
            if not _linked:
                # a CIB certificate row does not print the segment name itself, so the definition gets its own
                # short link in the row instead of disappearing from the page
                _cell = _row.find("</td>")
                if _cell > 0:
                    _lbl = "CIB segments" if en else "شرائح CIB"
                    _row = (_row[:_cell] + ' · <a href="' + _seg_href + '" style="color:inherit;'
                            'text-decoration:underline dotted;text-underline-offset:3px">' + _lbl + "</a>"
                            + _row[_cell:])
        rows += _row
    body = (crumbs_html([(home_lbl, home_url), (h1, None)]) + f'<h1>{esc(h1)}: <span class="h1cnt">{esc(_cnt)}</span></h1>' + land_nav(f"/{cat}/", lang) + intro +
            f'<div class="card"><table class="list rs"><thead>{head}</thead><tbody>{rows}</tbody></table></div>'
            f'<p><a class="btn" href="{calc}">{btn}</a></p>')
    canon = f"{ROOT}/{'en/' if en else ''}{cat}/"
    jl = ld(lang, [(home_lbl, ROOT + ("/en/" if en else "/")), (h1, canon)], title, desc, canon)
    return shell(lang, title, desc, f"/{cat}/", f"/en/{cat}/", canon, body, jl, cat_ui=True)
BMF = json.load(open("data/bm_funds.json", encoding="utf-8"))
BM_MAP = {"bm-day-by-day": "Fund_04", "bm-misr-daily-ci": "Fund_24", "bm-first": "Fund_01", "bm-second": "Fund_02", "bm-third": "Fund_06", "bm-fourth-hassn": "Fund_05", "bm-omr": "Fund_03"}
_AM = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
def ar_date(iso_d):
    y, m, d = iso_d.split("-"); return f"{int(d)} {_AM[int(m)-1]} {y}"
def en_date(iso_d):
    y, m, d = iso_d.split("-"); return f"{int(d)} {_EN_M[int(m)-1]} {y}"
_EN_M = ["January","February","March","April","May","June","July","August","September","October","November","December"]
def fund_cells(f, lang="ar"):
    if lang == "en":
        return _fund_cells_en(f)
    """(price html, performance html). Unit price = latest official ticker snapshot (data/bm_funds.json) with its valuation date; the older kb figure is labelled historical."""
    perf = f["publishedPerformance"]
    m = re.match(r"^سعر الوثيقة المعلن:\s*[\d.,]+\s*جم\s*\((.*)\)\s*$", perf)
    if m: perf = m.group(1)
    per = f["performancePeriod"]
    perf_html = esc(perf) + (f'<br><span class="disc">فترة الأداء / المصدر: {esc(per)}</span>' if per and per not in ("غير متاح", "غير متاح في المصدر") else "")
    old = f["navPrice"]
    slug = BM_MAP.get(f["id"])
    h = BMF["history"].get(slug) if slug else None
    if h:
        last = h[-1]
        price = f'<b>{esc(last["price"])} جم</b><br><span class="disc">سعر الوثيقة بتاريخ {esc(ar_date(last["date"]))} (الجدول الرسمي لبنك مصر)</span>'
        if old and old not in ("غير متاح", "غير متاح في المصدر") and re.sub(r"[^\d.]", "", old.split("جم")[0]) != last["price"]:
            price += f'<br><span class="disc">سعر تاريخي: {esc(old)}، المصدر: {esc(f["reviewedDate"])} (غير محدّث)</span>'
    elif old and old not in ("غير متاح", "غير متاح في المصدر"):
        price = f'{esc(old)}<br><span class="disc">بتاريخ: {esc(per)}</span>'
    else:
        price = "غير متاح"
    return price, perf_html
def _fund_cells_en(f):
    """English twin of fund_cells: the same two figures, the same labels, nothing added."""
    perf = tr(f["publishedPerformance"])
    per = tr(f.get("performancePeriod") or "")
    perf_html = esc(perf) + (f'<br><span class="disc">Performance period / source: {esc(per)}</span>'
                             if per and per not in ("Not available", "Not available in the source") else "")
    old = f.get("navPrice")
    slug = BM_MAP.get(f["id"])
    h = BMF["history"].get(slug) if slug else None
    if h:
        last = h[-1]
        price = (f'<b>EGP {esc(last["price"])}</b><br><span class="disc">Unit price on {esc(en_date(last["date"]))} '
                 f'(Banque Misr official table)</span>')
        if old and old not in ("غير متاح", "غير متاح في المصدر") and re.sub(r"[^\d.]", "", old.split("جم")[0]) != last["price"]:
            price += f'<br><span class="disc">Earlier price: {esc(tr(old))}, source: {esc(tr(f["reviewedDate"]))} (not updated)</span>'
    elif old and old not in ("غير متاح", "غير متاح في المصدر"):
        price = f'{esc(tr(old))}<br><span class="disc">As of: {esc(per)}</span>'
    else:
        price = "Not available"
    return price, perf_html
def funds_page(lang="ar"):
    if lang == "en":
        return _funds_page_en()
    h1 = "صناديق الاستثمار في البنوك المصرية"
    # 21 Dec 2026 (main, item 4): the counter said 23 while the data carries 26 - the dollar-tree funds were
    # never counted. All three trees are merged by id, the same way the site merges its products.
    _seen = {}
    for _src in (kb.get("funds") or [], ex.get("funds") or [], usd.get("funds") or []):
        for _f in _src:
            _seen.setdefault(_f["id"], _f)
    fl = list(_seen.values())
    of = kb["otherFunds"]
    # 27 Dec 2026 (Mohamed, via main): the funds page carries its own counter, «N صندوقاً» only - the two
    # tables are not added together, because one is funds and the other is published performance.
    title = f"{len(fl)} صندوقاً — {h1}"
    desc = f"{len(fl)} صندوقاً موثقاً من المواقع الرسمية للبنوك، وأداء {len(of['rows'])} صندوقاً من بيانات الجمعية المصرية لإدارة الاستثمار."
    r1 = "".join(f'<tr data-cf-bank="{f["bankId"]}" data-cf-type="{esc(f["type"])}"><td class="nm">{esc(f["officialName"])}</td><td data-l="البنك"><a href="{purl("ar", f["bankId"])}">{esc(banks[f["bankId"]]["nameAr"])}</a></td><td data-l="النوع">{esc(f["type"])}</td>'
                 f'<td data-l="سعر الوثيقة">{fund_cells(f)[0]}</td><td data-l="الأداء المنشور (منفصل عن السعر)">{fund_cells(f)[1]}</td>'
                 f'<td data-l="المصدر"><a href="{uhref(f["sourceUrl"])}" target="_blank" rel="noopener noreferrer">{esc(f["sourceLabel"])} ↗</a><br>{esc(f["reviewedDate"])}</td><td class="cf-cmpcell"><button type="button" class="cf-cmp" aria-pressed="false">قارن</button></td></tr>' for f in fl)
    r2 = "".join(f'<tr data-cf-bank="{r["bankId"]}" data-cf-type="{esc(r["type"])}"><td class="nm">{esc(r["name"])}</td><td data-l="البنك"><a href="{purl("ar", r["bankId"])}">{esc(banks[r["bankId"]]["nameAr"])}</a></td><td data-l="النوع">{esc(r["type"])}</td>'
                 f'<td data-l="سعر الوثيقة">{esc(r["nav"])}</td><td data-l="منذ بداية العام">{esc(r["ytd"])}</td><td data-l="سنة">{esc(r["y1"])}</td><td data-l="3 سنوات">{esc(r["y3"])}</td><td class="cf-cmpcell"><button type="button" class="cf-cmp" aria-pressed="false">قارن</button></td></tr>' for r in of["rows"] if r["bankId"] in banks)
    body = (crumbs_html([("الرئيسية", f"{BASE}/"), (h1, None)]) + f'<h1>{esc(h1)}: <span class="h1cnt">{len(fl)} صندوقاً</span></h1>' + land_nav("/funds/") +
            f'<h2>صناديق موثقة من المواقع الرسمية للبنوك</h2><div class="card"><table class="list rs" data-cf-kind="funds"><thead><tr><th>الصندوق</th><th>البنك</th><th>النوع</th><th>سعر الوثيقة</th><th>الأداء المنشور (منفصل عن السعر)</th><th>المصدر</th><th class="cf-cmpth"><span class="cf-sr">مقارنة</span></th></tr></thead><tbody>{r1}</tbody></table></div>'
            f'<h2>أداء صناديق أخرى للبنوك</h2><p>المصدر: <a href="{uhref(of["sourceUrl"])}" target="_blank" rel="noopener noreferrer">{esc(of["sourceLabel"])} ↗</a>، بيانات {esc(of["asOf"])}.</p>'
            f'<div class="card"><table class="list rs"><thead><tr><th>الصندوق</th><th>البنك</th><th>النوع</th><th>سعر الوثيقة (بتاريخ {esc(of["asOf"])})</th><th>منذ بداية العام</th><th>سنة</th><th>3 سنوات</th><th class="cf-cmpth"><span class="cf-sr">مقارنة</span></th></tr></thead><tbody>{r2}</tbody></table></div>')
    canon = f"{ROOT}/funds/"
    jl = ld("ar", [("الرئيسية", ROOT + "/"), (h1, canon)], title, desc, canon)
    return shell("ar", title, desc, "/funds/", None, canon, body, jl, cat_ui=True)

def _funds_page_en():
    """The English fund page. Same rows, same figures, same two tables as the Arabic page; only the words differ."""
    h1 = "Investment funds in Egyptian banks"
    # 21 Dec 2026 (main, item 4): the counter said 23 while the data carries 26 - the dollar-tree funds were
    # never counted. All three trees are merged by id, the same way the site merges its products.
    _seen = {}
    for _src in (kb.get("funds") or [], ex.get("funds") or [], usd.get("funds") or []):
        for _f in _src:
            _seen.setdefault(_f["id"], _f)
    fl = list(_seen.values())
    of = kb["otherFunds"]
    title = f"{len(fl)} funds — {h1}"
    desc = (f"{len(fl)} funds documented from the banks' official sites, and the performance of "
            f"{len(of['rows'])} funds from the Egyptian Investment Management Association.")
    def src_cell(lbl, url, date):
        return (f'<a href="{uhref(url)}" target="_blank" rel="noopener noreferrer">{esc(lbl)} ↗</a><br>{esc(date)}')
    r1 = ""
    for f in fl:
        price, perf = fund_cells(f, "en")
        r1 += (f'<tr data-cf-bank="{f["bankId"]}" data-cf-type="{esc(tr(f["type"]))}"><td class="nm">{esc(tr(f["officialName"]))}</td>'
               f'<td data-l="Bank"><a href="{purl("en", f["bankId"])}">{esc(bname(f["bankId"], "en"))}</a></td>'
               f'<td data-l="Type">{esc(tr(f["type"]))}</td><td data-l="Unit price">{price}</td>'
               f'<td data-l="Published performance (separate from the price)">{perf}</td>'
               f'<td data-l="Source">{src_cell(tr(f["sourceLabel"]), f["sourceUrl"], tr(f["reviewedDate"]))}</td><td class="cf-cmpcell"><button type="button" class="cf-cmp" aria-pressed="false">Compare</button></td></tr>')
    r2 = ""
    for r in of["rows"]:
        if r["bankId"] not in banks:
            continue
        r2 += (f'<tr data-cf-bank="{r["bankId"]}" data-cf-type="{esc(tr(r["type"]))}"><td class="nm">{esc(r["name"])}</td>'
               f'<td data-l="Bank"><a href="{purl("en", r["bankId"])}">{esc(bname(r["bankId"], "en"))}</a></td>'
               f'<td data-l="Type">{esc(tr(r["type"]))}</td><td data-l="Unit price">{esc(tr(r["nav"]))}</td>'
               f'<td data-l="Year to date">{esc(tr(r["ytd"]))}</td><td data-l="One year">{esc(tr(r["y1"]))}</td>'
               f'<td data-l="Three years">{esc(tr(r["y3"]))}</td><td class="cf-cmpcell"><button type="button" class="cf-cmp" aria-pressed="false">Compare</button></td></tr>')
    body = (crumbs_html([("Home", f"{BASE}/en/"), (h1, None)]) + f'<h1>{esc(h1)}: <span class="h1cnt">{len(fl)} funds</span></h1>' + land_nav("/en/funds/", "en") +
            f'<h2>Funds documented from the banks\u2019 official sites</h2><div class="card"><table class="list rs" data-cf-kind="funds"><thead><tr>'
            '<th>Fund</th><th>Bank</th><th>Type</th><th>Unit price</th><th>Published performance (separate from the price)</th>'
            f'<th>Source</th><th class="cf-cmpth"><span class="cf-sr">Compare</span></th></tr></thead><tbody>{r1}</tbody></table></div>'
            f'<h2>Performance of other bank funds</h2><p>Source: <a href="{uhref(of["sourceUrl"])}" target="_blank" '
            f'rel="noopener noreferrer">{esc(tr(of["sourceLabel"]))} ↗</a>, data as of {esc(tr(of["asOf"]))}.</p>'
            f'<div class="card"><table class="list rs"><thead><tr><th>Fund</th><th>Bank</th><th>Type</th>'
            f'<th>Unit price (as of {esc(tr(of["asOf"]))})</th><th>Year to date</th><th>One year</th><th>Three years</th>'
            f'<th class="cf-cmpth"><span class="cf-sr">Compare</span></th>'
            f'</tr></thead><tbody>{r2}</tbody></table></div>')
    canon = f"{ROOT}/en/funds/"
    jl = ld("en", [("Home", ROOT + "/en/"), (h1, canon)], title, desc, canon)
    return shell("en", title, desc, "/funds/", "/en/funds/", canon, body, jl, cat_ui=True)


# Layout for the English home page only: its own small style block, so no rule that other pages use changes.
HOME_CSS = ('.en-hero{margin:14px 0 6px}'
 '.en-by{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 14px;font-size:.85rem}'
 '.en-by b{color:var(--eb-ink);font-weight:900}'
 '.en-lead{font-size:1rem;line-height:1.75;margin:.5em 0 .2em}'
 '.en-cta{margin:.6em 0 .2em;display:flex;flex-wrap:wrap;gap:8px}'
 '.en-cta .btn.gold{background:var(--eb-gold);color:var(--eb-ink-dark)}'
 '.en-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:10px;margin:8px 0 4px}'
 '.en-grid a.ec{display:flex;flex-direction:column;gap:3px;background:var(--eb-white);border:1px solid var(--eb-border);'
 'border-top:3px solid var(--eb-gold);border-radius:.9rem;padding:12px 14px;text-decoration:none;color:var(--eb-ink-800)}'
 '.en-grid a.ec:hover{border-color:var(--eb-ink)}'
 '.en-grid a.ec .ec-t{font-weight:900;color:var(--eb-ink);font-size:.95rem}'
 '.en-grid a.ec .ec-n{font-weight:800;font-size:.8rem;color:var(--eb-grey-600)}'
 '.en-grid a.ec .ec-r{font-size:.78rem;color:var(--eb-grey-500);font-weight:700}'
 '.en-bk{display:grid;grid-template-columns:repeat(auto-fill,minmax(232px,1fr));gap:8px;margin:8px 0 4px}'
 '.en-bk a{display:flex;align-items:center;gap:9px;background:var(--eb-white);border:1px solid var(--eb-border);'
 'border-radius:.85rem;padding:8px 10px;text-decoration:none;color:var(--eb-ink-800);min-width:0}'
 '.en-bk a>span{display:flex;flex-direction:column;min-width:0;line-height:1.25}'
 '.en-bk a:hover{border-color:var(--eb-ink)}'
 '.en-bk img.logo{width:58px;height:34px;margin:0;padding:3px;flex:none}'
 '.en-bk .bk-n{display:block;font-weight:800;font-size:.82rem}'
 '.en-bk .bk-c{display:block;font-size:.72rem;color:var(--eb-grey-500);font-weight:700}'
 '.en-cbe{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin:8px 0 2px}'
 '.en-cbe div{background:var(--eb-cream-5);border:1px solid var(--eb-cream-2);border-radius:.75rem;padding:9px 11px}'
 '.en-cbe b{display:block;font-size:1.12rem;color:var(--eb-ink);font-weight:900;direction:ltr;text-align:start}'
 '.en-cbe span{font-size:.75rem;color:var(--eb-grey-600);font-weight:700}')

def _num(n):
    return f"{n:,}"

_EN_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
              "September", "October", "November", "December"]


def _today_en():
    """21 Dec 2026 (main, item 3): the indexed English home carries the same data date the interactive
    page shows, in English, so a search result never looks older than the site."""
    import datetime as _dt
    d = _dt.date.today()
    return f"{d.day} {_EN_MONTHS[d.month - 1]} {d.year}"


def _data_date_en():
    """22 Dec 2026 (Mohamed, via main: «لازم الأرقام تتطابق»): the English home printed today's date while the
    Arabic home printed the data's own last-update date, so one site showed two dates for the same data. Both
    read the same field now, and the English form is that same date written in English."""
    s = str((kb.get("meta") or {}).get("lastUpdated") or "").strip()
    m = re.match(r"^(?:(\S+)\s+)?(\d{1,2})\s+(\S+)\s+(\d{4})$", s)
    if not m:
        return _today_en()
    wd, day, mon, year = m.groups()
    mon_en = _AR2EN_MONTH.get(mon)
    if not mon_en:
        return _today_en()
    wd_en = _AR2EN_WEEKDAY.get(wd or "", "")
    return ((wd_en + " ") if wd_en else "") + "%d %s %s" % (int(day), mon_en, year)


_AR2EN_WEEKDAY = {"الاثنين": "Monday", "الثلاثاء": "Tuesday", "الأربعاء": "Wednesday", "الخميس": "Thursday",
                  "الجمعة": "Friday", "السبت": "Saturday", "الأحد": "Sunday"}
_AR2EN_MONTH = {"يناير": "January", "فبراير": "February", "مارس": "March", "أبريل": "April", "مايو": "May",
                "يونيو": "June", "يوليو": "July", "أغسطس": "August", "سبتمبر": "September",
                "أكتوبر": "October", "نوفمبر": "November", "ديسمبر": "December"}


_EN_FX_SECTION = """
<section id="fx-section" aria-label="Official currency rates" style="margin:24px 0;background:#fff;border:2px solid #d1d5db;border-radius:16px;overflow:hidden">
  <div style="padding:12px;background:linear-gradient(90deg,#fff8e6,#fff);border-bottom:1px solid #e5e7eb">
    <button id="toggle-fx-btn" type="button" style="display:inline-flex;align-items:center;gap:10px;background:#8a6d1f;color:#fff;font-weight:800;font-size:16px;padding:12px 18px;border:0;border-radius:12px;cursor:pointer">
      <span>&#128177; Official currency rates</span><span id="fx-chevron" style="font-size:12px">&#9664;</span>
    </button>
    <div id="fx-select-wrap" style="display:none;margin-top:12px;max-width:320px">
      <label for="fx-bank-select" style="display:block;font-size:12px;font-weight:700;color:#374151;margin-bottom:4px">Choose the rate source:</label>
      <select id="fx-bank-select" style="width:100%;background:#fff;border:1px solid #d1d5db;border-radius:12px;padding:10px;font-weight:700">
        <option value="BM" selected>Banque Misr (BM)</option>
        <option value="CBE">Central Bank of Egypt (CBE)</option>
        <option value="NBE">National Bank of Egypt (NBE)</option>
        <option value="CIB">Commercial International Bank (CIB)</option>
        <option value="QNB">QNB Egypt</option>
      </select>
    </div>
  </div>
  <div id="fx-content" style="display:none;padding:16px">
    <div style="display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;align-items:center;border-bottom:1px solid #f3f4f6;padding-bottom:12px;margin-bottom:12px;font-size:12px">
      <span id="fx-timestamp" style="font-weight:700;color:#374151"></span>
      <span id="fx-read" style="font-weight:700;color:#374151"></span>
      <a id="fx-source-link" href="#" target="_blank" rel="noopener noreferrer" style="font-weight:800;color:#7b1e3a;text-decoration:underline">Official rates page &#8599;</a>
    </div>
    <p id="fx-delay-note" style="font-size:12px;font-weight:700;color:#78350f;background:#fffbeb;border:1px solid #fde68a;border-radius:12px;padding:10px;margin:0 0 12px"></p>
    <div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;text-align:left">
      <thead id="fx-table-head"></thead><tbody id="fx-table-body" style="font-size:14px"></tbody>
    </table></div>
  </div>
</section>
<script>(function(){
  var NA=["\u063a\u064a\u0631 \u0645\u062a\u0627\u062d","\u063a\u064a\u0631 \u0645\u062a\u0627\u062d \u0641\u064a \u0627\u0644\u0645\u0635\u062f\u0631"];
  var NAMES={BM:"Banque Misr",CBE:"Central Bank of Egypt",NBE:"National Bank of Egypt",CIB:"Commercial International Bank",QNB:"QNB Egypt"};
  var CN={USD:"US Dollar",EUR:"Euro",GBP:"British Pound",CAD:"Canadian Dollar",DKK:"Danish Krone",NOK:"Norwegian Krone",SEK:"Swedish Krona",CHF:"Swiss Franc",JPY:"Japanese Yen (100)",AUD:"Australian Dollar",KWD:"Kuwaiti Dinar",SAR:"Saudi Riyal",AED:"UAE Dirham",BHD:"Bahraini Dinar",OMR:"Omani Rial",QAR:"Qatari Riyal",JOD:"Jordanian Dinar",CNY:"Chinese Yuan"};
  var sec=document.getElementById("fx-section"); if(!sec) return;
  var sel=document.getElementById("fx-bank-select"), btn=document.getElementById("toggle-fx-btn"),
      content=document.getElementById("fx-content"), chev=document.getElementById("fx-chevron"),
      wrap=document.getElementById("fx-select-wrap");
  var kb=null, st=null;
  function parts(d,when){ var p={}; new Intl.DateTimeFormat("en-GB",d).formatToParts(when||new Date()).forEach(function(x){p[x.type]=x.value}); return p; }
  function cairo(){ return parts({timeZone:"Africa/Cairo",weekday:"short",day:"2-digit",month:"2-digit",hour:"2-digit",minute:"2-digit",hour12:false}, new Date()); }
  function state(bank){
    var s=(st||{})[bank];
    if(!s||!s.readAt) return {stale:true,readAt:null};
    var age=(new Date()-new Date(s.readAt))/60000, o=cairo(), mins=parseInt(o.hour,10)*60+parseInt(o.minute,10);
    var inHours=["Sun","Mon","Tue","Wed","Thu"].indexOf(o.weekday)>=0 && mins>=8*60+15 && mins<=16*60+45;
    var stale=isNaN(age)||(inHours? age>30 : age>72*60)||(s.dateOnly&&inHours);
    return {stale:stale,readAt:s.readAt};
  }
  function fmt(iso){ try{ var p=parts({timeZone:"Africa/Cairo",day:"2-digit",month:"2-digit",hour:"2-digit",minute:"2-digit",hour12:false}, new Date(iso)); return p.day+"/"+p.month+" "+p.hour+":"+p.minute; }catch(e){ return ""; } }
  function render(){
    if(!kb) return;
    var bank=sel.value, d=(kb.fxRates||{})[bank]||kb.fxRates.BM, fs=state(bank);
    document.getElementById("fx-timestamp").textContent=NAMES[bank]||bank;
    document.getElementById("fx-read").textContent=fs.readAt?("Last source check: "+fmt(fs.readAt)+" (Cairo time)"):"";
    document.getElementById("fx-source-link").href=d.sourceUrl||"#";
    document.getElementById("fx-delay-note").textContent="Note: the rates shown may lag the bank's published rates by 15 to 30 minutes. Before any decision, check the bank's official page.";
    document.getElementById("fx-table-head").innerHTML='<tr><th style="padding:8px">Currency</th><th style="padding:8px">Code</th><th style="padding:8px">Buy (EGP)</th><th style="padding:8px">Sell (EGP)</th></tr>';
    var tb=document.getElementById("fx-table-body");
    if(fs.stale){ tb.innerHTML='<tr><td colspan="4" style="padding:24px 12px;text-align:center;font-size:13px;font-weight:800;color:#6b7280">Not available: the rates are hidden because the last read is older than the allowed limit, and we do not show a figure that is not current.</td></tr>'; return; }
    var rows=(d.currencies||[]).map(function(c){ var p=c.cash||c; return {code:c.code,buy:p.buy,sell:p.sell}; })
      .filter(function(r){ return !(NA.indexOf(r.buy)>=0 && NA.indexOf(r.sell)>=0); });
    tb.innerHTML=rows.map(function(r){
      function v(x){ return NA.indexOf(x)>=0 ? "Not available in the source" : x; }
      return '<tr><td style="padding:8px;border-top:1px solid #f3f4f6">'+(CN[r.code]||r.code)+'</td><td style="padding:8px;border-top:1px solid #f3f4f6">'+r.code+'</td><td style="padding:8px;border-top:1px solid #f3f4f6" dir="ltr">'+v(r.buy)+'</td><td style="padding:8px;border-top:1px solid #f3f4f6" dir="ltr">'+v(r.sell)+'</td></tr>';
    }).join("");
  }
  btn.addEventListener("click",function(){
    var open=content.style.display!=="none";
    content.style.display=open?"none":"block"; wrap.style.display=open?"none":"block";
    chev.innerHTML=open?"&#9664;":"&#9660;";
  });
  sel.addEventListener("change",render);
  Promise.all([
    fetch("../data/knowledge_base.json",{cache:"no-store"}).then(function(r){return r.json()}).catch(function(){return null}),
    fetch("../data/fx_status.json",{cache:"no-store"}).then(function(r){return r.json()}).catch(function(){return null})
  ]).then(function(res){ kb=res[0]; st=res[1]; render(); });
})();</script>
"""

def en_home():
    """The English home page - a real English document at /en/, not the Arabic file behind ?lang=en.
    21 Dec 2026 (Mohamed, via main, بند 9 of the Muse report): the English side had 1,146 product pages and
    no indexable page above them. Same palette, header, footer and disclaimer as the rest of the site; the
    words are the ones the site already uses in English. Every figure is counted from the data at build time."""
    nb = len({p["bankId"] for p in products})
    total = len(products)
    cnt = {}
    for p in products:
        cnt[p["bankId"]] = cnt.get(p["bankId"], 0) + 1
    # 21 Dec 2026 (main, item 4): the counter said 23 while the data carries 26 - the dollar-tree funds were
    # never counted. All three trees are merged by id, the same way the site merges its products.
    _seen = {}
    for _src in (kb.get("funds") or [], ex.get("funds") or [], usd.get("funds") or []):
        for _f in _src:
            _seen.setdefault(_f["id"], _f)
    fl = list(_seen.values())
    h1 = "Banks in Egypt: certificates, deposits and savings accounts compared"
    title = f"Banks in Egypt: savings rates across {nb} banks"
    desc = (f"Compare savings certificates, deposits, savings accounts and investment funds from {nb} Egyptian banks. "
            f"Every figure comes from the bank's official page or bulletin, with its source link and review date. "
            f"Free, no sign-up.")
    c = kb.get("cbeNote") or {}
    _WD = {"الخميس": "Thursday", "الأربعاء": "Wednesday", "الثلاثاء": "Tuesday", "الاثنين": "Monday",
           "الأحد": "Sunday", "السبت": "Saturday", "الجمعة": "Friday"}
    next_meet = tr(c.get("nextMeeting") or "")
    for a, e in _WD.items():
        next_meet = next_meet.replace(a, e)
    cbe = ""
    if c:
        boxes = "".join(f'<div><b>{esc(v)}</b><span>{esc(k)}</span></div>' for k, v in (
            ("Overnight deposit", c.get("depositRate")), ("Overnight lending", c.get("lendingRate")),
            ("Main operation", c.get("mainOperationRate")), ("Discount rate", c.get("discountRate"))) if v)
        cbe = (f'<div class="card"><h2 style="margin-top:0">Monetary Policy Committee - Central Bank of Egypt</h2>'
               f'<p class="chips"><span class="chip">{esc(tr(c.get("decisionDate") or ""))}</span></p>'
               f'<p>{esc(tr(c.get("changeSummary") or ""))}</p><div class="en-cbe">{boxes}</div>'
               + (f'<p class="disc">Next Monetary Policy Committee meeting: {esc(next_meet)}.</p>' if next_meet else "")
               + (f'<p class="disc"><a href="{uhref(c.get("statementUrl") or c.get("sourceUrl"))}" target="_blank" '
                  f'rel="noopener noreferrer">Official statement on the Central Bank of Egypt site &nearr;</a></p>'
                  if (c.get("statementUrl") or c.get("sourceUrl")) else "")
               + '</div>')
    cats = ""
    for cat, label in (("certificates", "Savings certificates"), ("deposits", "Deposits"), ("accounts", "Savings accounts")):
        # 21 Dec 2026 (main, on Mohamed's screenshot): the hero counts every currency (1,146) but the
        # category cards counted Egyptian pounds only (233+173+387 = 793), so the two figures on the same
        # page disagreed. The cards now count what the hero counts; the best-rate line stays on the EGP
        # products, because a dollar rate is not comparable with a pound one.
        ps = [p for p in products if p["category"] == cat and p["_cur"] == "EGP"
              and str(p.get("currency") or "EGP").upper() == "EGP"]
        n_cat = len([p for p in products if p["category"] == cat])
        best = sorted(ps, key=lambda p: (-_rank(p), tr(p["name"])))[0] if ps else None
        rng = ""
        if best is not None and _rank(best) >= 0:
            rng = f'Highest annual rate {_rank(best):.2f}% &middot; {esc(bname(best["bankId"], "en"))}'
        cats += (f'<a class="ec" href="{BASE}/en/{cat}/"><span class="ec-t">{esc(label)}</span>'
                 f'<span class="ec-n">{_num(n_cat)} products</span><span class="ec-r">{rng}</span></a>')
    cats += (f'<a class="ec" href="{BASE}/en/funds/"><span class="ec-t">Investment funds</span>'
             f'<span class="ec-n">{_num(len(fl))} funds</span>'
             f'<span class="ec-r">Documented from the banks\u2019 official sites</span></a>')
    banks_html = ""
    for b in sorted(cnt, key=lambda x: (-cnt[x], bname(x, "en"))):
        nm = bname(b, "en")
        logo = (f'<img class="logo" src="/assets/logos/t/{LF(b)}.webp" alt="{esc(nm)}" width="112" height="56" '
                f'decoding="async" loading="lazy">') if banks[b].get("logoUrl") else ""
        banks_html += (f'<a href="{purl("en", b)}">{logo}<span><span class="bk-n">{esc(nm)}</span>'
                       f'<span class="bk-c">{_num(cnt[b])} products</span></span></a>')
    body = (
        f'<style>{HOME_CSS}</style>'
        + crumbs_html([("Home", f"{BASE}/en/"), ("Banks in Egypt", None)])
        + '<div class="card en-hero"><div class="en-by"><b>Banks in Egypt</b>'
          '<span class="disc">Managed by Mohamed Gamal &middot; Change Manager &middot; Branches Transformation</span></div>'
        + f'<h1>{esc(h1)}</h1>'
        + f'<p class="en-lead">Compare <b>{_num(total)}</b> savings products from <b>{nb}</b> Egyptian banks: certificates, '
          'deposits, savings accounts and investment funds, in Egyptian pounds and in other currencies the banks publish. '
          'Every figure comes from the bank&rsquo;s own page or bulletin, and every product carries its source link and '
          'review date. Where a bank does not publish a figure, the site says so instead of estimating it.</p>'
        + f'<p class="disc">Last update of data: <b>{_data_date_en()}</b></p>'
        + '<p class="en-cta"><a class="btn gold" href="/?lang=en">Open the interactive comparison</a>'
          f'<a class="btn" href="{BASE}/en/certificates/">Savings certificates</a>'
          f'<a class="btn" href="{BASE}/en/deposits/">Deposits</a>'
          f'<a class="btn" href="{BASE}/en/accounts/">Savings accounts</a></p></div>'
        + cbe
        + '<h2 class="grp">Browse by product</h2><div class="en-grid">' + cats + '</div>'
        + f'<h2 class="grp">Browse by bank</h2><p class="disc">{nb} banks, each with the products it publishes. '
          'Every bank page lists its accounts, then its certificates, then its deposits, then its investment funds.</p>'
        + '<div class="en-bk">' + banks_html + '</div>'
        + '<h2 class="grp">How the figures are checked</h2><div class="card"><ul>'
          '<li>Every rate is read from the bank&rsquo;s official page or bulletin, or from the Central Bank of Egypt, '
          'and the product page shows the source and the date it was last reviewed.</li>'
          '<li>A product whose rate the bank does not publish is shown with &ldquo;Not available in the source&rdquo;. '
          'The site never fills a gap with an estimate.</li>'
          '<li>Rates change at the bank&rsquo;s discretion at any time. The official source is the reference if a figure here '
          'has moved since its review date.</li>'
          '</ul></div>'
        # 28 Dec 2026 (Mohamed, via main: «ما فيش حاجة ناقصة ما بين النسختين»): the Arabic home carries the paragraph
        # that explains how the ranking is built; the English home had none, so an English reader could not tell why
        # a tiered certificate sits where it does. Same words, same examples, translated.
        + '<h2 class="grp">How the ranking works</h2><div class="card"><p>'
          'Tiered certificates are ranked by the average of their yearly rates over the term '
          '(for example 22%, 17.5% and 13.25% average to 17.58%). A fixed certificate ranks by its fixed rate. '
          'A variable-rate certificate ranks by the rate announced today, and its average over the term shows '
          '&ldquo;Not available in the source&rdquo; because the future rate is unknown. Deposits and accounts with tiers '
          'or several tenors rank by the highest announced rate, and their average shows &ldquo;Not available in the '
          'source&rdquo;. Check the tier rows inside the card before deciding.</p></div>'
        + '<p><a class="btn" href="/?lang=en#plan-section">Calculate the expected return on your amount</a></p>')
    canon = f"{ROOT}/en/"
    jl = ld("en", [("Home", ROOT + "/en/")], title, desc, canon)
    jl["@graph"].append({"@type": "ItemList", "name": "Product categories", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "url": ROOT + u}
        for i, (n, u) in enumerate((("Savings certificates", "/en/certificates/"), ("Deposits", "/en/deposits/"),
                                    ("Savings accounts", "/en/accounts/"), ("Investment funds", "/en/funds/")))]})
    # 28 Dec 2026 (Mohamed, via main: «اضبط الإنجليزي على المصري»): the Arabic home has carried the official
    # currency table since launch and the English home never had it, so an English visitor saw no exchange rates
    # at all. Same section, same five sources, same 30-minute rule (fxState in app-lazy.js): past the limit the
    # table is hidden and the last read is printed, never a figure we cannot stand behind.
    body += _EN_FX_SECTION
    # 27 Dec 2026 (Mohamed, via main): the last back from the home page left the site. The English home keeps
    # an entry of its own and re-pushes it on popstate, so back stays here - same rule as the Arabic home.
    body += ('<script>(function(){try{history.pushState({ebHome:1},"",location.href);'
             'window.addEventListener("popstate",function(){history.pushState({ebHome:1},"",location.href)});}catch(e){}})();</script>')
    # 31 Dec 2026 (Mohamed, via main): the English share card is its own English artwork, not the Arabic base.
    return shell("en", title, desc, "/", "/en/", canon, body, jl).replace(
        BASE + '/assets/og-v3.png', BASE + '/assets/og-home-en.png')

def land_pages():
    out = {f"/{c}/": cat_page(c) for c in LAND}; out["/funds/"] = funds_page()
    # 21 Dec 2026 (بند 9): the English landing pages, generated from the same data in the same build.
    out["/en/"] = en_home()
    for c in LAND:
        out[f"/en/{c}/"] = cat_page(c, "en")
    out["/en/funds/"] = funds_page("en")
    out.update(legal_pages()); return out

# ---- 6 Dec 2026: privacy policy and terms of use, Arabic and English. PREVIEW ONLY until Mohamed says «انشر»:
# the --prod build returns nothing, so the live tree and the live sitemap never carry them.
# Both pages describe what the code actually does (verified in the code: no cookies, one local-storage key
# eb_lang, a cookieless GoatCounter, flag images from flagcdn, no forms) — no template promises.
# Contact clause: محمد اختار العنوان egyptbanks.info@gmail.com (6 ديسمبر 2026)، فالبند بقى حقيقي في
# النسختين. لو العنوان اتغير، يتغير هنا وفي MAIL في مكان واحد.
MAIL = "egyptbanks.info@gmail.com"
LEGAL_UPDATED_AR = "6 ديسمبر 2026"
LEGAL_UPDATED_EN = "6 December 2026"

def _legal_body(lang):
    en = lang == "en"
    if not en:
        sec = [
            ("مين بيشغّل الموقع", ["مبادرة شخصية مستقلة، مش تابعة لأي بنك ولا لأي جهة حكومية.",
              "الموقع بيجمع وينشر بيانات الشهادات والودائع والحسابات وصناديق الاستثمار من الصفحات الرسمية للبنوك ومن البنك المركزي المصري، وبينشرها مجانًا."]),
            ("إحنا بنجمع إيه منك", ["مفيش. الموقع مافيهوش حسابات ولا نماذج ولا تسجيل ولا مكان ترفع فيه أي حاجة، ومايطلبش منك تدخل اسمك ولا تليفونك ولا بريدك ولا رقم قومي ولا أي بيانات شخصية."]),
            ("الكوكيز", ["الموقع مابيستخدمش كوكيز خالص."]),
            ("اللي بيتخزن على جهازك", ["مفتاح واحد اسمه eb_lang بيسجّل اختيارك للغة عشان الموقع يفتح بنفس اللغة في المرة الجاية. المفتاح ده مايخرجش من جهازك ومش بيتبعت لأي حد، وتقدر تمسحه من إعدادات المتصفح في أي وقت."]),
            ("إحصاء الزيارات", ["بنعدّ الزيارات بـGoatCounter، وهو عدّاد بدون كوكيز. بيبعت مسار الصفحة اللي اتحمّلت، ومصدر الزيارة، وعرض الشاشة، وهل الزائر بوت، والمعاملات اللي في اللينك. مايستخدمش معرف شخصي، ولا بيتابعك على مواقع تانية، ومش بيبني ملف تعريف عنك."]),
            ("حاجات بتتحمّل من مواقع تانية", ["صور الأعلام بتتحمّل من flagcdn.com. ولما تضغط لينك بنك أو البنك المركزي بتخرج من موقعنا، وساعتها بتطبق سياسة الخصوصية بتاعة الموقع اللي رحت له."]),
            ("البيانات والأرقام", ["كل رقم منقول من المصدر الرسمي، وجنب كل منتج اسم مصدره ولينكه وتاريخ مراجعته. الأرقام استرشادية ومتغيرة من البنوك في أي وقت، والمصدر الرسمي هو المرجع."]),
            ("تعديلات", ["لو اتغيّر أي حاجة في السياسة دي بنحدّث تاريخ آخر تعديل اللي فوق."]),
        ]
    else:
        sec = [
            ("Who runs this site", ["An independent personal initiative, not affiliated with any bank or government body.",
              "The site collects and publishes data on certificates, deposits, accounts and investment funds from the banks' official pages and from the Central Bank of Egypt, and publishes it free of charge."]),
            ("What we collect from you", ["Nothing. There are no accounts, no forms, no sign-up and nowhere to upload anything, and the site never asks you to enter your name, phone number, email, national ID or any other personal data."]),
            ("Cookies", ["The site uses no cookies at all."]),
            ("What is stored on your device", ["One key named eb_lang records your language choice so the site opens in the same language next time. It never leaves your device and is never sent to anyone, and you can clear it in your browser settings at any time."]),
            ("Visit counting", ["Visits are counted with GoatCounter, a cookieless counter. It sends the page path loaded, the referring site, your screen width, whether the visitor is a bot, and the query string in the link. It uses no personal identifier, does not track you across other sites, and builds no profile of you."]),
            ("Resources loaded from other sites", ["Flag images load from flagcdn.com. When you follow a link to a bank or to the Central Bank of Egypt you leave this site, and that site's own privacy policy applies."]),
            ("The data on this site", ["Every figure comes from the official source, and each product shows its source name, source link and review date. Figures are indicative and banks change them at any time; the official source is the reference."]),
            ("Changes", ["If anything here changes, the last-updated date above changes with it."]),
        ]
    out = "".join(f"<h2>{esc(t)}</h2>" + "".join(f"<p>{esc(x)}</p>" for x in ps) for t, ps in sec)
    if en:
        out += f"<h2>Contact</h2><p>If you have a question about this policy, or a correction to a figure on the site, write to <a href='mailto:{MAIL}'>{MAIL}</a>.</p>"
    else:
        out += f"<h2>التواصل</h2><p>لو عندك سؤال عن السياسة دي، أو تصحيح لرقم في الموقع، اكتب على <a href='mailto:{MAIL}'>{MAIL}</a>.</p>"
    return out

def _terms_body(lang):
    en = lang == "en"
    if not en:
        sec = [
            ("طبيعة الموقع", ["الموقع أداة معلوماتية بتقارن أوعية الادخار والصناديق في البنوك المصرية، ومش استشارة مالية ولا توصية استثمارية ولا عرض شراء أو اكتتاب، ومش بديل عن مراجعة البنك."]),
            ("مصادر البيانات", ["كل الأرقام من الصفحات أو النشرات الرسمية للبنوك ومن البنك المركزي المصري، ومكتوب جنب كل منتج مصدره ولينكه وتاريخ مراجعته. الأرقام استرشادية ومتغيرة من البنوك في أي وقت، والمصدر الرسمي هو المرجع عند أي اختلاف."]),
            ("الأرقام المحسوبة", ["لو ظهر رقم محسوب (زي العائد المتوقع على مبلغ)، ده تقدير رياضي مبني على المعدل المعلن قبل الضرائب والمصاريف، ومش رقم منشور من البنك. الرقم المنشور من البنك هو الأساس."]),
            ("الاستخدام", ["الموقع متاح للاستخدام الشخصي وللبحث. ممنوع استخدامه في إيهام حد بأرقام غير صحيحة أو نسبها لغير مصدرها."]),
            ("الملكية", ["البيانات المجمعة وتنظيم الصفحات ملك Mohamed Gamal. أسماء البنوك وشعاراتها ملك البنوك نفسها وبتُستخدم للتعريف فقط، والموقع مش تابع لأي بنك."]),
            ("حدود المسؤولية", ["الموقع بيبذل مجهوده إن الأرقام مطابقة للمصدر الرسمي بتاريخ المراجعة، ومش مسؤول عن أي قرار اتاخد على أساس الأرقام بعد تغيّرها من البنك، ولا عن أي انقطاع أو خطأ تقني."]),
            ("التعديلات", ["الشروط دي بتتحدّث مع تطوير الموقع، وتاريخ آخر تحديث مكتوب فوق."]),
        ]
    else:
        sec = [
            ("What this site is", ["An information tool that compares savings products and funds in Egyptian banks. It is not financial advice, not an investment recommendation, not an offer to buy or subscribe, and not a substitute for checking with the bank."]),
            ("Data sources", ["Every figure comes from the banks' official pages or bulletins and from the Central Bank of Egypt, and each product shows its source name, source link and review date. Figures are indicative and change at any time; the official source is the reference if they differ."]),
            ("Calculated figures", ["Where a figure is calculated (such as the expected return on an amount), it is a mathematical estimate based on the published rate before tax and fees, not a figure published by the bank. The bank's published figure is the basis."]),
            ("Use", ["The site is free to use for personal use and research. Do not use it to mislead anyone with figures that are wrong or wrongly attributed."]),
            ("Ownership", ["The compiled data and page structure belong to Mohamed Gamal. Bank names and logos belong to the banks and are used for identification only; the site is not affiliated with any bank."]),
            ("Limits of liability", ["The site makes a best effort to match the official source as of each review date, and is not responsible for a decision taken on figures the bank has since changed, nor for any outage or technical error."]),
            ("Changes", ["These terms change as the site develops; the last-updated date is shown above."]),
        ]
    out = "".join(f"<h2>{esc(t)}</h2>" + "".join(f"<p>{esc(x)}</p>" for x in ps) for t, ps in sec)
    if en:
        out += f"<h2>Contact</h2><p>Questions about these terms: <a href='mailto:{MAIL}'>{MAIL}</a>.</p>"
    else:
        out += f"<h2>التواصل</h2><p>أي سؤال عن الشروط دي: <a href='mailto:{MAIL}'>{MAIL}</a>.</p>"
    return out

def legal_pages():
    # Published 6 Dec 2026 after Mohamed said «انشر الكل»: both the preview tree and the production tree
    # carry the two pages, and the sitemap lists them.
    out = {}
    specs = [
        ("privacy", "سياسة الخصوصية", "Privacy policy",
         "سياسة خصوصية موقع مقارنة أوعية الادخار في البنوك المصرية: مفيش جمع لبيانات شخصية، مفيش كوكيز، وتفصيل اللي بيتخزن على جهازك وإحصاء الزيارات.",
         "Privacy policy for the Egyptian banks savings comparison site: no personal data collected, no cookies, and what is stored on your device and how visits are counted.",
         _legal_body),
        ("terms", "شروط الاستخدام", "Terms of use",
         "شروط استخدام موقع مقارنة أوعية الادخار في البنوك المصرية: طبيعة الموقع، مصادر البيانات، الأرقام المحسوبة، الملكية، وحدود المسؤولية.",
         "Terms of use for the Egyptian banks savings comparison site: what the site is, data sources, calculated figures, ownership and limits of liability.",
         _terms_body),
    ]
    for slug, t_ar, t_en, d_ar, d_en, builder in specs:
        pa, pe = f"/{slug}/", f"/en/{slug}/"
        out[pa] = shell("ar", t_ar, d_ar, pa, pe, ROOT + pa,
                        f"<h1>{esc(t_ar)}</h1><p class='disc'>آخر تحديث: {LEGAL_UPDATED_AR}</p>" + builder("ar") +
                        f"<p><a href='{BASE}{pe}'>English version</a></p>",
                        {"@context": "https://schema.org", "@graph": [{"@type": "WebPage", "name": t_ar, "description": d_ar, "url": ROOT + pa, "inLanguage": "ar"}]})
        out[pe] = shell("en", t_en, d_en, pa, pe, ROOT + pe,
                        f"<h1>{esc(t_en)}</h1><p class='disc'>Last updated: {LEGAL_UPDATED_EN}</p>" + builder("en") +
                        f"<p><a href='{BASE}{pa}' lang='ar' hreflang='ar'>Arabic version</a></p>",
                        {"@context": "https://schema.org", "@graph": [{"@type": "WebPage", "name": t_en, "description": d_en, "url": ROOT + pe, "inLanguage": "en"}]})
    return out

def write(path, content):
    path = os.path.join(OUT, path.lstrip("/"), "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(content)

MON = {"يناير":1,"فبراير":2,"مارس":3,"أبريل":4,"مايو":5,"يونيو":6,"يوليو":7,"أغسطس":8,"سبتمبر":9,"أكتوبر":10,"نوفمبر":11,"ديسمبر":12}
def iso(d):
    m = re.match(r"(\d+)\s+(\S+)\s+(\d{4})", str(d or ""))
    return f"{m.group(3)}-{MON[m.group(2)]:02d}-{int(m.group(1)):02d}" if m and m.group(2) in MON else None

# 10 Dec 2026 (Mohamed, via main 16:20): the file set is pinned at four children - sitemap-pages.xml plus
# exactly three product shards. Before this, the shard count followed the product count, so a shard could
# appear in the middle of the day and the index would point at a file no deploy had published yet (404).
SITEMAP_PRODUCT_SHARDS = 3
SITEMAP_CHILDREN = ["sitemap-pages.xml"] + [f"sitemap-products-{i}.xml" for i in range(1, SITEMAP_PRODUCT_SHARDS + 1)]

def _split_balanced(items, parts):
    """Cut items into exactly `parts` consecutive chunks of near-equal size - never more, never fewer,
    so the child file names are the same every build whatever the product count."""
    parts = max(1, int(parts))
    per = max(1, -(-len(items) // parts))
    chunks = [items[i:i + per] for i in range(0, len(items), per)][:parts]
    while len(chunks) < parts:
        chunks.append([])
    return chunks

def sitemap_children():
    """Production sitemap, split: sitemap.xml becomes a sitemap index pointing at sitemap-pages.xml plus
    sitemap-products-N.xml chunks. Google kept answering «could not fetch» for the single 397 KB file, so the
    same URL set is published as smaller children (robots.txt still points at sitemap.xml)."""
    def ent(path_ar, path_en, last):
        out = ""
        for lang, path in (("ar", path_ar), ("en", path_en)):
            out += f"  <url>\n    <loc>{ROOT}{path}</loc>\n" + (f"    <lastmod>{last}</lastmod>\n" if last else "")
            out += f'    <xhtml:link rel="alternate" hreflang="ar" href="{ROOT}{path_ar}"/>\n    <xhtml:link rel="alternate" hreflang="en" href="{ROOT}{path_en}"/>\n  </url>\n'
        return out
    HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    # 21 Dec 2026 (بند 9): the English landing pages are listed beside their Arabic counterparts, so each
    # pair is one hreflang group in the sitemap exactly as it is in the page heads.
    core = []
    for lp, lp_en in (('/', '/en/'), ('/certificates/', '/en/certificates/'), ('/deposits/', '/en/deposits/'),
                      ('/accounts/', '/en/accounts/'), ('/funds/', '/en/funds/')):
        for path in (lp, lp_en):
            core.append(f'  <url>\n    <loc>{ROOT}{path}</loc>\n    <changefreq>daily</changefreq>\n'
                        f'    <xhtml:link rel="alternate" hreflang="ar" href="{ROOT}{lp}"/>\n'
                        f'    <xhtml:link rel="alternate" hreflang="en" href="{ROOT}{lp_en}"/>\n  </url>\n')
    for slug in ('privacy', 'terms'):  # published 6 Dec 2026 («انشر الكل»)
        core.append(ent(f"/{slug}/", f"/en/{slug}/", None))
    prod = []
    all_dates = []
    for b in sorted({p["bankId"] for p in products}):
        dates = [d for d in (iso(p["reviewedDate"]) for p in products if p["bankId"] == b) if d]
        last = max(dates) if dates else None
        if last: all_dates.append(last)
        core.append(ent(f"/banks/{b.lower()}/", f"/en/banks/{b.lower()}/", last))
        for p in products:
            if p["bankId"] == b:  # 14 Dec 2026: every product page is listed, rated or not
                d = iso(p["reviewedDate"])
                if d: all_dates.append(d)
                prod.append(ent(f"/banks/{b.lower()}/{p['id']}/", f"/en/banks/{b.lower()}/{p['id']}/", d))
    children = [("sitemap-pages.xml", core)]
    for i, chunk in enumerate(_split_balanced(prod, SITEMAP_PRODUCT_SHARDS), 1):
        children.append((f"sitemap-products-{i}.xml", chunk))
    assert [n for n, _ in children] == SITEMAP_CHILDREN, "sitemap file set left the pinned four: %s" % [n for n, _ in children]
    files = {name: HEAD + "".join(blocks) + "</urlset>\n" for name, blocks in children}
    latest = max(all_dates) if all_dates else None
    idx = '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for name, _ in children:
        idx += f"  <sitemap>\n    <loc>{ROOT}/{name}</loc>\n" + (f"    <lastmod>{latest}</lastmod>\n" if latest else "") + "  </sitemap>\n"
    idx += "</sitemapindex>\n"
    return idx, files, latest

def sitemap():
    """Kept for the preview build: the full single urlset (preview/_seo/sitemap.pages.xml)."""
    idx, files, _ = sitemap_children()
    merged = []
    for name, body in files.items():
        inner = body.split("<urlset", 1)[1].split(">", 1)[1].rsplit("</urlset>", 1)[0]
        merged.append(inner)
    head = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    sm = head + "".join(merged) + "</urlset>\n"
    return sm, len(re.findall(r"<loc>([^<]+)</loc>", sm))
    def ent(path_ar, path_en, last):
        out = ""
        for lang, path in (("ar", path_ar), ("en", path_en)):
            out += f"  <url>\n    <loc>{ROOT}{path}</loc>\n" + (f"    <lastmod>{last}</lastmod>\n" if last else "")
            out += f'    <xhtml:link rel="alternate" hreflang="ar" href="{ROOT}{path_ar}"/>\n    <xhtml:link rel="alternate" hreflang="en" href="{ROOT}{path_en}"/>\n  </url>\n'
        return out
    x = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n  <url>\n    <loc>%s/</loc>\n    <changefreq>daily</changefreq>\n  </url>\n' % ROOT
    n = 0
    for lp in ('/certificates/', '/deposits/', '/accounts/', '/funds/'):
        x += f'  <url>\n    <loc>{ROOT}{lp}</loc>\n    <changefreq>daily</changefreq>\n  </url>\n'; n += 1
    for b in sorted({p["bankId"] for p in products}):
        last = max([d for d in (iso(p["reviewedDate"]) for p in products if p["bankId"] == b) if d] or [None])
        x += ent(f"/banks/{b.lower()}/", f"/en/banks/{b.lower()}/", last); n += 1
        for p in products:
            if p["bankId"] == b:
                x += ent(f"/banks/{b.lower()}/{p['id']}/", f"/en/banks/{b.lower()}/{p['id']}/", iso(p["reviewedDate"])); n += 1
    return x + "</urlset>\n", n

def check():
    """Release check: every page on disk equals what the current data generates (stale = rates changed but pages not rebuilt), and the sitemap rules hold."""
    stale = []; missing = []
    # 27 Dec 2026: the build writes the page, then asset_ver.stamp_tree() rewrites every JS/CSS reference
    # with ?v=<sha1> on disk. check() compared the *unstamped* generated string with those stamped files,
    # so it reported every page as stale on every run (2459 of 2402) and the release gate never passed.
    # The stamp is applied here first, exactly as the build applies it, so a real stale page is the only
    # thing left to report.
    _cv = {a: _asset_ver.ver(a) for a in _asset_ver.ASSETS}
    def cmp(path, content):
        content = _asset_ver.stamp_html(content, _cv)
        f = os.path.join(OUT, path.lstrip("/"), "index.html")
        if not os.path.exists(f): missing.append(f)
        elif open(f, encoding="utf-8").read() != content: stale.append(f)
    for b in sorted({p["bankId"] for p in products}):
        for lang in ("ar", "en"): cmp(purl(lang, b)[len(BASE):], bank_page(b, lang))
    for p in products:
        for lang in ("ar", "en"): cmp(purl(lang, p["bankId"], p["id"])[len(BASE):], product_page(p, lang))
    for p in WITHDRAWN:
        for lang in ("ar", "en"): cmp(purl(lang, p["bankId"], p["id"])[len(BASE):], notice_page(p, lang))
    for lp, c in land_pages().items(): cmp(lp, c)
    idx, files, _ = sitemap_children()
    locs = []
    for _name, _body in files.items(): locs += re.findall(r"<loc>([^<]+)</loc>", _body)
    idx_locs = re.findall(r"<loc>([^<]+)</loc>", idx)
    if sorted(idx_locs) != sorted(f"{ROOT}/{n_}" for n_ in files):
        print("index children mismatch", idx_locs[:3]); return False
    # 10 Dec 2026 (Mohamed): the set is pinned at four children, and no stray shard may sit in the tree.
    if sorted(files) != sorted(SITEMAP_CHILDREN):
        print("sitemap file set is not the pinned four:", sorted(files)); return False
    stray = sorted(n_ for n_ in os.listdir(".") if re.match(r"sitemap-products-\d+\.xml$", n_) and n_ not in files)
    if stray:
        print("stray shard on disk, the index no longer lists it:", stray); return False
    if os.path.exists("sitemap.xml") and open("sitemap.xml", encoding="utf-8").read() != idx:
        print("sitemap.xml on disk is not the current index"); return False
    for n_, body in files.items():
        if not os.path.exists(n_) or open(n_, encoding="utf-8").read() != body:
            print("child on disk missing or stale:", n_); return False
    bad = [u for u in locs if not u.startswith(ROOT + "/") or "/preview" in u]
    noidx = set()  # 14 Dec 2026: no product page carries noindex any more, so the sitemap can leak none
    leak = [u for u in locs if u in noidx]
    robots = open("robots.txt").read()
    print("pages checked", 4 + 2 * (len({p['bankId'] for p in products}) + len(products)), "missing", len(missing), "stale", len(stale), "sitemap urls", len(locs), "bad", len(bad), "noindex-in-sitemap", len(leak), "robots disallows /preview/:", "Disallow: /preview/" in robots)
    for l in (missing + stale)[:10]: print(" ", l)
    return not (missing or stale or bad or leak) and "Disallow: /preview/" in robots

TIER_CSS = (".tier-row{display:flex;gap:8px;justify-content:space-between;font-weight:700}"
            ".tier-lab{opacity:.75;min-width:0}"
            "@media(max-width:480px){.tier-row{flex-wrap:wrap;row-gap:2px}"
            ".tier-lab{flex:1 1 100%;overflow-wrap:anywhere;font-size:12.5px;line-height:1.35}"
            ".tier-val{flex:1 1 100%;width:100%;min-width:0;display:block;text-align:end;font-size:12px;line-height:1.45}"".tier-val span{white-space:nowrap}}"
            ".tier-val span{white-space:nowrap}")

def tier_val_html(rate):
    """Split a rate string into nowrap parts so a value breaks only between words, never inside one."""
    import re as _re
    t = str(rate)
    m = _re.match(r'^(\s*[\d.,]+%?\s*)(.*?)(\s*\([^()]*\)\s*)?$', t)
    if not m:
        parts = t.split()
    else:
        num, mid, suf = m.group(1), m.group(2), m.group(3) or ''
        parts = []
        if num.strip(): parts.append(num.strip())
        parts += [w for w in mid.split() if w]
        if suf.strip(): parts.append(suf.strip())
    return '<bdi class="tier-val" dir="ltr">' + ' '.join('<span>%s</span>' % x for x in parts) + '</bdi>'

def main():
    if "--check" in sys.argv: sys.exit(0 if check() else 1)
    if "--sitemap" in sys.argv:
        if PREVIEW:
            sm, n = sitemap(); os.makedirs("preview/_seo", exist_ok=True)
            open("preview/_seo/sitemap.pages.xml", "w", encoding="utf-8").write(sm)
        else:
            idx, files, _ = sitemap_children()
            open("sitemap.xml", "w", encoding="utf-8").write(idx)
            # 2 Jan 2027 (Mohamed, via main): the index ships once, as sitemap.xml. sitemap-index.xml was a
            # byte-identical second copy registered in robots.txt, and three older split files
            # (sitemap-core / -products-ar / -products-en, 1148 urls each) were still live from an earlier
            # build. All four are removed on every build so they cannot come back.
            for gone in ("sitemap-index.xml", "sitemap-core.xml", "sitemap-products-ar.xml", "sitemap-products-en.xml"):
                if os.path.exists(gone):
                    os.remove(gone)
                    print("removed retired sitemap", gone)
            for name, body in files.items(): open(name, "w", encoding="utf-8").write(body)
            for stale in sorted(n for n in os.listdir(".") if re.match(r"sitemap-products-\d+\.xml$", n) and n not in files):
                os.remove(stale); print("removed stale shard", stale)
            n = sum(len(re.findall(r"<loc>([^<]+)</loc>", b)) for b in files.values())
            print("sitemap index", 1, "children", len(files), "urls", n)
            return
        print("sitemap urls", n); return
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    # 14 Dec 2026: a bare run (no --all, no --only) used to leave todo_b/todo_p empty, write nothing and still
    # print "banks [] products 0" - a stale tree looked exactly like a finished build, and the live static pages
    # ran on old data for days. A bare run now builds every page.
    if "--all" not in sys.argv and only is None:
        print("mk_pages: no --all/--only given, building every page")
        sys.argv.append("--all")
    todo_b = set(); todo_p = []
    if "--all" in sys.argv:
        todo_b = {p["bankId"] for p in products} | {b for b, v in banks.items() if isinstance(v, dict) and v.get("alertAr")}; todo_p = products
    elif only:
        for it in only.split(","):
            b, _, pid = it.partition(":")
            todo_b.add(b)
            if pid: todo_p += [p for p in products if p["id"] == pid and p["bankId"] == b]
    for b in sorted(todo_b):
        for lang in ("ar", "en"): write(purl(lang, b)[len(BASE):] if PREVIEW else purl(lang, b), bank_page(b, lang))
    if "--all" in sys.argv:
        for lp, c in land_pages().items(): write(lp if not PREVIEW else lp, c)
    for p in todo_p:
        for lang in ("ar", "en"): write(purl(lang, p["bankId"], p["id"])[len(BASE):] if PREVIEW else purl(lang, p["bankId"], p["id"]), product_page(p, lang))
    for p in WITHDRAWN:
        for lang in ("ar", "en"): write(purl(lang, p["bankId"], p["id"])[len(BASE):] if PREVIEW else purl(lang, p["bankId"], p["id"]), notice_page(p, lang))
    # 10 Dec 2026 (Mohamed): a variable-rate product must never ship "غير متاح" while its bank publishes a
    # formula, and no product may carry another product's equation. Runs on the build only, never on live.
    import rate_gate as _rate_gate
    _rate_gate.assert_ok(PREVIEW)
    if not PREVIEW:
        import guard_currency as _gcur
        if _gcur.main() != 0:
            raise SystemExit('build stopped: currency guard failed (see above)')
        import currency_gate as _cg
        if _cg.main() != 0:
            raise SystemExit('build stopped: currency name gate failed (see above)')
        import currency_guard as _cg2
        _cg2.assert_ok()
    # 7 Dec 2026: a build that leaves Arabic inside the English tree fails here, before anything is pushed.
    import en_gate as _en_gate
    _en_gate.assert_ok(not PREVIEW)
    print("banks", sorted(todo_b), "products", len(todo_p))
    _n_stamp, _v = _asset_ver.stamp_tree()
    _asset_ver.stamp_lazy_loader(_v)
    print("asset stamps: %d html files re-stamped" % _n_stamp)

if __name__ == "__main__":
    main()
