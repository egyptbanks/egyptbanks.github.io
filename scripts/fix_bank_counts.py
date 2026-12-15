#!/usr/bin/env python3
"""Rewrite the hardcoded per-bank product counts in the home page bank browser
from data/products.json, so the counters always equal the bank page counts."""
import json, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
prods = json.load(open(os.path.join(ROOT, 'data', 'products.json')))
prods = prods['products'] if isinstance(prods, dict) and 'products' in prods else prods
counts = {}
for p in prods:
    if isinstance(p, dict) and p.get('bankId'):
        counts[p['bankId'].lower()] = counts.get(p['bankId'].lower(), 0) + 1
changed = {}
pat = re.compile(r'(\["([a-z0-9]+)", "[^"]*", "[^"]*", )(\d+)(\])')
def sub(m):
    slug = m.group(2)
    if slug in counts and int(m.group(3)) != counts[slug]:
        changed[slug] = (int(m.group(3)), counts[slug])
        return f'{m.group(1)}{counts[slug]}{m.group(4)}'
    return m.group(0)
for rel in ('index.html', 'en/index.html'):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        continue
    t = open(p, encoding='utf-8').read()
    t2 = pat.sub(sub, t)
    if t2 != t:
        open(p, 'w', encoding='utf-8').write(t2)
print('bank counters updated:', json.dumps(changed, ensure_ascii=False))
