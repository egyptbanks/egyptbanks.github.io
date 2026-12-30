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


def _num(v):
    m = re.search(r'(\d+(?:\.\d+)?)', str(v if v is not None else ''))
    return round(float(m.group(1)), 4) if m else None


def check(verbose=False):
    kb = json.load(open(os.path.join(REPO, 'data/knowledge_base.json'), encoding='utf-8'))
    cbe = kb.get('cbeRates') or {}
    prods = json.load(open(os.path.join(REPO, 'data/products.json'), encoding='utf-8'))['products']
    missing, drift, bad_basis, marked = [], [], [], 0
    for p in prods:
        if 'كوريدور' not in json.dumps(p, ensure_ascii=False):
            continue
        car = p.get('corridorAtRead')
        if not car:
            missing.append(p['id'])
            continue
        marked += 1
        basis = car.get('basis')
        if basis not in cbe:
            bad_basis.append(f"{p['id']}: basis «{basis}» is not a cbeRates key")
            continue
        was, now = _num(car.get('rate')), _num(cbe.get(basis))
        if was is None or now is None or was != now:
            drift.append(f"{p['id']}: read against {basis} {car.get('rate')} (as of {car.get('asOf')}, "
                         f"row reviewed {car.get('reviewedDate')}) — the CBE rate is now {cbe.get(basis)}")
    return missing, drift, bad_basis, marked


def assert_ok(prod=True):
    missing, drift, bad_basis, marked = check()
    problems = (missing + drift + bad_basis)
    if problems:
        print(f"corridor_drift_gate: {len(problems)} row(s) need attention ({marked} marked rows checked)")
        for p in (missing[:10] + drift[:20] + bad_basis[:10]):
            print("  -", p)
        raise SystemExit("publish stopped by corridor_drift_gate")
    print(f"corridor drift OK: {marked} corridor-linked rows still match the CBE rates they were read against")


def main():
    missing, drift, bad_basis, marked = check()
    problems = missing + drift + bad_basis
    for p in problems:
        print("  -", p)
    print(f"corridor rows marked: {marked} | problems: {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
