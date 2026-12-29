"""Builds preview/index.html from the live index.html (staged USD switcher). Live files are never modified."""
import os as _os, sys as _sys

import derive_fields as _derive_fields  # 18 Dec 2026: derived fields are computed, never typed
_derive_fields.run()
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from mk_variable_rates import apply_rates as _apply_rates
import corridor_rates as _corridor_rates  # noqa: E402
_corridor_rates.apply()  # 29 Dec 2026: corridor-linked rows are generated from cbeRates, never typed
_apply_rates()  # 7 Dec 2026: one rate in one place - recompute every formula-driven figure before any page is built

import news_pin as _news_pin  # 19 Dec 2026 (Mohamed, via main): the Fed item stays in the ticker for good - a news rewrite cannot drop it or give it an expiry
_news_pin.main()

import re
import importlib.util as _ilu
_bl_spec = _ilu.spec_from_file_location('bank_links', 'scripts/bank_links.py')
_bl = _ilu.module_from_spec(_bl_spec); _bl_spec.loader.exec_module(_bl)
# 22 Dec 2026 (Mohamed, a11y/perf review via main): the home page loaded tw.css as a render-blocking
# request before anything could paint. The stylesheet is inlined at build time instead, so the first paint
# waits for no extra round trip. The file itself still ships unchanged (the colour/digit gates scan it).
def _inline_tw(html):
    css = open("preview/tw.css", encoding="utf-8").read()
    link = '<link rel="stylesheet" href="tw.css">'
    if link not in html:
        raise SystemExit("inline tw.css: stylesheet link not found in the built page")
    return html.replace(link, "<style>" + css + "</style>", 1)

src = open("scripts/base_index.html", encoding="utf-8").read()
import site_counts as _site_counts  # 19 Dec 2026: the bank count in the head is computed, never typed
out = src

# 18 Dec 2026: the preview page asks for its data under /preview/data/, but only products.json was ever
# copied there, so every other fetch 404'd ("[data] failed to load: knowledge_base.json 404") and the
# preview never rendered a card. Copy the files the page fetches, before any early return.
import shutil as _sh, glob as _glob
_os.makedirs("preview/data", exist_ok=True)
for _f in ("knowledge_base", "egp_extra", "usd", "fx", "fx_status", "news", "news_en", "en", "bm_funds", "central_db"):
    # 21 Dec 2026: the preview is the staging tree, so a staged file (preview/<name>.json) wins over the
    # published one - otherwise a preview-only correction in the staging copy was silently overwritten by
    # data/ on the next build and the preview went back to the live figures.
    # only the five files publish.py promotes from preview/ are staging-authoritative; the rest stay data/
    _staged = "preview/%s.json" % _f
    _src = _staged if (_f in ("en", "usd", "egp_extra", "news_en", "fx") and _os.path.exists(_staged)) else "data/%s.json" % _f
    if _os.path.exists(_src):
        _sh.copy(_src, "preview/data/%s.json" % _f)
print("preview data files:", len(_glob.glob("preview/data/*.json")))

# 19 Dec 2026 (via main): one slice per bank next to the full file. A visitor who picks a bank reads its
# slice instead of the whole 1.16 MB file; «جميع البنوك» still reads the full file.
import mk_bank_slices as _bank_slices
_bank_slices.main()

SKIPPED = []

def rep(old, new, count=1):
    # 6 Dec 2026: base_index.html now carries the current page (the new calculator design and the review fixes
    # live there, not only in preview/index.html), so a patch whose anchor is already in its patched form is a
    # no-op instead of a hard failure. Skips are reported at the end, so nothing goes missing silently.
    global out
    if old not in out:
        SKIPPED.append(old[:60].replace("\n", " "))
        return
    out = out.replace(old, new) if count == 0 else out.replace(old, new, count)

# ---- 6 Dec 2026: scripts/base_index.html is now the live-form page (the new calculator design and the
# review fixes live there). This build adds the preview chrome back, and the result is byte-identical to
# preview/index.html. publish.py reverses exactly these steps.

# paths: preview lives one level down
out = out.replace('href="manifest.webmanifest"', 'href="../manifest.webmanifest"')
out = out.replace('href="assets/', 'href="../assets/')
out = out.replace('src="assets/count.js"', 'src="../assets/count.js"')
out = out.replace('./data/bm_funds.json', '../data/bm_funds.json')
for _f in ("en", "usd", "egp_extra", "news_en", "fx"):
    out = out.replace('"./data/' + _f + '.json"', '"./' + _f + '.json"')
# the per-bank slices: ./data/egp_extra/<BANK>.json -> ./egp_extra/<BANK>.json under /preview/
out = out.replace('"./data/egp_extra/', '"./egp_extra/')
out = out.replace('!u.startsWith("../") ? u.replace', '!u.startsWith("../") ? "../" + u.replace')
# only rewrite the live-relative data paths once; './data/x' is a substring of '../data/x'
if '../data/knowledge_base.json' not in out:
    out = out.replace('./data/knowledge_base.json', '../data/knowledge_base.json')
# 9 Dec 2026: the preview banner has its own news list (preview/news.json) so a preview-only item can be
# added without touching data/news.json, which the live home page reads.
if '"./news.json"' not in out:
    out = out.replace('"./data/news.json"', '"./news.json"')

# ---- 13 Dec 2026 (parent, for Mohamed to review): if a data file fails to load the page stays empty with no
# explanation. Preview-only: a visible failure panel with a retry button, and the failing file named in the console.
# Injected at the top of <head> so it wraps the page's own fetches.
_DATA_FAIL_JS = """<script>(function(){
  var shown=false;
  function show(file,status){
    if(shown) return; shown=true;
    console.error("[data] failed to load:", file, status);
    var host=document.getElementById("products-section");
    if(!host){ if(!window.__dataFailPending){ window.__dataFailPending=1; document.addEventListener("DOMContentLoaded", function(){ shown=false; show(file,status); }); } return; }
    var box=document.createElement("div");
    box.id="data-error";
    box.setAttribute("role","alert");
    box.style.cssText="margin:16px 0;padding:16px;border:1px solid #C0392B;border-radius:16px;background:#FFF5F5;text-align:center;font-weight:800;color:#262A30";
    var st=document.createElement("style");
    st.textContent="html.data-failed #products-empty,html.data-failed #products-grid,html.data-failed #products-head{display:none!important}html.data-failed #results-counter{visibility:hidden!important}";
    document.head.appendChild(st);
    document.documentElement.classList.add("data-failed");
    // 13 Dec 2026 (Mohamed, via parent): no technical detail on the page - the failing file stays in the console only.
    var _en=false; try{ _en=(localStorage.getItem("eb_lang")||"")==="e" || document.documentElement.lang==="en"; }catch(e){}
    var _t = _en ? {t:"Could not load the data", b:"An error occurred while loading the site data. Please try again.", r:"Try again"}
                 : {t:"تعذر تحميل البيانات", b:"حدث خطأ أثناء تحميل بيانات الموقع. يرجى إعادة المحاولة.", r:"إعادة المحاولة"};
    box.innerHTML='<div style="font-size:16px;margin-bottom:6px">'+_t.t+'</div>'+
      '<div style="font-weight:600;font-size:12px;color:#262A30;margin-bottom:10px">'+_t.b+'</div>'+
      '<button id="data-retry" type="button" style="background:#262A30;color:#fff;border:0;border-radius:10px;padding:10px 18px;font-weight:800;cursor:pointer">'+_t.r+'</button>';
    host.insertBefore(box, host.firstChild);
    document.getElementById("data-retry").onclick=function(){
      location.href=location.pathname.replace(/\/?$/,"/")+"?retry="+Date.now();
    };
  }
  var orig=window.fetch;
  window.fetch=function(input,init){
    var url=(typeof input==="string")?input:(input&&input.url)||"";
    return orig.apply(this,arguments).then(function(r){
      if(!r.ok && /\.json(\?|$)/.test(url)) show(url.replace(/^.*\//,"").replace(/\?.*$/,""), r.status);
      return r;
    },function(e){
      if(/\.json(\?|$)/.test(url)) show(url.replace(/^.*\//,"").replace(/\?.*$/,""), "network error");
      throw e;
    });
  };
})();</script>"""
if 'id="data-error"' not in out:
    out = out.replace('<head>', '<head>' + _DATA_FAIL_JS, 1)

# ---- 13 Dec 2026 (parent): the matching-count line lives inside the hidden planner section, so a visitor
# never saw it. The preview mirrors it above the cards. Preview-only: publish.py strips the marked block.
_COUNT_JS = """<!-- preview-count:start --><script>(function(){
  function sync(){
    var src=document.getElementById("results-counter"), host=document.getElementById("products-head");
    if(!src||!host) return;
    var el=document.getElementById("preview-count");
    if(!el){ el=document.createElement("span"); el.id="preview-count";
      el.className="text-xs font-bold text-gray-600"; el.setAttribute("dir","rtl"); host.appendChild(el); }
    if(el.textContent!==src.textContent) el.textContent=src.textContent;
    var n=(src.textContent.match(/\d[\d,]*/)||[""])[0].replace(/,/g,"");
    el.style.display=(n==="0")?"none":"";
  }
  setInterval(sync, 400); document.addEventListener("DOMContentLoaded", sync);
})();</script><!-- preview-count:end -->"""
if 'preview-count:start' not in out:
    out = out.replace('</body>', _COUNT_JS + '</body>', 1)

# no service worker on the preview, noindex, and the staging banner
out = re.sub(r"    <script>if\('serviceWorker'.*?</script>\n", "", out, count=1, flags=re.S)
if 'name="robots"' not in out:
    rep('catch(e){}</script>\n', 'catch(e){}</script>\n<meta name="robots" content="noindex,nofollow">\n', 1)
BANNER = '<div style="background:var(--eb-warn-bg);border-bottom:1px solid var(--eb-warn-border);color:var(--eb-warn-text);text-align:center;font-weight:800;font-size:12px;padding:6px 10px">نسخة معاينة، غير معتمدة: البيانات قيد المراجعة ولم تُنشر في الموقع الرئيسي بعد</div>'
if 'نسخة معاينة، غير معتمدة' not in out:
    rep('\n    <main class="max-w-6xl', '\n' + BANNER + '\n    <main class="max-w-6xl', 1)
# switcher right before the plan section
switcher = "<div id=\"currency-switch\" class=\"mb-5 border-b border-gray-100\" style=\"padding-bottom:1rem\">\n                <label class=\"block text-sm font-extrabold text-gray-900 text-start\" id=\"cur-title\"></label>\n                <p class=\"text-xs text-gray-500 mt-0.5 mb-2 text-start\" id=\"cur-hint\"></p>\n                <div class=\"grid grid-cols-2 gap-2.5 sm:max-w-md pt-1\" id=\"cur-buttons\" role=\"tablist\"></div>\n            </div>"
if 'id="currency-switch"' not in out:
    rep("<div id=\"plan-grid\" class=\"grid grid-cols-1 md:grid-cols-2 gap-x-5\"", switcher + "<div id=\"plan-grid\" class=\"grid grid-cols-1 md:grid-cols-2 gap-x-5\"", 1)
rep('<span>خطتك لمبلغك</span>', '<span>تفاصيل استثمارك</span>', 1)

# 6 Dec 2026 (review): base_index.html now carries the current page itself - the new calculator design, the
# English layer and the review fixes - so a preview build is just the preview chrome above. The long patch
# chain below is for the old frozen base and is skipped when the base is already current.
# 19 Dec 2026 (via main): the page script is a file now (app.js), so the preview-only path rewrites that used to
# land inside the HTML have to land inside the script too - same rules, same order as the page above. The asserts
# make a silent no-op impossible: a preview app.js left in live form shows live-form logo paths in the cards.
# 19 Dec 2026 (via main): the picker order is written into the page, so it must be recomputed from the data on
# every build - otherwise a changed count would make the list jump under the visitor's finger again.
import mk_bank_options as _bank_opts
_bank_opts.main()
_app = open("app.js", encoding="utf-8").read()
for _a, _b in (('./data/bm_funds.json', '../data/bm_funds.json'),
               ('"./data/en.json"', '"./en.json"'),
               ('"./data/usd.json"', '"./usd.json"'),
               ('"./data/egp_extra.json"', '"./egp_extra.json"'),
               ('"./data/news_en.json"', '"./news_en.json"'),
               ('"./data/fx.json"', '"./fx.json"'),
               ('"./data/egp_extra/', '"./egp_extra/'),
               ('"./data/news.json"', '"./news.json"'),
               ('"./data/knowledge_base.json"', '"../data/knowledge_base.json"'),
               ('!u.startsWith("../") ? u.replace', '!u.startsWith("../") ? "../" + u.replace')):
    _app = _app.replace(_a, _b)
assert '../data/knowledge_base.json' in _app, "preview app.js still in live form"
assert '"./egp_extra/' in _app, "preview app.js slice path not rewritten"
open("preview/app.js", "w", encoding="utf-8").write(_app)
print("preview/app.js written:", len(_app))

# 22 Dec 2026 (Mohamed, via main): the cards, the calculator and the tables moved to app-lazy.js. It needs the
# same preview-only path rewrites as the core script, or a preview build would ask for live-form data URLs and
# show empty cards.
_lazy = open("app-lazy.js", encoding="utf-8").read()
for _a, _b in (('./data/bm_funds.json', '../data/bm_funds.json'),
               ('"./data/en.json"', '"./en.json"'),
               ('"./data/usd.json"', '"./usd.json"'),
               ('"./data/egp_extra.json"', '"./egp_extra.json"'),
               ('"./data/news_en.json"', '"./news_en.json"'),
               ('"./data/fx.json"', '"./fx.json"'),
               ('"./data/egp_extra/', '"./egp_extra/'),
               ('"./data/news.json"', '"./news.json"'),
               ('"./data/knowledge_base.json"', '"../data/knowledge_base.json"'),
               ('!u.startsWith("../") ? u.replace', '!u.startsWith("../") ? "../" + u.replace')):
    _lazy = _lazy.replace(_a, _b)
open("preview/app-lazy.js", "w", encoding="utf-8").write(_lazy)
print("preview/app-lazy.js written:", len(_lazy))

# 22 Dec 2026 (Mohamed, via main): the page loads app.min.js and app-lazy.min.js. The preview copies are
# minified from the rewritten sources, so the preview tree runs exactly what the live tree ships.
import subprocess as _sp
_TERSER = '/tmp/twbuild/node_modules/.bin/terser'
for _src, _out in (('preview/app.js', 'preview/app.min.js'), ('preview/app-lazy.js', 'preview/app-lazy.min.js')):
    if _os.path.exists(_TERSER):
        _r = _sp.run([_TERSER, _src, '-c', 'passes=2', '-m', '--comments', 'false', '-o', _out], capture_output=True, text=True)
        if _r.returncode != 0:
            raise SystemExit('terser failed on %s: %s' % (_src, (_r.stderr or '')[:300]))
    else:
        _sh.copy(_src, _out)
print("preview minified:", _os.path.getsize("preview/app.min.js"), _os.path.getsize("preview/app-lazy.min.js"))

if 'id="cb-section"' in out:
    out = _bl.sync_into(out)  # 14 Dec 2026: bank drawer counts are rebuilt from data, never carried stale
    try:  # 19 Dec 2026: this early-return path writes the page too, so the social card is synced here as well
        from mk_social_count import sync_home as _sync_social_image_early
        out = _sync_social_image_early(out, "preview")
    except Exception as _e:
        print("social image sync skipped:", _e)
    open("preview/index.html", "w", encoding="utf-8").write(_inline_tw(_site_counts.normalize_head_counts(out)))
    print("ok", len(out), "(base already current; chrome only)")
    raise SystemExit(0)
rep('aria-label="خطتك لمبلغك"', 'aria-label="تفاصيل استثمارك"', 1)
# ---- 1 Dec: back-to-top button stops at the start of the planner section ("تفاصيل استثمارك"); a second press (already there) goes to the very top
rep('<section aria-label="تفاصيل استثمارك" class=', '<section id="plan-section" aria-label="تفاصيل استثمارك" class=', 1)
rep('window.scrollTo({top:0,behavior:rm?"auto":"smooth"});', 'var sec=document.getElementById("plan-section"),y=window.scrollY||document.documentElement.scrollTop,st=sec?Math.max(0,Math.round(sec.getBoundingClientRect().top+y-8)):0;window.scrollTo({top:(sec&&y>st+40)?st:0,behavior:rm?"auto":"smooth"});', 1)
for o,n in (("1. المبلغ المتوقع","2. المبلغ المتوقع"),("2. نوع الوعاء","3. نوع الوعاء"),("3. طبيعة العائد","4. طبيعة العائد"),("4. اختر البنك","5. اختر البنك")):
    rep(o,n,1)

# ids for elements we toggle / retext
rep('<p class="text-xs text-gray-500">اكتب المبلغ بالجنيه، ويظهر العائد المتوقع على كل بطاقة.</p>', '<p class="text-xs text-gray-500" id="amount-hint">اكتب المبلغ بالجنيه، ويظهر العائد المتوقع على كل بطاقة.</p>')
rep('pointer-events-none">ج.م</span>', 'pointer-events-none" id="amount-unit">ج.م</span>')
rep('<section aria-label="ملاحظة وقرارات البنك المركزي"', '<section id="cbe-section" aria-label="ملاحظة وقرارات البنك المركزي"')
rep('<section id="unverified-section"', '<section id="unverified-section"')

# unit strings in expected-return cards
rep('الحد الأدنى لهذا المنتج ${fmtEgp(est.min)} جم</span>', 'الحد الأدنى لهذا المنتج ${fmtEgp(est.min)} ${S("unit")}</span>')
rep('${fmtEgp(est.annual)} جم سنويًا', '${fmtEgp(est.annual)} ${S("unit")} سنويًا')
rep('≈ ${fmtEgp(est.monthly)} جم شهريًا', '≈ ${fmtEgp(est.monthly)} ${S("unit")} شهريًا')
rep('maximumFractionDigits: 2})} جم يوميًا', 'maximumFractionDigits: 2})} ${S("unit")} يوميًا')
rep('if (est.state === "na") return', 'if (est.state === "tier") return `<span class="text-[12px] font-extrabold text-gray-700 block mt-0.5">يختلف العائد حسب الشريحة أو المدة، راجع التفاصيل أدناه</span>`;\n                                    if (est.state === "na") return')
rep('            if (min && amount < min) return { state: "below", min: min };', '            if (min && amount < min) return { state: "below", min: min };\n            if (item.returnBy === "tier") return { state: "tier" };')
rep('const isTop = !isBelow && rankRate(item) === maxRate;', 'const isTop = !isBelow && maxRate > 0 && rankRate(item) === maxRate;')

# data load: keep EGP copy, fix relative logo paths, then apply currency
rep('KNOWLEDGE_BASE = liveData;', 'KNOWLEDGE_BASE = liveData; fixPaths(liveData);')
rep('            syncCbeBox();\n            renderProducts();\n            updateCompareLine();', '            await loadUsd();\n            KB_EGP = KNOWLEDGE_BASE;\n            initCurrency();\n            syncCbeBox();\n            renderProducts();')


# rank note override + maturity-only return (cumulative certificates)
rep('        function rankBasisText(item) {', '        function rankBasisText(item) {\n            if (item.rankNote) return item.rankNote;')
rep('            if (item.returnBy === "tier") return { state: "tier" };', '            if (item.returnBy === "tier") return { state: "tier" };\n            if (item.returnBy === "maturity") { const u = Math.floor(amount / item.purchasePrice); if (u < 1) return { state: "below", min: item.purchasePrice }; return { state: "maturity", years: item.maturityYears, rate: rate0(item), price: item.purchasePrice, units: u, cost: u * item.purchasePrice, left: Math.round((amount - u * item.purchasePrice) * 100) / 100, total: u * (1000 - item.purchasePrice) }; }')
rep('        function expectedReturn(item, amount) {', '        function rate0(item) { return Number(item.headlineRate); }\n        function expectedReturn(item, amount) {')
rep('if (est.state === "na") return', 'if (est.state === "maturity") return `<span class="text-base sm:text-lg font-black text-bordeaux block mt-0.5">${fmtEgp(est.total)} ${S("unit")} إجمالي العائد عند الاستحقاق (بعد ${est.years} سنوات)</span><span class="text-[11px] font-bold text-gray-600 block">لا يوجد صرف شهري: العائد يُصرف مجمّعاً في نهاية المدة</span><span class="text-[10px] text-gray-500 block mt-1 leading-relaxed">طريقة الحساب: تُباع الشهادة كاملة فقط بسعر ${est.price} دولار وتُسترد بـ 1,000 دولار عند الاستحقاق. بمبلغك تشتري ${est.units} شهادة (${fmtEgp(est.cost)} دولار)، والعائد = ${est.units} × (1,000 − ${est.price}). المتبقي غير المستثمر: ${fmtEgp(est.left)} دولار. (يعادل 2.25% سنوياً مركباً) قبل الضرائب والمصاريف</span>`;\n                                    if (est.state === "na") return')

# ---- multiples / calc bounds
rep('        function expectedReturn(item, amount) {', r"""        function investStep(item, min) {
            const t = String(item.minAmount || "");
            if (/مضاعفات(?:ها)?\s*(?:ال)?ألف/.test(t)) return 1000;
            if (/مضاعفات\s*مليون/.test(t)) return 1000000;
            let m = t.match(/مضاعفات(?:ها)?\s*([\d,]{3,})/);
            if (m) return Number(m[1].replace(/,/g, ""));
            if (/ومضاعفاتها/.test(t) && min) return min;
            return null;
        }
        function expectedReturn(item, amount) {""")
rep('            const rate = Number(item.headlineRate);\n', '            if (item.calcMin && amount < item.calcMin) return { state: "belowcalc", min: item.calcMin };\n            const rate = Number(item.headlineRate);\n')
rep('            return {\n                state: "ok",', '            const stp = investStep(item, min); let base = amount; let why = "";\n            if (stp && min) { base = min + Math.floor((amount - min) / stp) * stp; why = "step"; }\n            if (item.calcMax && base > item.calcMax) { base = item.calcMax; why = "cap"; }\n            if (base === amount) why = "";\n            return {\n                state: "ok", base: base, left: Math.round((amount - base) * 100) / 100, why: why, step: stp,')
rep('annual: Math.round(amount * rate / 100),', 'annual: Math.round(base * rate / 100),')
rep('monthly: Math.round(amount * rate / 1200),', 'monthly: Math.round(base * rate / 1200),')
rep('(amount * rate / 36500)', '(base * rate / 36500)')
rep('if (est.state === "tier") return', 'if (est.state === "belowcalc") return `<span class="text-[12px] font-extrabold text-gray-700 block mt-0.5">لا يُحتسب عائد على أقل من ${fmtEgp(est.min)} ${S("unit")}</span>`;\n                                    if (est.state === "tier") return')
rep('طريقة الحساب: المبلغ × ${est.rate}% سنويًا ÷ 12 — ${returnCaveat(item)}</span>', 'طريقة الحساب: المبلغ × ${est.rate}% سنويًا ÷ 12 — ${returnCaveat(item)}</span>\n                                        ${est.why === "step" ? `<span class="text-[10px] font-bold text-gray-700 block mt-1">يُشترى المنتج بمضاعفات ${fmtEgp(est.step)} ${S("unit")}: العائد محسوب على ${fmtEgp(est.base)} ${S("unit")}، والمتبقي غير المستثمر ${fmtEgp(est.left)} ${S("unit")}</span>` : (est.why === "cap" ? `<span class="text-[10px] font-bold text-gray-700 block mt-1">العائد محسوب على أول ${fmtEgp(est.base)} ${S("unit")} فقط (الحد الأقصى المعلن للاحتساب)</span>` : "")}')

rep('if (label.indexOf("متغير") >= 0) return "بسعر اليوم، ويتغير مع قرار البنك المركزي";', 'if (label.indexOf("متغير") >= 0) return state_currency === "usd" ? "المعدل متغير ويحدده البنك" : "بسعر اليوم، ويتغير مع قرار البنك المركزي";')
# ---- user edits 30 Nov 09:43: fees row, unverified pill, personal-initiative line
rep("""                                <div class="flex justify-between gap-2">
                                    <dt class="text-gray-500 font-semibold">المصاريف الدورية:</dt>
                                    <dd class="font-semibold text-gray-700">${item.periodicFees}</dd>
                                </div>""", """                                ${/^\\s*غير متاح/.test(String(item.periodicFees || "")) ? "" : `<div class="flex justify-between gap-2">
                                    <dt class="text-gray-500 font-semibold">المصاريف الدورية:</dt>
                                    <dd class="font-semibold text-gray-700">${item.feesUrl ? `<a href="${item.feesUrl}" data-href-ar="${item.feesUrl}" data-href-en="${item.feesUrlEn || item.feesUrl}" target="_blank" rel="noopener noreferrer" class="text-bordeaux underline hover:text-gold-dark">${item.periodicFees} ↗</a>` : item.periodicFees}</dd>
                                </div>`}""")
rep("موسومة: غير مؤكد", "غير مؤكد")
rep("""                <p class="text-sm font-black text-bordeaux">
                    Managed by Mohamed Gamal
                </p>""", """                <div class="text-center sm:text-right">
                    <p class="text-xs font-bold text-gray-600 mb-1">مبادرة شخصية، ليست رأي أو موقف جهة عملي</p>
                    <p class="text-sm font-black text-bordeaux" dir="ltr">&copy; 2026 Mohamed Gamal. All rights reserved.</p>
                </div>""")

# ---- 30 Nov v2: payout-aware return lines, cumulative total, visible tiers, filter contrast
rep('        function expectedReturn(item, amount) {', r"""        function payoutInfo(item) {
            const pay = String(item.payout || ""), all = pay + " " + String(item.rateTypeLabel || "");
            const per = [];
            if (/يومي/.test(pay)) per.push("d");
            if (/شهري/.test(pay)) per.push("m");
            if (/ربع سنوي/.test(pay)) per.push("q");
            if (/نصف سنوي/.test(pay)) per.push("s");
            return { per: per, end: !per.length && /نهاية المدة|الاستحقاق|تراكمي/.test(all), prepaid: /مقدم/.test(all) };
        }
        function expectedReturn(item, amount) {""")
rep('daily: String(item.payout || "").indexOf("يومي") >= 0 ? (base * rate / 36500) : null', 'daily: String(item.payout || "").indexOf("يومي") >= 0 ? (base * rate / 36500) : null,\n                per: payoutInfo(item).per,\n                cum: item.cumTotalPct ? Math.round(base * item.cumTotalPct / 100) : null,\n                cumPct: item.cumTotalPct || null, cumNote: item.cumNote || ""')
rep("""                                    return `
                                        <span class="text-base sm:text-lg font-black text-bordeaux block mt-0.5">${fmtEgp(est.annual)}""", """                                    if (est.cum !== null) return `<span class="text-base sm:text-lg font-black text-bordeaux block mt-0.5">${fmtEgp(est.cum)} ${S("unit")} إجمالي العائد عند الاستحقاق</span><span class="text-[11px] font-bold text-gray-600 block">لا يوجد صرف شهري: العائد يُصرف مجمّعاً في نهاية المدة</span><span class="text-[10px] text-gray-500 block mt-1 leading-relaxed">طريقة الحساب: المبلغ × ${est.cumPct}% إجمالي العائد (${est.cumNote}) قبل الضرائب والمصاريف</span>${est.why === "step" ? `<span class="text-[10px] font-bold text-gray-700 block mt-1">يُشترى المنتج بمضاعفات ${fmtEgp(est.step)} ${S("unit")}: العائد محسوب على ${fmtEgp(est.base)} ${S("unit")}، والمتبقي غير المستثمر ${fmtEgp(est.left)} ${S("unit")}</span>` : ""}`;
                                    return `
                                        <span class="text-base sm:text-lg font-black text-bordeaux block mt-0.5">${fmtEgp(est.annual)}""")
rep("""                                        <span class="text-[11px] font-bold text-gray-600 block">≈ ${fmtEgp(est.monthly)} ${S("unit")} شهريًا</span>
""", """                                        ${est.per.filter(k => k !== "d").map(k => { const N = {m: 12, q: 4, s: 2}[k], L = {m: "شهريًا", q: "ربع سنويًا", s: "نصف سنويًا"}[k]; return `<span class="text-[11px] font-bold text-gray-600 block">≈ ${fmtEgp(Math.round(est.base * est.rate / (100 * N)))} ${S("unit")} ${L}</span>`; }).join("")}
""")
rep('طريقة الحساب: المبلغ × ${est.rate}% سنويًا ÷ 12 — ${returnCaveat(item)}</span>', '${est.per.length === 0 ? "طريقة الحساب: المبلغ × " + est.rate + "% سنويًا" : (est.per.length === 1 ? "طريقة الحساب: المبلغ × " + est.rate + "% سنويًا ÷ " + {d: 365, m: 12, q: 4, s: 2}[est.per[0]] : "طريقة الحساب: المبلغ × " + est.rate + "% سنويًا ÷ عدد دورات الصرف")} — ${returnCaveat(item)}</span>')
rep('            if (label.indexOf("تراكمي") >= 0) return "يُصرف مجمّعاً في نهاية المدة";', '            if (label.indexOf("تراكمي") >= 0) return "يُصرف مجمّعاً في نهاية المدة";\n            { const pi = payoutInfo(item); if (pi.prepaid) return "يُدفع العائد مقدمًا"; if (pi.end) return "يُصرف في نهاية المدة"; }')
# tiers: visible rows, remaining behind a toggle
i0 = out.index("const tiersHtml = item.tiers ? `")
i1 = out.index('` : "";', i0) + len('` : "";')
out = out[:i0] + r"""const tiersHtml = (item.tiers && item.tiers.length) ? (() => {
                    const rowH = t => `<div class="flex items-center justify-between gap-2 py-1 border-b border-gray-200/60 last:border-0"><span class="font-bold text-gray-700">${t.label}</span><span class="font-extrabold text-bordeaux text-left">${t.rate}</span></div>`;
                    const vis = item.tiers.slice(0, 3), rest = item.tiers.slice(3);
                    return `<div class="mt-3 pt-2 border-t border-gray-100">
                        <span class="text-[11px] font-bold text-gray-500 block mb-1">العائد حسب الشريحة / المدة:</span>
                        <div class="bg-gray-50 rounded-xl px-2.5 py-1.5 border border-gray-200 text-xs">${vis.map(rowH).join("")}
                        ${rest.length ? `<div id="tier-box-${item.id}" class="hidden">${rest.map(rowH).join("")}</div>` : ""}</div>
                        ${rest.length ? `<button type="button" onclick="toggleTiers('${item.id}')" class="mt-2 w-full flex items-center justify-between text-xs font-extrabold text-bordeaux bg-bordeaux-soft/60 hover:bg-bordeaux-soft px-3 py-2 rounded-xl transition cursor-pointer"><span>عرض باقي الشرائح (${rest.length})</span><span id="tier-icon-${item.id}">▼</span></button>` : ""}
                    </div>`;
                })() : "";""" + out[i1:]

# ---- English layer
eng = open("scripts/en_engine.js", encoding="utf-8").read()
rep('        const state = {', eng + '\n        const state = {')
rep('            syncCbeBox();\n            renderProducts();\n            updateCompareLine();', '            syncCbeBox();\n            renderProducts();\n            initLang();')
rep('<div style="background:var(--eb-warn-bg);', '<style>.lang-on{background:var(--eb-ink);color:var(--eb-white);border-color:var(--eb-ink)!important}.lang-btn{background:var(--eb-white);color:var(--eb-ink)}#lang-toggle{font-family:inherit;width:40px;height:40px;padding:0;display:inline-flex;align-items:center;justify-content:center;border-radius:.75rem;background:var(--eb-ink);color:var(--eb-white);border:2px solid var(--eb-gold-2);box-shadow:0 1px 4px rgba(0,0,0,.25);font-weight:800;font-size:15px;line-height:1;cursor:pointer}.bk-row{display:flex;flex-direction:row;align-items:center;gap:6px}@media(max-width:639px){.bk-row,html.lang-en .bk-row{flex-direction:column-reverse;gap:6px;align-items:center}}html.lang-en body{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}html.lang-en #news-ticker .nt-view{margin-right:0;margin-left:-18px}html.lang-en #fx-table-head th:first-child{text-align:left;border-radius:.75rem 0 0 0}html.lang-en #fx-table-head th:last-child{border-radius:0 .75rem 0 0}html.lang-en .swift-grid .swift-code,html.lang-en .swift-grid .swift-site{padding-right:0;padding-left:5.75rem;justify-content:flex-start;text-align:left}@media(min-width:640px){html.lang-en .swift-grid .swift-code,html.lang-en .swift-grid .swift-site{padding-left:0}}</style>\n<div style="background:var(--eb-warn-bg);')

js = open("scripts/preview_currency.js", encoding="utf-8").read()
rep('        const state = {', js + '\n        const state = {')
# call applyCurrency on first render handled by initCurrency
rep('<style>.lang-on{', '<style>.filter-type-btn.active,.filter-rate-btn.active{background-color:var(--eb-ink)!important;color:var(--eb-white)!important;border-color:var(--eb-ink)!important}.lang-on{')
# ---- 30 Nov v3: selectable tiers -> expected return per selected tier (preview only)
rep('        function payoutInfo(item) {', r"""        const TIER_SEL = {}, TIER_OPEN = {};
        function tierKind(t) {
            const l = String(t.label || "").trim();
            if (/السنة (الأولى|الثانية|الثالثة)/.test(l)) return "year";
            if (/جم|شريحة|أكثر من|فأكثر|دولار/.test(l)) return "band";
            if (/^(صرف )?(يومي|شهري|ربع سنوي|نصف سنوي|سنوي)$/.test(l)) return "payout";
            if (/أسبوع|شهر|شهور|شهرًا|سنة/.test(l)) return "tenor";
            if (/^\s*\d+\s*(يوم|أيام|يوماً)(?!.*\(من)/.test(l)) return "tenor";
            return null;
        }
        function selTier(item) {
            const i = TIER_SEL[item.id];
            if (i === undefined || !item.tiers || !item.tiers[i]) return null;
            const t = item.tiers[i], kind = tierKind(t), m = String(t.rate || "").match(/\d+(?:\.\d+)?/);
            if (!kind) return null;
            const r = { auto: TIER_SEL[item.id] === undefined, kind: kind, label: t.label, rateText: t.rate, rate: m ? parseFloat(m[0]) : null, per: null, months: null, days: null };
            const l = String(t.label);
            if (kind === "tenor") {
                if (/أسبوع/.test(l)) r.days = 7;
                else if (/سنة/.test(l)) r.months = 12;
                else { const n = l.match(/(\d+)/); r.months = /^\s*شهر/.test(l) && !n ? 1 : (n ? parseInt(n[1], 10) : (/شهر/.test(l) ? 1 : null)); }
                if (/آخر المدة/.test(l)) r.per = []; else if (/\(شهري\)/.test(l)) r.per = ["m"];
            }
            if (kind === "payout") r.per = {"يومي": ["d"], "شهري": ["m"], "ربع سنوي": ["q"], "نصف سنوي": ["s"], "سنوي": []}[l.replace(/^صرف\s+/, "").trim()];
            return r;
        }
        function selectTier(id, i) { TIER_SEL[id] = TIER_SEL[id] === i ? undefined : i; renderProducts(); }
        function payoutInfo(item) {""")
# expectedReturn: selected tier drives the rate
rep('if (item.returnBy === "tier") return { state: "tier" };', 'if (item.returnBy === "tier" && !selTier(item)) return { state: "tier" };\n            { const T0 = selTier(item); if (T0 && (T0.kind === "band" || T0.rate === null || (T0.kind === "tenor" && !T0.months && !T0.days))) return { state: "bandna", tier: T0 }; }', 0)
rep('const rate = Number(item.headlineRate);', 'const T = selTier(item); const rate = T ? T.rate : Number(item.headlineRate);')
rep('per: payoutInfo(item).per,\n                cum: item.cumTotalPct ?', 'per: (T && T.per) ? T.per : payoutInfo(item).per,\n                tier: T, total: T && T.kind === "tenor" ? Math.round(base * rate * (T.days ? T.days / 365 : T.months / 12) / 100) : null,\n                cum: (!T && item.cumTotalPct) ?')
rep('cumPct: item.cumTotalPct || null', 'cumPct: T ? null : (item.cumTotalPct || null)')
rep('daily: String(item.payout || "").indexOf("يومي") >= 0 ?', 'daily: (T && T.per ? T.per.indexOf("d") >= 0 : String(item.payout || "").indexOf("يومي") >= 0) ?')
# render: band not available + selected tier line + tenor total
rep('if (est.state === "tier") return', 'if (est.state === "bandna") return `<span class="text-[11px] font-extrabold text-bordeaux block"><span>الشريحة المختارة:</span> <span>${est.tier.label}</span> · <span>${est.tier.rateText}</span></span><span class="text-[12px] font-extrabold text-gray-700 block mt-1">غير متاح: لم نتأكد من المصدر هل يُحتسب سعر هذه الشريحة على كامل المبلغ أم على كل شريحة بسعرها، لذلك لا نحسب عائدًا تقديريًا</span>`;\n                                    if (est.state === "tier") return', 1)
rep('''                                    return `
                                        <span class="text-base sm:text-lg font-black text-bordeaux block mt-0.5">${fmtEgp(est.annual)} ${S("unit")} سنويًا</span>''', '''                                    return `
                                        ${est.tier ? `<span class="text-[11px] font-extrabold text-bordeaux block"><span>${est.tier.auto ? "المدة:" : "الشريحة المختارة:"}</span> <span>${est.tier.label}</span> · <span>${est.tier.rateText}</span></span>` : ""}
                                        ${est.tier && est.tier.kind === "tenor" ? `<span class="text-base sm:text-lg font-black text-bordeaux block mt-0.5">≈ ${fmtEgp(est.total)} ${S("unit")} إجمالي العائد خلال هذه المدة</span>` : `<span class="text-base sm:text-lg font-black text-bordeaux block mt-0.5">${fmtEgp(est.annual)} ${S("unit")} سنويًا</span>`}''')
rep('''                                        ${est.why === "step" ?''', '''                                        ${est.tier && est.tier.kind === "tenor" ? (est.tier.days ? `<span class="text-[10px] text-gray-500 block mt-1">حساب المدة: المبلغ × ${est.rate}% × ${est.tier.days} يوم ÷ 365</span>` : `<span class="text-[10px] text-gray-500 block mt-1">حساب المدة: المبلغ × ${est.rate}% × ${est.tier.months} شهر ÷ 12</span>`) : ""}
                                        ${est.why === "step" ?''')
# tier rows selectable
rep('const rowH = t => `<div class="flex items-center justify-between gap-2 py-1 border-b border-gray-200/60 last:border-0"><span class="font-bold text-gray-700">${t.label}</span><span class="font-extrabold text-bordeaux text-left">${t.rate}</span></div>`;',
 '''const selOk = item.tiers.length > 1;
                    const rowH = (t, i) => selOk && tierKind(t) ? `<button type="button" onclick="selectTier('${item.id}', ${i}, this)" aria-pressed="${TIER_SEL[item.id] === i}" class="tier-row w-full flex items-center justify-between gap-2 py-1.5 px-1.5 rounded-lg border-b border-gray-200/60 last:border-0 text-start cursor-pointer ${TIER_SEL[item.id] === i ? "tier-on" : ""}"><span class="font-bold text-gray-700"><span>${TIER_SEL[item.id] === i ? "●" : "○"}</span> <span>${t.label}</span></span><span class="font-extrabold text-bordeaux text-left">${t.rate}</span></button>` : `<div class="flex items-center justify-between gap-2 py-1 border-b border-gray-200/60 last:border-0"><span class="font-bold text-gray-700">${t.label}</span><span class="font-extrabold text-bordeaux text-left">${t.rate}</span></div>`;''')
rep('${vis.map(rowH).join("")}', '${vis.map((t, i) => rowH(t, i)).join("")}')
rep('${rest.map(rowH).join("")}', '${rest.map((t, i) => rowH(t, i + 3)).join("")}')
rep('<div id="tier-box-${item.id}" class="hidden">', '<div id="tier-box-${item.id}" class="${TIER_OPEN[item.id] ? "" : "hidden"}">')
rep('<span id="tier-icon-${item.id}">▼</span>', '<span id="tier-icon-${item.id}">${TIER_OPEN[item.id] ? "▲" : "▼"}</span>')
rep('<span class="text-[11px] font-bold text-gray-500 block mb-1">العائد حسب الشريحة / المدة:</span>', '<span class="text-[11px] font-bold text-gray-500 block mb-1">العائد حسب الشريحة / المدة:</span>${selOk && item.tiers.some(tierKind) ? `<span class="text-[10px] font-extrabold text-bordeaux block mb-1">اختر شريحة لحساب العائد المتوقع على مبلغك</span>` : ""}')
rep('''            if (box.classList.contains("hidden")) {''', '''            TIER_OPEN[id] = box.classList.contains("hidden");
            if (box.classList.contains("hidden")) {''')
rep('            const label = String(item.rateTypeLabel || "");\n            if (item.category === "deposits" && item.tiers', '            const label = String(item.rateTypeLabel || "");\n            { const T1 = selTier(item); if (T1) return T1.kind === "year" ? "عن السنة المختارة فقط" : "قبل الضرائب والمصاريف"; }\n            if (item.category === "deposits" && item.tiers')
# ---- 30 Nov v4: term-aware expected return (sub-year, multi-year, multi-term)
rep(r'''            const i = TIER_SEL[item.id];
            if (i === undefined || !item.tiers || !item.tiers[i]) return null;''', r'''            let i = TIER_SEL[item.id];
            if (i === undefined && item.tiers && item.tiers.length === 1 && !item.cumTotalPct && tierKind(item.tiers[0]) === "tenor") i = 0;
            if (i === undefined || !item.tiers || !item.tiers[i]) return null;''')
rep(r'''                if (/أسبوع/.test(l)) r.days = 7;
                else if (/سنة/.test(l)) r.months = 12;''', r'''                if (/^\s*\d+\s*(يوم|أيام|يوماً)/.test(l)) r.days = parseInt(l.match(/\d+/)[0], 10);
                else if (/أسبوع/.test(l)) r.days = 7;
                else if (/سنتان|سنتين/.test(l)) r.months = 24;
                else if (/(\d+)\s*سنوات/.test(l)) r.months = 12 * parseInt(l.match(/(\d+)\s*سنوات/)[1], 10);
                else if (/شهرين/.test(l)) r.months = 2;
                else if (/سنة/.test(l)) r.months = 12;''')
rep('        function selectTier(id, i) {', r'''        function termMonths(item) {
            const d = String(item.duration || "").trim(); let m;
            if ((m = d.match(/^(\d+)\s*(سنوات|سنة)$/))) return 12 * parseInt(m[1], 10);
            if (/^سنة$/.test(d)) return 12;
            if (/^سنتان$|^سنتين$/.test(d)) return 24;
            if ((m = d.match(/^(\d+)\s*(شهور|شهرًا|شهر)$/))) return parseInt(m[1], 10);
            return null;
        }
        function termTierCount(item) {
            return (item.tiers || []).filter(t => { const k = tierKind(t); return k !== "year" && k !== "payout" && /أسبوع|يوم|أيام|شهر|شهور|شهرين|سنة|سنوات|سنتان/.test(String(t.label || "")); }).length;
        }
        function termExtra(item, T, base, rate, per) {
            const TM = termMonths(item);
            if (!TM || TM <= 12 || item.cumTotalPct || (T && (T.kind === "tenor" || T.kind === "year"))) return null;
            const yrs = TM / 12, lab = String(item.rateTypeLabel || "");
            const yt = (item.tiers || []).filter(t => tierKind(t) === "year");
            if (yt.length >= 2 && !T) { const rs = yt.map(t => (String(t.rate).match(/\d+(?:\.\d+)?/) || [null])[0]); if (rs.some(x => x === null)) return null; return { kind: "total", years: yrs, total: Math.round(base * rs.reduce((a, x) => a + parseFloat(x), 0) / 100), grad: true }; }
            if (!/^ثابت/.test(lab)) return /متغير/.test(lab) ? { kind: "var", years: yrs } : null;
            if (per.length || /يومي/.test(String(item.payout || ""))) return { kind: "total", years: yrs, total: Math.round(base * rate * yrs / 100) };
            return { kind: "na", years: yrs };
        }
        function selectTier(id, i) {''')
rep('if (item.returnBy === "tier" && !selTier(item)) return { state: "tier" };', 'if (!selTier(item) && termTierCount(item) >= 2) return { state: "pickterm" };\n            if (item.returnBy === "tier" && !selTier(item)) return { state: "tier" };')
rep('                tier: T, total: T && T.kind === "tenor"', '                termX: termExtra(item, T, base, rate, (T && T.per) ? T.per : payoutInfo(item).per),\n                tier: T, total: T && T.kind === "tenor"')
rep('if (est.state === "bandna") return', r'''if (est.state === "pickterm") return `<span class="text-[12px] font-extrabold text-gray-700 block mt-0.5">اختر المدة أو الشريحة من الجدول أسفل البطاقة لحساب العائد على مدتها</span>`;
                                    if (est.state === "bandna") return''')
rep('''                                        ${est.why === "step" ?''', r'''                                        ${est.termX ? (est.termX.kind === "total" ? `<span class="text-[12px] font-extrabold text-bordeaux block mt-1">≈ ${fmtEgp(est.termX.total)} ${S("unit")} إجمالي العائد خلال مدة المنتج (${est.termX.years === 2 ? "سنتان" : est.termX.years + " سنوات"})</span><span class="text-[10px] text-gray-500 block">${est.termX.grad ? "محسوب بمعدل كل سنة على حدة، بدون تركيب" : "بدون تركيب: العائد يُصرف دوريًا"}</span>` : (est.termX.kind === "na" ? `<span class="text-[11px] font-extrabold text-gray-700 block mt-1">إجمالي العائد على مدة المنتج غير متاح: طريقة احتساب العائد عند الاستحقاق غير موضحة في المصدر</span>` : `<span class="text-[11px] font-extrabold text-gray-700 block mt-1">إجمالي العائد على مدة المنتج غير متاح: المعدل متغير</span>`)) : ""}
                                        ${est.why === "step" ?''')
# ---- 30 Nov: English ticker (LTR layout, right-to-left motion); Arabic untouched
rep('}.lang-on{', '}html.lang-en #news-ticker .nt-date{padding:0 22px 0 9px;border-radius:0 0 0 18px}html.lang-en #news-ticker .nt-view{border-radius:0 20px 0 20px;margin-right:0;margin-left:-18px}html.lang-en #news-ticker .nt-track{animation-name:nt-scroll-en}html.lang-en #news-ticker a{direction:ltr}@keyframes nt-scroll-en{from{transform:translateX(0)}to{transform:translateX(-50%)}}.lang-on{')
rep('}.lang-on{', '}.tier-row{background:transparent}.tier-row.tier-on{background:var(--eb-cream-11);box-shadow:inset 0 0 0 1.5px var(--eb-ink)}.lang-on{')

# ---- 30 Nov: amount-band awareness (mismatch, caps, first-band calc)
rep("        function expectedReturn(item, amount) {", '        function amtNum(s) { s = String(s).trim(); const m = s.match(/^([\\d.,]+)?\\s*(مليون|ملايين|ألف)?/); if (!m || (!m[1] && !m[2])) return null; let n = m[1] ? parseFloat(m[1].replace(/,/g, "")) : 1; if (m[2] === "ألف") n *= 1e3; else if (m[2]) n *= 1e6; return Number.isFinite(n) ? n : null; }\n        function bandRange(label) {\n            let l = String(label).trim(), m;\n            const N = "([\\\\d.,]+(?:\\\\s*(?:مليون|ملايين|ألف))?|مليون|ألف)";\n            if ((m = l.match(new RegExp("شريحة\\\\s+" + N)))) { const lo = amtNum(m[1]); return lo === null ? null : { lo: lo, hi: Infinity, loIn: true, hiIn: false, open: true }; }\n            l = l.split(" — ")[0];\n            if ((m = l.match(new RegExp("^من\\\\s+" + N + "\\\\s+(?:إلى|حتى)\\\\s+(أقل من\\\\s+)?" + N)))) { const lo = amtNum(m[1]), hi = amtNum(m[3]); return lo === null || hi === null ? null : { lo: lo, hi: hi, loIn: true, hiIn: !m[2] }; }\n            if ((m = l.match(new RegExp("^أكثر من\\\\s+" + N + "\\\\s+حتى\\\\s+" + N)))) { const lo = amtNum(m[1]), hi = amtNum(m[2]); return lo === null || hi === null ? null : { lo: lo, hi: hi, loIn: false, hiIn: true }; }\n            if ((m = l.match(new RegExp("^أكثر من\\\\s+" + N)))) { const lo = amtNum(m[1]); return lo === null ? null : { lo: lo, hi: Infinity, loIn: false, hiIn: false }; }\n            if ((m = l.match(new RegExp("^" + N + "\\\\s*(?:جم|دولار)?\\\\s*فأكثر")))) { const lo = amtNum(m[1]); return lo === null ? null : { lo: lo, hi: Infinity, loIn: true, hiIn: false }; }\n            return null;\n        }\n        function inBand(b, a) { return (b.loIn ? a >= b.lo : a > b.lo) && (b.hiIn ? a <= b.hi : a < b.hi); }\n        function bandList(item) {\n            const out = [], tiers = item.tiers || []; let mixed = false;\n            tiers.forEach((t, i) => { const k = tierKind(t); if (k === "band") { const r = bandRange(t.label); if (r) out.push(Object.assign({ i: i, t: t }, r)); } else if (k) mixed = true; if (k === "band" && /—\\s*(أسبوع|شهر|شهرين|\\d+\\s*شهور|سنة)/.test(String(t.label))) mixed = true; });\n            const op = out.filter(b => b.open).sort((a, b) => a.lo - b.lo); op.forEach((b, k) => { if (op[k + 1]) b.hi = op[k + 1].lo; });\n            if (!out.length) return null; mixed = mixed || out.some(b => b.open); return { list: out, mixed: mixed };\n        }\n        function singleRate(t) { const m = String(t.rate || "").match(/\\d+(?:\\.\\d+)?\\s*%/g); return m && m.length === 1 ? parseFloat(m[0]) : null; }\n        function tierRates(t) {\n            const txt = String(t.rate || ""), lab = String(t.label || ""), W = "(شهري|ربع سنوي|نصف سنوي|سنوي)", out = []; let m;\n            const re1 = new RegExp("(\\\\d+(?:\\\\.\\\\d+)?)\\\\s*%\\\\s*" + W, "g"); while ((m = re1.exec(txt))) out.push({ k: m[2], r: parseFloat(m[1]) });\n            if (out.length) return out;\n            const re2 = new RegExp(W + "\\\\s*(\\\\d+(?:\\\\.\\\\d+)?)\\\\s*%", "g"); while ((m = re2.exec(txt))) out.push({ k: m[1], r: parseFloat(m[2]) });\n            if (out.length) return out;\n            const nums = txt.match(/\\d+(?:\\.\\d+)?(?=\\s*%)/g), pl = lab.match(/\\(([^)]*\\/[^)]*)\\)/);\n            if (nums && pl) { const ks = pl[1].split("/").map(x => x.trim()); if (ks.length === nums.length) return ks.map((k, i) => ({ k: k, r: parseFloat(nums[i]) })); }\n            return null;\n        }\n' + "        function expectedReturn(item, amount) {")
rep('            if (!selTier(item) && termTierCount(item) >= 2) return { state: "pickterm" };', '            let FT = null;\n            { const BI = bandList(item);\n              if (BI && item.returnBy !== "maturity") {\n                const BL = BI.list, sel = TIER_SEL[item.id];\n                if (sel !== undefined) { const sb = BL.find(b => b.i === sel); if (sb && !inBand(sb, amount)) return { state: "mismatch", tier: { label: sb.t.label, rateText: sb.t.rate } }; }\n                if (item.tierMin && sel !== undefined && item.tiers[sel] && item.tierMin[item.tiers[sel].label] > amount) return { state: "tiermin", min: item.tierMin[item.tiers[sel].label] };\n                if (!BI.mixed && BL.length > 1) {\n                  const sorted = BL.slice().sort((a, b) => a.lo - b.lo), cur = sorted.find(b => inBand(b, amount));\n                  if (!cur && amount < sorted[0].lo && item.calcMin) return { state: "belowcalc", min: item.calcMin };\n                  if (!cur && amount > sorted[sorted.length - 1].hi && item.maxBalance) return { state: "abovemax", max: item.maxBalance };\n                  const use = cur || (amount > sorted[sorted.length - 1].hi ? sorted[sorted.length - 1] : null);\n                  if (use) {\n                    const r = singleRate(use.t), rs = r === null ? tierRates(use.t) : null;\n                    if (r !== null || rs) FT = { auto: true, kind: "bandc", label: use.t.label, rateText: use.t.rate, rate: r !== null ? r : rs[0].r, rates: rs, assumed: use !== sorted[0], per: rs ? [] : null, months: null, days: null };\n                    else return { state: "bandna", auto: true, capped: !cur, tier: { label: use.t.label, rateText: use.t.rate, kind: "band" } };\n                  }\n                }\n              } }\n            if (item.tierMin && TIER_SEL[item.id] !== undefined && item.tiers[TIER_SEL[item.id]] && item.tierMin[item.tiers[TIER_SEL[item.id]].label] > amount) return { state: "tiermin", min: item.tierMin[item.tiers[TIER_SEL[item.id]].label] };\n' + '            if (!FT && !selTier(item) && termTierCount(item) >= 2) return { state: "pickterm" };')
rep('item.returnBy === "tier" && !selTier(item)) return { state: "tier" };', 'item.returnBy === "tier" && !selTier(item) && !FT) return { state: "tier" };')
rep('const T0 = selTier(item);', 'const T0 = FT || selTier(item);')
rep('const T = selTier(item); const rate = T ? T.rate', 'const T = FT || selTier(item); const rate = T ? T.rate')
rep('if (est.state === "bandna") return `<span class="text-[11px] font-extrabold text-bordeaux block"><span>الشريحة المختارة:</span>', 'if (est.state === "mismatch") return `<span class="text-[11px] font-extrabold text-bordeaux block"><span>الشريحة المختارة:</span> <span>${est.tier.label}</span> · <span>${est.tier.rateText}</span></span><span class="text-[12px] font-extrabold text-gray-700 block mt-1">غير متوافقة مع المبلغ المختار: المبلغ المدخل لا يقع ضمن هذه الشريحة، لذلك لا نحسب عائدًا</span>`;\n                                    if (est.state === "abovemax") return `<span class="text-[12px] font-extrabold text-gray-700 block mt-0.5">غير متاح — الحد الأقصى للرصيد في هذا الحساب ${fmtEgp(est.max)} ${S("unit")}</span>`;\n                                    if (est.state === "tiermin") return `<span class="text-[12px] font-extrabold text-gray-700 block mt-0.5">غير متاح — الحد الأدنى لهذه المدة ${fmtEgp(est.min)} ${S("unit")}</span>`;\n                                    if (est.state === "bandna") return `<span class="text-[11px] font-extrabold text-bordeaux block"><span>${est.auto ? "الشريحة التي يقع فيها المبلغ:" : "الشريحة المختارة:"}</span>')
rep('<span>${est.tier.auto ? "المدة:" : "الشريحة المختارة:"}</span>', '<span>${est.tier.auto ? (est.tier.kind === "bandc" ? "الشريحة التي يقع فيها المبلغ:" : "المدة:") : "الشريحة المختارة:"}</span>')
rep('(est.why === "cap" ? `<span class="text-[10px] font-bold text-gray-700 block mt-1">العائد محسوب على أول ${fmtEgp(est.base)} ${S("unit")} فقط (الحد الأقصى المعلن للاحتساب)</span>` : "")', '(est.why === "cap" ? `<span class="text-[10px] font-bold text-gray-700 block mt-1">العائد محسوب على أول ${fmtEgp(est.base)} ${S("unit")} فقط (الحد الأقصى المعلن للاحتساب)</span>${item.capNote ? `<span class="text-[10px] font-bold text-gray-700 block mt-1">${item.capNote}</span>` : ""}` : "")')
rep('                tier: T, total: T && T.kind === "tenor"', '                multi: (T && T.rates) ? T.rates.map(x => ({ k: x.k, r: x.r, annual: Math.round(base * x.r / 100) })) : null,\n                tier: T, total: T && T.kind === "tenor"')
rep('${est.tier && est.tier.kind === "tenor" ? `<span class="text-base sm:text-lg font-black text-bordeaux block mt-0.5">≈ ${fmtEgp(est.total)}', '${est.multi ? est.multi.map(x => `<span class="text-[12px] font-extrabold text-bordeaux block mt-0.5">${{"شهري": "مع الصرف الشهري:", "ربع سنوي": "مع الصرف الربع سنوي:", "نصف سنوي": "مع الصرف النصف سنوي:", "سنوي": "مع الصرف السنوي:"}[x.k] || x.k}</span><span class="text-base font-black text-bordeaux block">${fmtEgp(x.annual)} ${S("unit")} سنويًا (${x.r}%)</span>`).join("") : ""}${est.multi ? "" : est.tier && est.tier.kind === "tenor" ? `<span class="text-base sm:text-lg font-black text-bordeaux block mt-0.5">≈ ${fmtEgp(est.total)}')
rep('${est.why === "step" ? `<span class="text-[10px] font-bold text-gray-700 block mt-1">يُشترى', '${est.tier && est.tier.assumed ? `<span class="text-[10px] font-bold text-gray-700 block mt-1">أساس الاحتساب: يُطبَّق معدل الشريحة التي يقع فيها المبلغ على الرصيد كله</span>` : ""}${est.why === "step" ? `<span class="text-[10px] font-bold text-gray-700 block mt-1">يُشترى', 0)

rep('leading-relaxed">${est.per.length === 0 ? "طريقة الحساب: المبلغ × "', 'leading-relaxed">${est.multi ? "طريقة الحساب: المبلغ × معدل الشريحة حسب دورية الصرف" : est.per.length === 0 ? "طريقة الحساب: المبلغ × "')
# ---- 30 Nov: Islamic / conventional ("نمطي / إسلامي") filter under the bank name, Islamic chip, no-rate handling
rep('                        </select>\n                    </div>\n                </div>\n            </div>\n\n            <div class="mt-6 pt-4',
    '                        </select>\n                        <div id="mode-wrap" class="hidden mt-3">\n                            <span class="text-xs font-bold text-gray-600 block mb-1.5" id="mode-label">نوع المعاملات لدى هذا البنك:</span>\n                            <div id="mode-buttons" class="grid grid-cols-3 gap-2" role="group"></div>\n                        </div>\n                    </div>\n                </div>\n            </div>\n\n            <div class="mt-6 pt-4')
rep('            selectedBank: "BM",\n', '            selectedBank: "BM",\n            selectedMode: "all",\n')
rep('            let filtered = KNOWLEDGE_BASE.products.filter(item => {\n                const matchBank = state.selectedBank === "ALL" || item.bankId === state.selectedBank;',
    '            syncModeUI();\n            let filtered = KNOWLEDGE_BASE.products.filter(item => {\n                const matchMode = state.selectedMode === "all" || (state.selectedMode === "islamic") === !!item.islamic;\n                const matchBank = matchMode && (state.selectedBank === "ALL" || item.bankId === state.selectedBank);')
MODEJS = r'''        function modeCounts() {
            const c = { all: 0, conv: 0, isl: 0 };
            KNOWLEDGE_BASE.products.forEach(p => { if (state.selectedBank === "ALL" || p.bankId === state.selectedBank) { c.all++; if (p.islamic) c.isl++; else c.conv++; } });
            return c;
        }
        function syncModeUI() {
            const wrap = document.getElementById("mode-wrap"); if (!wrap) return;
            const c = modeCounts(), both = c.conv > 0 && c.isl > 0;
            if (!both) state.selectedMode = "all";
            wrap.classList.toggle("hidden", !both);
            if (!both) return;
            const ml = document.getElementById("mode-label"); if (ml) ml.textContent = state.selectedBank === "ALL" ? "نوع المعاملات (في كل البنوك):" : "نوع المعاملات لدى هذا البنك:";
            const opts = [["all", "الكل", c.all], ["conventional", "نمطي", c.conv], ["islamic", "إسلامي", c.isl]];
            document.getElementById("mode-buttons").innerHTML = opts.map(o => `<button type="button" data-mode="${o[0]}" aria-pressed="${state.selectedMode === o[0]}" style="min-width:0;overflow-wrap:anywhere;letter-spacing:-0.2px" class="mode-btn text-xs sm:text-xs font-extrabold py-2 px-2 rounded-xl border transition ${state.selectedMode === o[0] ? "bg-bordeaux text-white border-bordeaux shadow-sm" : "bg-gray-50 text-gray-700 border-gray-200 hover:bg-gray-100"}"><span>${o[1]}</span> <bdi class="opacity-80">(${o[2]})</bdi></button>`).join("");
            document.querySelectorAll(".mode-btn").forEach(b => b.addEventListener("click", () => { state.selectedMode = b.dataset.mode; renderProducts(); }));
        }
        function rankRate(item) {
            if (item.headlineRate === null || item.headlineRate === undefined || !Number.isFinite(Number(item.headlineRate))) return -1;
'''
rep('        function rankRate(item) {\n', MODEJS)
rep('                state.selectedBank = e.target.value;\n                renderProducts();', '                state.selectedBank = e.target.value;\n                state.selectedMode = "all";\n                renderProducts();')
rep('<span class="inline-block text-[11px] font-extrabold px-2 py-0.5 rounded-md border ${badgeClass} mt-0.5">', '${item.islamic ? `<span class="inline-block text-[11px] font-extrabold px-2 py-0.5 rounded-md bg-emerald-50 text-emerald-800 border border-emerald-300 mt-0.5 ml-1">إسلامي</span>` : ""}<span class="inline-block text-[11px] font-extrabold px-2 py-0.5 rounded-md border ${badgeClass} mt-0.5">')
rep('            if (!amount) return { state: "need" };', '            if (!amount) return { state: "need" };\n            if (item.calcNA) return { state: "na" };')

# ---- 30 Nov: Banque Misr FX rates in the ticker (same data/knowledge_base.json as the FX table)
rep('if (x.products && x.products.length) KNOWLEDGE_BASE.products = KNOWLEDGE_BASE.products.concat(x.products)', 'if (x.products && x.products.length) { const xids = new Set(x.products.map(p => p.id)); KNOWLEDGE_BASE.products = KNOWLEDGE_BASE.products.filter(p => !xids.has(p.id)).concat(x.products); }')
rep('else KNOWLEDGE_BASE.banks[b] = x.banks[b]; });', 'else KNOWLEDGE_BASE.banks[b] = x.banks[b]; }); fixPaths(KNOWLEDGE_BASE);')
rep('</body>', open("scripts/ticker_fx.js", encoding="utf-8").read().replace("./data/knowledge_base.json", "../data/knowledge_base.json") + '</body>')
# ---- 2 Dec: Banque Misr fund unit prices in the ticker (data/bm_funds.json, captured daily from the official page by scripts/fund_prices.py)
rep('</body>', open("scripts/ticker_funds.js", encoding="utf-8").read() + '</body>')
rep('</body>', open("scripts/fund_cards.js", encoding="utf-8").read() + '</body>')

# ---- 3 Dec: unified logo treatment: trimmed v2 logos (assets/logos/v2), always on a white tile (no dark tiles)
rep('const fix = (u) => (u && !/^(https?:)?\\/\\//.test(u) && !u.startsWith("../") ? "../" + u : u);', 'const fix = (u) => (u && !/^(https?:)?\\/\\//.test(u) && !u.startsWith("../") ? "../" + u.replace(/^assets\\/logos\\/([^\\/]+)\\.[a-z0-9]+$/i, "assets/logos/v2/$1.png") : u);')
rep('if (b.logoUrl) b.logoUrl = fix(b.logoUrl); });', 'b.logoDark = false; if (b.logoUrl) b.logoUrl = fix(b.logoUrl); });')
rep('if (e.logo) e.logo = fix(e.logo); });', 'e.logoDark = false; if (e.logo) e.logo = fix(e.logo); });')
rep('const tileSize = small ? "w-16 h-10" : "w-24 h-14";', 'const tileSize = small ? "w-20 h-10" : "w-28 h-14";')
rep('flex items-center justify-center p-2 shrink-0 overflow-hidden shadow-xs">\n                    <img src="${thumbLogo(bank.logoUrl)}"', 'flex items-center justify-center p-1.5 shrink-0 overflow-hidden shadow-xs">\n                    <img src="${thumbLogo(bank.logoUrl)}"')

# ---- 3 Dec: calculator spacing + expected investment term filter
rep('<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">', '<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-x-5" style="row-gap:1.6rem">')
rep('<div class="grid grid-cols-2 gap-2 pt-1" id="type-filter-group">', '<div class="grid grid-cols-2 gap-2.5 pt-2" id="type-filter-group">')
rep('<div class="grid grid-cols-3 gap-2 pt-1" id="rate-type-group">', '<div class="grid grid-cols-3 gap-2.5 pt-2" id="rate-type-group">')
rep('data-type="funds" class="filter-type-btn ', 'data-type="funds" class="col-span-2 filter-type-btn ')
rep('<div class="grid grid-cols-2 gap-2 sm:max-w-md" id="cur-buttons"', '<div class="grid grid-cols-2 gap-2.5 sm:max-w-md pt-1" id="cur-buttons"')
rep('5. اختر البنك', '6. اختر البنك'); rep('4. طبيعة العائد', '5. طبيعة العائد'); rep('3. نوع الوعاء', '4. نوع الوعاء')
rep('<div class="border-b border-gray-100 pb-3 mb-5">', '<div class="border-b border-gray-100 pb-3 mb-4">')
rep('<div id="currency-switch" class="mb-6 pb-5 border-b border-gray-100">', '<div id="currency-switch" class="mb-5 border-b border-gray-100" style="padding-bottom:1rem">')
_chips = "".join('<button type="button" data-m="%d" onclick="termSet(%d)" aria-pressed="%s" class="term-btn%s bg-gray-50 text-gray-700 hover:bg-gray-100 font-bold text-xs sm:text-sm py-2.5 px-4 rounded-xl border border-gray-200 transition shrink-0 whitespace-nowrap">%s</button>' % (m, m, "true" if m == 0 else "false", " active" if m == 0 else "", t) for m, t in ((0, "الكل"), (3, "3 شهور"), (6, "6 شهور"), (12, "سنة"), (36, "3 سنوات"), (60, "5 سنوات")))
_term = '<div class="space-y-2 md:col-span-2 lg:col-span-4" id="term-filter"><label class="block text-sm font-extrabold text-gray-900">3. مدة الاستثمار المتوقعة</label><p class="text-xs text-gray-500">اختر المدة التي تنوي ربط مبلغك فيها، فتظهر الشهادات والودائع المناسبة لها.</p><div class="flex gap-2 pt-2 overflow-x-auto pb-1" id="term-chips" style="-webkit-overflow-scrolling:touch;scrollbar-width:thin">' + _chips + '</div><div id="term-custom" class="flex items-center gap-2 mt-3 flex-wrap"><span class="text-xs font-bold text-gray-600">مدة أخرى:</span><input id="term-y" type="number" min="0" max="30" inputmode="numeric" placeholder="سنوات" aria-label="سنوات" oninput="termCustom()" style="width:5.5rem" class="bg-gray-50 text-gray-700 font-bold text-xs sm:text-sm py-2.5 px-3 rounded-xl border border-gray-200"><input id="term-mo" type="number" min="0" max="360" inputmode="numeric" placeholder="شهور" aria-label="شهور" oninput="termCustom()" style="width:5.5rem" class="bg-gray-50 text-gray-700 font-bold text-xs sm:text-sm py-2.5 px-3 rounded-xl border border-gray-200"></div><p id="term-note" class="text-xs font-bold text-gold-dark hidden space-y-0.5"></p></div>\n\n                '
rep('<div class="space-y-2">\n                    <label class="block text-sm font-extrabold text-gray-900">4. نوع الوعاء', _term + '<div class="space-y-2">\n                    <label class="block text-sm font-extrabold text-gray-900">4. نوع الوعاء')
rep('function renderProducts() {', open("scripts/term_filter.js", encoding="utf-8").read() + '        function renderProducts() {')
rep('let filtered = KNOWLEDGE_BASE.products.filter(item => {', 'TERM_STAT.unk = 0;\n            let filtered = KNOWLEDGE_BASE.products.filter(item => {')
rep('return matchBank && matchType && matchRate;', 'return matchBank && matchType && matchRate && termOk(item);')
rep('filtered.sort(rankCompare);', 'filtered.sort(rankCompare); termNote(filtered);')
rep('<p class="text-xs text-gray-500 mt-1">جرّب اختيار "جميع البنوك" أو "الكل" في نوع العائد.</p>', '<p class="text-xs text-gray-500 mt-1">جرّب اختيار "جميع البنوك" أو "الكل" في نوع العائد.</p>${TERM_M ? `<p class="text-xs font-extrabold text-gray-700 mt-3">لا توجد مدة مطابقة بالضبط. المدد المتاحة مع اختياراتك الحالية:</p><div class="flex flex-wrap justify-center gap-2 mt-2">${termAvail().map(c => `<button type="button" onclick="termSet(${c[0]})" class="term-btn bg-gray-50 text-gray-700 font-bold text-xs py-2 px-3 rounded-xl border border-gray-200">${c[1]}</button>`).join("") || "<span class=\\"text-xs text-gray-500\\">-</span>"}</div>` : ""}')
rep('<dd class="font-bold text-gray-900">${item.duration}</dd>', '<dd class="font-bold text-gray-900">${item.duration}${termLine(item)}</dd>')
rep('function selectTier(id, i) { TIER_SEL[id] = TIER_SEL[id] === i ? undefined : i; renderProducts(); }', 'function selectTier(id, i) { termPick(id, i); }')
rep('function rankRate(item) {\n', 'function rankRate(item) {\n            { const h = termHitRate(item); if (h !== null) return h; }\n')
rep('<span class="text-sm sm:text-base font-black text-bordeaux block mt-0.5">${item.rateDisplay}</span>', '<span class="text-sm sm:text-base font-black text-bordeaux block mt-0.5">${termHeadline(item)}</span>')
# English: no flash of Arabic before the language layer is ready
rep("<head>", "<head><script>try{var _q=new URLSearchParams(location.search).get('lang'),_l=_q||localStorage.getItem('eb_lang');if(_l==='en'){document.documentElement.classList.add('eb-wait');setTimeout(function(){document.documentElement.classList.remove('eb-wait')},5000)}}catch(e){}</script>")
rep("            initLang();\n            renderFunds();", "            await initLang();\n            document.documentElement.classList.remove('eb-wait');\n            renderFunds();")
rep("</head>", "<style>html.eb-wait body{opacity:0}html.eb-wait::before{content:'Loading…';direction:ltr;position:fixed;inset:0;display:flex;align-items:center;justify-content:center;font:700 16px system-ui,sans-serif;color:var(--eb-ink);background:var(--eb-bg);z-index:99}</style></head>")
rep("</head>", "<style>.term-btn.active{background-color:var(--eb-ink)!important;color:var(--eb-white)!important;border-color:var(--eb-ink)!important}</style></head>")

import bank_links
rep("</head>", "<style>main .rounded-2xl.border-gray-200:not(.border-r-4){border-color:var(--eb-border)}</style></head>")
rep('</body>', bank_links.build() + '</body>')
# ---- 1 Dec: GoatCounter visit statistics (free hosted, no cookies, no personal data, ~3.5KB)
# Dashboard: https://egyptbanks.goatcounter.com  |  docs: https://www.goatcounter.com/help/start
GC_ENDPOINT = "https://egyptbanks.goatcounter.com/count"
rep('</body>', '<script data-goatcounter="%s" async src="../assets/count.js"></script>\n</body>' % GC_ENDPOINT)
rep('</body>', open("scripts/hint_tips.js", encoding="utf-8").read() + '</body>')


# ---- 30 Nov: band tier tables are display-only (amount drives the tier); highlight the matching band
rep('const selOk = item.tiers.length > 1;', 'const selOk = item.tiers.length > 1 && !item.tiers.every(t => tierKind(t) === "band"); const BI0 = item.tiers.every(t => tierKind(t) === "band") ? bandList(item) : null; const hitI = (BI0 && state.amount) ? (BI0.list.find(b => inBand(b, state.amount)) || {}).i : undefined;')
rep(': `<div class="flex items-center justify-between gap-2 py-1 border-b border-gray-200/60 last:border-0"><span class="font-bold text-gray-700">${t.label}</span>', ': `<div class="flex items-center justify-between gap-2 py-1 border-b border-gray-200/60 last:border-0 ${hitI === i ? "bg-bordeaux-soft/70 rounded-lg px-1.5" : ""}"><span class="font-bold text-gray-700">${hitI === i ? "<span class=\'text-bordeaux\'>✓</span> " : ""}${t.label}${hitI === i ? " <span class=\'text-[10px] font-extrabold text-bordeaux\'>شريحتك</span>" : ""}</span>')

# ---- 30 Nov: Youth accounts: the part above the cap is priced on the reference savings tiers (whole-balance basis, flagged as the site owner's reading)
rep('        function expectedReturn(item, amount) {', """        function excessOf(item, amount, base) {
            const ref = (KNOWLEDGE_BASE.products || []).find(p => p.id === item.excessRef); if (!ref) return null;
            const BI = bandList(ref); if (!BI) return null;
            const hit = BI.list.find(b => inBand(b, amount)); if (!hit) return null;
            const rs = tierRates(hit.t); let rate = null;
            if (rs) { const y = rs.find(x => x.k === "سنوي") || rs[0]; rate = y.r; } else rate = singleRate(hit.t);
            if (rate === null || rate === undefined) return null;
            const ex = Math.round((amount - base) * 100) / 100;
            return { amount: ex, rate: rate, annual: Math.round(ex * rate / 100), label: hit.t.label, refName: ref.name };
        }
        function expectedReturn(item, amount) {""")
rep('            return {\n                state: "ok", base: base,', '            const EX = (why === "cap" && item.excessRef) ? excessOf(item, amount, base) : null;\n            return {\n                excess: EX, firstAnnual: Math.round(base * rate / 100), state: "ok", base: base,')
rep('annual: Math.round(base * rate / 100),', 'annual: Math.round(base * rate / 100) + (EX ? EX.annual : 0),')
rep('daily: (T && T.per ?', 'daily: EX ? null : (T && T.per ?')
rep('per: (T && T.per) ? T.per : payoutInfo(item).per,\n                termX', 'per: EX ? [] : ((T && T.per) ? T.per : payoutInfo(item).per),\n                termX')
rep('${est.multi ? "طريقة الحساب: المبلغ × معدل الشريحة حسب دورية الصرف" :', '${est.excess ? "طريقة الحساب: عائد الجزء الأول + عائد الباقي" : est.multi ? "طريقة الحساب: المبلغ × معدل الشريحة حسب دورية الصرف" :')
rep('${item.capNote ? `<span class="text-[10px] font-bold text-gray-700 block mt-1">${item.capNote}</span>` : ""}', '${est.excess ? `<span class="text-[10px] font-bold text-gray-700 block mt-1">أول ${fmtEgp(est.base)} ${S("unit")} بمعدل الحساب (${fmtEgp(est.firstAnnual)}) + الباقي ${fmtEgp(est.excess.amount)} ${S("unit")} بشريحة التوفير ${est.excess.rate}% (${fmtEgp(est.excess.annual)})</span><span class="text-[10px] font-bold text-gray-700 block mt-1">الحساب تقريبي، تأكد من البنك</span>` : item.capNote ? `<span class="text-[10px] font-bold text-gray-700 block mt-1">${item.capNote}</span>` : ""}')

# ---- 30 Nov round 2 UI
import ui_round2
out = ui_round2.apply(out)


# ---- 1 Dec: youth accounts: show the linked savings tiers (the part above the cap) with the amount's tier highlighted
rep('        function excessOf(item, amount, base) {', r"""        function linkedTiersHtml(item) {
            if (!item.excessRef || !item.calcMax) return "";
            const ref = (KNOWLEDGE_BASE.products || []).find(p => p.id === item.excessRef); if (!ref || !ref.tiers) return "";
            const BI = bandList(ref), a = state.amount;
            const hit = (BI && a > item.calcMax) ? (BI.list.find(b => inBand(b, a)) || {}).i : undefined;
            const rows = ref.tiers.map((t, i) => `<div class="flex items-center justify-between gap-2 py-1 border-b border-gray-200/60 last:border-0 ${hit === i ? "bg-bordeaux-soft/70 rounded-lg px-1.5" : ""}"><span class="font-bold text-gray-700">${hit === i ? "<span class='text-bordeaux'>✓</span> " : ""}${t.label}${hit === i ? " <span class='text-[10px] font-extrabold text-bordeaux'>شريحتك</span>" : ""}</span><span class="font-extrabold text-bordeaux text-left">${t.rate}</span></div>`).join("");
            return `<div class="mt-2"><span class="text-[10px] font-extrabold text-gray-600 block mb-1">الجزء الزائد عن حد الاحتساب يُحتسب وفق شرائح التوفير المعلنة:</span><div class="bg-gray-50 rounded-xl px-2.5 py-1.5 border border-gray-200 text-xs">${rows}</div></div>`;
        }
        function excessOf(item, amount, base) {""")
rep('${TIER_OPEN[item.id] ? "▲" : "▼"}</span></button>` : ""}\n                    </div>`;', '${TIER_OPEN[item.id] ? "▲" : "▼"}</span></button>` : ""}${linkedTiersHtml(item)}\n                    </div>`;')


# ---- 1 Dec: duration rows follow the official table: rate by the user's amount band, range rows show a range, unconfirmed rates show غير متاح
rep('        function termMonths(item) {', r'''        function durFrac(s) {
            s = String(s).trim(); let m;
            if ((m = s.match(/(\d+)\s*(يوم|أيام|يوماً)/))) return parseInt(m[1], 10) / 365;
            if (/أسبوع/.test(s)) return 7 / 365;
            if ((m = s.match(/(\d+)\s*(سنوات|سنة)/))) return parseInt(m[1], 10);
            if (/سنتين|سنتان/.test(s)) return 2;
            if (/سنة/.test(s)) return 1;
            if ((m = s.match(/(\d+)\s*(شهور|شهرًا|شهر)/))) return parseInt(m[1], 10) / 12;
            if (/شهرين/.test(s)) return 2 / 12;
            if (/شهر/.test(s)) return 1 / 12;
            return null;
        }
        function termMonths(item) {''')
rep('''if (kind === "payout") r.per = {"يومي": ["d"], "شهري": ["m"], "ربع سنوي": ["q"], "نصف سنوي": ["s"], "سنوي": []}[l.replace(/^صرف\\s+/, "").trim()];
            return r;''', r'''if (kind === "payout") r.per = {"يومي": ["d"], "شهري": ["m"], "ربع سنوي": ["q"], "نصف سنوي": ["s"], "سنوي": []}[l.replace(/^صرف\\s+/, "").trim()];
            if (kind === "tenor") {
                const pc = (String(t.rate || "").match(/\d+(?:\.\d+)?\s*%/g) || []).length, tb = item.tenorBands;
                if (tb && pc === tb.length) {
                    const a = state.amount, bi = a ? tb.findIndex(b => (b.loIn ? a >= b.lo : a > b.lo) && a <= b.hi) : -1;
                    if (bi < 0) { r.rate = null; r.naWhy = !a ? "multi" : (a < tb[0].lo ? "below" : "above"); }
                    else r.rate = parseFloat(String(t.rate).match(/\d+(?:\.\d+)?/g)[bi]);
                } else if (pc > 1) { r.rate = null; r.naWhy = "multi"; }
                const rg = l.match(/^(.*?)\s*(وأقل من|و أقل من|حتى أقل من|حتى)\s*(.*)$/);
                if (rg) { const lo = durFrac(rg[1]), hi = durFrac(rg[3]); if (lo !== null && hi !== null) { r.fracLo = lo; r.fracHi = hi; r.hiExcl = /أقل/.test(rg[2]); } }
            }
            return r;''')
rep('{ const T0 = FT || selTier(item); if (T0 && (T0.kind === "band"', '{ const T0 = FT || selTier(item); if (T0 && T0.naWhy) return { state: "tenorna", tier: T0, why: T0.naWhy }; if (T0 && (T0.kind === "band"')
rep('total: T && T.kind === "tenor" ? Math.round(base * rate * (T.days ? T.days / 365 : T.months / 12) / 100) : null,', 'total: T && T.kind === "tenor" ? Math.round(base * rate * (T.fracLo !== undefined ? T.fracLo : (T.days ? T.days / 365 : T.months / 12)) / 100) : null, totalHi: (T && T.kind === "tenor" && T.fracHi !== undefined) ? Math.round(base * rate * T.fracHi / 100) : null,')
rep('if (est.state === "mismatch") return', r'''if (est.state === "tenorna") return `<span class="text-[11px] font-extrabold text-bordeaux block"><span>الشريحة المختارة:</span> <span>${est.tier.label}</span> · <span>${est.tier.rateText}</span></span><span class="text-[12px] font-extrabold text-gray-700 block mt-1">${est.why === "below" ? "غير متاح: المبلغ أقل من الحد الأدنى المعلن لجدول الأسعار" : est.why === "above" ? "غير متاح: النشرة لا تعلن سعرًا لهذا المبلغ، ويُرجع فيه لإدارة البنك" : "غير متاح: المعدل المعلن لهذه الشريحة غير محدد بسعر واحد، لذلك لا نحسب عائدًا تقديريًا"}</span>`;
                                    if (est.state === "mismatch") return''')
rep('≈ ${fmtEgp(est.total)} ${S("unit")} إجمالي العائد خلال هذه المدة', '${(est.totalHi !== null && est.totalHi !== undefined) ? "من ≈ " + fmtEgp(est.total) + " " + S("unit") + " إلى " + (est.tier.hiExcl ? "أقل من " : "") + "≈ " + fmtEgp(est.totalHi) + " " + S("unit") + " إجمالي العائد (حسب مدة الوديعة داخل الشريحة)" : "≈ " + fmtEgp(est.total) + " " + S("unit") + " إجمالي العائد خلال هذه المدة"}', 0)
rep('${est.tier && est.tier.kind === "tenor" ? (est.tier.days ?', r'''${est.tier && est.tier.kind === "tenor" && est.tier.fracLo !== undefined ? `<span class="text-[10px] text-gray-500 block mt-1">حساب المدة: المبلغ × ${est.rate}% × (مدة الوديعة بالسنة)، بين أول الشريحة وآخرها</span>` : est.tier && est.tier.kind === "tenor" ? (est.tier.days ?''')


# ---- 2 Dec: upfront-percent-of-face certificates (United Bank prepaid, KFH Future): total paid once at issue, never annualised
rep('if (min && amount < min) return { state: "below", min: min };', 'if (min && amount < min) return { state: "below", min: min };\n            if (item.upfrontPct) return { state: "upfront", list: item.upfrontPct.map(x => ({ label: x.label, pct: x.pct, total: Math.round(amount * x.pct / 100) })) };')
rep('if (est.state === "na") return', r'''if (est.state === "upfront") return `${est.list.map(x => `<span class="text-base sm:text-lg font-black text-bordeaux block mt-0.5">${x.label ? `<span>${x.label}</span><span>: </span>` : ""}<span>${fmtEgp(x.total)} جم تُدفع مقدماً</span></span>`).join("")}<span class="text-[11px] font-bold text-gray-600 block">لا يوجد عائد شهري أو سنوي: يُدفع العائد مرة واحدة عند الإصدار</span><span class="text-[10px] text-gray-500 block mt-1 leading-relaxed">طريقة الحساب: المبلغ × ${est.list.map(x => x.pct).join("% أو ")}% من المبلغ، عن كامل المدة. قبل الضرائب والمصاريف</span>`;
                                    if (est.state === "na") return''')

# ---- 2 Dec: products whose rate depends on the payout frequency must ask for it (no silent maximum)
rep('if (!FT && !selTier(item) && termTierCount(item) >= 2) return { state: "pickterm" };', 'if (!FT && !selTier(item) && (termTierCount(item) >= 2 || item.pickPayout)) return { state: "pickterm" };')

# ---- 2 Dec: "at maturity" payout tier = a payout choice; "X% of the sukuk value at maturity" tiers = one total figure
rep('(يومي|شهري|ربع سنوي|نصف سنوي|سنوي)$/.test(l)) return "payout";', '(يومي|شهري|ربع سنوي|نصف سنوي|سنوي|عند الاستحقاق)$/.test(l)) return "payout";')
rep('            if (item.upfrontPct) return', '            { const ti = TIER_SEL[item.id], tt = ti !== undefined && item.tiers ? item.tiers[ti] : null, pm = tt && String(tt.rate || "").match(/(\\d+(?:\\.\\d+)?)\\s*%\\s*(?:من قيمة (?:الصك|الشهادة)|عن كامل مدة الوديعة$)/); if (pm) return { state: "pctvalue", label: tt.label, pct: parseFloat(pm[1]), total: Math.round(amount * parseFloat(pm[1]) / 100) }; }\n            if (item.upfrontPct) return')
rep('if (est.state === "na") return', r'''if (est.state === "pctvalue") return `<span class="text-base sm:text-lg font-black text-bordeaux block mt-0.5"><span>${fmtEgp(est.total)} جم تُصرف عند الاستحقاق</span></span><span class="text-[11px] font-bold text-gray-600 block">لا يوجد صرف دوري: يُصرف العائد مجمّعاً في نهاية المدة</span><span class="text-[10px] text-gray-500 block mt-1 leading-relaxed">طريقة الحساب: المبلغ × ${est.pct}% عن كامل المدة عند الاستحقاق. قبل الضرائب والمصاريف</span>`;
                                    if (est.state === "na") return''')

# ---- 5 Dec: wider tier-band parsing (calculator picks the amount band instead of the top rate)
rep('function renderProducts() {', open("scripts/band_patch.js", encoding="utf-8").read() + '        function renderProducts() {')
rep('function renderProducts() {', open("scripts/tier_fast.js", encoding="utf-8").read() + '        function renderProducts() {')

out = _bl.sync_into(out)  # 14 Dec 2026: bank drawer counts are rebuilt from data, never carried stale
from mk_social_count import sync_home as _sync_social_image
out = _sync_social_image(out, "preview")
open("preview/index.html", "w", encoding="utf-8").write(_inline_tw(_site_counts.normalize_head_counts(out)))
print("ok", len(out))
if SKIPPED:
    print("skipped patches:", len(SKIPPED))
    for x in SKIPPED: print("   -", x)
