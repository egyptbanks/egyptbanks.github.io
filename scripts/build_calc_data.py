#!/usr/bin/env python3
"""Build preview/calculator/calc-meta.json - the small side file the return calculator needs.

The calculator reads the products themselves from preview/egp_extra.json (the same file the homepage uses).
This file adds only what that file does not carry:
  banks      name (AR + EN), logo, colour and initials for every bank that has products
  published  the products whose own page exists in the repo (banks/<bank>/<product>/index.html)
  en         English display strings for the products, taken from the site's own translation map
             (data/en.json). A name the map does not carry gets an English label from OVERRIDES below;
             a product with neither is left out of the English page rather than shown in Arabic.

    python3 scripts/build_calc_data.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "preview", "calculator", "calc-meta.json")

# English labels for the products data/en.json does not translate (names built from figures).
OVERRIDES = {
    "bdc-td-periodic-10k": "Term deposit — monthly interest (min EGP 10,000)",
    "bdc-td-periodic-500k": "Term deposit — monthly interest (min EGP 500,000)",
    "bdc-td-maturity-10k": "Term deposit — interest at maturity (min EGP 10,000)",
    "bdc-td-maturity-500k": "Term deposit — interest at maturity (min EGP 500,000)",
    "bdc-td-maturity-6m-1m": "6-month term deposit — interest at maturity (min EGP 1 million)",
    "bdc-td-maturity-18m": "18-month term deposit — interest at maturity",
    "alex-prime-42-variable": "Alex Prime 42 certificate — variable return",
    "ebank-elite-3y": "Elite certificate, 3 years, EGP (fixed)",
    "ebank-motamyeza-3y": "Motamyeza certificate, 3 years, EGP (fixed)",
    "ebank-fixed-5y": "5-year certificate, EGP (fixed)",
    "ebank-variable-3y": "3-year certificate, EGP (variable)",
    "ebank-variable-plus-3y": "Variable Plus certificate, 3 years",
    "idb-prime-12m": "Prime deposits, 12 months",
    "idb-allegiance-18m": "Allegiance deposits, 18 months",
    "idb-step-up-6m": "Step-Up deposits, 6 months",
    "awb-flexi-3in1": "Flexi 3 in 1 term deposit",
    "baraka-td-6m-1y": "6-month and 1-year deposits with a monthly return",
    "nsb-cert-3y": "3-year certificate",
    "nsb-cert-cumulative-18m": "Cumulative certificate, 18 months",
    "nsb-rad-elgamil-1y": "Rad Elgamil deposit, 1 year (60+)",
    "nsb-rad-elgamil-3y": "Rad Elgamil deposit, 3 years (60+)",
    "mashreq-egp-cert": "EGP savings certificate — Mashreq (3 to 10 years)",
    "mashreq-fixed-deposit": "Fixed deposit — Mashreq (7 days to 1 year)",
    "mashreq-neo-cd-3y": "Mashreq NEO savings certificate — 3 years",
    "mashreq-neo-cd-5y": "Mashreq NEO savings certificate — 5 years",
    "mashreq-neo-cd-7y": "Mashreq NEO savings certificate — 7 years",
    "mashreq-neo-cd-10y": "Mashreq NEO savings certificate — 10 years",
    "baraka-sakk-10y": "Al Baraka sakk, 10 years",
    "alex-star-fixed-5y": "Alex Star certificate — fixed return (5 years)",
    "enbd-time-deposits": "Time Deposits",
    "enbd-goal-recurring": "Goal Recurring Deposits",
    "enbd-gold-savings-cert": "Gold Savings Certificates",
    "enbd-islamic-term-deposits": "Islamic Term Deposits",
    "enbd-mudaraba-general-investment": "Mudaraba General Investments",
    "enbd-wakala-deposits": "Wakala Deposits",
}

LABEL_OVERRIDES = {
    "إسلامي • متوقع متغير (حتى 14%)": "Islamic • projected, variable (up to 14%)",
    "متغير (سعر الكوريدور − 0.35%)": "Variable (corridor rate − 0.35%)",
}


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def main():
    extra = load("data/egp_extra.json")
    kb = load("preview/data/knowledge_base.json")
    pub = load("data/products.json")
    en = load("data/en.json")

    banks = {}
    for b in pub["banks"]:
        banks[b["id"]] = {"id": b["id"], "nameAr": b["nameAr"], "nameEn": b["nameEn"],
                          "logoUrl": "", "color": "#262A30", "initials": b["id"][:4],
                          "page": b.get("page", "")}
    for src in (kb.get("banks") or {}, extra.get("banks") or {}):
        for bid, b in src.items():
            if not b or not b.get("nameAr"):
                continue
            tgt = banks.setdefault(bid, {"id": bid, "nameAr": b.get("nameAr", ""), "nameEn": b.get("nameEn", "")})
            for k in ("nameAr", "nameEn", "logoUrl", "color", "fallbackInitials"):
                if b.get(k):
                    tgt["fallbackInitials" if k == "fallbackInitials" else k] = b[k]
    for bid, b in banks.items():
        if b.get("logoUrl"):
            b["logoUrl"] = "/" + b["logoUrl"].lstrip("/")

    used = sorted({p["bankId"] for p in extra["products"]})
    banks = {k: v for k, v in banks.items() if k in used}

    published = []
    for p in extra["products"]:
        path = os.path.join(ROOT, "banks", str(p["bankId"]).lower(), p["id"], "index.html")
        if os.path.isfile(path):
            published.append(p["id"])

    strings = {}
    untranslated = []
    for p in extra["products"]:
        if p.get("category") == "accounts":
            continue
        name = en.get(p["name"]) or OVERRIDES.get(p["id"])
        if not name:
            untranslated.append(p["id"])
            continue
        label = p.get("rateTypeLabel") or ""
        strings[p["id"]] = {
            "name": name,
            "rateTypeLabel": en.get(label) or LABEL_OVERRIDES.get(label) or label,
            "tax": en.get(p.get("tax") or "") or p.get("tax") or "",
        }

    meta = {"banks": banks, "published": published, "en": strings,
            "generatedFrom": "data/egp_extra.json + data/en.json + preview/data/knowledge_base.json"}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, separators=(",", ":"))
    print("calc-meta.json: %d banks, %d published pages, %d EN strings, %d untranslated"
          % (len(banks), len(published), len(strings), len(untranslated)))
    if untranslated:
        print("  untranslated:", ", ".join(untranslated))


if __name__ == "__main__":
    main()
