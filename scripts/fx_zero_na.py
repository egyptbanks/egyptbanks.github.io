#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""31 Dec 2026 (main): a printed 0 in an FX cell is not a price.

NBE prints 0 in the banknote column for currencies it does not quote in cash, and in the transfer column for
the Gulf dinars; BM does the same for a few. Stored as 0 the page shows «0.00» next to the krone, which reads
as a real rate. The rule is one rule for every bank: a printed 0 becomes «غير متاح في المصدر», the same text
used when the page prints nothing at all.

Run: python scripts/fx_zero_na.py   (rewrites data/knowledge_base.json in place, prints how many cells changed)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
KB = os.path.join(REPO, 'data', 'knowledge_base.json')
NA = 'غير متاح في المصدر'


HITS = []


def zero_to_na(kb):
    """Mutate an in-memory knowledge_base dict; return how many cells changed. The build calls this on the
    dict it is about to write, so a fetch that returns 0 can never reach the file."""
    n = 0
    del HITS[:]
    for bank, v in (kb.get('fxRates') or {}).items():
        for c in v.get('currencies', []):
            for side in ('cash', 'transfer'):
                d = c.get(side)
                if not isinstance(d, dict):
                    continue
                for k in ('buy', 'sell'):
                    val = d.get(k)
                    try:
                        if val is not None and float(str(val).replace(',', '')) == 0:
                            d[k] = NA
                            n += 1
                            HITS.append(f"{bank} {c.get('code')} {side}.{k}")
                    except (TypeError, ValueError):
                        pass
    return n


def apply(path=KB, verbose=True):
    with open(path, encoding='utf-8') as fh:
        kb = json.load(fh)
    n = zero_to_na(kb)
    if n:
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump(kb, fh, ensure_ascii=False, indent=1)
    if verbose:
        print(f"fx_zero_na: {n} zero cell(s) -> «{NA}»" + ("" if not n else " | " + ", ".join(HITS[:12])))
    return n


if __name__ == '__main__':
    apply()
    sys.exit(0)
