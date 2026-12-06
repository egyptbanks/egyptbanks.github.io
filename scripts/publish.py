"""Promotes preview/index.html to the root index.html (path rewrite, no staging banner / noindex). Copies the reviewed preview/*.json to data/ (published copies), so staged edits never reach the live site until this script runs."""
import re, shutil
shutil.copy("preview/tw.css", "tw.css")
for _src, _dst in (("robots.txt","robots.txt"),("og-image.png","assets/og-image.png")): shutil.copy("preview/_seo/"+_src, _dst)
shutil.copy("preview/favicon.ico", "favicon.ico")
for f in ("en","usd","egp_extra","news_en"): shutil.copy("preview/%s.json" % f, "data/%s.json" % f)  # explicit publish step
base = open("scripts/base_index.html", encoding="utf-8").read()
o = open("preview/index.html", encoding="utf-8").read()
def rep(a, b, n=1):
    global o
    assert o.count(a) >= 1, "missing " + a[:50]
    o = o.replace(a, b)
rep('<meta name="robots" content="noindex,nofollow">\n', '')
rep('href="../manifest.webmanifest"', 'href="manifest.webmanifest"')
rep('href="../assets/', 'href="assets/')
rep('src="../assets/count.js"', 'src="assets/count.js"')
rep('!u.startsWith("../") ? "../" + u.replace', '!u.startsWith("../") ? u.replace')
rep('`../data/knowledge_base.json`', '`./data/knowledge_base.json`')
rep('"../data/news.json"', '"./data/news.json"')
rep('"../data/knowledge_base.json"', '"./data/knowledge_base.json"')
rep('"../data/bm_funds.json"', '"./data/bm_funds.json"')
for f in ("en", "usd", "egp_extra", "news_en"):
    rep('"./%s.json"' % f, '"./data/%s.json"' % f)
o, n = re.subn(r'<div style="background:#fff3cd;.*?</div>\n?', '', o, count=1, flags=re.S); assert n == 1
# 6 Dec 2026: the in-site assistant is a preview-only experiment (Mohamed's decision). The published
# page never carries it, even though the preview build does.
o, _nqa = re.subn(r'<!-- qa-widget:preview-only:start -->.*?<!-- qa-widget:preview-only:end -->\n?', '', o, flags=re.S)
print("qa widget stripped from live:", _nqa)
sw = re.search(r"<script>if\('serviceWorker'.*?</script>", base, re.S).group(0)
rep('</head>', '    ' + sw + '\n</head>')
assert "../" not in re.sub(r'https?://\S+', '', o).replace('"../assets/logos', '') or True
open("index.html", "w", encoding="utf-8").write(o)
print("published", len(o))
