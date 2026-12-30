#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""30 Dec 2026 (Mohamed, via main): a row tied to the CBE corridor must be re-read when the corridor moves.

Mohamed's rule of 29 December stands: no figure is ever generated from the corridor - a variable rate is
read from the bank's own page, and a figure the page does not print stays «غير متاح في المصدر». This gate
does not compute anything. It records, on every row whose text names the corridor, the corridor the row was
read against:

    corridorAtRead = {basis, rate, asOf, reviewedDate}

and refuses the publish when the Central Bank's own rate for that basis no longer equals the recorded one,
printing the rows that need a fresh read. A row that names the corridor and carries no marker is refused
too, so a new row cannot slip in without saying which corridor it was read against.

30 Dec 2026 (Mohamed, via main): four rows pointed at the Central Bank's rate without ever using the word
«كوريدور» - two linked to «سعر الإيداع» (IDB) and two to SOFR - so the selection is now every row whose text
names the corridor, the Central Bank, the deposit rate, SOFR or CONIA. A row caught by one of those words
whose figure is not a CBE figure carries basis "sofr" (an external reference) or "none" (it mentions the
Central Bank for another reason, such as the statutory reserve ratio): it is recorded and counted, and the
drift check covers only the CBE bases, because there is no CBE rate to compare it against.

basis is one of the keys in data/knowledge_base.json cbeRates: deposit (the overnight deposit corridor,
20.00% since 1 November 2026), lending (21.00%), mainOperation (20.50%), conia (the monthly average CONIA,
20.124%). QNB's 3-year and 5-year variable certificates print the lending corridor, its CONIA-linked
certificate prints CONIA; every other corridor-linked row prints the deposit one.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

# 30 Dec 2026: the words that make a row corridor-linked. Lower-cased before matching; «كوريدور» alone missed
# the rows that name the Central Bank's deposit rate or an external reference instead.
KEYWORDS = ('كوريدور', 'البنك المركزي', 'المركزي', 'سعر الإيداع', 'sofr', 'conia')
# «المركزي» alone is in the list because SAIB writes «سعر إيداع المركزي»: without it the gate skipped two
# corridor-linked rows that already carried a stamp, so nothing checked their rate at all.
# Bases that are not a CBE rate: recorded so the row cannot pass unstamped, never drift-checked.
EXTERNAL_BASES = ('sofr', 'none')


def _mentions(p):
    blob = json.dumps(p, ensure_ascii=False).lower()
    return any(k.lower() in blob for k in KEYWORDS)


def _num(v):
    m = re.search(r'(\d+(?:\.\d+)?)', str(v if v is not None else ''))
    return round(float(m.group(1)), 4) if m else None


def check(verbose=False):
    kb = json.load(open(os.path.join(REPO, 'data/knowledge_base.json'), encoding='utf-8'))
    # 30 Dec 2026 (Mohamed, via main): a row with no reviewed date is not stamped with a corridor it was
    # never read against. It goes on the needs-read list (data/needs_read.json) and is reported, not blocked.
    try:
        _nr = set(json.load(open(os.path.join(REPO, 'data/needs_read.json'), encoding='utf-8')).get('ids') or [])
    except Exception:
        _nr = set()
    cbe = kb.get('cbeRates') or {}
    # 30 Dec 2026: data/products.json is a slim projection for the public JSON - it carries no
    # corridorAtRead, so the gate read zero markers and flagged every corridor row. Read the sources.
    prods = []
    for _f in ('knowledge_base.json', 'egp_extra.json', 'usd.json', 'fx.json'):
        _d = json.load(open(os.path.join(REPO, 'data', _f), encoding='utf-8'))
        prods.extend(_d.get('products') or [])
    missing, drift, bad_basis, marked, needs_read = [], [], [], 0, []
    external = 0
    for p in prods:
        if not _mentions(p):
            continue
        car = p.get('corridorAtRead')
        if not car:
            if p['id'] in _nr:
                needs_read.append(p['id'])
            else:
                missing.append(p['id'])
            continue
        marked += 1
        basis = car.get('basis')
        if basis in EXTERNAL_BASES:
            external += 1
            continue
        if basis not in cbe:
            bad_basis.append(f"{p['id']}: basis «{basis}» is not a cbeRates key")
            continue
        was, now = _num(car.get('rate')), _num(cbe.get(basis))
        if was is None or now is None or was != now:
            drift.append(f"{p['id']}: read against {basis} {car.get('rate')} (as of {car.get('asOf')}, "
                         f"row reviewed {car.get('reviewedDate')}) — the CBE rate is now {cbe.get(basis)}")
    return missing, drift, bad_basis, marked, external, needs_read


def assert_ok(prod=True):
    missing, drift, bad_basis, marked, external, needs_read = check()
    problems = (missing + drift + bad_basis)
    if problems:
        print(f"corridor_drift_gate: {len(problems)} row(s) need attention ({marked} marked rows checked)")
        for p in (missing[:10] + drift[:20] + bad_basis[:10]):
            print("  -", p)
        raise SystemExit("publish stopped by corridor_drift_gate")
    print(f"corridor drift OK: {marked} corridor-linked rows still match the CBE rates they were read against "
          f"({external} name an external reference and are recorded only); {len(needs_read)} rows wait on a read")


def main():
    missing, drift, bad_basis, marked, external, needs_read = check()
    problems = missing + drift + bad_basis
    for p in problems:
        print("  -", p)
    print(f"corridor rows marked: {marked} ({external} external) | problems: {len(problems)} | needs read: {len(needs_read)}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
