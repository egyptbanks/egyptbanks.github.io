#!/usr/bin/env python3
"""Guard: an EN translation keyed on a digit-masked Arabic string must not carry the digits of one
row, or every other row that masks to the same key silently renders that row's numbers.
Found 12 Dec 2026: '#% شهرياً' -> '6.75% monthly' made every EN tier on two SCB pages show 6.75%."""
import json, re, glob, sys
NUM = re.compile(r'\d+(?:[.,]\d+)*')
AR = re.compile(r'[\u0600-\u06FF]')
EN = json.load(open('scripts/en_data_map.json', encoding='utf-8'))
strings = set()
def walk(o):
    if isinstance(o, str): strings.add(o)
    elif isinstance(o, dict):
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
for f in glob.glob('data/*.json') + glob.glob('preview/*.json'):
    if f.endswith('en.json'): continue
    try: walk(json.load(open(f, encoding='utf-8')))
    except Exception: pass
groups = {}
for s in strings:
    if not AR.search(s): continue
    groups.setdefault(NUM.sub('#', s), set()).add(tuple(NUM.findall(s)))
bad = []
for key, variants in groups.items():
    if '#' not in key or len(variants) < 2: continue
    val = EN.get(key)
    if isinstance(val, str) and '#' not in val:
        bad.append((key, val, len(variants)))
print(f'checked {len(groups)} masked keys; collisions with a digit-bound EN value: {len(bad)}')
for k, v, n in bad[:20]: print(f'  {n} variants  {k[:60]!r} -> {v[:60]!r}')
sys.exit(1 if bad else 0)
