"""Computes the displayed figures of every product that carries a `formula` from ONE rate: cbeRates.deposit.
The rate lives in data/knowledge_base.json (cbeRates) and cbeNote.depositRate is kept equal to it, so the site
never holds two versions of the same number. Run before the build. Prints what it computed."""
import json, re, sys

# The EN layer translates the text the page actually draws, so every drawn form needs its own entry.
# These two are the basis phrases the product card appends in JS (see termHeadline in base_index.html).
EN_BASIS = (("حسب دورية الصرف", "depending on payout frequency"),
            ("حسب المدة والشريحة", "depending on term and tier"))
EN_NOTE_EN = "The return is computed from the published CBE deposit rate, not a figure published by the bank; the formula is the one on the bank's page."


def _mask(t):
    return re.sub(r'\d+(?:[.,]\d+)*', '#', t)


def apply_en_entries(verbose=True):
    """Writes the strings the computed product card actually draws into scripts/en_data_map.json.

    For a product with a payout or tenor choice the card takes rateDisplay, drops the trailing parenthetical
    and appends a basis phrase, so that headline exists in no data field and the EN layer leaves it Arabic.
    Deriving it here from the same rateDisplay keeps the map in step with the renderer instead of drifting,
    and both the exact and the digit-masked form are written so an entry survives a change in the CBE rate.
    """
    kb = json.load(open('data/knowledge_base.json', encoding='utf-8'))
    path = 'scripts/en_data_map.json'
    m = json.load(open(path, encoding='utf-8'))
    before = len(m)
    for p in kb['products']:
        if not p.get('formula'):
            continue
        ar_full = p.get('rateDisplay') or ''
        en_full = p.get('rateDisplayEn') or ''
        if not ar_full or not en_full:
            continue
        ar_base = re.sub(r'\s*\([^)]*\)\s*$', '', ar_full).strip()
        en_base = re.sub(r'\s*\([^)]*\)\s*$', '', en_full).strip()
        for ar, en in ((ar_full, en_full), (ar_base, en_base)):
            m.setdefault(ar, en)
            m.setdefault(_mask(ar), _mask(en))
        for ar_tail, en_tail in EN_BASIS:
            ar, en = f"{ar_base} {ar_tail}", f"{en_base} {en_tail}"
            m.setdefault(ar, en)
            m.setdefault(_mask(ar), _mask(en))
        for n in (p.get('notes') or []):
            if 'العائد محسوب' in n:
                m.setdefault(n, EN_NOTE_EN)
                m.setdefault(n.replace('،', ','), EN_NOTE_EN)
    json.dump(m, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if verbose:
        print('EN map:', len(m), 'entries (+%d drawn card strings)' % (len(m) - before))

def apply_rates(verbose=True):
    """Recomputes every formula-driven figure from the single CBE rate. Called by build_preview.py and
    publish.py before any page is generated, so a change to cbeRates can never leave the three computed
    products on stale numbers while the rest of the site shows the new rate."""


    KB = 'data/knowledge_base.json'
    kb = json.load(open(KB, encoding='utf-8'))
    note = kb.get('cbeNote') or {}
    cbe = kb.get('cbeRates')
    if not cbe:
        cbe = {'deposit': float(str(note.get('depositRate', '0')).replace('%', '')),
               'asOf': note.get('decisionDate'), 'sourceUrl': note.get('sourceUrl'),
               'lending': note.get('lendingRate'), 'mainOperation': note.get('mainOperationRate')}
        kb['cbeRates'] = cbe
    dep = float(cbe['deposit'])
    # one number, two places that must agree
    disp = f"{dep:.2f}%"
    if note.get('depositRate') != disp:
        note['depositRate'] = disp
    kb['cbeNote'] = note
    json.dump(kb, open(KB, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)  # same indent as update_and_build.py

    for f in ('data/knowledge_base.json', 'preview/egp_extra.json', 'preview/usd.json'):
        d = json.load(open(f, encoding='utf-8'))
        n = 0
        for p in d['products']:
            fo = p.get('formula')
            if not fo: continue
            rows = []
            for v in fo['variants']:
                rows.append((v, round(dep + float(v['spread']), 2)))
            # 31 Dec 2026: two corridor rows (baraka-platinum-3y, hdb-reg-005) carry formula variants with a
            # spread only and put the whole sentence in formula.displayAr/displayEn with a {0} slot. The label
            # join assumed every variant had labelAr and stopped the publish with KeyError: 'labelAr'.
            _labelled = all(v.get('labelAr') and v.get('labelEn') for v, _r in rows)
            if _labelled:
                _body_ar = ' · '.join(f"{v['labelAr']} {r:.2f}%" for v, r in rows)
                _body_en = ' · '.join(f"{v['labelEn']} {r:.2f}%" for v, r in rows)
            else:
                _body_ar = ' · '.join(f"{r:.2f}%" for _v, r in rows)
                _body_en = _body_ar
            # 21 Dec 2026 (correction 12): a product whose figure the bank publishes as a fixed number
            # («14%» while the corridor was 19%) must show that published figure as published, and the
            # figure the same formula gives on today's corridor next to it — never one without the other.
            if fo.get('published'):
                # bidi isolates (U+2066/U+2069) around each figure: a trailing LRM was not enough, the
                # RTL run still printed «%15.00» instead of «15.00%» (checked in Chrome, 21 Dec)
                _L, _P = '\u2066', '\u2069'
                _val_ar = ' · '.join(f"{_L}{r:.2f}%{_P}" for _, r in rows)
                _val_en = ' · '.join(f"{r:.2f}%" for _, r in rows)
                # 21 Dec 2026 (main, approved by Mohamed): number first, then the words - no colon
                # glued to a figure, so the line reads right-to-left without any marker stuck to a number.
                p['rateDisplay'] = f"{_L}{fo['published']}{_P} كما ينشر البنك — و{_val_ar} على كوريدور {_L}{dep:.2f}%{_P} الحالي"
                p['rateDisplayEn'] = f"{fo['published']} as the bank publishes it — and {_val_en} on the current {dep:.2f}% corridor"
            elif not _labelled and fo.get('displayAr'):
                p['rateDisplay'] = fo['displayAr'].format(_body_ar)
                p['rateDisplayEn'] = (fo.get('displayEn') or fo['displayAr']).format(_body_en)
            else:
                p['rateDisplay'] = _body_ar + f" (ناتج محسوب من سعر إيداع المركزي {dep:.2f}%)"
                p['rateDisplayEn'] = _body_en + f" (computed from the CBE deposit rate of {dep:.2f}%)"
            head = [r for v, r in rows if v.get('key') == fo.get('headline')]
            p['headlineRate'] = head[0] if head else max(r for _, r in rows)
            p['computedFrom'] = {'rate': dep, 'asOf': cbe.get('asOf'), 'sourceUrl': cbe.get('sourceUrl')}
            n += 1
            print(f"  {p['id']:<26} {p['rateDisplay'][:80]}  headline {p['headlineRate']}")
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f, 'products with formula:', n)
    print('CBE deposit rate used:', disp, '| asOf', cbe.get('asOf'), '|', cbe.get('sourceUrl'))

    # The payout rows the calculator shows live in egp_extra.json "overrides" and were hand-typed too. They are
    # regenerated from the same formula here, so the rate has exactly one home.
    kb_now = json.load(open(KB, encoding='utf-8'))
    formula_ids = {p['id']: p for p in kb_now['products'] if p.get('formula')}
    for f in ('data/egp_extra.json', 'preview/egp_extra.json'):
        d = json.load(open(f, encoding='utf-8'))
        ov = d.setdefault('overrides', {})
        for pid, prod in formula_ids.items():
            fo = prod['formula']; rows = []
            annual_style = any('سنويًا' in (t.get('rate') or '') for t in (ov.get(pid, {}).get('tiers') or []))
            for v in fo['variants']:
                if not v.get('labelAr'):
                    continue  # a display-style row has no tier labels; its sentence carries the figure
                r = round(float(cbe['deposit']) + float(v['spread']), 2)
                rows.append({'label': v['labelAr'], 'rate': (f"{r:.2f}% سنويًا" if annual_style else f"{r:.2f}%")})
            if not rows:
                continue
            o = ov.setdefault(pid, {})
            o['tiers'] = rows
            if pid.startswith('saib'):
                o['pickPayout'] = True
            print('  override tiers', pid, [t['rate'] for t in rows])
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    # 7 Dec 2026: the EN map is derived from the same numbers, so it is rebuilt with them.
    apply_en_entries(verbose)


if __name__ == "__main__":
    apply_rates()
