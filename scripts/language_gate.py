#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""30 Dec 2026 (Mohamed, via main): the Arabic site must not print Latin product names.

A row whose name is more than 60% ASCII letters is refused - unless its bank is named in Latin in the
first place (BANKS_LATIN) or the row is already on the pending list (data/language_pending.json) while
the other agent decides what to do with it. The pending list keeps the known backlog from blocking the
build while still refusing any new Latin name.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FILES = ('knowledge_base.json', 'egp_extra.json', 'usd.json', 'fx.json')
# banks whose own name is Latin on the site, so a Latin product name is the official one
BANKS_LATIN = {'HSBC'}


def latin_ratio(s):
    s = str(s or '')
    letters = [c for c in s if c.isalpha()]
    if not letters:
        return 0.0
    return sum(1 for c in letters if ord(c) < 128) / len(letters)


def main():
    try:
        pending = set(json.load(open(os.path.join(REPO, 'data/language_pending.json'), encoding='utf-8')).get('ids') or [])
    except Exception:
        pending = set()
    problems = []
    for f in FILES:
        d = json.load(open(os.path.join(REPO, 'data', f), encoding='utf-8'))
        for p in d.get('products') or []:
            if p.get('bankId') in BANKS_LATIN or p['id'] in pending:
                continue
            if latin_ratio(p.get('name')) > 0.6:
                problems.append(f"{p['id']} ({p.get('bankId')}): «{p.get('name')}»")
    if problems:
        print(f"language gate FAIL: {len(problems)} Latin name(s) on the Arabic site")
        for p in problems[:15]:
            print("  -", p)
        return 1
    print(f"language gate OK: no Latin name outside the pending list ({len(pending)} rows pending)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
