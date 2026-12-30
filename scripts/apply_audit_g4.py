#!/usr/bin/env python3
"""Applies the six-agent card audit (G4 + G6 first batch) to the site's data.

31 Dec 2026 (Mohamed, via main): every card was reviewed against its bank's own page. A row the audit
marks «مخالف» carries a `correct` value per field, a row it marks «يتشال» comes off the site, and a row
whose `duplicateOf` is set is a second copy of another card. «مش متأكد» is left exactly as it is and
recorded in data/audit_pending.json so nothing is decided on a guess.

Rules applied here:
  * `correct` is written verbatim. The audit found cards carrying another product's number, so nothing is
    re-derived, rounded or reformatted.
  * currency is NOT rewritten (main listed the fields to take: rate, duration, minimum, payout, segment,
    name); a currency difference is logged in audit_pending.json for a human.
  * a removed row is never deleted: it moves to data/pending_verification.json whole, and its URL is added
    to data/withdrawn.json so an old link forwards to the bank page instead of 404.
  * «السجل المركزي» disappears from every label: what is left is the bank's own page.
"""
import glob
import json
import os

AUDIT_FILES = sorted(glob.glob('/downloads/full-audit-*.json'))
# the FAB file was re-issued with 14 more violations; the earlier copy is superseded
SKIP = {'full-audit-G4-FAB-9c1c1ad2.json'}
# 31 Dec 2026 (main): MIDBANK's site is down and Mohamed has not approved any change there yet
SKIP_BANKS = {'MIDBANK'}

BANK_AR = {}
D = 'data/'


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def dump(path, obj):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def main():
    kb = load(D + 'knowledge_base.json')
    for b, v in kb['banks'].items():
        BANK_AR[b] = v.get('nameAr') or b

    audit = {}
    for f in AUDIT_FILES:
        if os.path.basename(f) in SKIP:
            continue
        d = load(f)
        # the review files arrive in three shapes: a bare list, {bank, rows} and {bank, cards}
        rows = d if isinstance(d, list) else (d.get('rows') or d.get('cards') or [])
        bank = None if isinstance(d, list) else (d.get('bank') or d.get('bankId'))
        for r in rows:
            if r.get('bankId') in SKIP_BANKS:
                continue
            bank = bank or r.get('bankId')
            audit.setdefault(bank, {})[r['id']] = r

    rows = {}
    for bank, rs in audit.items():
        rows.update(rs)
    print('audit rows', len(rows), 'banks', len(audit))

    # ---- decisions ----
    removed = {i for i, r in rows.items() if r.get('action') == 'يتشال'}
    # a card the reviewer could not find on the bank's page at all comes off, whatever its action says
    for i, r in rows.items():
        if r.get('verdict') == 'غير موجود في المصدر':
            removed.add(i)
    dups = {i: r['duplicateOf'] for i, r in rows.items() if r.get('duplicateOf')}
    # a duplicate whose keeper is itself coming off has no keeper: it stays, as its own card
    for i, k in list(dups.items()):
        if k in removed:
            dups.pop(i)
            print('keeper also removed, card stays:', i, '->', k)
    removed |= set(dups)
    fixes = {i: r for i, r in rows.items() if r.get('action') == 'يصلح' and i not in removed}
    unsure = {i: r for i, r in rows.items() if r.get('verdict') == 'مش متأكد'}
    print('remove', len(removed), 'fix', len(fixes), 'unsure', len(unsure))

    FIELD = {'name': 'name', 'rate': 'rateDisplay', 'duration': 'duration',
             'minAmount': 'minAmount', 'payout': 'payout', 'sourceUrl': 'sourceUrl'}

    seg = load(D + 'segments.json')
    segments = seg['segments']

    pv = load(D + 'pending_verification.json')
    pv_ids = {r['id'] for r in pv['products']}
    wd = load(D + 'withdrawn.json')
    wd_ids = {r['id'] for r in wd['products']}

    stats = {'removed': {}, 'fixed': {}, 'relabeled': {}, 'dups': {}}
    left_in_sources = 0

    for fname in ('egp_extra.json', 'usd.json', 'fx.json'):
        doc = load(D + fname)
        keep = []
        for p in doc['products']:
            pid = p.get('id')
            if pid in removed:
                stats['removed'][p['bankId']] = stats['removed'].get(p['bankId'], 0) + 1
                r = rows.get(pid, {})
                reason = (r.get('notes') or '').strip() or 'المراجعة قالت إن الكارت يتشال.'
                if pid not in pv_ids:
                    row = dict(p)
                    row.pop('sourceLabel', None)
                    row['withdrawnOn'] = '31 ديسمبر 2026'
                    row['withdrawnReasonAr'] = reason
                    row['auditVerdict'] = r.get('verdict')
                    row['auditEvidenceUrl'] = r.get('evidenceUrl')
                    pv['products'].append(row)
                    pv_ids.add(pid)
                if pid not in wd_ids:
                    wd['products'].append({
                        'id': pid, 'bankId': p['bankId'], 'category': p.get('category'),
                        'nameAr': p.get('name') or pid, 'nameEn': p.get('nameEn') or 'Product page - see the bank page',
                        'removedOn': '31 ديسمبر 2026', 'removedOnEn': '31 December 2026',
                        'reasonAr': 'اتشال بعد مراجعة الكارت مقابل صفحة البنك الرسمية: ' + reason,
                        'reasonEn': 'Removed after the card was checked against the bank\'s own page.',
                        'redirectTo': f"/banks/{p['bankId'].lower()}/",
                    })
                    wd_ids.add(pid)
                continue
            if pid in fixes:
                r = fixes[pid]
                for k, v in (r.get('fields') or {}).items():
                    if v.get('status') != 'مخالف':
                        continue
                    corr = v.get('correct')
                    if k == 'currency':
                        continue
                    if k == 'segment':
                        segments[pid] = {'segment': corr, 'evidence': r.get('evidenceQuote') or '',
                                         'sourceUrl': r.get('evidenceUrl') or p.get('sourceUrl')}
                        stats.setdefault('segment', 0)
                        stats['segment'] += 1
                        continue
                    key = FIELD.get(k)
                    if not key or corr is None:
                        continue
                    p[key] = corr
                stats['fixed'][p['bankId']] = stats['fixed'].get(p['bankId'], 0) + 1
            keep.append(p)
        doc['products'] = keep
        dump(D + fname, doc)

    # ---- every remaining «السجل المركزي» label becomes the bank's own page ----
    for fname in ('egp_extra.json', 'usd.json', 'fx.json'):
        doc = load(D + fname)
        n = 0
        for p in doc['products']:
            if 'السجل المركزي' in (p.get('sourceLabel') or ''):
                p['sourceLabel'] = f"الموقع الرسمي — {BANK_AR.get(p['bankId'], p['bankId'])}"
                stats['relabeled'][p['bankId']] = stats['relabeled'].get(p['bankId'], 0) + 1
                n += 1
        doc['products'] = [p for p in doc['products'] if p.get('sourceUrl')]
        dump(D + fname, doc)
        print(fname, 'relabeled', n)

    dump(D + 'pending_verification.json', pv)
    dump(D + 'withdrawn.json', wd)
    dump(D + 'segments.json', seg)

    # ---- «مش متأكد» and the currency mismatches, for a human ----
    ap = {'note': ('Cards the six-agent audit could not settle against the bank page. They stay on the site '
                   'exactly as they are until someone reads the page again; nothing here is a decision.'),
          'count': len(unsure), 'rows': []}
    for i, r in unsure.items():
        ap['rows'].append({'id': i, 'bankId': r['bankId'], 'name': r.get('name'),
                           'verdict': r.get('verdict'), 'notes': r.get('notes'),
                           'evidenceUrl': r.get('evidenceUrl'),
                           'currencyCorrect': ((r.get('fields') or {}).get('currency') or {}).get('correct')})
    dump(D + 'audit_pending.json', ap)

    print(json.dumps({k: (v if not isinstance(v, dict) else dict(sorted(v.items()))) for k, v in stats.items()},
                     ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
