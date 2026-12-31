"""Corridor-linked rows: the printed figure is generated from ONE stored corridor rate at build time.

Why this exists (29 Dec 2026, Mohamed via main): nine rows carried a hand-typed number that was derived from
the CBE corridor. When the CBE moves the corridor, a hand-typed number stays behind silently. Here the row
keeps its wording (a template) and only the digits come from the corridor.

The one source of the rate is knowledge_base.json -> cbeRates (deposit / lending / mainOperation), the same
value the CBE card and the calculator read. A row opts in by carrying:

  "formula": {
     "basis": "deposit",                 # deposit | lending | mainOperation  (default deposit)
     "variants": [{"spread": 0.50}, {"spread": 0.25}],
     "headline": 0                       # which variant ranks the row
  }

and a rateDisplay / rateDisplayEn template that uses {0}, {1}, ... for each variant and {dep} for the base
rate. Templates keep the bank's own wording untouched; only the numbers are generated. A figure the bank
prints itself as a fixed number (UB: «14%» while the corridor was 19%) stays literal in the template, exactly
as the 21 Dec 2026 decision requires.

Run: python scripts/corridor_rates.py [--check]
"""
import glob
import json
import os
import re
import sys

KB = 'data/knowledge_base.json'
FILES = ('data/knowledge_base.json', 'data/egp_extra.json', 'data/usd.json',
         'preview/knowledge_base.json', 'preview/egp_extra.json', 'preview/usd.json')
SLICES = ('data/egp_extra/*.json', 'preview/egp_extra/*.json')


def _bases(kb):
    cbe = kb.get('cbeRates') or {}
    note = kb.get('cbeNote') or {}
    def num(v, default=None):
        if v is None:
            return default
        return float(str(v).replace('%', '').strip())
    dep = num(cbe.get('deposit'), num(note.get('depositRate')))
    return {
        'deposit': dep,
        'lending': num(cbe.get('lending'), num(note.get('lendingRate'))),
        'mainOperation': num(cbe.get('mainOperation'), num(note.get('mainOperationRate'))),
    }, cbe


def _save(path, data):
    """Keep the file's own serialisation: the compact single-line JSON (egp_extra, slices, products) must stay
    compact, or every corridor change rewrites the whole file and hides the real diff."""
    raw = open(path, encoding='utf-8').read()
    compact = raw.count('\n') <= 1
    with open(path, 'w', encoding='utf-8') as fh:
        if compact:
            json.dump(data, fh, ensure_ascii=False, separators=(',', ':'))
        else:
            json.dump(data, fh, ensure_ascii=False, indent=1)


def _fill(p, bases, cbe):
    fo = p.get('formula') or {}
    variants = fo.get('variants') or []
    if not variants:
        return None
    basis = fo.get('basis') or 'deposit'
    base = bases.get(basis)
    if base is None:
        raise SystemExit(f"corridor_rates: {p.get('id')} wants basis {basis!r} but no such rate is stored")
    vals = [round(base + float(v.get('spread') or 0), 2) for v in variants]

    def fmt(text):
        if not text:
            return text
        out = text
        for i, v in enumerate(vals):
            out = out.replace('{%d}' % i, f"{v:.2f}%")
        return out.replace('{dep}', f"{base:.2f}%")

    # 31 Dec 2026: the template is kept on the row, so a corridor move regenerates the digits instead of
    # leaving a stale number in the display while headlineRate moves on. Without this the second run finds
    # no placeholder and the two disagree - the exact bug this file exists to prevent.
    tpl = fo.get('displayAr') or p.get('rateDisplay')
    tplEn = fo.get('displayEn') or p.get('rateDisplayEn')
    if tpl and ('{' in str(tpl)):
        fo['displayAr'] = tpl
    if tplEn and ('{' in str(tplEn)):
        fo['displayEn'] = tplEn
    old = (p.get('rateDisplay'), p.get('rateDisplayEn'), p.get('headlineRate'))
    p['rateDisplay'] = fmt(tpl)
    if p.get('rateDisplayEn'):
        p['rateDisplayEn'] = fmt(tplEn)
    hi = fo.get('headline')
    # 29 Dec 2026: an earlier formula shape named the ranking variant by key ("headline": "base",
    # variants[].key) instead of by index. Resolve either shape; an unknown key falls back to the first.
    if isinstance(hi, str):
        keys = [str(v.get('key') or '') for v in variants]
        hi = keys.index(hi) if hi in keys else 0
    p['headlineRate'] = vals[int(hi)] if hi is not None else vals[0]
    p['computedFrom'] = {'rate': base, 'basis': basis,
                         'asOf': cbe.get('asOf'), 'sourceUrl': cbe.get('sourceUrl')}
    # a row whose tier table prints the same variants keeps them in step with the display
    tiers = p.get('tiers') or []
    if len(tiers) == len(vals):
        for t, v in zip(tiers, vals):
            r = t.get('rate') or ''
            t['rate'] = (f"{v:.2f}% سنوياً" if 'سنوياً' in r else f"{v:.2f}%")
    return old


def apply(verbose=True, check=False):
    kb = json.load(open(KB, encoding='utf-8'))
    bases, cbe = _bases(kb)
    if bases['deposit'] is None:
        raise SystemExit('corridor_rates: no CBE deposit rate stored - refusing to guess one')
    files = [f for f in FILES if os.path.exists(f)]
    for pat in SLICES:
        files += sorted(glob.glob(pat))
    seen, changed = set(), 0
    for f in files:
        d = json.load(open(f, encoding='utf-8'))
        prods = d.get('products') or []
        hit = 0
        for p in prods:
            if not p.get('formula'):
                continue
            old = _fill(p, bases, cbe)
            if old is None:
                continue
            hit += 1
            seen.add(p['id'])
            if old != (p.get('rateDisplay'), p.get('rateDisplayEn'), p.get('headlineRate')):
                changed += 1
            if verbose and not check:
                print(f"  {p['id']:<32} {p.get('rateDisplay')}")
        if hit and not check:
            _save(f, d)
    if check:
        print(f"corridor_rates: {len(seen)} rows generated from deposit {bases['deposit']:.2f}% | "
              f"asOf {cbe.get('asOf')}")
        return 0
    print(f"corridor_rates: {len(seen)} rows, {changed} changed | deposit {bases['deposit']:.2f}% | "
          f"lending {bases['lending']} | main {bases['mainOperation']} | asOf {cbe.get('asOf')}")
    return 0


if __name__ == '__main__':
    sys.exit(apply(check='--check' in sys.argv))
