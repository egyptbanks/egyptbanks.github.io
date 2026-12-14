"""Builds the homepage's data files without the per-product notes.

14 Dec 2026 (Mohamed, via main): the notes are 26% of the gzipped payload the homepage downloads, and the cards
no longer show them - they stay on each product page, which is built from the full files. Same content otherwise:
same products, same order, same fields, minus `notes`.
"""
import json, io, os

SRC = 'data'
OUT = os.path.join('data', 'home')
os.makedirs(OUT, exist_ok=True)
total_before = total_after = 0
for name in ('knowledge_base', 'egp_extra', 'usd', 'fx'):
    p = os.path.join(SRC, name + '.json')
    if not os.path.exists(p):
        continue
    d = json.load(io.open(p, encoding='utf-8'))
    prods = d.get('products') or []
    d['products'] = [{k: v for k, v in prod.items() if k != 'notes'} for prod in prods]
    body = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
    io.open(os.path.join(OUT, name + '.json'), 'w', encoding='utf-8').write(body)
    total_before += os.path.getsize(p)
    total_after += len(body.encode('utf-8'))
    print('%-14s %7d -> %7d bytes' % (name, os.path.getsize(p), len(body.encode('utf-8'))))
print('home data total %d -> %d bytes' % (total_before, total_after))
