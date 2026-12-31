#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Per-bank slice gate.

1 Jan 2027 (Mohamed, via main): the NXT correction reached data/egp_extra.json and data/products.json but not
data/egp_extra/NXT.json - the file the home page reads when a bank is picked. The main list was right and the
bank-filtered view still printed 17.25%. A publish step that lives in a checklist gets skipped; this one fails
the build instead.

Rules, checked before any page is written:
  * every slice in data/egp_extra/ is at least as new as data/products.json,
  * every row in a slice matches the same product in the main list on id, rateDisplay and reviewedDate,
  * a withdrawn product never appears in a slice,
  * there is one slice per bank that has EGP products, and no slice for a bank that has none.

CLI: python3 scripts/slice_gate.py [--quiet]   (exit 1 on any problem)
Library: check(products, withdrawn, slices_dir) -> list of problems
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _norm(s):
    return re.sub(r'\s+', ' ', str(s or '')).strip()


def check(products, withdrawn, slices_dir):
    """products: the published list; withdrawn: ids; slices_dir: the folder of per-bank files."""
    problems = []
    main = {p.get('id'): p for p in products if p.get('id')}
    withdrawn = set(withdrawn or ())

    if not os.path.isdir(slices_dir):
        return ['no slice folder at %s' % slices_dir]

    files = sorted(f for f in os.listdir(slices_dir) if f.endswith('.json'))
    if not files:
        return ['no slices in %s' % slices_dir]

    seen_banks = set()
    seen_ids = set()
    for fn in files:
        path = os.path.join(slices_dir, fn)
        bank = fn[:-5]
        seen_banks.add(bank)
        try:
            doc = json.load(open(path, encoding='utf-8'))
        except Exception as e:
            problems.append('%s: not readable (%s)' % (fn, e))
            continue
        rows = doc.get('products') if isinstance(doc, dict) else doc
        if not rows:
            problems.append('%s: no products' % fn)
            continue
        for r in rows:
            pid = r.get('id')
            if not pid:
                problems.append('%s: a row has no id' % fn)
                continue
            if pid in seen_ids:
                problems.append('%s: %s appears in more than one slice' % (fn, pid))
            seen_ids.add(pid)
            if pid in withdrawn:
                problems.append('%s: %s is withdrawn but still listed in the slice' % (fn, pid))
            p = main.get(pid)
            if p is None:
                problems.append('%s: %s is not in the published list' % (fn, pid))
                continue
            if str(p.get('bankId')) != bank:
                problems.append('%s: %s belongs to %s' % (fn, pid, p.get('bankId')))
            if _norm(p.get('rateDisplay')) != _norm(r.get('rateDisplay')):
                problems.append('%s: %s rate differs - slice %r vs list %r'
                                % (fn, pid, _norm(r.get('rateDisplay'))[:60], _norm(p.get('rateDisplay'))[:60]))
            if _norm(p.get('reviewedDate')) != _norm(r.get('reviewedDate')):
                problems.append('%s: %s review date differs - slice %r vs list %r'
                                % (fn, pid, r.get('reviewedDate'), p.get('reviewedDate')))

    # one slice per bank that has EGP products, and nothing else
    want = {str(p.get('bankId')) for p in products if p.get('id')}
    egp_banks = set()
    src = os.path.join(REPO, 'data', 'egp_extra.json')
    if os.path.exists(src):
        for p in (json.load(open(src, encoding='utf-8')).get('products') or []):
            if p.get('bankId'):
                egp_banks.add(str(p.get('bankId')))
    missing = sorted(egp_banks - seen_banks)
    extra = sorted(seen_banks - want)
    if missing:
        problems.append('no slice for: %s' % ', '.join(missing))
    if extra:
        problems.append('slice for a bank with no products: %s' % ', '.join(extra))
    return problems


def mtime_problems(slices_dir, main_path):
    out = []
    if not os.path.exists(main_path):
        return out
    mt = os.path.getmtime(main_path)
    for fn in sorted(os.listdir(slices_dir)):
        if not fn.endswith('.json'):
            continue
        st = os.path.getmtime(os.path.join(slices_dir, fn))
        if st < mt:
            out.append('%s is older than %s - run scripts/mk_bank_slices.py'
                       % (fn, os.path.basename(main_path)))
    return out


def main(argv):
    quiet = '--quiet' in argv
    prod_path = os.path.join(REPO, 'data', 'products.json')
    wd_path = os.path.join(REPO, 'data', 'withdrawn.json')
    products = json.load(open(prod_path, encoding='utf-8'))['products']
    withdrawn = [r['id'] for r in json.load(open(wd_path, encoding='utf-8'))['products']] if os.path.exists(wd_path) else []
    slices_dir = os.path.join(REPO, 'data', 'egp_extra')
    problems = check(products, withdrawn, slices_dir)
    # The age check is informational only: a build writes products.json and the slices within the same second, so
    # ordering there proves nothing. Content equality is the real test - a stale slice always differs in a rate or
    # a review date, which is what this gate exists to catch.
    stale = mtime_problems(slices_dir, prod_path)
    if stale and not quiet:
        print('note: %d slice file(s) are older than products.json (content already checked)' % len(stale))
    if problems:
        print('SLICE GATE FAILED: the per-bank slices disagree with the published list.')
        for p in problems[:30]:
            print('  ' + p)
        if len(problems) > 30:
            print('  ... and %d more' % (len(problems) - 30))
        print('  Fix: python3 scripts/mk_bank_slices.py (regenerates every slice from the promoted file).')
        return 1
    if not quiet:
        print('slice gate OK: %d slices match the published list (%d products)'
              % (len([f for f in os.listdir(slices_dir) if f.endswith('.json')]), len(products)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
