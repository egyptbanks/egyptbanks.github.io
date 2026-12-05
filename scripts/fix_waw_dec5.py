# -*- coding: utf-8 -*-
# 5 Dec 2026: the isolated Arabic waw between Latin words or digits reads as a Latin "g" on screen
# ("NSB وEGPOST", "6 و9 شهور"). Replace it with the Arabic comma in the data files, and apply the same
# change to the English lookup keys (they are digit-masked, so the pattern also covers "#").
import io, re, json, sys

VALUE = re.compile(r'(?<=[A-Za-z0-9%\)])\s?و\s?(?=[A-Za-z0-9%\(])')
KEY = re.compile(r'(?<=[A-Za-z0-9%\)#])\s?و\s?(?=[A-Za-z0-9%\(#])')

def norm(s):
    s = VALUE.sub('، ', s)
    return s.replace('،  ', '، ')

files = ['data/knowledge_base.json', 'preview/egp_extra.json', 'preview/usd.json']
for f in files:
    t = io.open(f, encoding='utf-8').read()
    n = len(VALUE.findall(t))
    io.open(f, 'w', encoding='utf-8').write(norm(t))
    print(f, 'replaced', n)

# English map: keys and values both go through the key pattern so a masked key still matches
for f in ['scripts/en_data_map.json', 'scripts/en_round4.json']:
    d = json.load(io.open(f, encoding='utf-8'))
    def walk(o):
        if isinstance(o, dict):
            return {KEY.sub('، ', k).replace('،  ', '، '): walk(v) for k, v in o.items()}
        if isinstance(o, list):
            return [walk(x) for x in o]
        if isinstance(o, str):
            return KEY.sub('، ', o).replace('،  ', '، ')
        return o
    io.open(f, 'w', encoding='utf-8').write(json.dumps(walk(d), ensure_ascii=False, indent=1))
    print(f, 'keys normalized')

for f in ['scripts/en_round3.py', 'scripts/en_islamic.py', 'scripts/en_ui.py']:
    t = io.open(f, encoding='utf-8').read()
    n = len(KEY.findall(t))
    io.open(f, 'w', encoding='utf-8').write(KEY.sub('، ', t).replace('،  ', '، '))
    print(f, 'replaced', n)
