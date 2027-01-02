#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2 Jan 2027 (Mohamed, via main): a card must not contradict its own place in the ranking.

Two contradictions reached the visitor:
  1. a card with a rate (headlineRate > 0, so the compare table sorts it) still carried the note
     «أساس الترتيب: غير متاح» - the card told the reader it was not ranked while it was.
  2. ten rows printed a rate in their cell but had no headlineRate, so the ranking never saw them:
     the visitor reads 21.00% on a card that sits at the bottom with the unranked ones.

Hard checks, every product:
  1. headlineRate > 0 and rankNote starting with «أساس الترتيب: غير متاح» -> fail.
  2. a row whose text names the corridor or the central bank prints a standalone rate of 5% or more, its
     headlineRate is empty, and it is not in data/rank_unread.json (the rows whose printed number has not
     been read from the bank yet) -> fail.
  3. a ranked row whose cell prints a different number than the one it is ranked by -> fail. This is the
     check that keeps a card from carrying a figure nothing read from the bank this cycle.
     A margin such as «سعر الكوريدور + 0.50%» is not a rate and does not trip this.
Usage: python3 scripts/rank_consistency_gate.py
"""
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREES = ("egp_extra.json", "knowledge_base.json", "usd.json")
PCT = re.compile(r"(?<![\d.])(\d{1,2}(?:[.,]\d{1,3})?)\s*%")
# check 2 covers the rows whose own text names the corridor or the central bank: that is the set the ranking
# pass is about (a rate linked to a published formula). Upfront-payment cards elsewhere print a percentage
# that is not an annual rate, and they are not this gate's business.
CORRIDOR = re.compile(r"كوريدور|المركزي|corridor|CBE", re.I)
CONTRA = "أساس الترتيب: غير متاح"


def rows():
    for f in TREES:
        d = json.load(open(os.path.join(REPO, "data", f), encoding="utf-8"))
        for p in d.get("products") or []:
            yield f, p


def _text(p):
    parts = [p.get("name", ""), p.get("rateDisplay", ""), p.get("rateTypeLabel", ""), " ".join(p.get("notes") or [])]
    for t in p.get("tiers") or []:
        parts += [str(t.get("label", "")), str(t.get("rate", ""))]
    return " | ".join(str(x) for x in parts if x)


def printed_rates(p):
    vals = [float(m.replace(",", ".")) for m in PCT.findall(str(p.get("rateDisplay") or ""))]
    return [v for v in vals if 5 <= v <= 40]


def printed_rate(p):
    vals = printed_rates(p)
    return max(vals) if vals else None


def report():
    try:
        unread = {r["id"] for r in json.load(open(os.path.join(REPO, "data/rank_unread.json"), encoding="utf-8")).get("rows") or []}
    except Exception:
        unread = set()
    bad = []
    for f, p in rows():
        try:
            h = float(p.get("headlineRate"))
        except Exception:
            h = None
        note = str(p.get("rankNote") or "")
        if h and h > 0 and note.startswith(CONTRA):
            bad.append("%s %s: ranked at %s%% but the note says «أساس الترتيب: غير متاح»" % (f, p["id"], p["headlineRate"]))
            continue
        r = printed_rate(p)
        if not (h and h > 0) and p["id"] not in unread and CORRIDOR.search(_text(p)):
            if r is not None:
                bad.append("%s %s: prints %s%% but headlineRate is empty and it is not in data/rank_unread.json"
                           % (f, p["id"], ("%g" % r)))
        elif h and h > 0 and CORRIDOR.search(_text(p)) and printed_rates(p) and not any(abs(h - v) <= 0.02 for v in printed_rates(p)):
            # 3. a ranked corridor card whose cell prints numbers, none of which is the one it is ranked by
            bad.append("%s %s: ranked at %s%% but the cell prints %s and nothing matches"
                       % (f, p["id"], ("%g" % h), ", ".join("%g%%" % v for v in printed_rates(p))))
    if bad:
        print("RANK CONSISTENCY GATE FAIL: %d problem(s):" % len(bad))
        for b in bad[:12]:
            print("   " + b)
        print("   fix: a ranked row describes its real basis; a row that prints a rate either carries headlineRate "
              "from the bank's page or sits in data/rank_unread.json until the number is read")
        return 1
    print("RANK CONSISTENCY GATE OK: no card contradicts its ranking basis (%d rows declared unread)" % len(unread))
    return 0


def assert_ok():
    if report() != 0:
        raise SystemExit("stopped by the rank consistency gate: a card would contradict its ranking")


if __name__ == "__main__":
    sys.exit(report())
