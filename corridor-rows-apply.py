#!/usr/bin/env python3
"""Applies the 29 Dec 2026 corridor-row change to the site data, idempotently.

Run from the repo root:  python3 corridor-rows-apply.py [--check]
Then:                    python3 scripts/corridor_rates.py   (fills the numbers back in)

Running the applier twice is harmless: it restores the templates and corridor_rates fills them again to the
same figures, so the final tree is identical.

What it does (nothing else):
  1. gives 7 rows a `formula` block + a display template, so their figure is generated from
     knowledge_base.json -> cbeRates (deposit) at build time instead of being typed by hand;
  2. removes the stale duplicate `qnb-3y-variable` from knowledge_base.json (the row that is read lives in
     egp_extra.json; the knowledge_base copy still said 21.00% from 14 Dec);
  3. keeps every file's own JSON serialisation (the compact one-line files stay one line).

`--check` writes nothing and prints what would change.
"""
import glob
import json
import sys

SPEC = {
    # id: formula + display template. {0},{1}... are the variants, {dep} is the corridor rate itself.
    'bm-triple-corridor-variable': dict(
        formula={"basis": "deposit", "variants": [{"spread": 0.50}, {"spread": 0.25}], "headline": 0},
        rateDisplay="شهري {0} سنوياً — يومي {1} سنوياً"),
    'bm-youmati-certificate': dict(
        formula={"basis": "deposit", "variants": [{"spread": 0.0}], "headline": 0},
        rateDisplay="{0} سنوياً حالياً (يُصرف يومياً)"),
    'bdc-primo-variable': dict(
        formula={"basis": "deposit", "variants": [{"spread": 0.50}]},
        rateDisplay="{0} (سعر الكوريدور {dep} + 0.50%)"),
    'arab-cd-3y-floating': dict(
        formula={"basis": "deposit", "variants": [{"spread": 0.25}]},
        rateDisplay="{0} (وفقًا لسعر الإيداع المعلن في إطار الكوريدور)"),
    'arab-cd-5y-floating': dict(
        formula={"basis": "deposit", "variants": [{"spread": 0.25}]},
        rateDisplay="{0} (وفقًا لسعر الإيداع المعلن في إطار الكوريدور)"),
    'ub-pdf-investment-inclusion': dict(
        formula={"basis": "deposit", "variants": [{"spread": -5.0}]},
        rateDisplay="\u206614.00%\u2069 كما ينشر البنك — و\u2066{0}\u2069 على كوريدور \u2066{dep}\u2069 الحالي",
        rateDisplayEn="14.00% as the bank publishes it — and {0} on the current {dep} corridor"),
    'qnb-3y-variable': dict(
        formula={"basis": "deposit", "variants": [{"spread": 0.0}]},
        rateDisplay="سعر الكوريدور للإيداع المعلن من البنك المركزي (حالياً {0} سنوياً) — صرف شهري أو ربع سنوي",
        rateDisplayEn="CBE overnight deposit corridor rate (currently {0} per year) — monthly or quarterly payout"),
}
DROP_FROM_KB = ('qnb-3y-variable',)
FILES = (['data/knowledge_base.json', 'data/egp_extra.json'] + sorted(glob.glob('data/egp_extra/*.json'))
         + ['preview/knowledge_base.json', 'preview/egp_extra.json'] + sorted(glob.glob('preview/egp_extra/*.json')))


def save(path, data, compact):
    with open(path, 'w', encoding='utf-8') as fh:
        if compact:
            json.dump(data, fh, ensure_ascii=False, separators=(',', ':'))
        else:
            json.dump(data, fh, ensure_ascii=False, indent=1)


def main(check=False):
    touched = 0
    for f in FILES:
        raw = open(f, encoding='utf-8').read()
        compact = raw.count('\n') <= 1
        d = json.loads(raw)
        prods = d.get('products') or []
        n = 0
        if f == 'data/knowledge_base.json':
            keep = [p for p in prods if p.get('id') not in DROP_FROM_KB]
            if len(keep) != len(prods):
                n += len(prods) - len(keep)
                d['products'] = prods = keep
                print(f"  {f}: dropped duplicate {DROP_FROM_KB}")
        for p in prods:
            s = SPEC.get(p.get('id'))
            if not s:
                continue
            if p.get('formula') != s['formula'] or p.get('rateDisplay') != s['rateDisplay']:
                n += 1
                p['formula'] = s['formula']
                p['rateDisplay'] = s['rateDisplay']
                if 'rateDisplayEn' in s:
                    p['rateDisplayEn'] = s['rateDisplayEn']
                print(f"  {f}: {p['id']}")
        if n:
            touched += 1
            if not check:
                save(f, d, compact)
    print(("would touch %d file(s)" % touched) if check else ("touched %d file(s)" % touched))
    return 0


if __name__ == '__main__':
    sys.exit(main(check='--check' in sys.argv))
