#!/usr/bin/env python3
"""Cache-busting version stamps for the site's JS and CSS.

22 Dec 2026 (Mohamed, via main): a visitor whose browser held app.min.js from before a publish kept running the
old code - the fixed page still looked broken until a hard reload. Every reference to a JS/CSS file now carries
?v=<first 8 hex of the file's own sha1>, recomputed from the file's bytes on every build, so a new publish breaks
the cache by itself and an unchanged file keeps the same stamp.

Usage: python3 scripts/asset_ver.py [--check]   (default: rewrite every .html under the repo root and preview/)
"""
import hashlib, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = (
    "app.min.js", "app-lazy.min.js", "tw.css",
    "assets/count.js", "assets/bank-filter.js", "assets/cat-filter.js",
    "assets/fonts/cairo.css", "assets/cat-filter.css",
)
SKIP_DIRS = {".git", "node_modules", "rag", "scripts", "data", "assets/fonts"}


def ver(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return None
    with open(p, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]


def _pat(asset):
    return re.compile(r'(["\'])((?:\.\./)*/?)' + re.escape(asset) + r'(?:\?v=[^"\']*)?(["\'])')


def stamp_html(html, vers):
    for a in ASSETS:
        v = vers.get(a)
        if not v:
            continue
        html = _pat(a).sub(lambda m, a=a, v=v: m.group(1) + m.group(2) + a + "?v=" + v + m.group(3), html)
    return html


def stamp_lazy_loader(vers):
    """app.min.js loads app-lazy.min.js at runtime; the literal there carries the lazy file's stamp."""
    v = vers.get("app-lazy.min.js")
    if not v:
        return 0
    n = 0
    for f in ("app.min.js", "preview/app.min.js"):
        p = os.path.join(ROOT, f)
        if not os.path.exists(p):
            continue
        s = open(p, encoding="utf-8").read()
        new = re.sub(r'"app-lazy\.min\.js(?:\?v=[0-9a-f]*)?"', '"app-lazy.min.js?v=%s"' % v, s)
        if new != s:
            open(p, "w", encoding="utf-8").write(new)
            n += 1
    return n


def html_files():
    for base, dirs, files in os.walk(ROOT):
        rel = os.path.relpath(base, ROOT)
        top = rel.split(os.sep)[0]
        if top in SKIP_DIRS:
            dirs[:] = []
            continue
        for f in files:
            if f.endswith(".html"):
                yield os.path.join(base, f)


def stamp_tree(check=False):
    vers = {a: ver(a) for a in ASSETS}
    changed = 0
    for p in html_files():
        s = open(p, encoding="utf-8").read()
        new = stamp_html(s, vers)
        if new != s:
            changed += 1
            if not check:
                open(p, "w", encoding="utf-8").write(new)
    return changed, vers


if __name__ == "__main__":
    check = "--check" in sys.argv
    changed, vers = stamp_tree(check=check)
    patched = 0 if check else stamp_lazy_loader(vers)
    print("asset stamps %s: %d html files%s | %s" % (
        "would change" if check else "written", changed,
        "" if check else (", lazy loader in %d files" % patched),
        " ".join("%s=%s" % (a.split("/")[-1], v) for a, v in vers.items() if v)))
    sys.exit(0)
