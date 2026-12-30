#!/usr/bin/env python3
"""31 Dec 2026 (Mohamed, via main): no card may carry a currency the site does not know.

Every row's `currency` (and every entry of `currencies`) must be one of the ISO codes the site actually
publishes. A made-up or misspelled currency would sit in the calculator's filter and produce a wrong
figure, so the build stops here instead.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# the codes the site publishes today, plus the ones a bank could publish next
KNOWN = {"EGP", "USD", "EUR", "GBP", "SAR", "AED", "QAR", "KWD", "AUD", "CAD", "CHF", "JPY", "JOD", "OMR", "BHD"}


def rows():
    with open(os.path.join(ROOT, "data/products.json"), encoding="utf-8") as f:
        return json.load(f).get("products") or []


def check(verbose=True):
    bad = []
    seen = set()
    for p in rows():
        cur = str(p.get("currency") or "").upper()
        seen.add(cur)
        if cur not in KNOWN:
            bad.append((p.get("id"), p.get("bankId"), cur))
        for c in (p.get("currencies") or []):
            c = str(c).upper()
            if c not in KNOWN:
                bad.append((p.get("id"), p.get("bankId"), c))
    if verbose:
        if bad:
            print(f"currency guard FAILED: {len(bad)} card(s) carry a currency the site does not know")
            for i, b, c in bad[:10]:
                print("  ", i, b, repr(c))
        else:
            print(f"currency guard OK: {len(rows())} cards, every currency is one of {len(seen)} known codes ({', '.join(sorted(seen))})")
    return not bad


def assert_ok(verbose=True):
    if not check(verbose):
        raise SystemExit(1)


if __name__ == "__main__":
    sys.exit(0 if check(True) else 1)
