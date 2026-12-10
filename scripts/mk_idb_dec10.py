# -*- coding: utf-8 -*-
"""IDB repricing read from the official page on 10 Dec 2026 (preview only).

Source: https://www.idb.com.eg/.../الحسابات-والودائع/الودائع-والشهادات/
Findings on the page today:
  - شهادة "اختيارك" الثلاثية (أفراد): 19.00% سنوياً صرف شهري، 19.25% سنوياً صرف ربع سنوي (دوريتان فقط).
  - شهادة التنمية بالدولار الأمريكي (أفراد): 4,75% سنوياً تُصرف شهرياً.
Everything else on the page matches our data (ستار المتدرج 21% / 16.25% / 12.5%، حساب توفير ستار حتى 13%).
"""
import json, io
REV = "10 ديسمبر 2026"

def patch(path, pid, fn):
    d = json.load(io.open(path, encoding="utf-8"))
    hit = False
    for p in d["products"]:
        if p["id"] == pid:
            fn(p); hit = True; print("patched", pid); break
    if not hit: raise SystemExit("not found: " + pid)
    io.open(path, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))

def ikh(p):
    p["headlineRate"] = 19.25
    p["rateDisplay"] = "من 19.00% (صرف شهري) حتى 19.25% (صرف ربع سنوي)"
    p["payout"] = "شهري أو ربع سنوي"
    p["tiers"] = [{"label": "صرف شهري", "rate": "19.00% سنوياً"},
                  {"label": "صرف ربع سنوي", "rate": "19.25% سنوياً"}]
    p["reviewedDate"] = REV
    p["notes"] = [n for n in p.get("notes", []) if "16.25" not in n and "17.25" not in n]
    p["notes"].append("الصفحة الرسمية في 10 ديسمبر 2026 تنشر 19.00% صرف شهري و19.25% صرف ربع سنوي فقط")

def usd(p):
    p["headlineRate"] = 4.75
    p["rateDisplay"] = "4.75% سنوياً (يُصرف شهرياً)"
    p["reviewedDate"] = REV
    p["notes"] = [n for n in p.get("notes", []) if "4.00" not in n]
    p["notes"].append("الصفحة الرسمية في 10 ديسمبر 2026 تنشر 4.75% سنوياً صرف شهري")

patch("preview/egp_extra.json", "idb-ikhtiyarak-3y", ikh)
patch("preview/usd.json", "usd-idb-development-3y", usd)
