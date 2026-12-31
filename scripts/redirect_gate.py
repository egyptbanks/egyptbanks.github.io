#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Redirect gate.

31 Dec 2026 (Mohamed, via main): a redirect that lands on another withdrawn row is a dead end - the
visitor follows an old link to a "this card was removed" page that sends them to a card that does not
exist either. Every redirectTo must point at something that exists on the built site:

  * a live product page  /banks/<bank>/<id>/  where <id> is in data/products.json, or
  * the bank's own page  /banks/<bank>/       where that bank page is built.

Chains (A -> B -> C) are refused too: A must point straight at the final destination.

Run it after mk_central_db.py (products.json must be current), before mk_pages.py.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def parse(u):
    parts = [x for x in (u or '').strip('/').split('/') if x]
    if len(parts) == 2 and parts[0] == 'banks':
        return parts[1].lower(), None
    if len(parts) == 3 and parts[0] == 'banks':
        return parts[1].lower(), parts[2]
    return None, None


def main():
    prod = json.load(open(os.path.join(REPO, 'data', 'products.json'), encoding='utf-8'))
    live = {p['id'] for p in prod['products']}
    w = json.load(open(os.path.join(REPO, 'data', 'withdrawn.json'), encoding='utf-8'))
    rows = w['products']
    withdrawn_ids = {r['id'] for r in rows}
    banks = {d.lower() for d in os.listdir(os.path.join(REPO, 'banks'))
             if os.path.isdir(os.path.join(REPO, 'banks', d))}

    stale_live = [r['id'] for r in rows if r['id'] in live]
    bad_format, missing_bank, dead_product, chain = [], [], [], []
    checked = 0
    for r in rows:
        u = r.get('redirectTo')
        if not u:
            continue
        checked += 1
        bank, pid = parse(u)
        if bank is None:
            bad_format.append((r['id'], u)); continue
        if bank not in banks:
            missing_bank.append((r['id'], u)); continue
        if pid is None:
            continue
        if pid in withdrawn_ids:
            chain.append((r['id'], u)); continue
        if pid not in live:
            dead_product.append((r['id'], u)); continue

    problems = []
    for name, lst in (('withdrawn row whose id is a live product', stale_live),
                      ('not a /banks/ path', bad_format), ('bank page missing', missing_bank),
                      ('points at a withdrawn row (chain)', chain),
                      ('product is not live', dead_product)):
        if lst:
            problems.append((name, lst))
    if problems:
        total = sum(len(l) for _, l in problems)
        print('redirect gate FAIL: %d of %d redirects do not resolve' % (total, checked))
        for name, lst in problems:
            print('  - %s: %d, e.g. %s' % (name, len(lst), lst[:5]))
        print('  fix: point the row at a live product page or at /banks/<bankId>/ '
              '(scripts/fix_redirects.py resolves chains and dead ends)')
        return 1
    print('redirect gate OK: %d redirects, every one lands on a live product or its bank page' % checked)
    return 0


if __name__ == '__main__':
    sys.exit(main())
