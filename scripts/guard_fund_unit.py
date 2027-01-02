#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2 Jan 2027: a fund unit price must carry its currency on both trees.

The live English funds page showed «205.3100 (1 January 2027)» - a price with no currency at all.
The Arabic cell is «205.3100 جم (2 يناير 2027)»; the English translation turned the month and dropped
the unit. The English gate cannot catch this: it fails on Arabic reaching an English page, and a
missing unit is not Arabic.

Two hard checks:
  1. Built pages: every unit-price cell on funds/ and en/funds/ carries a currency token - the Arabic
     unit on the Arabic page, a Latin code (EGP / USD / EUR) on the English one - or the explicit
     not-available wording. Arabic on the English page is the exact shape of the 2 Jan error.
  2. Data: a fund row whose unit price prints a number carries a currency word in the same string.

Usage:
  python3 scripts/guard_fund_unit.py            # repo trees
  python3 scripts/guard_fund_unit.py --file F   # one built page (regression test)
Exit 0 = clean, 1 = a price would ship with no currency.
"""
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = ("funds/index.html", "en/funds/index.html", "preview/funds/index.html", "preview/en/funds/index.html")
# only the documented-funds table: the second table is the association's own sheet and prints its unit
# price as a bare number under a header that carries the date, by design (unchanged, not this guard's scope)
TABLE = re.compile(r'<table[^>]*data-cf-kind="funds"[^>]*>.*?</table>', re.S)
CELL = re.compile(r'<td data-l="(?:Unit price|سعر الوثيقة)">(.*?)</td>', re.S)
CUR_EN = re.compile(r'\b(?:EGP|USD|EUR)\b')
CUR_AR = re.compile(r'جم|دولار|يورو|جنيه|EGP|USD|EUR')
NA = ("غير متاح", "Not available")
DATA = ("knowledge_base.json", "egp_extra.json", "usd.json")
NUM = re.compile(r'\d')


def table_cells(path):
    try:
        html = open(path, encoding="utf-8").read()
    except OSError:
        return None
    t = TABLE.search(html)
    return CELL.findall(t.group(0)) if t else []


def check_page(path):
    cells = table_cells(path)
    if cells is None:
        return []
    # the page says which language it is in; the path alone would misread a saved copy
    try:
        head = open(path, encoding="utf-8").read(4000)
    except OSError:
        head = ""
    is_en = 'lang="en"' in head or '/en/' in path.replace(os.sep, '/')
    cur = CUR_EN if is_en else CUR_AR
    bad = []
    for cell in cells:
        text = re.sub(r"<[^>]+>", " ", cell)
        if not NUM.search(text):
            continue
        if cur.search(text) or any(n in text for n in NA):
            continue
        bad.append(re.sub(r"\s+", " ", text).strip()[:80])
    return bad


def check_data():
    bad = []
    for name in DATA:
        p = os.path.join(REPO, "data", name)
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        for f in d.get("funds") or []:
            v = str(f.get("navPrice") or "")
            if NUM.search(v) and not CUR_AR.search(v) and not any(n in v for n in NA):
                bad.append("%s %s: %s" % (name, f.get("id"), v[:60]))
    return bad


def report(pages=None):
    bad = []
    for p in (pages or [os.path.join(REPO, x) for x in PAGES]):
        for t in check_page(p):
            bad.append("%s :: %s" % (os.path.relpath(p, REPO), t))
    if pages is None:
        bad += ["data :: %s" % t for t in check_data()]
    if bad:
        print("FUND UNIT GUARD FAIL: %d unit-price cell(s) with no currency:" % len(bad))
        for t in bad[:10]:
            print("   " + t)
        print("   fix: the price string carries its unit in data/ (جم / دولار), and scripts/en_labels.py "
              "rebuilds the whole string in English (N EGP (date)) instead of translating the month alone")
        return 1
    counts = {}
    for x in PAGES:
        p = os.path.join(REPO, x)
        if os.path.exists(p):
            counts[x] = len(table_cells(p) or [])
    # AR and EN must agree, and the table must exist - an empty or missing table is not a pass
    ar = counts.get("funds/index.html")
    en = counts.get("en/funds/index.html")
    if not ar or not en:
        print("FUND UNIT GUARD FAIL: the documented-funds table is missing (ar=%s, en=%s)" % (ar, en))
        return 1
    if ar != en:
        print("FUND UNIT GUARD FAIL: Arabic shows %d unit prices, English shows %d" % (ar, en))
        return 1
    print("FUND UNIT GUARD OK: %d unit-price cells carry a currency on both trees" % ar)
    return 0


def assert_ok():
    if report() != 0:
        raise SystemExit("stopped by the fund unit guard: a unit price would ship with no currency")


if __name__ == "__main__":
    if "--file" in sys.argv:
        sys.exit(report([sys.argv[sys.argv.index("--file") + 1]]))
    sys.exit(report())
