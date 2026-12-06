"""One-off (6 Dec 2026, Mohamed's approval): the three variable-rate products stop carrying a hand-written
computed number and carry the bank's formula instead. mk_variable_rates.py then computes the display from the
single CBE deposit rate. Nothing here invents a figure: the spreads are the ones the banks' own pages state
(verified 4 Dec 2026, see each product's sourceUrl)."""
import json

P = 'data/knowledge_base.json'  # the three live here (shared by preview and live; computed fields are regenerated, never hand-typed)
d = json.load(open(P, encoding='utf-8'))
F = {
 'saib-prime-variable': {
   'bankWordingAr': 'شهري = سعر إيداع المركزي + 0.50% · يومي = سعر إيداع المركزي',
   'bankWordingEn': 'Monthly = CBE deposit rate + 0.50% · Daily = CBE deposit rate',
   'variants': [{'key': 'monthly', 'labelAr': 'شهري', 'labelEn': 'Monthly', 'spread': 0.5},
                {'key': 'daily', 'labelAr': 'يومي', 'labelEn': 'Daily', 'spread': 0.0}],
   'headline': 'monthly'},
 'saib-excellence-variable': {
   'bankWordingAr': 'شهري = سعر إيداع المركزي + 1.00% · يومي = سعر إيداع المركزي + 0.75%',
   'bankWordingEn': 'Monthly = CBE deposit rate + 1.00% · Daily = CBE deposit rate + 0.75%',
   'variants': [{'key': 'monthly', 'labelAr': 'شهري', 'labelEn': 'Monthly', 'spread': 1.0},
                {'key': 'daily', 'labelAr': 'يومي', 'labelEn': 'Daily', 'spread': 0.75}],
   'headline': 'monthly'},
 'hdb-variable-3y': {
   'bankWordingAr': 'يومي = سعر الإيداع · شهري = + 0.25% · ربع سنوي = + 0.30% · نصف سنوي = + 0.35%',
   'bankWordingEn': 'Daily = deposit rate · Monthly = + 0.25% · Quarterly = + 0.30% · Semi-annual = + 0.35%',
   'variants': [{'key': 'daily', 'labelAr': 'يومي', 'labelEn': 'Daily', 'spread': 0.0},
                {'key': 'monthly', 'labelAr': 'شهري', 'labelEn': 'Monthly', 'spread': 0.25},
                {'key': 'quarterly', 'labelAr': 'ربع سنوي', 'labelEn': 'Quarterly', 'spread': 0.30},
                {'key': 'semi', 'labelAr': 'نصف سنوي', 'labelEn': 'Semi-annual', 'spread': 0.35}],
   'headline': 'semi'},
}
NEW_NOTE = 'العائد محسوب من سعر إيداع المركزي المعلن، مش رقم منشور من البنك؛ المعادلة كما تنص صفحة البنك.'
for p in d['products']:
    if p['id'] in F:
        p['formula'] = F[p['id']]
        p['notes'] = [NEW_NOTE if ('محسوب' in n) else n for n in (p.get('notes') or [])]
        json.dumps(p)  # keep it serialisable
        print('formula set:', p['id'], '| notes', len(p['notes']))
json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
