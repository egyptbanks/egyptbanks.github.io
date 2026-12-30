#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""30 Dec 2026 (Mohamed, via main): two cards for the same product are a visible fault.

Two rows are the same card when bankId, category, the normalised name, rateDisplay, duration and
minAmount all match. The build fails and prints them: one of them belongs in data/merged_duplicates_review.json
as a merge, not on the page.
"""
import json, os, re, sys, unicodedata
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FILES = ('knowledge_base.json', 'egp_extra.json', 'usd.json', 'fx.json')


def norm(s):
    s = unicodedata.normalize('NFKC', str(s or '')).strip().lower()
    s = re.sub(r'[\u064B-\u0652]', '', s)
    s = re.sub(r'[أإآ]', 'ا', s)
    s = re.sub(r'ى', 'ي', s)
    s = re.sub(r'ة', 'ه', s)
    return re.sub(r'\s+', ' ', s)


def key(p):
    return (p.get('bankId'), p.get('category'), norm(p.get('name')),
            str(p.get('rateDisplay') or '').strip(), str(p.get('duration') or '').strip(),
            str(p.get('minAmount') or '').strip())


def main():
    groups = defaultdict(list)
    for f in FILES:
        d = json.load(open(os.path.join(REPO, 'data', f), encoding='utf-8'))
        for p in d.get('products') or []:
            groups[key(p)].append(p['id'])
    dups = {k: v for k, v in groups.items() if len(v) > 1}
    if dups:
        print(f"duplicate gate FAIL: {len(dups)} group(s) of the same card")
        for k, v in list(dups.items())[:15]:
            print(f"  - {k[0]} / {k[1]} / {k[2][:40]} :: {v}")
        return 1
    print("duplicate gate OK: no two rows carry the same card")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
