"""Derive the fields the site filters on, at build time - never hand-typed.

18 Dec 2026 (Mohamed, via main): an audit found the data carried free text where the site needs values:
currency written «usd» in 126 rows and «USD» in 42, durations in 121 shapes, no Islamic flag, and three
headline rates stored as text. This script derives, for every published product:

  currency_iso      one ISO form (upper case), and the currency field is normalised to it
  term_months_min   smallest term in months parsed from the product's own duration text
  term_months_max   largest term in months (same value when the product has a single term)
  islamic           True when the product's own text names an Islamic structure
  headlineRate      as a number when it was stored as text

Products whose source prints no term keep min/max = None, and open-ended products read 0. Nothing is guessed.
It runs from publish.py and build_preview.py, so the values are recomputed on every build.
"""
import json
import re

CURRENCY_ISO = {
    'egp': 'EGP', 'usd': 'USD', 'eur': 'EUR', 'gbp': 'GBP', 'sar': 'SAR', 'aed': 'AED',
    'qar': 'QAR', 'aud': 'AUD', 'kwd': 'KWD', 'jod': 'JOD', 'omr': 'OMR', 'bhd': 'BHD',
}

ISLAMIC_TERMS = ('إسلامي', 'اسلامي', 'إسلامية', 'اسلامية', 'مضاربة', 'وكالة', 'صكوك', 'مرابحة',
                 'كنانة', 'متوافق', 'حلال')

UNIT_MONTHS = {
    'سنة': 12, 'سنه': 12, 'سنوات': 12, 'سنين': 12, 'عام': 12, 'أعوام': 12, 'اعوام': 12,
    'شهر': 1, 'شهور': 1, 'شهراً': 1, 'شهرا': 1, 'أشهر': 1, 'اشهر': 1,
    'أسبوع': 1, 'اسبوع': 1, 'أسابيع': 1, 'اسابيع': 1, 'يوم': 1, 'أيام': 1, 'ايام': 1,
}
DUALS = {'سنتان': 24, 'سنتين': 24, 'عامان': 24, 'عامين': 24, 'شهران': 2, 'شهرين': 2,
         'أسبوعان': 1, 'أسبوعين': 1, 'اسبوعان': 1, 'اسبوعين': 1}
WORD_NUM = {'واحدة': 1, 'واحد': 1, 'اثنين': 2, 'اثنتين': 2, 'ثلاث': 3, 'ثلاثة': 3, 'أربع': 4,
            'أربعة': 4, 'اربع': 4, 'اربعة': 4, 'خمس': 5, 'خمسة': 5, 'ست': 6, 'ستة': 6,
            'سبع': 7, 'سبعة': 7, 'ثماني': 8, 'ثمانية': 8, 'تسع': 9, 'تسعة': 9, 'عشر': 10, 'عشرة': 10}
JOIN = {'أو', 'او', 'و', 'إلى', 'الى', 'حتى', 'لغاية', 'من'}


def term_range(text):
    """(min_months, max_months) from the product's own duration wording, or (None, None)."""
    if not text:
        return (None, None)
    t = str(text).strip()
    if 'غير متاح' in t:
        return (None, None)
    if 'مفتوح' in t:
        return (0, 0)  # open-ended: no maturity date, which is not a missing term
    toks = re.findall(r'\d+(?:\.\d+)?|[\u0621-\u064A]+', t)
    out, pending = [], []
    for tok in toks:
        if re.fullmatch(r'\d+(?:\.\d+)?', tok):
            pending.append(float(tok))
            continue
        if tok in JOIN:
            continue
        if tok in UNIT_MONTHS:
            mult = UNIT_MONTHS[tok]
            if pending:
                out.extend(int(round(n * mult)) for n in pending)
                pending = []
            else:
                out.append(mult)
            continue
        if tok in DUALS:
            out.append(DUALS[tok])
            pending = []
            continue
        if tok in WORD_NUM:
            pending.append(float(WORD_NUM[tok]))
            continue
        pending = []
    if pending and 'شهر' in t:
        out.extend(int(n) for n in pending)
    if not out:
        return (None, None)
    return (min(out), max(out))


def is_islamic(p):
    hay = ' '.join(str(p.get(k) or '') for k in ('name', 'notes', 'note', 'category', 'page'))
    for t in (p.get('tiers') or []):
        hay += ' ' + str(t.get('label') or '')
    return any(k in hay for k in ISLAMIC_TERMS)


def derive(products):
    for p in products:
        cur = str(p.get('currency') or '').strip().lower()
        if cur:
            p['currency_iso'] = CURRENCY_ISO.get(cur, cur.upper())
            p['currency'] = p['currency_iso']
        lo, hi = term_range(p.get('duration'))
        p['term_months_min'] = lo
        p['term_months_max'] = hi
        if 'islamic' not in p:
            p['islamic'] = is_islamic(p)
        hr = p.get('headlineRate')
        if isinstance(hr, str):
            try:
                p['headlineRate'] = float(hr.replace(',', '').strip())
            except ValueError:
                pass
    return products


def run():
    total = 0
    for f in ('data/products.json', 'preview/data/products.json',
              'data/egp_extra.json', 'preview/egp_extra.json'):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except FileNotFoundError:
            continue
        rows = d.get('products', []) if isinstance(d, dict) else d
        derive(rows)
        open(f, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')))
        total += len(rows)
        print('derive_fields: %s -> %d products' % (f, len(rows)))
    return total


if __name__ == '__main__':
    run()
