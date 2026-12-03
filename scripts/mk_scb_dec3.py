# -*- coding: utf-8 -*-
# SCB confirmed rate updates from official pages, 3 Dec 2026 (scbank.com.eg).
import json, io

REV = "3 ديسمبر 2026"
SRC_CERT = "جدول أسعار شهادات بنك قناة السويس الرسمي (محدّث 3 ديسمبر 2026 09:45)"
SRC_SUKUK = "صفحة أسعار العائد على صكوك الودائع والشهادات بالفرع الإسلامي — بنك قناة السويس (محدّثة 3/12/2026 09:45)"

kb_path = "data/knowledge_base.json"
kb = json.load(io.open(kb_path, encoding="utf-8"))
for p in kb["products"]:
    if p["id"] == "scb-cert-classic":
        p["headlineRate"] = 18.85
        p["rateDisplay"] = "شهري 18.75% — ربع سنوي 18.85%"
        p["tiers"] = [
            {"label": "شهري", "rate": "18.75% سنوياً"},
            {"label": "ربع سنوي", "rate": "18.85% سنوياً"},
        ]
        p["sourceLabel"] = SRC_CERT
        p["reviewedDate"] = REV
    elif p["id"] == "scb-cert-infinity":
        p["rateTypeLabel"] = "متغير"
        p["headlineRate"] = 20.75
        p["rateDisplay"] = "يومي 20.50% — شهري 20.75%"
        p["payout"] = "يومي أو شهري"
        p["minAmount"] = "1,000,000 جم (مضاعفات 100,000 جم)"
        p["tiers"] = [
            {"label": "يومي", "rate": "20.50% سنوياً"},
            {"label": "شهري", "rate": "20.75% سنوياً"},
        ]
        p["sourceLabel"] = SRC_CERT
        p["reviewedDate"] = REV
json.dump(kb, io.open(kb_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

ex_path = "preview/egp_extra.json"
ex = json.load(io.open(ex_path, encoding="utf-8"))
for p in ex["products"]:
    if p["id"] == "isl-scb-sukuk-khair":
        p["headlineRate"] = 18.85
        p["rateDisplay"] = "18.75% شهرياً — 18.85% ربع سنوي"
        p["tiers"] = [
            {"label": "صرف شهري", "rate": "18.75% سنويًا"},
            {"label": "صرف ربع سنوي", "rate": "18.85% سنويًا"},
        ]
        p["sourceLabel"] = SRC_SUKUK
        p["reviewedDate"] = REV
json.dump(ex, io.open(ex_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("scb-cert-classic, scb-cert-infinity, isl-scb-sukuk-khair updated")
