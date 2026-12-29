"""English gate: stops a build or a publish when the English layer would show Arabic.

Hard check (fails the run): no Arabic character in any built English page.
  preview tree: preview/en/**/index.html      live tree: en/**/index.html
Soft check (printed as a warning, does not fail): Arabic strings in the preview data that have
no exact or digit-masked key in preview/en.json. The page layer also translates by splitting
sentences and by glossary, so a hit here is a prompt to look, not proof of a break.

Why this exists (7 Dec 2026): the «الربع سنوي» → «ربع سنوي» wording change created new Arabic
strings in the data, the matching English keys were never added, and 14 English pages plus 4
calculator cards went out showing Arabic. Any change to Arabic data text must go through
scripts/mk_en.py, and this gate makes that impossible to forget.

Usage:
  python3 scripts/en_gate.py            # preview tree
  python3 scripts/en_gate.py --prod     # live tree
Exit 0 = clean, 1 = Arabic would show (offending strings printed).
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR = re.compile(r'[\u0600-\u06FF]')
MASK = lambda t: re.sub(r'\d+(?:[.,]\d+)*', '#', t)


# 29 Dec 2026 (Mohamed, via main): the gate now separates our own wording from the bank's.
# A run of the bank's own wording sits inside <span class="srcq" lang="ar" dir="rtl"> and a product or
# bank name the source publishes only in Arabic sits inside <span class="arname" ...>. Both are allowed and
# counted; every other Arabic character in an English page is a failure, because it means a label of ours
# was never translated.
ALLOWED = re.compile(r'<span class="(?:srcq|arname)"[^>]*>.*?</span>', re.S)


def check_pages(prod):
    base = os.path.join(ROOT, "en" if prod else "preview/en")
    bad = []
    for f in glob.glob(base + "/**/index.html", recursive=True):
        t = ALLOWED.sub("", open(f, encoding="utf-8").read())
        hits = set()
        for m in re.finditer(r'>([^<>]*)<', t):
            if AR.search(m.group(1)):
                hits.add(m.group(1).strip())
        for m in re.finditer(r'(?:content|title|alt|aria-label|placeholder)="([^"]*)"', t):
            if AR.search(m.group(1)):
                hits.add(m.group(1).strip())
        if hits:
            bad.append((os.path.relpath(f, ROOT), sorted(hits)[:2]))
    return bad


def count_allowed(prod=False):
    """How much Arabic is allowed by rule: the bank's quoted wording and Arabic-only names."""
    base = os.path.join(ROOT, "en" if prod else "preview/en")
    q = n = 0
    for f in glob.glob(base + "/**/index.html", recursive=True):
        t = open(f, encoding="utf-8").read()
        for m in ALLOWED.finditer(t):
            if 'class="srcq"' in m.group(0):
                q += 1
            else:
                n += 1
    return q, n


def soft_data_gaps(limit=8):
    try:
        en = json.load(open(os.path.join(ROOT, "preview/en.json"), encoding="utf-8"))
    except Exception:
        return []
    gaps = []
    for f in glob.glob(os.path.join(ROOT, "preview/*.json")) + glob.glob(os.path.join(ROOT, "preview/data/*.json")):
        if os.path.basename(f) in ("en.json", "news_en.json"):
            continue
        try:
            obj = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        stack = [obj]
        while stack:
            v = stack.pop()
            if isinstance(v, dict):
                stack += list(v.values())
            elif isinstance(v, list):
                stack += v
            elif isinstance(v, str) and AR.search(v) and len(v.strip()) > 3:
                s = v.strip()
                if s in en or MASK(s) in en:
                    continue
                gaps.append((os.path.basename(f), s))
    return gaps[:limit]


def report(prod=False):
    pages = check_pages(prod)
    if pages:
        print("EN GATE FAIL: %d English pages still show Arabic:" % len(pages))
        for f, s in pages[:10]:
            print("   %s :: %s" % (f, s[0][:110] if s else ""))
        print("   fix: our own wording goes in scripts/en_labels.py (LABELS/TEMPLATES); the bank's own wording is marked with tr_quote()/quote_english(); rebuild the pages")
        return 1
    total = len(glob.glob(os.path.join(ROOT, "en" if prod else "preview/en", "**/index.html"), recursive=True))
    q, n = count_allowed(prod)
    print("EN GATE OK: %d English pages clean (%s tree) - %d quoted bank wording spans, %d Arabic-only names allowed"
          % (total, "live" if prod else "preview", q, n))
    gaps = soft_data_gaps()
    if gaps:
        print("   note: %d data strings have no exact key (sentence-split/glossary may still cover them), e.g. %s" % (len(gaps), gaps[0][1][:80]))
    return 0


def assert_ok(prod=False):
    if report(prod) != 0:
        raise SystemExit("stopped by the English gate: English pages would show Arabic")


if __name__ == "__main__":
    sys.exit(report("--prod" in sys.argv))
