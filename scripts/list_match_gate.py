#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""30 Dec 2026 (Mohamed, via main): a category page row must print what its product data says.

The 29 December commits changed the data and the product pages but never rebuilt /certificates/,
/accounts/ or /deposits/, so the list printed 20.00% for a certificate whose card had no figure,
and «غير متاح في المصدر» for two NBE FX certificates the data had moved to 0.50%. Nothing checked
the list against the data, so the two could drift apart silently.

This gate reads every row of every category page - Arabic and English - and checks it two ways:

  1. the row on disk matches the row a fresh build makes from the current data (staleness), and
  2. the rate cell prints no percentage the data does not carry, and prints one when the data
     carries a headline rate or a tier rate (data agreement).

Any difference stops the publish and names the product and the page.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

_ROW = re.compile(r'<tr data-cf-deal="[^"]*"[^>]*>(.*?)</tr>', re.S)
_HREF = re.compile(r'<td class="nm"><a href="([^"]+)"')
_RATE = re.compile(r'<td data-l="(?:العائد|Rate)">(.*?)</td>', re.S)
_TAG = re.compile(r'<[^>]+>')


def _text(cell_html):
    import html as _html
    return re.sub(r'\s+', ' ', _html.unescape(_TAG.sub(' ', cell_html))).strip()


def _pcts(text):
    """The percentages a string prints, as floats."""
    out = set()
    for m in re.finditer(r'(\d+(?:\.\d+)?)\s*%', text):
        try:
            out.add(round(float(m.group(1)), 4))
        except ValueError:
            pass
    return out


def _rows(page_html):
    """{product path: (rate cell html, rate cell text)} for every list row."""
    out = {}
    for row in _ROW.findall(page_html):
        h = _HREF.search(row)
        r = _RATE.search(row)
        if not h or not r:
            continue
        out[h.group(1)] = (r.group(1), _text(r.group(1)))
    return out


def _data_numbers(p):
    """Every percentage the product's own data carries, plus the ones it carries as a headline."""
    txt = " ".join(str(p.get(k) or "") for k in ("rateDisplay", "rateDisplayEn", "headlineRate"))
    for t in (p.get("tiers") or []):
        txt += " " + str(t.get("rate") or "")
    return _pcts(txt)


def _has_numeric_rate(p):
    for k in ("headlineRate",):
        if _pcts(str(p.get(k) or "")):
            return True
    for t in (p.get("tiers") or []):
        if _pcts(str(t.get("rate") or "")):
            return True
    return False


def check(verbose=False):
    if "--prod" not in sys.argv:
        sys.argv.append("--prod")
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    os.chdir(REPO)
    import mk_pages as mp

    problems = []
    checked = 0
    by_id = {p["id"]: p for p in mp.products}
    for cat in mp.LAND:
        for lang in ("ar", "en"):
            page = ("en/" if lang == "en" else "") + f"{cat}/index.html"
            if not os.path.exists(page):
                problems.append(f"{page}: missing")
                continue
            on_disk = open(page, encoding="utf-8").read()
            fresh = mp.cat_page(cat, lang)
            d_rows, f_rows = _rows(on_disk), _rows(fresh)
            for path, (_, disk_txt) in d_rows.items():
                pid = path.rstrip("/").split("/")[-1]
                p = by_id.get(pid)
                checked += 1
                if p is None:
                    problems.append(f"{page}: row {pid} has no product in the data")
                    continue
                # 1. staleness: the built row must equal the row this data would build now
                if path in f_rows and f_rows[path][1] != disk_txt:
                    a, b = disk_txt, f_rows[path][1]
                    i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
                    lo = max(0, i - 25)
                    problems.append(f"{page}: {pid} prints «…{a[lo:i + 45]}…» but the data builds «…{b[lo:i + 45]}…»")
                    continue
                # 2. data agreement
                cell = _pcts(disk_txt)
                data = _data_numbers(p)
                extra = cell - data
                if extra:
                    problems.append(f"{page}: {pid} prints {sorted(extra)}% that the data does not carry")
                # A split card prints one option: a "سعر إيداع المركزي" option carries no margin at all,
                # so the reverse direction (data has a rate, cell prints none) only holds for a card that
                # was not split. The staleness comparison above already covers a stale cell either way.
                if len(mp.CARD_SPLIT(p, lang)) == 1 and _has_numeric_rate(p) and not cell:
                    problems.append(f"{page}: {pid} carries a rate in the data but the row prints none")
            if len(d_rows) != len(f_rows):
                problems.append(f"{page}: {len(d_rows)} rows on disk, {len(f_rows)} built from the data")
            if verbose:
                print(f"  {page}: {len(d_rows)} rows")
    return problems, checked


def assert_ok(prod=True):
    problems, checked = check()
    if problems:
        print(f"list_match_gate: {len(problems)} problem(s) in {checked} rows")
        for p in problems[:25]:
            print("  -", p)
        raise SystemExit("publish stopped by list_match_gate")
    print(f"list match OK: {checked} category rows match their data")


if __name__ == "__main__":
    problems, checked = check(verbose=True)
    if problems:
        print(f"list_match_gate: {len(problems)} problem(s) in {checked} rows")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print(f"list match OK: {checked} category rows match their data")
