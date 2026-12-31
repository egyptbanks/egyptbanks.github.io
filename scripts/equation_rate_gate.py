#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""31 Dec 2026 (Mohamed, via main): a spread is not a rate.

Two rows shipped with the bank's margin stored as the yield: baraka-platinum-3y at 0.50% (the bank prints
«كوريدور ناقص 0.50%») and hdb-reg-005 at 1.00% (the bank prints «هامش قدره 1%»). Both ranked at the bottom of
the top-yield list carrying a number that looks real - worse than a row with no number, because nothing on the
card says the figure is wrong.

The rule this gate enforces: a row whose own text carries an equation (the corridor, a margin, a ± spread) and
whose recorded rate is a small positive number below 5% is almost certainly the spread, not the yield. It stops
the publish and names the row. A row whose text carries an equation and no number at all is not this gate's
business - corridor_drift_gate owns those.

A genuine small rate (a savings account that really pays 0.25% and happens to mention the corridor) is allowed
by listing the id in scripts/equation_rate_allow.txt, one per line, with the reason after a space.

Run: python scripts/equation_rate_gate.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PRODUCTS = os.path.join(REPO, 'data', 'products.json')
ALLOW = os.path.join(HERE, 'equation_rate_allow.txt')

# the words that make a row an equation row
MARKERS = re.compile(r'كوريدور|هامش|ناقص|زائد|البنك المركزي|سعر الإيداع|sofr|conia|±', re.I)
# a spread written as a sign + number: «+ 0.50%», «− 1.00%», «-0.5%»
SPREAD = re.compile(r'[+\-−]\s*\d')
# the ceiling: below this, a positive figure on an equation row is a spread, not a yield
FLOOR = 5.0


def _load(path):
    with open(path, encoding='utf-8') as fh:
        d = json.load(fh)
    return d if isinstance(d, list) else (d.get('products') or [])


def _allow():
    ids = {}
    if not os.path.exists(ALLOW):
        return ids
    for line in open(ALLOW, encoding='utf-8'):
        line = line.split('#')[0].strip()
        if not line:
            continue
        parts = line.split(None, 1)
        ids[parts[0]] = parts[1] if len(parts) > 1 else ''
    return ids


def _numbers(p):
    """Every figure the row records as its rate: the headline and each tier."""
    out = []
    def take(field, v):
        # a string that is itself the equation («سعر الكوريدور + 0.50%») is text, not a recorded figure:
        # the digits in it are the spread by definition, so only a plain figure counts here.
        if isinstance(v, (int, float)):
            out.append((field, float(v)))
        elif isinstance(v, str) and v.strip():
            if MARKERS.search(v) or SPREAD.search(v):
                return
            m = re.search(r'\d+(\.\d+)?', v)
            if m:
                out.append((field, float(m.group(0))))
    take('headlineRate', p.get('headlineRate'))
    for i, t in enumerate(p.get('tiers') or []):
        take(f'tiers[{i}].rate', t.get('rate'))
    return out


def _text(p):
    parts = [str(p.get('rateDisplay') or ''), str(p.get('rateDisplayEn') or ''),
             str(p.get('rankNote') or ''), str(p.get('rateTypeLabel') or '')]
    parts += [str(n) for n in (p.get('notes') or [])]
    parts += [str(t.get('label') or '') for t in (p.get('tiers') or [])]
    return ' · '.join(parts)


def check(products=None):
    rows = _load(PRODUCTS) if products is None else products
    allow = _allow()
    bad = []
    for p in rows:
        if p.get('id') in allow:
            continue
        text = _text(p)
        if not MARKERS.search(text):
            continue
        eq = bool(SPREAD.search(text)) or 'كوريدور' in text or 'هامش' in text
        if not eq:
            continue
        for field, v in _numbers(p):
            if 0 < v < FLOOR:
                bad.append(f"{p.get('id')} ({p.get('bankId')}): {field} = {v:g}% on an equation row - "
                           f"«{text[:90]}»")
                break
    return bad


def assert_ok(check_only=False):
    bad = check()
    if bad:
        print(f"equation_rate_gate: {len(bad)} row(s) carry a spread as their rate")
        for b in bad[:20]:
            print('  -', b)
        raise SystemExit('publish stopped by equation_rate_gate')
    if not check_only:
        print('equation_rate_gate OK: no equation row records a sub-5% figure as its rate')


def main():
    bad = check()
    for b in bad:
        print('  -', b)
    print(f"equation rows with a sub-{FLOOR:g}% rate: {len(bad)}")
    return 1 if bad else 0


if __name__ == '__main__':
    raise SystemExit(main())
