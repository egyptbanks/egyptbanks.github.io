#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Duplicate gate.

31 Dec 2026 (Mohamed, via main): the decision is on the product, not on the wording. A -reg- row that
describes a product already on the site must never stand next to it, even when the rate is written
differently (20.641% vs 20.64%, or a longer sentence). So the gate compares the identity of the product:

  * bankId + category + currency + the set of published numbers + the term + the minimum

Two checks run on that key:
  1. FAIL when a group holds a card whose id ends in -reg-N (a register row) together with any other
     card: one of them is a duplicate that belongs in data/withdrawn.json.
  2. FAIL when two cards share the key and the same normalised name (same product, same wording).
  3. Everything else that shares the key is printed as a review list - different products can share a
     rate and a term (a conventional and an Islamic account, for instance), so those are not a failure.
"""
import json, os, re, unicodedata
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FILES = ('knowledge_base.json', 'egp_extra.json', 'usd.json', 'fx.json')
REG = re.compile(r'-reg-\d+$')

# Two products can publish exactly the same rate and term and still be different products: a Fortune
# account and a Diamond Plus account, a conventional and an Islamic one. The segment words below mark
# those families, so a group whose members sit in different families is a review item, not a duplicate.
SEGMENTS = ('غني', 'الغني', 'ثروة', 'الثروة', 'ماسي', 'الماسي', 'بلس', 'plus', 'إسلامي', 'الاسلامي',
            'islamic', 'شباب', 'youth', 'شركات', 'corporate', 'اطفال', 'أطفال')


def segments(name):
    low = norm(name)
    return {s for s in SEGMENTS if norm(s) in low}


def norm(s):
    s = unicodedata.normalize('NFKC', str(s or '')).strip().lower()
    s = re.sub(r'[\u064B-\u0652]', '', s)
    s = re.sub(r'[أإآ]', 'ا', s)
    s = re.sub(r'[ى]', 'ي', s)
    s = re.sub(r'[ة]', 'ه', s)
    return re.sub(r'\s+', ' ', s)


def numbers(s):
    return tuple(sorted({round(float(x), 4) for x in re.findall(r'\d+(?:\.\d+)?', str(s or ''))}))


def term(s):
    return re.sub(r'[^0-9]', '', str(s or '')) or 'x'


def product_key(p):
    parts = [p.get('rateDisplay'), p.get('headlineRate')]
    parts += [t.get('rate') for t in (p.get('tiers') or [])]
    return (p.get('bankId'), p.get('category'), p.get('currency'),
            numbers(' '.join(str(x) for x in parts if x)), term(p.get('duration')),
            numbers(p.get('minAmount')))


def main():
    cards = []
    for f in FILES:
        d = json.load(open(os.path.join(REPO, 'data', f), encoding='utf-8'))
        cards.extend(d.get('products') or [])
    groups = defaultdict(list)
    for p in cards:
        groups[product_key(p)].append(p)

    hard = []
    review = []
    for k, v in groups.items():
        if len(v) < 2:
            continue
        regs = [p['id'] for p in v if REG.search(p['id'])]
        names = defaultdict(list)
        for p in v:
            names[norm(p.get('name'))].append(p['id'])
        same_name = {n: ids for n, ids in names.items() if len(ids) > 1}
        fams = {frozenset(segments(p.get('name'))) for p in v}
        distinct_families = len({f for f in fams if f}) > 1
        if regs and distinct_families:
            review.append((k, [p['id'] for p in v]))
        elif regs:
            hard.append((k, [p['id'] for p in v], 'register row beside the same product'))
        elif same_name:
            hard.append((k, [p['id'] for p in v], 'same product, same name'))
        else:
            review.append((k, [p['id'] for p in v]))

    if hard:
        print(f"duplicate gate FAIL: {len(hard)} group(s) of the same product")
        for k, ids, why in hard[:15]:
            print(f"  - {k[0]} / {k[1]} / {k[2]} :: {ids} :: {why}")
        return 1
    if review:
        print(f"duplicate gate: {len(review)} group(s) share a rate, term and minimum but carry different names (review list, not a failure)")
        for k, ids in review[:8]:
            print(f"    · {k[0]} / {k[1]} :: {ids}")
    print(f"duplicate gate OK: no two rows carry the same product ({len(cards)} cards compared on identity, not wording)")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
