# -*- coding: utf-8 -*-
"""Refuse a publish that carries a bordeaux (wine-red) colour anywhere in the built site.

21 Dec 2026 (Mohamed, via main): the identity moved to charcoal and gold, but the old bordeaux was still
live in a few places - the selected state of a new filter, the retry box text, and a pink "soft" overlay in
the stylesheet. This scans every built page and the stylesheet the way the English gate scans text, so the
colour cannot come back unnoticed.
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HEX = re.compile(r'#([0-9a-fA-F]{6})\b')
RGB = re.compile(r'rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})')

# bank brand colours are data (the bank's own logo colour), never our palette
ALLOW = {'8a1538', '6b132b'}


def _wine(r, g, b):
    return 90 <= r <= 175 and g < 70 and b < 70


def scan(path):
    out = []
    try:
        s = open(path, encoding='utf-8', errors='replace').read()
    except Exception:
        return out
    for m in HEX.finditer(s):
        h = m.group(1).lower()
        if h in ALLOW:
            continue
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        if _wine(r, g, b):
            out.append('#' + h)
    for m in RGB.finditer(s):
        r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if _wine(r, g, b):
            out.append('rgb(%d,%d,%d)' % (r, g, b))
    return out


def built_files():
    files = []
    for base, dirs, names in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', 'scripts', 'preview')]
        for n in names:
            if n.endswith('.html') or n == 'tw.css':
                # the root index.html is a copy of preview/index.html written by publish.py after the gates;
                # scanning the staged page is what matters, so the stale copy is skipped here
                if base == ROOT and n == 'index.html':
                    continue
                files.append(os.path.join(base, n))
    # the staged tree is what publish.py promotes, so it is scanned in full
    for base, dirs, names in os.walk(os.path.join(ROOT, 'preview')):
        dirs[:] = [d for d in dirs if d not in ('_seo', 'assets')]
        for n in names:
            if n.endswith('.html') or n == 'tw.css':
                files.append(os.path.join(base, n))
    for extra in ('app.js', 'preview/app.js', 'preview/tw.css'):
        p = os.path.join(ROOT, extra)
        if os.path.exists(p):
            files.append(p)
    return files


def assert_ok(verbose=True):
    bad = {}
    for f in built_files():
        hits = scan(f)
        if hits:
            bad[os.path.relpath(f, ROOT)] = sorted(set(hits))
    if bad:
        print('COLOUR GATE STOP: bordeaux still in %d built file(s):' % len(bad))
        for f, hits in list(bad.items())[:15]:
            print('   %s  %s' % (f, ', '.join(hits)))
        sys.exit(1)
    if verbose:
        print('colour gate OK: no bordeaux in %d built files' % len(built_files()))


if __name__ == '__main__':
    assert_ok()
