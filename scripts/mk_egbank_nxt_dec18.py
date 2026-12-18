# -*- coding: utf-8 -*-
# EGBANK Tharwa Plus and NXT 3y certificate, re-read on the banks' own pages 18 Dec 2026 (cloud browser, config-b).
# EGBANK: https://www.eg-bank.com/En/AccountsAndDeposits -> "CD Interest Rate: Daily: 18.25% Monthly: 18.50% Quarterly: 18.65%"
# NXT: https://www.banknxteg.com/personal/deposits/certificate-of-deposit/ -> "شهري: 18% ربع سنوي: 18.25% نصف سنوي: 18.50% سنوي: 18.75%"
import json, io
DATE = "18 ديسمبر 2026"
THARWA_DISPLAY = "العائد السنوي الثابت حسب دورية الصرف: يومي 18.25%، شهري 18.50%، ربع سنوي 18.65% (وفق صفحة البنك)"
NXT_DISPLAY = "العائد السنوي الثابت حسب دورية الصرف: شهري 18.00%، ربع سنوي 18.25%، نصف سنوي 18.50%، سنوي 18.75% (وفق صفحة البنك)"
THARWA_TIERS = [
    {"label": "صرف يومي", "rate": "18.25% سنوياً"},
    {"label": "صرف شهري", "rate": "18.50% سنوياً"},
    {"label": "صرف ربع سنوي", "rate": "18.65% سنوياً"},
]
NXT_TIERS = [
    {"label": "صرف شهري", "rate": "18.00% سنوياً"},
    {"label": "صرف ربع سنوي", "rate": "18.25% سنوياً"},
    {"label": "صرف نصف سنوي", "rate": "18.50% سنوياً"},
    {"label": "صرف سنوي", "rate": "18.75% سنوياً"},
]
n = 0
for path in ("preview/egp_extra.json",):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d.get("products", []):
        if p.get("id") == "egbank-tharwa-plus-3y":
            p["tiers"] = THARWA_TIERS
            p["headlineRate"] = 18.65
            p["rateDisplay"] = THARWA_DISPLAY
            p["reviewedDate"] = DATE
            n += 1
        elif p.get("id") == "nxt-fixed-3y":
            p["tiers"] = NXT_TIERS
            p["headlineRate"] = 18.75
            p["rateDisplay"] = NXT_DISPLAY
            p["reviewedDate"] = DATE
            n += 1
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("touched", n, "cards in", path)
m = json.load(io.open("scripts/en_data_map.json", encoding="utf-8"))
m[THARWA_DISPLAY] = "Fixed annual yield by payout frequency: daily 18.25%, monthly 18.50%, quarterly 18.65% (per the bank's page)"
m[NXT_DISPLAY] = "Fixed annual yield by payout frequency: monthly 18.00%, quarterly 18.25%, semi-annual 18.50%, annual 18.75% (per the bank's page)"
io.open("scripts/en_data_map.json", "w", encoding="utf-8").write(json.dumps(m, ensure_ascii=False, indent=1))
print("en map keys", len(m))
