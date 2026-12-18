"""Digit gate: stops a build or a publish when a page would show Arabic-Indic digits.

18 Dec 2026 (Mohamed, via main): the CBE card mixed two numeral systems - the decision sentence
printed Latin digits while the next-meeting sentence printed ٢٨ / ٢٠٢٧. Every number on the site
is Latin (0-9) from now on, in the Arabic and the English pages alike. This gate makes it
impossible to ship a page that regresses.

Hard check (fails the run): no U+0660-U+0669 and no U+06F0-U+06F9 in the text of any built page.
Scripts, styles and HTML comments are stripped first, so a code comment that names the digit
range does not trip it.

Usage:
  python3 scripts/digit_gate.py            # preview tree
  python3 scripts/digit_gate.py --prod     # live tree
Exit 0 = clean, 1 = a page would show Arabic-Indic digits (offending strings printed).
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIGITS = re.compile('[\u0660-\u0669\u06F0-\u06F9]')
TRANS = str.maketrans('\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669\u06F0\u06F1\u06F2\u06F3\u06F4\u06F5\u06F6\u06F7\u06F8\u06F9',
                      '01234567890123456789')


def latin(text):
    """The same text with every Arabic-Indic digit written as a Latin one."""
    return text.translate(TRANS)


def visible_text(html):
    t = re.sub(r'<script\b.*?</script>', ' ', html, flags=re.S | re.I)
    t = re.sub(r'<style\b.*?</style>', ' ', t, flags=re.S | re.I)
    t = re.sub(r'<!--.*?-->', ' ', t, flags=re.S)
    return t


def pages(prod):
    if prod:
        return sorted(glob.glob(os.path.join(ROOT, '*.html')) +
                      glob.glob(os.path.join(ROOT, 'en', '**', 'index.html'), recursive=True))
    return sorted(glob.glob(os.path.join(ROOT, 'preview', '*.html')) +
                  glob.glob(os.path.join(ROOT, 'preview', 'en', '**', 'index.html'), recursive=True))


def check_pages(prod):
    bad = []
    for f in pages(prod):
        html = open(f, encoding='utf-8', errors='ignore').read()
        t = visible_text(html)
        hits = []
        for m in DIGITS.finditer(t):
            a = max(0, m.start() - 60)
            b = min(len(t), m.end() + 60)
            hits.append(' '.join(t[a:b].split()))
        if hits:
            bad.append((os.path.relpath(f, ROOT), hits))
    return bad


def report(prod=False):
    bad = check_pages(prod)
    total = len(pages(prod))
    if bad:
        print('DIGIT GATE FAIL: %d of %d pages show Arabic-Indic digits:' % (len(bad), total))
        for f, hits in bad[:12]:
            print('   %s :: %s' % (f, hits[0][:120]))
            print('      would read: %s' % latin(hits[0])[:120])
        print('   fix: write the number with Latin digits (0-9) in scripts/base_index.html, '
              'scripts/mk_pages.py or the data file, then rebuild')
        return 1
    print('DIGIT GATE OK: %d pages carry Latin digits only (%s tree)' % (total, 'live' if prod else 'preview'))
    return 0


def assert_ok(prod=False):
    if report(prod) != 0:
        raise SystemExit('stopped by the digit gate: a page would show Arabic-Indic digits')


if __name__ == '__main__':
    sys.exit(report('--prod' in sys.argv))
