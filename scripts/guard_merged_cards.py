#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Merged-card guard.

31 Dec 2026 (Mohamed, via main): «احنا كنا ظبطنا دي قبل كده ورجعت تاني». On 31 Dec at 03:20 the merged
two-term Banque Misr cards came down (27a9d6d4f0) and fourteen minutes later the 30 December bulletin sync
put them straight back (9a02101608) - the removal lived only in data/withdrawn.json, and nothing stopped a
data drop from creating a new card that covers two terms while each term already has its own card.

Rule this gate enforces: a card whose duration carries more than one term («3 و5 سنوات», «3 أو 4 أو 5»)
must not exist next to one card per term for the same product, same bank, same category and same currency.
A drop that brings one back fails the build here, with the id, instead of publishing a duplicate.

Mohamed's instruction is that the merged card comes down and the per-term cards stay, so the fix is to
withdraw the merged id (data/withdrawn.json) - never to delete the per-term rows.

ALLOWED: the three cases reviewed on 31 Dec and left alone on purpose (no complete per-term coverage, or a
figure that lives only on the merged card). Each one is named here, with the reason, so the gate cannot
quietly start failing on them and nobody can widen it without writing a reason.

Run it after mk_llms.py (data/products.json must be current), before mk_pages.py.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

ALLOWED = {
    'nbk-fixed-rate-cd':
        'no 4-year card exists (only 3-year and a differently named 5-year row), so the merged card is the '
        'only place the 4-year term is published',
    'isl-saib-smart-islamic':
        'per-term cards exist, but the 14% headline lives only on this card and it is the row kept by the '
        '18 Dec decision; removing it would drop a published figure',
    'dep-scb-upfront-egp-4':
        'not a duplicate: the title says one year while the duration lists two terms - a wording conflict '
        'inside one card, not a merged card next to per-term cards',
}

AR_DIGITS = {ord(c): str(i) for i, c in enumerate('٠١٢٣٤٥٦٧٨٩')}
UNIT = r'(?:سنوات|سنة|سنين|شهور|شهر|أشهر|اشهر|شهراً|شهرا|أيام|يوم|أسابيع|أسبوع|اسبوع)'


def norm(s):
    return re.sub(r'\s+', ' ', str(s or '').translate(AR_DIGITS)).strip()


def terms_in(duration):
    """The distinct numbers a duration prints, when it prints a term unit too."""
    d = norm(duration)
    if not re.search(r'(سنوات|سنة|سنين|شهر|شهور|أشهر|اشهر)', d):
        return set()
    return {int(x) for x in re.findall(r'\d+', d)}


def base_of(name):
    """'شهادة الثبات بالدولار الأمريكي — 3 سنوات' -> 'شهادة الثبات بالدولار الأمريكي'."""
    m = re.match(r'^(.*?)\s*[—–-]\s*\d+\s*' + UNIT + r'\s*$', norm(name))
    return m.group(1).strip() if m else None


def single_term(duration):
    d = norm(duration)
    ns = re.findall(r'\d+', d)
    return len(set(ns)) == 1 and bool(re.search(r'(سنوات|سنة|سنين|شهر|شهور|أشهر|اشهر)', d))


def source_rows():
    """Every row the data files carry, by id -> the file it came from."""
    out = {}
    for name in ('knowledge_base', 'egp_extra', 'usd', 'fx'):
        path = os.path.join(REPO, 'data', '%s.json' % name)
        if not os.path.exists(path):
            continue
        for p in json.load(open(path, encoding='utf-8')).get('products') or []:
            out.setdefault(p.get('id'), []).append('%s.json' % name)
    return out


def main():
    prod = json.load(open(os.path.join(REPO, 'data', 'products.json'), encoding='utf-8'))['products']
    withdrawn = set()
    wpath = os.path.join(REPO, 'data', 'withdrawn.json')
    if os.path.exists(wpath):
        withdrawn = {r['id'] for r in json.load(open(wpath, encoding='utf-8'))['products']}

    # the other half of the 31 Dec regression: the bulletin sync that brought the merged cards back also deleted
    # their withdrawn rows, so nothing on the site said they had ever been retired. A withdrawn id that a data
    # drop writes back into a source file is that same regression, caught before it reaches a page.
    back = {i: f for i, f in source_rows().items() if i in withdrawn}

    problems = []
    for p in prod:
        if p['id'] in withdrawn:
            continue
        ts = terms_in(p.get('duration'))
        if len(ts) < 2:
            continue
        name = norm(p.get('name'))
        if base_of(name) is not None:      # the card already names a single term
            continue
        base = name
        twins = []
        for q in prod:
            if q['id'] == p['id'] or q['bankId'] != p['bankId'] or q.get('category') != p.get('category'):
                continue
            if (q.get('currency') or 'EGP') != (p.get('currency') or 'EGP'):
                continue
            if not single_term(q.get('duration')):
                continue
            qb = base_of(q.get('name'))
            if qb is not None and qb == base:
                twins.append(q['id'])
        if len(twins) >= 2:
            problems.append((p['id'], p.get('bankId'), p.get('name'), p.get('duration'), sorted(twins)))

    if back:
        print('MERGED-CARD GATE FAILED: a withdrawn card is back in the data files.')
        for i, f in sorted(back.items())[:30]:
            print('  %-28s back in %s' % (i, ', '.join(f)))
        print('  Fix: drop the row from the data file again (the withdrawn list is what keeps it off the site).')
        return 1

    live = [x for x in problems if x[0] not in ALLOWED]
    if problems and not live:
        for pid, bank, name, dur, twins in problems:
            print('allow-listed: %-24s %s' % (pid, ALLOWED[pid]))
    if live:
        print('MERGED-CARD GATE FAILED: a card covers several terms while each term has its own card.')
        for pid, bank, name, dur, twins in live:
            print('  %-8s %-24s %s (%s)  next to %s' % (bank, pid, name, dur, ', '.join(twins)))
        print('  Fix: withdraw the merged id (data/withdrawn.json) so the per-term cards stand alone.')
        print('  A reviewed case that must stay: add it to ALLOWED in this file with its reason.')
        return 1
    print('merged-card gate OK: %d multi-term cards, none with a per-term twin' % len(
        [p for p in prod if len(terms_in(p.get('duration'))) >= 2]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
