"""Fails the build when a product names a bank the page cannot name.

22 Dec 2026 (Mohamed, via main): «عرض المزيد» died at 6 of 526 because data/knowledge_base.json carried
`egbank-current` without an EGBANK entry in its own banks map, and the card renderer read `bank.nameAr`
unguarded. The renderer now falls back to the id, but a product whose bank has no name is still a data
fault: the card would print a bare code where the bank's name belongs. This gate reads every product file
the page serves and fails if a product's bankId has no entry in that file's banks map.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FILES = [
    "data/knowledge_base.json",
    "data/egp_extra.json",
    "data/products.json",
    "data/usd.json",
]


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def main():
    # the page merges every file's banks into one map, so the rule is the union: a product may name a bank
    # that another served file describes, but that bank has to be described somewhere with a name.
    union = {}
    loaded = []
    for rel in FILES:
        path = os.path.join(ROOT, rel)
        if not os.path.isfile(path):
            continue
        data = load(rel)
        if not isinstance(data, dict):
            continue
        loaded.append((rel, data))
        banks = data.get("banks") or {}
        if isinstance(banks, list):
            banks = {b.get("id"): b for b in banks if isinstance(b, dict)}
        for bid, b in banks.items():
            if b and b.get("nameAr"):
                union[bid] = b

    problems = []
    checked = 0
    # knowledge_base.json is the file the first paint runs on, alone, before any other file is merged into the
    # page - so its own products must be covered by its own banks map, not by another file's.
    for rel, data in loaded:
        if rel != "data/knowledge_base.json":
            continue
        own = data.get("banks") or {}
        if isinstance(own, list):
            own = {b.get("id"): b for b in own if isinstance(b, dict)}
        for p in (data.get("products") or []):
            bid = p.get("bankId") if isinstance(p, dict) else None
            if bid and not (own.get(bid) or {}).get("nameAr"):
                problems.append("%s is served alone at first paint: bank %s has no name in its own banks map (product %s)" % (rel, bid, p.get("id")))
    for rel, data in loaded:
        missing = {}
        for p in (data.get("products") or []):
            if not isinstance(p, dict):
                continue
            bid = p.get("bankId")
            if not bid:
                continue
            checked += 1
            if bid not in union:
                missing.setdefault(bid, []).append(p.get("id"))
        for bid, ids in sorted(missing.items()):
            problems.append("%s: bank %s has no name anywhere, used by %d product(s) e.g. %s" % (rel, bid, len(ids), ids[0]))

    if problems:
        print("bank map gate STOP: %d bank(s) used by products have no name" % len(problems))
        for p in problems[:20]:
            print("   " + p)
        sys.exit(1)
    print("bank map gate OK: %d products, every bankId has a name (%d banks known)" % (checked, len(union)))
    return 0


if __name__ == "__main__":
    main()
