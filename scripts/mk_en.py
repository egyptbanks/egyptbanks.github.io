"""Builds preview/en.json from scripts/en_data_map.json (masked data strings) + scripts/en_ui.py (UI strings, glossary)."""
import json, sys
sys.path.insert(0, "scripts")
from en_ui import UI, GLOSS, PREFIX
m = json.load(open("scripts/en_data_map.json", encoding="utf-8"))
from en_islamic import ISL
for _k,_v in ISL.items(): m.setdefault(_k,_v)
from en_round3 import R3
for _k,_v in R3.items(): m.setdefault(_k,_v)
from en_round6 import R6  # 7 Dec 2026: homepage strings outside the product cards (footer link, bank sheet, fund history, assistant)
for _k,_v in R6.items(): m.setdefault(_k,_v)
from en_round7 import R7
from en_round8 import R8  # 31 Dec 2026: the six ADCB cards restored from the official rates page  # 20 Dec 2026: rate block carries the rate only, the date lives in the notes
for _k,_v in R7.items(): m.setdefault(_k,_v)
for _k,_v in R8.items(): m.setdefault(_k,_v)
import re as _re
_M = lambda t: _re.sub(r'\d+(?:[.,]\d+)*', '#', t)
_r4 = json.load(open("scripts/en_round4.json", encoding="utf-8"))["pairs"]
for _k,_v in _r4.items(): m.setdefault(_M(_k), _M(_v))
_r5 = json.load(open("scripts/en_round5.json", encoding="utf-8"))["pairs"]
for _k,_v in _r5.items(): m.setdefault(_k,_v)
m.update(UI); m["__glossary"] = GLOSS; m["__prefix"] = PREFIX
from en_calc_ui import CALC, GLOSS_ADD
m.update(CALC)
m["__glossary"].update(GLOSS_ADD)
json.dump(m, open("preview/en.json", "w", encoding="utf-8"), ensure_ascii=False)
print(len(m))
