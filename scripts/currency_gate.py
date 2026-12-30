#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""30 Dec 2026 (Mohamed, via main): a product whose name names a currency must carry that currency.

398 products said «دولار» or «يورو» in their name while currencies was ['egp'], so the currency filter
put a dollar certificate under the pound and the «عملات أخرى» counter was wrong. This gate reads every
product's name, finds the currency it names, and fails the build when the row does not carry it.

A name that names more than one currency is not a tag error: those rows are listed in
data/needs_currency_review.json and are skipped here (they need the bank's page read first).
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FILES = ('knowledge_base.json', 'egp_extra.json', 'usd.json', 'fx.json')

# longest phrase first: «جنيه إسترليني» must not be read as the pound sterling AND the Egyptian pound
PATTERNS = (
    ('gbp', ('جنيه إسترليني', 'الجنيه الإسترليني', 'إسترليني', 'استرليني', 'sterling', 'gbp')),
    # 30 Dec 2026: «دولار أسترالي» is AUD, «ريال قطري» is QAR - the qualified phrase must be read first
    ('aud', ('دولار أسترالي', 'دولار استرالي', 'الدولار الأسترالي', 'australian dollar', 'aud')),
    ('qar', ('ريال قطري', 'الريال القطري', 'qatari riyal', 'qar')),
    ('usd', ('دولار', 'dollar', 'usd')),
    ('eur', ('يورو', 'euro', 'eur')),
    ('sar', ('ريال', 'riyal', 'sar')),
    ('aed', ('درهم', 'dirham', 'aed')),
    ('kwd', ('دينار كويتي', 'دينار')),
    ('bhd', ('دينار بحريني',)),
    ('jod', ('دينار أردني', 'دينار اردني')),
    ('chf', ('فرنك', 'chf')),
    ('jpy', ('ين ياباني', 'ين يابانى', 'jpy')),
    ('sek', ('كرون سويدي',)),
    ('nok', ('كرون نرويجي',)),
    ('dkk', ('كرون دنماركي',)),
    ('cny', ('يوان', 'cny')),
)


def named(name):
    n = (name or '').lower()
    return sorted({code for code, pats in PATTERNS if any(p.lower() in n for p in pats)})


def check():
    try:
        review = {p['id'] for p in json.load(open(os.path.join(REPO, 'data/needs_currency_review.json'), encoding='utf-8')).get('products') or []}
    except Exception:
        review = set()
    problems = []
    for f in FILES:
        d = json.load(open(os.path.join(REPO, 'data', f), encoding='utf-8'))
        for p in d.get('products') or []:
            if p['id'] in review:
                continue
            found = named(p.get('name'))
            if len(found) != 1:
                continue
            cs = [str(c).lower() for c in (p.get('currencies') or [])]
            if found[0] not in cs:
                problems.append(f"{p['id']}: the name names {found[0]} but currencies is {cs or ['egp']}")
    return problems



def check_currency_field():
    """30 Dec 2026 (Mohamed, via main): the site reads `currency` (singular), not `currencies`.
    A row whose currency is not one of its currencies is a contradiction: the filter shows it under a
    currency it does not carry. Every row must have currency inside currencies."""
    problems = []
    for f in FILES:
        d = json.load(open(os.path.join(REPO, 'data', f), encoding='utf-8'))
        for p in d.get('products') or []:
            cur = str(p.get('currency') or '').lower()
            cs = [str(c).lower() for c in (p.get('currencies') or [])]
            if cur and cs and cur not in cs:
                problems.append(f"{p['id']}: currency {cur} is not in currencies {cs}")
    return problems


def main():
    problems = check() + check_currency_field()
    if problems:
        print(f"currency gate FAIL: {len(problems)} row(s)")
        for p in problems[:20]:
            print("  -", p)
        return 1
    print("currency gate OK: every product whose name names a currency carries it")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
