#!/usr/bin/env python3
"""Build the site's own 404 page (Arabic + English in one file).

GitHub Pages answers an unknown path with /404.html from the site root, so this page cannot live under
/preview/ — it is generated here from the same data the site uses (the banks and their own names) and
committed to the root. Nothing is typed by hand: the bank list comes from data/knowledge_base.json, so
the page cannot drift from the site.

21 Dec 2026 (correction 19, Mohamed via main): the site had no 404 page at all — a wrong URL got the
host's bare "Not Found". This one gives the visitor a way home and a way to find the bank they wanted.
"""
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
kb = json.load(open(os.path.join(ROOT, "data", "knowledge_base.json"), encoding="utf-8"))

# The bank list is the union the site itself uses: knowledge_base plus the two staged product files,
# each of which carries its own bank records. A single source listed only 12 of the 36 banks.
seen = {}
for path in ("data/knowledge_base.json", "data/egp_extra.json", "data/usd.json"):
    try:
        d = json.load(open(os.path.join(ROOT, path), encoding="utf-8"))
    except Exception:
        continue
    for bid, b in (d.get("banks") or {}).items():
        if not isinstance(b, dict):
            continue
        ar = (b.get("nameAr") or "").strip()
        en = (b.get("nameEn") or "").strip()
        if not ar:
            continue
        prev = seen.get(bid)
        if not prev or (len(ar) > len(prev[0])):
            seen[bid] = (ar, en or (prev[1] if prev else ar))
banks = sorted([(bid, v[0], v[1]) for bid, v in seen.items()], key=lambda x: x[1])

links = "\n".join(
    '      <a class="bk" href="/banks/{bid}/" data-s="{s}"><span class="bk-ar">{ar}</span><span class="bk-en">{en}</span></a>'.format(
        bid=html.escape(bid), s=html.escape((ar + " " + en).lower()),
        ar=html.escape(ar), en=html.escape(en))
    for bid, ar, en in banks
)

PAGE = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>الصفحة مش موجودة | البنوك في مصر</title>
<meta name="description" content="الرابط اللي فتحته مش موجود. ارجع للرئيسية أو دوّر على البنك اللي بتدور عليه من قائمة الـ{n} بنك.">
<meta name="robots" content="noindex,follow">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/icons/v3/icon-32.png">
<style>
:root{{--ink:#262A30;--ink2:#1C1F24;--gold:#C59B27;--cream:#FBF7EC;--line:#E6DFC9;--grey:#5B6069}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--cream);color:var(--ink);font-family:"Cairo","Segoe UI",system-ui,-apple-system,sans-serif}}
header{{background:linear-gradient(180deg,var(--ink2) 0%,var(--ink) 100%);padding:18px 20px}}
.brand{{display:inline-flex;align-items:center;gap:12px;text-decoration:none}}
.brand b{{font-size:26px;font-weight:900;background:linear-gradient(180deg,#FBEFC6 0%,#F0D78F 32%,#DDB245 66%,#C59B27 100%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}}
.gold{{height:2px;background:linear-gradient(90deg,#E8CE86 0%,#D9B457 45%,var(--gold) 100%)}}
main{{max-width:760px;margin:0 auto;padding:38px 20px 60px}}
h1{{font-size:clamp(22px,5vw,30px);margin:0 0 10px}}
p.lead{{color:var(--grey);font-weight:600;line-height:1.9;margin:0 0 22px}}
a.home{{display:inline-block;background:var(--ink);color:#fff;text-decoration:none;font-weight:800;border-radius:12px;padding:11px 20px;margin:0 0 26px}}
a.home:hover{{background:var(--ink2)}}
.search{{width:100%;padding:12px 14px;border:1px solid var(--line);border-radius:12px;font:inherit;background:#fff;margin-bottom:16px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:8px}}
.bk{{display:flex;justify-content:space-between;gap:8px;align-items:baseline;background:#fff;border:1px solid var(--line);border-radius:10px;padding:9px 12px;text-decoration:none;color:var(--ink);font-weight:700;font-size:14px}}
.bk:hover{{border-color:var(--gold)}}
.bk-en{{color:var(--grey);font-weight:600;font-size:12px;direction:ltr}}
.empty{{color:var(--grey);font-weight:700;padding:8px 2px}}
/* English view: the bank's English name leads and the Arabic one steps aside. The Arabic view keeps
   both, the Arabic name first. */
html[lang="en"] .bk-ar{{display:none}}
html[lang="en"] .bk-en{{display:inline;direction:ltr;color:var(--ink);font-weight:700;font-size:14px}}
</style>
</head>
<body>
<header><a class="brand" href="/"><b id="wm">البنوك في مصر</b></a></header>
<div class="gold"></div>
<main>
  <h1 id="h1">الصفحة مش موجودة</h1>
  <p class="lead" id="lead">الرابط اللي فتحته مش موجود أو المنتج اتشال من الموقع. تقدر ترجع للرئيسية، أو تكتب اسم البنك تحت وتوصل لصفحته.</p>
  <a class="home" href="/" id="home">الرجوع للرئيسية</a>
  <input class="search" id="q" type="search" placeholder="اكتب اسم البنك" autocomplete="off" aria-label="بحث عن بنك">
  <div class="grid" id="grid">
{links}
  </div>
  <p class="empty" id="empty" hidden>مفيش بنك بالاسم ده.</p>
</main>
<script>
(function(){{
  var en = /^\\/en(\\/|$)/.test(location.pathname) || /[?&]lang=en/.test(location.search);
  var T = en ? {{
    t: "Page not found", wm: "Banks in Egypt",
    lead: "The link you opened does not exist, or the product has been removed. Go back to the home page, or type the bank name below to reach its page.",
    home: "Back to the home page", ph: "Type a bank name", empty: "No bank matches that name."
  }} : {{
    t: "الصفحة مش موجودة", wm: "البنوك في مصر",
    lead: "الرابط اللي فتحته مش موجود أو المنتج اتشال من الموقع. تقدر ترجع للرئيسية، أو تكتب اسم البنك تحت وتوصل لصفحته.",
    home: "الرجوع للرئيسية", ph: "اكتب اسم البنك", empty: "مفيش بنك بالاسم ده."
  }};
  if (en) {{ document.documentElement.lang = "en"; document.documentElement.dir = "ltr"; }}
  document.title = T.t + (en ? " | Banks in Egypt" : " | البنوك في مصر");
  document.getElementById("h1").textContent = T.t;
  document.getElementById("wm").textContent = T.wm;
  document.getElementById("lead").textContent = T.lead;
  var home = document.getElementById("home");
  home.textContent = T.home;
  if (en) home.setAttribute("href", "/en/");
  var q = document.getElementById("q"), empty = document.getElementById("empty");
  q.placeholder = T.ph; empty.textContent = T.empty;
  var all = [].slice.call(document.querySelectorAll(".bk"));
  q.addEventListener("input", function(){{
    var v = q.value.trim().toLowerCase(), shown = 0;
    all.forEach(function(a){{
      var hit = !v || a.getAttribute("data-s") .indexOf(v) > -1;
      a.style.display = hit ? "" : "none"; if (hit) shown++;
    }});
    empty.hidden = shown > 0;
  }});
}})();
</script>
</body>
</html>
"""

# The template was written with doubled braces for a .format() call that never happens (the page is
# assembled with .replace), so the CSS and the JS reached the browser as "{{...}}" and the whole page
# rendered unstyled. Collapse them here, once.
out = PAGE.replace("{links}", links).replace("{n}", str(len(banks)))
out = out.replace("{{", "{").replace("}}", "}")
open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8").write(out)
print("404.html written:", len(banks), "banks,", len(out), "bytes")
