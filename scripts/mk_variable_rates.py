"""Computes the displayed figures of every product that carries a `formula` from ONE rate: cbeRates.deposit.
The rate lives in data/knowledge_base.json (cbeRates) and cbeNote.depositRate is kept equal to it, so the site
never holds two versions of the same number. Run before the build. Prints what it computed."""
import json, sys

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
    json.dump(kb, open(KB, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

    for f in ('data/knowledge_base.json', 'preview/egp_extra.json', 'preview/usd.json'):
        d = json.load(open(f, encoding='utf-8'))
        n = 0
        for p in d['products']:
            fo = p.get('formula')
            if not fo: continue
            rows = []
            for v in fo['variants']:
                rows.append((v, round(dep + float(v['spread']), 2)))
            p['rateDisplay'] = ' · '.join(f"{v['labelAr']} {r:.2f}%" for v, r in rows) + f" (ناتج محسوب من سعر إيداع المركزي {dep:.2f}%)"
            p['rateDisplayEn'] = ' · '.join(f"{v['labelEn']} {r:.2f}%" for v, r in rows) + f" (computed from the CBE deposit rate of {dep:.2f}%)"
            head = [r for v, r in rows if v['key'] == fo.get('headline')]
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
                r = round(float(cbe['deposit']) + float(v['spread']), 2)
                rows.append({'label': v['labelAr'], 'rate': (f"{r:.2f}% سنويًا" if annual_style else f"{r:.2f}%")})
            o = ov.setdefault(pid, {})
            o['tiers'] = rows
            if pid.startswith('saib'):
                o['pickPayout'] = True
            print('  override tiers', pid, [t['rate'] for t in rows])
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    apply_rates()
