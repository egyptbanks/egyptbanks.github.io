#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""30 Dec 2026 (Mohamed, via main): the English rate text must carry the same numbers as the Arabic one.

QNB's 3-year variable certificate printed 21.00% in Arabic and «currently 20.00% per year» in English for a
day: the Arabic rateDisplay was corrected on 29 December and the rateDisplayEn copies were not, and nothing
compared the two. This gate reads both texts for every product and refuses the publish when their numbers
differ, naming the product and both texts.

Only the numbers are compared, not the words: a translation may phrase a margin differently, but it may not
print a different figure.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

_NUM = re.compile(r'\d+(?:\.\d+)?')


def _nums(text):
    out = set()
    for m in _NUM.finditer(str(text or '')):
        try:
            out.add(round(float(m.group(0)), 4))
        except ValueError:
            pass
    return out


def _allow():
    path = os.path.join(HERE, 'rate_parity_allow.txt')
    out = {}
    if os.path.exists(path):
        for line in open(path, encoding='utf-8'):
            line = line.split('#')[0].strip()
            if line:
                parts = line.split(None, 1)
                out[parts[0]] = parts[1] if len(parts) > 1 else ''
    return out


def check(verbose=False):
    prods = json.load(open(os.path.join(REPO, 'data/products.json'), encoding='utf-8'))['products']
    allow = _allow()
    problems = []
    compared = 0
    skipped = 0
    for p in prods:
        ar = p.get('rateDisplay') or ''
        en = p.get('rateDisplayEn') or ''
        if not ar or not en:
            continue
        if p['id'] in allow:
            skipped += 1
            continue
        compared += 1
        a, b = _nums(ar), _nums(en)
        if a != b:
            problems.append(f"{p['id']}: Arabic {sorted(a)} vs English {sorted(b)} | AR: {ar[:80]} | EN: {en[:80]}")
    if verbose and skipped:
        print(f"  allowlisted: {skipped}")
    return problems, compared


def assert_ok(prod=True):
    problems, compared = check()
    if problems:
        print(f"rate_parity_gate: {len(problems)} product(s) print different numbers in Arabic and English "
              f"({compared} compared)")
        for p in problems[:20]:
            print("  -", p)
        raise SystemExit("publish stopped by rate_parity_gate")
    print(f"rate parity OK: {compared} products carry the same numbers in Arabic and English")


def main():
    problems, compared = check()
    for p in problems:
        print("  -", p)
    print(f"compared {compared} | problems {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
