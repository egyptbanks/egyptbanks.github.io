# -*- coding: utf-8 -*-
"""18 Dec 2026 (Mohamed, via main): the static English pages were clean while the English homepage
still showed Arabic on a card. The reason: the customer-segment bullet is built at runtime from the
product data, so a value the data gained after the last translation pass («أفراد فقط», «شركات», …) had
no English key and rendered as Arabic inside an otherwise English card. Every new enumerated value
repeats that, so this gate refuses to publish English while any value of a field an English page
renders as a label has no key. It names the field and the missing values, and where to add them.

The fields below are the ones the pages print verbatim from the data (a label, not a sentence). Free
text (names, rate lines, notes, source labels) is translated by mk_en.py's sentence machinery and is
already covered by en_gate, which renders and reads every static English page.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Fields whose values are printed as labels on an English page. Add a field here the moment a new
# enumerated data field starts rendering, so the next untranslated value stops the publish.
LABEL_FIELDS = ("segment", "customerTier", "currencyName")
# rateTypeLabel is deliberately NOT here: it is not printed verbatim, it goes through mk_en's sentence
# machinery (18 Dec: products carry unkeyed rateTypeLabel values and their English pages render clean,
# so an exact-key rule would block a publish over a string the page never shows in Arabic).

DATA_FILES = ("data/products.json", "data/knowledge_base.json", "data/egp_extra.json",
              "data/usd.json", "data/fx.json")

ARABIC = re.compile(r"[\u0600-\u06FF]")


def _products(path):
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
    except FileNotFoundError:
        return []
    if isinstance(doc, dict):
        return doc.get("products") or []
    return doc if isinstance(doc, list) else []


def collect():
    """field -> {value: product id that carries it}, over every data file the pages read."""
    seen = {}
    for rel in DATA_FILES:
        for p in _products(os.path.join(ROOT, rel)):
            for field in LABEL_FIELDS:
                v = p.get(field)
                if isinstance(v, str) and v.strip() and ARABIC.search(v):
                    seen.setdefault(field, {}).setdefault(v.strip(), p.get("id") or "?")
    return seen


def check():
    with open(os.path.join(ROOT, "preview/en.json"), encoding="utf-8") as f:
        en = json.load(f)
    problems = []
    checked = 0
    for field, values in sorted(collect().items()):
        for v, pid in sorted(values.items()):
            checked += 1
            if v not in en:
                problems.append({"field": field, "value": v, "product": pid})
    return {"checked": checked, "problems": problems, "ok": not problems}


def assert_ok(verbose=True):
    r = check()
    if r["ok"]:
        if verbose:
            print("EN FIELD GATE OK: %d rendered label values, every one has an English key" % r["checked"])
        return r
    by_field = {}
    for p in r["problems"]:
        by_field.setdefault(p["field"], []).append(p["value"])
    lines = ["EN FIELD GATE FAILED: a field an English page renders has no English key."]
    for field, values in sorted(by_field.items()):
        shown = "، ".join(values[:6]) + (" …" if len(values) > 6 else "")
        lines.append('  field "%s": %d value(s) with no key — %s' % (field, len(values), shown))
    lines.append("  add them to scripts/en_data_map.json, then run scripts/mk_en.py, then publish again.")
    msg = "\n".join(lines)
    if verbose:
        print(msg)
    raise SystemExit(msg)


if __name__ == "__main__":
    assert_ok(True)
