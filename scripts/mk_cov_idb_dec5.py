# -*- coding: utf-8 -*-
"""IDB coverage + rate correction (preview only, 5 Dec 2026).

Official pages read today:
  .../الحسابات والودائع/الودائع والشهادات/   and   .../حسابات التوفير/
Findings: no individual products missing (only corporate certs beyond our list);
savings tiers match; three numbers on our side were higher than today's page and are corrected.
"""
import json, io
REV = "5 ديسمبر 2026"

def patch(path, pid, fn):
    d = json.load(io.open(path, encoding="utf-8"))
    for p in d["products"]:
        if p["id"] == pid:
            fn(p); print("patched", pid); break
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))

def ikh(p):
    p["headlineRate"] = 17.25
    p["rateDisplay"] = "من 16.25% (صرف أسبوعي) حتى 17.25% (صرف سنوي)"
    p["payout"] = "أسبوعي / شهري / ربع سنوي / نصف سنوي / سنوي"
    p["tiers"] = [{"label": "صرف أسبوعي", "rate": "16.25% سنوياً"},
                  {"label": "صرف شهري", "rate": "16.50% سنوياً"},
                  {"label": "صرف ربع سنوي", "rate": "16.75% سنوياً"},
                  {"label": "صرف نصف سنوي", "rate": "17.00% سنوياً"},
                  {"label": "صرف سنوي", "rate": "17.25% سنوياً"}]
    p["reviewedDate"] = REV
    p["notes"] = [n for n in p.get("notes", []) if "18.00" not in n and "18.25" not in n]
    p["notes"].append("الصفحة الرسمية في 5 ديسمبر 2026 تنشر: 16.25% أسبوعي، 16.50% شهري، 16.75% ربع سنوي، 17.00% نصف سنوي، 17.25% سنوي (كان مُسجلاً لدينا 18.00% و18.25% من قراءة 4 ديسمبر)")

def dev(p):
    p["rateDisplay"] = "غير متاح (عائد متغير: شهري = سعر الإيداع السنوي للبنك المركزي، وربع سنوي = نفس السعر مضافاً إليه 0.25%)"
    p["reviewedDate"] = REV
    p["notes"] = [n for n in p.get("notes", []) if "0.50" not in n and "0.75" not in n]
    p["notes"].append("الصفحة الرسمية في 5 ديسمبر 2026: العائد الشهري يعادل سعر البنك المركزي للإيداع سنوياً، والربع سنوي يعادله مضافاً إليه هامش 0.25% فقط")

def usd(p):
    p["headlineRate"] = 4.00
    p["rateDisplay"] = "4.00% سنوياً (يُصرف شهرياً)"
    p["reviewedDate"] = REV
    p["notes"] = [n for n in p.get("notes", []) if "4.75" not in n]
    p["notes"].append("الصفحة الرسمية في 5 ديسمبر 2026 تنشر 4.00% سنوياً صرف شهري (كان مُسجلاً لدينا 4.75%)")

patch("preview/egp_extra.json", "idb-ikhtiyarak-3y", ikh)
patch("preview/egp_extra.json", "idb-development-3y-var", dev)
patch("preview/egp_extra.json", "idb-development-5y-var", dev)
patch("preview/usd.json", "usd-idb-development-3y", usd)
