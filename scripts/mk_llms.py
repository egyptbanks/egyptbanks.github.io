"""Generates preview/llms.txt and preview/data/products.json from the site's own data files.
Published figures only: every number is copied from the product record, which carries its official source and
review date. Calculated values are never included. PREVIEW ONLY: publish.py copies both files to the live tree
on the day Mohamed says «انشر». Run from the repo root."""
import json, datetime, os

# 12 Dec 2026: --tree data generates data/products.json from the published data files, so the file can never
# be a copy of a preview tree that carries unpublished rows. Default stays preview for llms.txt.
import sys as _argv
TREE = 'data' if '--tree' in _argv.argv and 'data' in _argv.argv else 'preview'
# 13 Dec 2026: each tree reads its own knowledge base. The preview build used to read the live file, so a row
# retired from the preview tree (split into per-term cards) still shipped in preview/data/products.json.
KB = json.load(open(f'{TREE}/knowledge_base.json', encoding='utf-8'))
EX = json.load(open(f'{TREE}/egp_extra.json', encoding='utf-8'))
US = json.load(open(f'{TREE}/usd.json', encoding='utf-8'))
# 14 Dec 2026: the non-dollar foreign-currency cards (EUR, GBP, AUD, ...) live in fx.json and were left
# out of this merge, so products.json published 903 records while the site carried 1015 cards.
import os as _os
FX = json.load(open(f'{TREE}/fx.json', encoding='utf-8')) if _os.path.exists(f'{TREE}/fx.json') else {'products': []}
BASE = 'https://egyptbanks.github.io'
CAT_AR = {'certificates': 'شهادات', 'accounts': 'حسابات', 'deposits': 'ودائع'}

banks = {}
for src in (KB.get('banks') or {}, EX.get('banks') or {}, US.get('banks') or {}, FX.get('banks') or {}):
    for k, v in (src or {}).items():
        cur = banks.setdefault(k, {})
        for f, val in (v or {}).items():
            if val: cur[f] = val

# 12 Dec 2026: the newest reviewedDate wins for a duplicated id, never the file order. A stale copy in one
# file used to win here while the product page took the fresh copy, so products.json could publish an old rate.
import sys as _sys
_sys.path.insert(0, 'scripts')
from merge_rule import merge_newest
# 17 Dec 2026: the customer segment the bank itself names for each product, kept in one auditable file
# (id -> segment + the bank's own wording) and carried into products.json so every card can show it.
SEGMENTS = {}
if os.path.exists('data/segments.json'):
    SEGMENTS = json.load(open('data/segments.json', encoding='utf-8')).get('segments') or {}
prods = merge_newest((KB.get('products') or []) + (EX.get('products') or []) + (US.get('products') or []) + (FX.get('products') or []))
live = [p for p in prods.values() if not p.get('discontinued') and not p.get('unverified')]

def page(p): return f"{BASE}/banks/{str(p['bankId']).lower()}/{p['id']}/"
def rate_text(p): return p.get('rateDisplay') or (f"{p['headlineRate']}%" if p.get('headlineRate') is not None else 'غير متاح')
def hr(p):
    """Numeric headline rate for sorting; some records store it as text ('21.00%')."""
    try: return float(str(p.get('headlineRate')).replace('%','').replace(',','').strip())
    except (TypeError, ValueError): return -1.0

today = datetime.date.today().isoformat()
L = []
L.append('# شهادات وودائع وحسابات وصناديق استثمار البنوك المصرية')
L.append('')
L.append('> موقع معلوماتي مستقل يقارن عوائد الشهادات والودائع والحسابات وصناديق الاستثمار في البنوك المصرية، '
         'بالجنيه المصري والدولار. كل رقم منقول من الصفحة أو النشرة الرسمية للبنك أو البنك المركزي المصري، '
         'ومكتوب جنب كل منتج مصدره ولينكه وتاريخ مراجعته. الموقع مبادرة شخصية، مش تابع لأي بنك، ومش استشارة مالية.')
L.append('')
L.append(f'آخر تحديث للبيانات: {today}. المنتجات المنشورة: {len(live)} منتجاً في {len({p["bankId"] for p in live})} بنكاً. '
         'الأرقام هنا كما نشرها البنك فقط؛ أي رقم محسوب أو غير مؤكد مش موجود في الملف ده.')
L.append('')
L.append('## الأقسام')
for c in ('certificates', 'accounts', 'deposits'):
    n = len([p for p in live if p.get('category') == c])
    L.append(f'- [{CAT_AR[c]}]({BASE}/{c}/): {n} منتجاً')
L.append(f'- [صناديق الاستثمار]({BASE}/funds/)')
L.append(f'- [سياسة الخصوصية]({BASE}/privacy/) — [Privacy policy]({BASE}/en/privacy/)')
L.append(f'- [شروط الاستخدام]({BASE}/terms/) — [Terms of use]({BASE}/en/terms/)')
L.append(f'- [بيانات كل المنتجات كملف JSON]({BASE}/data/products.json)')
L.append('')
L.append('## البنوك والمنتجات')
for b in sorted({p['bankId'] for p in live}, key=lambda x: (-len([p for p in live if p['bankId'] == x]), str(x))):
    nm = (banks.get(b) or {}).get('nameAr') or b
    en = (banks.get(b) or {}).get('nameEn') or ''
    L.append('')
    L.append(f'### {nm}' + (f' ({en})' if en else '') + f' — [صفحة البنك]({BASE}/banks/{str(b).lower()}/)')
    for p in sorted([p for p in live if p['bankId'] == b], key=lambda x: -hr(x)):
        extra = ' · '.join(x for x in (p.get('duration'), p.get('minAmount')) if x)
        L.append(f'- [{p["name"]}]({page(p)}): {rate_text(p)}' + (f' — {extra}' if extra else ''))
L.append('')
L.append('## ملاحظات')
L.append('- الأرقام بتتغير من البنوك في أي وقت؛ تاريخ مراجعة كل منتج مكتوب في صفحته مع رابط المصدر.')
L.append('- المنتجات الموقوفة أو غير المؤكدة مش داخلة في المقارنة ولا في الملف ده.')
L.append('- الموقع أداة معلوماتية مش توصية استثمارية؛ المصدر الرسمي للبنك هو المرجع.')
if TREE == 'preview':
    os.makedirs('preview/data', exist_ok=True)
    open('preview/llms.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n')

out = {'meta': {'site': 'شهادات وودائع وحسابات وصناديق استثمار البنوك المصرية', 'url': BASE + '/',
        'generated': today, 'products': len(live), 'banks': len({p['bankId'] for p in live}),
        'note': 'كل رقم منقول من المصدر الرسمي المذكور مع كل منتج. الأرقام استرشادية ومتغيرة؛ والمصدر الرسمي هو المرجع. '
                'المنتجات الموقوفة وغير المؤكدة مستبعدة. والأرقام المحسوبة (مثل العائد المتوقع) غير مدرجة في الملف.',
        'license': 'البيانات المجمعة ملك Mohamed Gamal؛ أسماء البنوك وشعاراتها ملك البنوك.'},
       'banks': [{'id': b, 'nameAr': (banks.get(b) or {}).get('nameAr'), 'nameEn': (banks.get(b) or {}).get('nameEn'),
                  'page': f'{BASE}/banks/{str(b).lower()}/'} for b in sorted({p['bankId'] for p in live})],
       'products': []}
for p in sorted(live, key=lambda x: (str(x['bankId']), x['id'])):
    rec = {'id': p['id'], 'bankId': p['bankId'], 'category': p.get('category'), 'name': p.get('name'),
           'rateType': p.get('rateType'), 'rateDisplay': rate_text(p), 'headlineRate': p.get('headlineRate'),
           'duration': p.get('duration'), 'payout': p.get('payout'), 'minAmount': p.get('minAmount'),
           'tiers': p.get('tiers'), 'notes': p.get('notes'), 'segment': p.get('segment'), 'segmentSrc': p.get('segmentSrc'), 'sourceLabel': p.get('sourceLabel'),
           'sourceUrl': p.get('sourceUrl'), 'reviewedDate': p.get('reviewedDate'), 'page': page(p),
           'currency': p.get('currency'), 'naConfirmedAt': p.get('naConfirmedAt'),
           # 30 Dec 2026 (Mohamed, via main): the corridor a variable row was read against travels with the
           # row so scripts/corridor_drift_gate.py can refuse a publish after the CBE moves.
           'corridorAtRead': p.get('corridorAtRead'),
           # 30 Dec 2026 (Mohamed, via main): the English rate text travels with the row so
           # scripts/rate_parity_gate.py can compare its numbers with the Arabic one.
           'rateDisplayEn': p.get('rateDisplayEn')}
    out['products'].append({k: v for k, v in rec.items() if v not in (None, [], '')})
OUTP = 'preview/data/products.json' if TREE == 'preview' else 'data/products.json'
open(OUTP, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
print('llms lines', len(L), '| products.json', len(out['products']), '| banks', out['meta']['banks'])
