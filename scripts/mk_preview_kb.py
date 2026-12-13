import json, io, subprocess, sys
# preview/knowledge_base.json = data/knowledge_base.json minus the rows the preview pilot replaces
DROP = {'dep-bm-flexplus-end', 'dep-bm-flexplus-monthly', 'dep-bm-flexplus-upfront', 'dep-bm-flexplus-12m',
        'bm-qemma-monthly', 'bm-qemma-quarterly',  # 13 Dec: merged into one card with two payout rows
        'dep-scb-td-standard', 'dep-scb-upfront'}  # 13 Dec: SCB deposits split into one card per term
kb = json.load(io.open('data/knowledge_base.json', encoding='utf-8'))
before = len(kb['products'])
kb['products'] = [p for p in kb['products'] if p.get('id') not in DROP]
io.open('preview/knowledge_base.json', 'w', encoding='utf-8').write(json.dumps(kb, ensure_ascii=False, indent=1))
print('preview/knowledge_base.json', before, '->', len(kb['products']), 'products')
