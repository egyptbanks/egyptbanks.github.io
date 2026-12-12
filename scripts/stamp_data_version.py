#!/usr/bin/env python3
"""Stamp the client's data fetches with a build hash, so every deploy is a new CDN URL.
GitHub Pages serves everything with cache-control: max-age=600 (Fastly), so without this the homepage cards and
the calculator could show rate data up to ten minutes old after a publish (measured 12 Dec 2026). The HTML cache
stays as it is: product pages are always verified with a cache-buster."""
import hashlib, os, re

FILES = ['data/knowledge_base.json', 'data/egp_extra.json', 'data/usd.json', 'data/fx.json', 'data/en.json',
         'preview/egp_extra.json', 'preview/usd.json', 'preview/fx.json', 'preview/en.json']
h = hashlib.sha1()
for f in FILES:
    if os.path.exists(f):
        with open(f, 'rb') as fh:
            h.update(fh.read())
VER = h.hexdigest()[:10]

NAMES = ['knowledge_base', 'fx_status', 'usd', 'egp_extra', 'fx', 'news', 'news_en', 'en', 'bm_funds']
for page in ('index.html', 'preview/index.html'):
    if not os.path.exists(page):
        continue
    s = open(page, encoding='utf-8').read()
    orig = s
    for n in NAMES:
        s = re.sub(rf'((?:\.\./|\./)?data/{n}\.json)(\?v=[0-9a-f]+)?', rf'\1?v={VER}', s)
        # the early-prefetch list builds its URLs as D+"egp_extra.json", so stamp the bare names too
        s = re.sub(rf'((?:D|L)\+"{n}\.json)(\?v=[0-9a-f]+)?(")', rf'\1?v={VER}\3', s)
    if s != orig:
        open(page, 'w', encoding='utf-8').write(s)
        print(f'{page}: stamped {VER}')
    else:
        print(f'{page}: no change')
print('data version', VER)
