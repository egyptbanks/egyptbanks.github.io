#!/usr/bin/env python3
"""Guard: one product id must not publish two different rateDisplay values.
(a) Across the source files (knowledge_base, egp_extra, usd, fx): fails when two rows for an id disagree on
    rateDisplay and neither is clearly newer, i.e. the winner would depend on file order.
(b) Against the generated data/products.json: fails when any row there differs from the newest source row.
Found 12 Dec 2026: idb-ikhtiyarak-3y was 19.00/19.25 in egp_extra (10 Dec) and 16.25/17.25 in products.json (5 Dec)."""
import json, os, sys
sys.path.insert(0, 'scripts')
from merge_rule import merge_newest, conflicts, date_key

rows = []
for f in ('data/knowledge_base.json', 'data/egp_extra.json', 'data/usd.json', 'data/fx.json'):
    if os.path.exists(f):
        rows += (json.load(open(f, encoding='utf-8')).get('products') or [])
bad = conflicts(rows)
_by = {}
for p in rows:
    if isinstance(p, dict) and p.get('id'):
        _by.setdefault(p['id'], []).append(p)
resolvable = [pid for pid, g in _by.items()
              if len({str(x.get('rateDisplay')) for x in g}) > 1 and pid not in {b[0] for b in bad}]
print(f'source files: {len(rows)} rows, {len(merge_newest(rows))} ids, unresolvable conflicts: {len(bad)}, '
      f'resolved by newest date: {len(resolvable)}')
for pid in resolvable:
    g = sorted(_by[pid], key=lambda x: str(x.get('reviewedDate')))
    print(f'  newest wins: {pid} -> {g[-1].get("reviewedDate")} {str(g[-1].get("rateDisplay"))[:50]!r} (older: {g[0].get("reviewedDate")})')
for pid, newest, tops in bad[:20]:
    print(f'  {pid} newest {newest}: {tops}')

def sources(tree):
    out = []
    for f in (f'{tree}/knowledge_base.json', f'{tree}/egp_extra.json', f'{tree}/usd.json', f'{tree}/fx.json'):
        if os.path.exists(f):
            out += (json.load(open(f, encoding='utf-8')).get('products') or [])
    return out

stale = []
for pf in ('data/products.json', 'preview/data/products.json'):
    if not os.path.exists(pf):
        continue
    tree = 'preview' if pf.startswith('preview/') else 'data'
    merged = merge_newest(sources(tree) or rows)
    for p in (json.load(open(pf, encoding='utf-8')).get('products') or []):
        src = merged.get(p.get('id'))
        if src and str(p.get('rateDisplay')) != str(src.get('rateDisplay')):
            stale.append((pf, p.get('id'), str(p.get('rateDisplay'))[:50], str(src.get('rateDisplay'))[:50], p.get('reviewedDate'), src.get('reviewedDate')))
print(f'generated products.json rows that differ from the newest source row: {len(stale)}')
for s in stale[:10]:
    print(f'  {s[0]} {s[1]}: file={s[2]!r} ({s[4]}) newest={s[3]!r} ({s[5]})')
sys.exit(1 if (bad or stale) else 0)
