# -*- coding: utf-8 -*-
# Sitemap index alternative: splits the production sitemap into smaller files + sitemap-index.xml.
# Default: writes to preview/_seo/idx/ (staging, not linked). --prod writes to the site root (only after the user's approval).
import sys, re, os, io
sys.argv = [sys.argv[0]] + [a for a in sys.argv[1:]]
PROD = "--prod" in sys.argv
sys.path.insert(0, "scripts"); import mk_pages as M
sm, n = M.sitemap()
blocks = re.findall(r"  <url>.*?</url>\n", sm, re.S)
head = sm.split("  <url>")[0]
root = M.ROOT
groups = {"sitemap-core.xml": [b for b in blocks if "/banks/" not in b or re.search(r"/banks/[a-z0-9]+/</loc>", b)],}
core = set(groups["sitemap-core.xml"])
rest = [b for b in blocks if b not in core]
ar = [b for b in rest if "/en/banks/" not in re.search(r"<loc>([^<]*)", b).group(1)]
en = [b for b in rest if "/en/banks/" in re.search(r"<loc>([^<]*)", b).group(1)]
groups["sitemap-products-ar.xml"] = ar; groups["sitemap-products-en.xml"] = en
out = "" if PROD else "preview/_seo/idx/"
os.makedirs(out or ".", exist_ok=True)
idx = '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
tot = 0
for name, bl in groups.items():
    io.open(out + name, "w", encoding="utf-8").write(head + "".join(bl) + "</urlset>\n"); tot += len(bl)
    idx += f"  <sitemap>\n    <loc>{root}/{name}</loc>\n  </sitemap>\n"
io.open(out + "sitemap-index.xml", "w", encoding="utf-8").write(idx + "</sitemapindex>\n")
print("files", len(groups), "urls", tot, "of", n)
