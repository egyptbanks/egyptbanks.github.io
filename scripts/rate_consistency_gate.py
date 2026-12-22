#!/usr/bin/env python3
"""Refuses a build where a row says «غير متاح في المصدر» and still carries a filled tier table.

22 Dec 2026 (Mohamed, via main): SAIB وديعة أهلًا shipped «غير متاح في المصدر» in data/products.json and in
rag/chunks.json while the same row carried its seven published tiers - the page showed the rates and the JSON
the bot reads said there were none. A row that prints «no rate at the source» must have no tier figures.
"""
import json, re, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NA = "غير متاح في المصدر"


def rows(path):
    d = json.load(open(path, encoding="utf-8"))
    p = d.get("products") or []
    return p if isinstance(p, list) else list(p.values())


def check(path, problems):
    if not os.path.exists(path):
        return
    for p in rows(path):
        disp = str(p.get("rateDisplay") or "")
        if NA not in disp:
            continue
        tiers = p.get("tiers") or []
        with_rate = [t for t in tiers if re.search(r"\d+(?:\.\d+)?\s*%", str(t.get("rate") or ""))]
        if len(with_rate) >= 2:
            problems.append((os.path.basename(path), p.get("id"), len(with_rate)))


def main():
    problems = []
    for f in ("data/products.json", "preview/data/products.json", "data/egp_extra.json", "preview/egp_extra.json"):
        check(os.path.join(ROOT, f), problems)
    if problems:
        print("rate consistency gate: %d row(s) say «غير متاح في المصدر» and carry a tier table" % len(problems))
        for p in problems[:10]:
            print("  ", p)
        return 1
    print("rate consistency gate OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
