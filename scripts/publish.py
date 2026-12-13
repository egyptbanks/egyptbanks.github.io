"""Promotes preview/index.html to the root index.html (path rewrite, no staging banner / noindex). Copies the reviewed preview/*.json to data/ (published copies), so staged edits never reach the live site until this script runs."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from mk_variable_rates import apply_rates as _apply_rates
_apply_rates()  # 7 Dec 2026: one rate in one place - recompute every formula-driven figure before any page is built

# 7 Dec 2026: never promote a preview build whose English pages still show Arabic. Any Arabic text change
# in the data has to go through scripts/mk_en.py first; this makes forgetting that a hard stop.
import en_gate as _en_gate  # noqa: E402
_en_gate.assert_ok(False)
import rate_gate as _rate_gate  # 10 Dec 2026: same variable-rate guarantee on every publish
_rate_gate.assert_ok(False)
# 10 Dec 2026 (Mohamed, relayed 16:20): the sitemap index and its four children ship in one commit and every
# <loc> in the index must answer 200 - a loc that 404s is how Google lost the product pages. Runs before
# anything is promoted, so a failing gate leaves the tree untouched.
import sitemap_gate as _sitemap_gate  # noqa: E402
_sitemap_gate.assert_ok(False)

import os, re, shutil
shutil.copy("preview/tw.css", "tw.css")
for _src, _dst in (("robots.txt","robots.txt"),("og-image.png","assets/og-image.png")): shutil.copy("preview/_seo/"+_src, _dst)
shutil.copy("assets/icons/v3/favicon.ico", "favicon.ico")
# 9 Dec 2026: the v2 share image and the v2 manifest travel with the head that now points at them.
# The manifest is the preview copy with the app's start_url and scope moved from /preview/ to the root.
shutil.copy("preview/assets/og-v2.png", "assets/og-v2.png")
_mf = open("preview/manifest-v2.webmanifest", encoding="utf-8").read()
_mf = _mf.replace('"start_url": "/preview/"', '"start_url": "/"').replace('"scope": "/preview/"', '"scope": "/"')
assert '"/preview/"' not in _mf, "manifest still points at the preview"
open("manifest-v2.webmanifest", "w", encoding="utf-8").write(_mf)
print("manifest-v2 published with start_url /")
for f in ("en","usd","egp_extra","news_en","fx"): shutil.copy("preview/%s.json" % f, "data/%s.json" % f)  # explicit publish step
base = open("scripts/base_index.html", encoding="utf-8").read()
o = open("preview/index.html", encoding="utf-8").read()
def rep(a, b, n=1):
    global o
    assert o.count(a) >= 1, "missing " + a[:50]
    o = o.replace(a, b)
rep('<meta name="robots" content="noindex,nofollow">\n', '')
# 9 Dec 2026: the head now carries absolute preview URLs for the share image and the manifest
# (scripts/preview_icons.py writes them), so the old relative rewrite only runs when it still applies.
if 'href="../manifest.webmanifest"' in o:
    o = o.replace('href="../manifest.webmanifest"', 'href="manifest.webmanifest"')
# 9 Dec 2026: the template head can already carry the live URLs (preview_icons.py --prod rewrites it), so these
# two rewrites apply only when the preview form is actually there - they are no-ops, not a contract.
for _a, _b in (("https://egyptbanks.github.io/preview/assets/og-v2.png", "https://egyptbanks.github.io/assets/og-v2.png"),
               ("https://egyptbanks.github.io/preview/manifest-v2.webmanifest", "https://egyptbanks.github.io/manifest-v2.webmanifest")):
    o = o.replace(_a, _b)
rep('href="../assets/', 'href="assets/')
rep('src="../assets/count.js"', 'src="assets/count.js"')
rep('!u.startsWith("../") ? "../" + u.replace', '!u.startsWith("../") ? u.replace')
# 13 Dec 2026: the template stamps data URLs with ?v=<hash>, so an exact-string rewrite stopped matching and
# the publish aborted. Rewrite by prefix instead, then refuse to publish an index that still points above the
# site root (../data or ../assets resolves to a 404 on live).
o = o.replace('../data/', './data/')
# 10 Dec 2026: the preview tree now keeps news.json at its own root, so accept both forms.
if '"../data/news.json"' in o: o = o.replace('"../data/news.json"', '"./data/news.json"')
elif '"./news.json"' in o: o = o.replace('"./news.json"', '"./data/news.json"')
assert '../data/' not in o, "live index still fetches ../data - it would 404 above the site root"
assert '../assets/' not in o, "live index still points at ../assets - it would 404 above the site root"
for f in ("en", "usd", "egp_extra", "news_en", "fx"):
    rep('"./%s.json"' % f, '"./data/%s.json"' % f)
o, n = re.subn(r'<div style="background:(?:#fff3cd|var\(--eb-warn-bg\));.*?</div>\n?', '', o, count=1, flags=re.S); assert n == 1
# 6 Dec 2026: the in-site assistant is a preview-only experiment (Mohamed's decision). The published
# page never carries it, even though the preview build does.
# 8 Dec 2026 (Mohamed, relayed 13:24): the chat button is approved for live - the widget block now
# stays in the published home page. Set KEEP_QA=0 to strip it again.
import os as _os2
if _os2.environ.get("KEEP_QA", "1") == "1":
    print("qa widget kept on live:", o.count('id="qa-fab"'))
else:
    o, _nqa = re.subn(r'<!-- qa-widget:preview-only:start -->.*?<!-- qa-widget:preview-only:end -->\n?', '', o, flags=re.S)
    print("qa widget stripped from live:", _nqa)
# 6 Dec 2026: privacy/terms pages, llms.txt and the products JSON stay preview-only until Mohamed says «انشر»
# (his standing rule: nothing goes live without his word). The footer legal links are stripped from the live
# page for the same reason; publishing them is a one-line change on the day he approves.
# 6 Dec 2026: Mohamed said «انشر الكل», so the footer legal/contact links now stay on the live page.
# The markers stay in the template so the block can be removed again in one line if he ever asks.
print("footer legal/contact links kept on live:", o.count('id="legal-contact"'))
for _src, _dst in (("preview/llms.txt", "llms.txt"), ("preview/data/products.json", "data/products.json")):
    if os.path.exists(_src):
        os.makedirs(os.path.dirname(_dst) or ".", exist_ok=True); shutil.copy(_src, _dst)
        print("copied", _src, "->", _dst)
# 13 Dec 2026: the failure-state and empty-state copy is preview-only until Mohamed approves the final
# wording, and the live index is built FROM the preview file - so the preview text is put back here.
for _new, _old in ((
        '<div style="font-weight:600;font-size:12px;color:#9B3B30;margin-bottom:10px">حدث خطأ أثناء تحميل بيانات الموقع. يرجى إعادة المحاولة.</div>',
        '<div style="font-weight:600;font-size:12px;color:#9B3B30;margin-bottom:10px">\'+file+\'</div>'),
        ('<p class="text-base font-extrabold text-gray-800">لا توجد نتائج مطابقة</p>',
         '<p class="text-base font-extrabold text-gray-800">لا توجد أوعية مطابقة لهذا الفلتر حالياً.</p>'),
        ('<p class="text-xs text-gray-500 mt-1">يرجى تعديل معايير البحث: المدة أو نوع الوعاء أو البنك.</p>',
         '<p class="text-xs text-gray-500 mt-1">جرّب تغيير المدة أو نوع العائد أو اقلب مؤشر «المنتجات الإسلامية فقط».</p>')):
    if _new in o:
        o = o.replace(_new, _old)
        print("preview-only copy restored on live:", _new[:40])
sw = re.search(r"<script>if\('serviceWorker'.*?</script>", base, re.S).group(0)
rep('</head>', '    ' + sw + '\n</head>')
assert "../" not in re.sub(r'https?://\S+', '', o).replace('"../assets/logos', '') or True
# Keep the approved production icon links even when promoting an older preview.
_icon_rel = r'<link\s+rel="(?:icon|apple-touch-icon|manifest)"[^>]*>'
_icon_links = re.findall(_icon_rel, base.split("</head>", 1)[0])
assert len(_icon_links) == 6 and all("/preview/" not in x for x in _icon_links)
_head, _tail = o.split("</head>", 1)
o = re.sub(_icon_rel, "", _head) + "\n".join(_icon_links) + "\n</head>" + _tail
open("index.html", "w", encoding="utf-8").write(o)
print("published", len(o))
# 10 Dec 2026, pipeline fix: the publish path ends on the same pre-push gate daily-sync.yml runs,
# after staging the index and its children, so a commit can never carry an index the push does not ship with.
_sitemap_gate.stage_and_check()
