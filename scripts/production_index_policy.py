#!/usr/bin/env python3
"""Apply the approved production indexing policy without changing the layout lock.

The published product set includes cards without a published numeric rate. The
lock pins their HTML layout, not their robots metadata or sitemap eligibility.
"""
from collections import Counter
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ORIGIN = 'https://egyptbanks.github.io'
SHARDS = ['sitemap-pages.xml'] + [f'sitemap-products-{i}.xml' for i in (1, 2, 3)]
OLD_ROBOTS = 'noidx=not p.get("headlineRate")'
OLD_INCLUDE = 'if p["bankId"] == b and p.get("headlineRate"):'
OLD_AUDIT = 'noidx = {f"{ROOT}/banks/{p[\'bankId\'].lower()}/{p[\'id\']}/" for p in products if not p.get("headlineRate")} | {f"{ROOT}/en/banks/{p[\'bankId\'].lower()}/{p[\'id\']}/" for p in products if not p.get("headlineRate")}'


def apply(path):
    s = path.read_text(encoding='utf-8')
    counts = [s.count(x) for x in (OLD_ROBOTS, OLD_INCLUDE, OLD_AUDIT)]
    if counts == [0, 0, 0]:
        # A newer approved layout lock can already have the same policy. The
        # output verifier below is still mandatory in that case.
        if 'noidx=False)' in s and 'noidx = set()' in s:
            return
        raise SystemExit('Cannot recognize indexing policy in locked template')
    # 16 Dec 2026: the approved layout lock moved past an earlier apply, so the locked
    # template can carry the policy in part (it had [0, 1, 0] while the first apply wrote
    # [1, 2, 1]). Apply whatever is left instead of refusing the whole build, then insist
    # that the template really ends up with the approved markers - and the output verifier
    # below still has to pass before anything is published.
    s = s.replace(OLD_ROBOTS, 'noidx=False').replace(OLD_INCLUDE, 'if p["bankId"] == b:').replace(OLD_AUDIT, 'noidx = set()')
    if 'noidx=False)' not in s or 'noidx = set()' not in s:
        raise SystemExit(f'Cannot apply the indexing policy to the locked template (found {counts})')
    compile(s, str(path), 'exec')
    path.write_text(s, encoding='utf-8')


def locs(file):
    return [e.text for e in ET.parse(file).findall('.//{*}loc')]


def verify():
    from index_gate import live_products
    products = live_products('data')
    expected = {f'{ORIGIN}{lang}/banks/{p["bankId"].lower()}/{p["id"]}/' for lang in ('', '/en') for p in products}
    index = locs('sitemap.xml')
    if index != [f'{ORIGIN}/{s}' for s in SHARDS]:
        raise SystemExit('Sitemap index does not point to the four pinned children in order')
    urls = [url for shard in SHARDS for url in locs(shard)]
    prod_urls = [url for shard in SHARDS[1:] for url in locs(shard)]
    found = set(prod_urls)
    if len(urls) != len(set(urls)) or found != expected:
        dups = [k for k,v in Counter(urls).items() if v > 1]
        raise SystemExit(f'Production sitemap coverage mismatch: missing={sorted(expected-found)[:5]} extra={sorted(found-expected)[:5]} duplicates={dups[:5]}')
    noindex = []
    for url in expected:
        local = Path(url.removeprefix(ORIGIN+'/')) / 'index.html'
        if not local.is_file() or not re.search(r'<meta\s+name="robots"\s+content="index,follow', local.read_text(encoding='utf-8')):
            noindex.append(str(local))
    if noindex:
        raise SystemExit(f'Published product pages missing or not indexable: {noindex[:8]}')
    print(f'Production index OK: {len(products)} products × 2 languages; {len(urls)} unique sitemap URLs')


if __name__ == '__main__':
    if sys.argv[1:] == ['--verify']:
        verify()
    elif len(sys.argv)==3 and sys.argv[1]=='--apply':
        apply(Path(sys.argv[2]))
    else:
        raise SystemExit('Usage: production_index_policy.py --apply <locked mk_pages.py> | --verify')
